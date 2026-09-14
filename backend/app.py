"""
Aplicación Flask para SQF Chequeos - Gestión de formularios en línea
"""

import os
import json
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
from config import config
from models import db, Usuario, Formulario, Auditoria
from catalogs import MODULOS, CATALOGO, CATALOGO_MEDICION, CATALOGO_TABLA, CATALOGO_PERSONAL, CATALOGO_SECCIONES

# Inicializar Flask
app = Flask(__name__, 
            template_folder='../frontend/templates',
            static_folder='../frontend/static')

# Configuración
env = os.getenv('FLASK_ENV', 'development')
app.config.from_object(config[env])

# Inicializar extensiones
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# ============================================================================
# CONTEXTO DE APLICACIÓN
# ============================================================================

@app.before_request
def antes_request():
    """Registrar IP en sesión para auditoría"""
    if 'ip_address' not in session:
        session['ip_address'] = request.remote_addr

def registrar_auditoria(accion, tabla, id_registro=None, cambios=None):
    """Registrar acción en auditoría"""
    if not current_user.is_authenticated:
        return
    
    auditoria = Auditoria(
        usuario_id=current_user.id,
        accion=accion,
        tabla=tabla,
        id_registro=id_registro,
        cambios=json.dumps(cambios) if cambios else None,
        ip_address=session.get('ip_address')
    )
    db.session.add(auditoria)
    db.session.commit()

# ============================================================================
# RUTAS DE AUTENTICACIÓN
# ============================================================================

@app.route('/')
def index():
    """Página principal"""
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login de usuario"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        usuario = Usuario.query.filter_by(username=username).first()
        
        if usuario and usuario.check_password(password) and usuario.activo:
            login_user(usuario, remember=request.form.get('recordarme'))
            registrar_auditoria('login', 'usuarios', usuario.id)
            return redirect(url_for('home'))
        else:
            return render_template('login.html', error='Usuario o contraseña incorrectos')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Logout de usuario"""
    registrar_auditoria('logout', 'usuarios', current_user.id)
    logout_user()
    return redirect(url_for('login'))

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    """Registro de nuevo usuario (solo admin)"""
    if request.method == 'POST':
        # Este endpoint normalmente solo es para admin
        # Por ahora permitimos auto-registro para pruebas
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        nombre_completo = request.form.get('nombre_completo')
        modulo = request.form.get('modulo')
        
        if Usuario.query.filter_by(username=username).first():
            return render_template('registro.html', error='El usuario ya existe')
        
        usuario = Usuario(
            username=username,
            email=email,
            nombre_completo=nombre_completo,
            modulo=modulo,
            rol='operario'
        )
        usuario.set_password(password)
        
        db.session.add(usuario)
        db.session.commit()
        
        registrar_auditoria('crear_usuario', 'usuarios', usuario.id)
        
        return redirect(url_for('login'))
    
    return render_template('registro.html', modulos=MODULOS)

# ============================================================================
# RUTAS PRINCIPALES
# ============================================================================

@app.route('/home')
@login_required
def home():
    """Página principal después de login"""
    return render_template('home.html', modulos=MODULOS)

@app.route('/modulo/<modulo>')
@login_required
def seleccionar_modulo(modulo):
    """Seleccionar módulo y tipo de formulario"""
    if modulo not in MODULOS:
        return jsonify({'error': 'Módulo no válido'}), 400
    
    formularios = {
        'grid': {cod: ent for cod, ent in CATALOGO.items() if ent.get('modulo') == modulo},
        'medicion': {cod: ent for cod, ent in CATALOGO_MEDICION.items() if ent.get('modulo') == modulo},
        'tabla': {cod: ent for cod, ent in CATALOGO_TABLA.items() if ent.get('modulo') == modulo},
        'personal': {cod: ent for cod, ent in CATALOGO_PERSONAL.items() if ent.get('modulo') == modulo},
        'secciones': {cod: ent for cod, ent in CATALOGO_SECCIONES.items() if ent.get('modulo') == modulo},
    }
    
    return render_template('seleccionar_formato.html', 
                         modulo=modulo, 
                         formularios=formularios)

@app.route('/formulario/<tipo>/<codigo>', methods=['GET', 'POST'])
@login_required
def formulario(tipo, codigo):
    """Mostrar formulario dinámico"""
    
    catalogo_map = {
        'grid': CATALOGO,
        'medicion': CATALOGO_MEDICION,
        'tabla': CATALOGO_TABLA,
        'personal': CATALOGO_PERSONAL,
        'secciones': CATALOGO_SECCIONES,
    }
    
    if tipo not in catalogo_map or codigo not in catalogo_map[tipo]:
        return jsonify({'error': 'Formulario no encontrado'}), 404
    
    entry = catalogo_map[tipo][codigo]
    
    if request.method == 'POST':
        # Guardar formulario
        try:
            datos = request.form.to_dict()
            
            # Procesar firmas si existen
            if 'firma_responsable' in request.files:
                firma_file = request.files['firma_responsable']
                if firma_file:
                    # Guardar firma temporalmente
                    firma_path = f"firmas/{codigo}_{datetime.now().timestamp()}_resp.png"
                    os.makedirs('firmas', exist_ok=True)
                    firma_file.save(firma_path)
                    datos['firma_responsable'] = firma_path
            
            if 'firma_supervisor' in request.files:
                firma_file = request.files['firma_supervisor']
                if firma_file:
                    firma_path = f"firmas/{codigo}_{datetime.now().timestamp()}_sup.png"
                    firma_file.save(firma_path)
                    datos['firma_supervisor'] = firma_path
            
            # Crear formulario
            formulario_obj = Formulario(
                codigo=codigo,
                tipo=tipo,
                modulo=entry.get('modulo'),
                usuario_id=current_user.id,
                datos_json=json.dumps(datos)
            )
            
            db.session.add(formulario_obj)
            db.session.commit()
            
            registrar_auditoria('crear_formulario', 'formularios', formulario_obj.id)
            
            return jsonify({
                'success': True,
                'mensaje': 'Formulario guardado correctamente',
                'formulario_id': formulario_obj.id,
                'redirect': url_for('historial')
            })
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    # Obtener datos para llenar campos automáticos
    contexto = {
        'codigo': codigo,
        'tipo': tipo,
        'entry': entry,
        'usuario': current_user,
        'fecha_actual': datetime.now().strftime('%d/%m/%Y'),
    }
    
    return render_template(f'formularios/{tipo}.html', **contexto)

# ============================================================================
# HISTORIAL Y GESTIÓN DE FORMULARIOS
# ============================================================================

@app.route('/historial')
@login_required
def historial():
    """Ver historial de formularios del usuario"""
    page = request.args.get('page', 1, type=int)
    
    formularios = Formulario.query.filter_by(usuario_id=current_user.id)\
        .order_by(Formulario.fecha_creacion.desc())\
        .paginate(page=page, per_page=10)
    
    return render_template('historial.html', formularios=formularios)

@app.route('/formulario/<int:id>/descargar')
@login_required
def descargar_formulario(id):
    """Descargar PDF del formulario"""
    formulario = Formulario.query.get(id)
    
    if not formulario or formulario.usuario_id != current_user.id:
        return jsonify({'error': 'No autorizado'}), 403
    
    registrar_auditoria('descargar_pdf', 'formularios', id)
    
    # Aquí se enviaría el archivo PDF
    # Por ahora retornamos JSON
    return jsonify({
        'success': True,
        'mensaje': 'Descarga iniciada',
        'formulario': {
            'id': formulario.id,
            'codigo': formulario.codigo,
            'tipo': formulario.tipo,
            'fecha': formulario.fecha_creacion.strftime('%d/%m/%Y %H:%M')
        }
    })

@app.route('/formulario/<int:id>/eliminar', methods=['POST'])
@login_required
def eliminar_formulario(id):
    """Eliminar formulario"""
    formulario = Formulario.query.get(id)
    
    if not formulario or formulario.usuario_id != current_user.id:
        return jsonify({'error': 'No autorizado'}), 403
    
    try:
        # Eliminar firmas asociadas si existen
        datos = json.loads(formulario.datos_json)
        if 'firma_responsable' in datos and os.path.exists(datos['firma_responsable']):
            os.remove(datos['firma_responsable'])
        if 'firma_supervisor' in datos and os.path.exists(datos['firma_supervisor']):
            os.remove(datos['firma_supervisor'])
        
        db.session.delete(formulario)
        db.session.commit()
        
        registrar_auditoria('eliminar_formulario', 'formularios', id)
        
        return jsonify({'success': True, 'mensaje': 'Formulario eliminado'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

# ============================================================================
# ADMIN - GESTIÓN DE USUARIOS
# ============================================================================

@app.route('/admin/usuarios')
@login_required
def admin_usuarios():
    """Panel de administración de usuarios (solo admin)"""
    if current_user.rol != 'admin':
        return jsonify({'error': 'No autorizado'}), 403
    
    usuarios = Usuario.query.all()
    return render_template('admin/usuarios.html', usuarios=usuarios)

@app.route('/admin/auditorias')
@login_required
def admin_auditorias():
    """Ver auditorías (solo admin)"""
    if current_user.rol != 'admin':
        return jsonify({'error': 'No autorizado'}), 403
    
    page = request.args.get('page', 1, type=int)
    auditorias = Auditoria.query.order_by(Auditoria.fecha.desc())\
        .paginate(page=page, per_page=20)
    
    return render_template('admin/auditorias.html', auditorias=auditorias)

# ============================================================================
# MANEJO DE ERRORES
# ============================================================================

@app.errorhandler(404)
def no_encontrado(error):
    return render_template('error.html', 
                         codigo=404, 
                         mensaje='Página no encontrada'), 404

@app.errorhandler(500)
def error_servidor(error):
    db.session.rollback()
    return render_template('error.html', 
                         codigo=500, 
                         mensaje='Error del servidor'), 500

# ============================================================================
# CREAR USUARIOS DE PRUEBA
# ============================================================================

def crear_usuarios_prueba():
    """Crear usuarios de prueba si no existen"""
    if Usuario.query.count() == 0:
        # Admin
        admin = Usuario(
            username='admin',
            email='admin@comercializadoraaz.com',
            nombre_completo='Administrador',
            rol='admin',
            modulo='PRODUCCION',
            activo=True
        )
        admin.set_password('admin123')
        
        # Supervisor
        supervisor = Usuario(
            username='supervisor',
            email='supervisor@comercializadoraaz.com',
            nombre_completo='Genesis Lopez',
            rol='supervisor',
            modulo='PRODUCCION',
            activo=True
        )
        supervisor.set_password('supervisor123')
        
        # Operario
        operario = Usuario(
            username='operario',
            email='operario@comercializadoraaz.com',
            nombre_completo='Operario Demo',
            rol='operario',
            modulo='PRODUCCION',
            activo=True
        )
        operario.set_password('operario123')
        
        db.session.add_all([admin, supervisor, operario])
        db.session.commit()
        
        print("✅ Usuarios de prueba creados:")
        print("   Admin: admin / admin123")
        print("   Supervisor: supervisor / supervisor123")
        print("   Operario: operario / operario123")

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    with app.app_context():
        # Crear tablas
        db.create_all()
        # Crear usuarios de prueba
        crear_usuarios_prueba()
    
    print("\n🚀 Aplicación iniciada!")
    print("📍 Accede a: http://localhost:5000")
    print("📝 Usa las credenciales de prueba mostradas arriba\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
