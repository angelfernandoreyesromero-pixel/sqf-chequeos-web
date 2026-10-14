"""
Aplicación Flask para AZ Chequeos - Gestión de formularios en línea
"""

import os
import json
import io
import zipfile
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_from_directory, send_file, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import extract, inspect, text
from werkzeug.security import generate_password_hash
from config import config
from models import db, Usuario, Formulario, Auditoria
from catalogs import MODULOS, MESES_ES, CATALOGO, CATALOGO_MEDICION, CATALOGO_TABLA, CATALOGO_PERSONAL, CATALOGO_SECCIONES, CATALOGO_DIARIO, ASIGNACION_PERSONAL
from time_utils import ahora_guatemala
import pdf_generator

# Inicializar Flask
app = Flask(__name__, 
            template_folder='../frontend/templates',
            static_folder='../frontend/static')
RUTA_VENTAS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ruta-ventas'))

CATALOGOS_FORMULARIOS = {
    'grid': CATALOGO,
    'medicion': CATALOGO_MEDICION,
    'tabla': CATALOGO_TABLA,
    'personal': CATALOGO_PERSONAL,
    'secciones': CATALOGO_SECCIONES,
    'diario': CATALOGO_DIARIO,
}
FORMULARIOS_POR_CODIGO = {
    codigo: (tipo, entry)
    for tipo, catalogo in CATALOGOS_FORMULARIOS.items()
    for codigo, entry in catalogo.items()
}

# Configuración
env = os.getenv('FLASK_ENV', 'development')
app.config.from_object(config[env])
if env == 'production' and not os.getenv('SECRET_KEY'):
    raise RuntimeError('SECRET_KEY debe definirse en producción.')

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


@app.context_processor
def contexto_logo():
    """Expone el logo solo cuando el archivo está instalado en static/img."""
    rutas_logo = (
        ('img/logo.png', os.path.join(app.static_folder, 'img', 'logo.png')),
        ('logo.png', os.path.join(app.static_folder, 'logo.png')),
    )
    logo_url = next((url for url, ruta in rutas_logo if os.path.isfile(ruta) and os.path.getsize(ruta) > 0), None)
    return {'logo_url': logo_url}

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


def modulos_usuario(usuario):
    """Devuelve módulos explícitos y los derivados de R asignados."""
    if usuario.rol == 'admin':
        return set(MODULOS)
    modulos = {modulo.strip().upper() for modulo in (usuario.modulo or '').split(',') if modulo.strip()}
    for codigo in formularios_usuario(usuario):
        entry = FORMULARIOS_POR_CODIGO[codigo][1]
        if entry.get('modulo'):
            modulos.add(entry['modulo'])
    return modulos


def formularios_usuario(usuario):
    """Devuelve los R permitidos; null conserva el acceso previo por módulo."""
    codigos_validos = set(FORMULARIOS_POR_CODIGO)
    if usuario.rol == 'admin':
        return codigos_validos
    if usuario.formularios_permitidos is not None:
        return set(usuario.formularios_permitidos.split(',')) & codigos_validos
    modulos = {modulo.strip().upper() for modulo in (usuario.modulo or '').split(',') if modulo.strip()}
    return {
        codigo for codigo, (_, entry) in FORMULARIOS_POR_CODIGO.items()
        if entry.get('modulo') in modulos
    }


def catalogos_por_modulo(modulo, usuario):
    permitidos = formularios_usuario(usuario)
    return {
        tipo: {
            codigo: entry for codigo, entry in catalogo.items()
            if entry.get('modulo') == modulo and codigo in permitidos
        }
        for tipo, catalogo in CATALOGOS_FORMULARIOS.items()
    }

# ============================================================================
# RUTAS DE AUTENTICACIÓN
# ============================================================================

@app.route('/')
def index():
    """Página principal"""
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    return render_template('login.html')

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

# ============================================================================
# RUTAS PRINCIPALES
# ============================================================================

@app.route('/home')
@login_required
def home():
    """Página principal después de login"""
    return render_template('home.html', modulos=sorted(modulos_usuario(current_user)))


@app.route('/ruta-ventas/', defaults={'filename': 'index.html'})
@app.route('/ruta-ventas/<path:filename>')
@login_required
def ruta_ventas(filename):
    """Servir la aplicación AZ Ruta únicamente a usuarios autenticados."""
    return send_from_directory(RUTA_VENTAS_DIR, filename)


@app.route('/usuarios', methods=['GET', 'POST'])
@login_required
def usuarios():
    """Crear y consultar usuarios; disponible únicamente para administradores."""
    if current_user.rol != 'admin':
        return jsonify({'error': 'Solo un administrador puede gestionar usuarios'}), 403

    error = None
    if request.method == 'POST':
        nombre = request.form.get('nombre_completo', '').strip()
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        rol = request.form.get('rol', 'operario').strip().lower()
        modulos = [modulo.strip().upper() for modulo in request.form.getlist('modulos') if modulo.strip()]
        formularios_permitidos = list(dict.fromkeys(request.form.getlist('formularios_permitidos')))

        if not nombre or not username or not email or not password:
            error = 'Completa todos los campos obligatorios.'
        elif len(password) < 6:
            error = 'La contraseña debe tener al menos 6 caracteres.'
        elif rol not in {'admin', 'supervisor', 'operario'}:
            error = 'El rol seleccionado no es válido.'
        elif any(modulo not in MODULOS for modulo in modulos):
            error = 'El módulo seleccionado no es válido.'
        elif any(codigo not in FORMULARIOS_POR_CODIGO for codigo in formularios_permitidos):
            error = 'El registro seleccionado no es válido.'
        elif not modulos and not formularios_permitidos:
            error = 'Selecciona al menos un módulo o un registro R.'
        elif Usuario.query.filter_by(username=username).first():
            error = 'Ese nombre de usuario ya existe.'
        elif Usuario.query.filter_by(email=email).first():
            error = 'Ese correo ya está registrado.'
        else:
            modulos.extend(
                FORMULARIOS_POR_CODIGO[codigo][1]['modulo']
                for codigo in formularios_permitidos
                if FORMULARIOS_POR_CODIGO[codigo][1].get('modulo')
            )
            nuevo_usuario = Usuario(
                nombre_completo=nombre,
                username=username,
                email=email,
                rol=rol,
                modulo=','.join(dict.fromkeys(modulos)) or None,
                formularios_permitidos=','.join(formularios_permitidos),
                activo=True,
            )
            nuevo_usuario.set_password(password)
            db.session.add(nuevo_usuario)
            db.session.commit()
            registrar_auditoria('crear_usuario', 'usuarios', nuevo_usuario.id)
            return redirect(url_for('usuarios'))

    lista_usuarios = Usuario.query.order_by(Usuario.nombre_completo).all()
    return render_template(
        'usuarios.html',
        usuarios=lista_usuarios,
        error=error,
        modulos=MODULOS,
        formularios_disponibles=FORMULARIOS_POR_CODIGO,
        registros_por_usuario={usuario.id: formularios_usuario(usuario) for usuario in lista_usuarios},
    )

@app.route('/usuarios/<int:usuario_id>/modulos', methods=['POST'])
@login_required
def actualizar_modulos_usuario(usuario_id):
    """Actualiza módulos sin modificar contraseña ni registros históricos."""
    if current_user.rol != 'admin':
        return jsonify({'error': 'Solo un administrador puede gestionar usuarios'}), 403
    usuario = Usuario.query.get_or_404(usuario_id)
    modulos = [modulo.strip().upper() for modulo in request.form.getlist('modulos') if modulo.strip()]
    if any(modulo not in MODULOS for modulo in modulos):
        return jsonify({'error': 'El módulo seleccionado no es válido'}), 400
    usuario.modulo = ','.join(dict.fromkeys(modulos)) or None
    db.session.commit()
    registrar_auditoria('actualizar_modulos_usuario', 'usuarios', usuario.id)
    return redirect(url_for('usuarios'))


@app.route('/usuarios/<int:usuario_id>/formularios', methods=['POST'])
@login_required
def actualizar_formularios_usuario(usuario_id):
    """Actualiza los R permitidos sin alterar módulos ni registros históricos."""
    if current_user.rol != 'admin':
        return jsonify({'error': 'Solo un administrador puede gestionar usuarios'}), 403
    usuario = Usuario.query.get_or_404(usuario_id)
    formularios = list(dict.fromkeys(request.form.getlist('formularios_permitidos')))
    if any(codigo not in FORMULARIOS_POR_CODIGO for codigo in formularios):
        return jsonify({'error': 'El registro seleccionado no es válido'}), 400
    usuario.formularios_permitidos = ','.join(formularios)
    db.session.commit()
    registrar_auditoria('actualizar_formularios_usuario', 'usuarios', usuario.id)
    return redirect(url_for('usuarios'))


@app.route('/usuarios/<int:usuario_id>/estado', methods=['POST'])
@login_required
def cambiar_estado_usuario(usuario_id):
    """Activa o inactiva el acceso sin tocar formularios ni auditorías."""
    if current_user.rol != 'admin':
        return jsonify({'error': 'Solo un administrador puede gestionar usuarios'}), 403
    usuario = Usuario.query.get_or_404(usuario_id)
    if usuario.id == current_user.id:
        return jsonify({'error': 'No puedes cambiar el estado de tu propio usuario'}), 400
    usuario.activo = request.form.get('activo') == '1'
    db.session.commit()
    registrar_auditoria('activar_usuario' if usuario.activo else 'inactivar_usuario', 'usuarios', usuario.id)
    return redirect(url_for('usuarios'))


@app.route('/usuarios/<int:usuario_id>/eliminar', methods=['POST'])
@login_required
def eliminar_usuario(usuario_id):
    """Elimina el acceso, conservando los registros históricos del usuario."""
    if current_user.rol != 'admin':
        return jsonify({'error': 'Solo un administrador puede gestionar usuarios'}), 403
    usuario = Usuario.query.get_or_404(usuario_id)
    if usuario.id == current_user.id:
        return jsonify({'error': 'No puedes eliminar tu propio usuario'}), 400

    # No se borra la fila: formularios y auditorías conservan su usuario_id.
    usuario.activo = False
    usuario.username = f'eliminado_{usuario.id}_{usuario.username}'[:80]
    usuario.email = f'eliminado_{usuario.id}_{usuario.email}'[:120]
    usuario.set_password(os.urandom(32).hex())
    db.session.commit()
    registrar_auditoria('eliminar_acceso_usuario', 'usuarios', usuario.id)
    return redirect(url_for('usuarios'))


@app.route('/usuarios/<int:usuario_id>/password', methods=['POST'])
@login_required
def cambiar_password_usuario(usuario_id):
    """Permite al administrador establecer una nueva contraseña sin mostrar la anterior."""
    if current_user.rol != 'admin':
        return jsonify({'error': 'Solo un administrador puede gestionar usuarios'}), 403
    usuario = Usuario.query.get_or_404(usuario_id)
    password = request.form.get('password', '')
    if len(password) < 6:
        return jsonify({'error': 'La contraseña debe tener al menos 6 caracteres'}), 400
    usuario.set_password(password)
    db.session.commit()
    registrar_auditoria('cambiar_password_usuario', 'usuarios', usuario.id)
    return redirect(url_for('usuarios'))

@app.route('/modulo/<modulo>')
@login_required
def seleccionar_modulo(modulo):
    """Seleccionar módulo y tipo de formulario"""
    if modulo not in MODULOS:
        return jsonify({'error': 'Módulo no válido'}), 400
    if modulo not in modulos_usuario(current_user):
        return jsonify({'error': 'No tienes permiso para acceder a este módulo'}), 403
    if modulo == 'CALIDAD':
        return redirect(url_for('modulo_calidad'))
    
    formularios = catalogos_por_modulo(modulo, current_user)
    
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
        'diario': CATALOGO_DIARIO,
    }
    
    if tipo not in catalogo_map or codigo not in catalogo_map[tipo]:
        return jsonify({'error': 'Formulario no encontrado'}), 404
    
    entry = catalogo_map[tipo][codigo]
    if entry.get('modulo') not in modulos_usuario(current_user):
        return jsonify({'error': 'No tienes permiso para acceder a este formulario'}), 403
    if codigo not in formularios_usuario(current_user):
        return jsonify({'error': 'No tienes permiso para acceder a este registro'}), 403

    borrador = {}
    borrador_id = request.args.get('borrador', type=int)
    if tipo == 'diario' and codigo in ('R-10', 'R-39', 'R-50', 'R-53', 'R-74', 'R-71') and borrador_id:
        borrador_obj = Formulario.query.filter_by(
            id=borrador_id,
            codigo=codigo,
            usuario_id=current_user.id,
        ).first_or_404()
        borrador = json.loads(borrador_obj.datos_json or '{}')
    
    if request.method == 'POST':
        try:
            datos = request.form.to_dict()
            datos['fecha'] = ahora_guatemala().strftime('%d/%m/%Y %H:%M:%S')
            datos.setdefault('mes', MESES_ES[ahora_guatemala().month - 1])
            datos.setdefault('anio', str(ahora_guatemala().year))

            asignacion = ASIGNACION_PERSONAL.get(codigo)
            if asignacion:
                campos_asignados = {
                    'responsables': 'responsable',
                    'supervisores': 'supervisor',
                }
                if tipo == 'diario' and codigo == 'R-74':
                    campos_asignados = {
                        'responsables': 'r74_responsable',
                        'supervisores': 'r74_verificador',
                    }
                for rol, campo in campos_asignados.items():
                    opciones = asignacion[rol]
                    valor = datos.get(campo, '').strip()
                    if (opciones and valor and valor not in opciones) or (not opciones and valor):
                        return jsonify({'error': f'{campo.replace("_", " ").capitalize()} no válido para {codigo}.'}), 400

            # No se permite cerrar un registro sin responsables ni firmas.
            if not (tipo == 'diario' and codigo in ('R-10', 'R-39', 'R-50', 'R-53', 'R-74', 'R-71') and request.form.get('accion') == 'borrador'):
                if asignacion:
                    campos_obligatorios = []
                    if asignacion['responsables']:
                        campo_responsable = 'r74_responsable' if tipo == 'diario' and codigo == 'R-74' else 'responsable'
                        campos_obligatorios.append(campo_responsable)
                    campo_supervisor = 'r74_verificador' if tipo == 'diario' and codigo == 'R-74' else 'supervisor'
                    if asignacion['supervisores']:
                        campos_obligatorios.append(campo_supervisor)
                else:
                    campos_obligatorios = [] if tipo == 'diario' and codigo == 'R-28' else ['responsable', 'supervisor']
                faltantes = [campo for campo in campos_obligatorios if not datos.get(campo, '').strip()]
                if tipo == 'personal' and codigo == 'R-03':
                    for indice in range(entry.get('filas', 0)):
                        for firma in ('firma', 'firma_enterado'):
                            if not datos.get(f'persona_{indice}_{firma}', '').startswith('data:image/'):
                                faltantes.append(f'firma de la fila {indice + 1}')
                elif tipo == 'diario' and codigo == 'R-01':
                    for firma in ('responsable', 'supervisor'):
                        if not datos.get(f'r01_0_firma_{firma}', '').startswith('data:image/'):
                            faltantes.append('firma de la fila 1')
                elif tipo == 'diario' and codigo == 'R-39':
                    for indice in range(len(entry.get('dias', []))):
                        for firma in ('responsable', 'verificacion'):
                            if not datos.get(f'r39_firma_{firma}_{indice}', '').startswith('data:image/'):
                                faltantes.append(f'firma de la fila {indice + 1}')
                elif tipo == 'diario' and codigo == 'R-21':
                    for firma in ('r21_firma_responsable', 'r21_firma_verificacion'):
                        if not datos.get(firma, '').startswith('data:image/'):
                            faltantes.append(firma.replace('_', ' '))
                elif tipo == 'diario' and codigo == 'R-28':
                    for firma in ('r28_firma_empleado', 'r28_firma_supervisor'):
                        if not datos.get(firma, '').startswith('data:image/'):
                            faltantes.append(firma.replace('_', ' '))
                elif tipo == 'diario' and codigo == 'R-50':
                    if not datos.get('r50_firma_verificacion', '').startswith('data:image/'):
                        faltantes.append('r50_firma_verificacion')
                    for seccion in entry.get('secciones_limpieza', []):
                        for semana in range(entry.get('semanas', 0)):
                            for firma in ('empleado', 'supervisor'):
                                clave = f"r50_{seccion['codigo']}_{semana}_firma_{firma}"
                                if not datos.get(clave, '').startswith('data:image/'):
                                    faltantes.append(firma + f' semana {semana + 1}')
                elif tipo == 'diario' and codigo == 'R-53':
                    for fila in range(entry.get('filas', 0)):
                        if not datos.get(f'r53_firma_{fila}', '').startswith('data:image/'):
                            faltantes.append(f'firma de verificador de la fila {fila + 1}')
                elif tipo == 'diario' and codigo == 'R-74':
                    for bloque in range(entry.get('bloques', 0)):
                        for firma in ('responsable', 'verificacion'):
                            if not datos.get(f'r74_firma_{firma}_{bloque}', '').startswith('data:image/'):
                                faltantes.append(f'firma del bloque {bloque + 1}')
                else:
                    firmas = ('firma_responsable', 'firma_verificacion') if tipo == 'personal' else ('firma_responsable', 'firma_supervisor')
                    for firma in firmas:
                        if not datos.get(firma, '').startswith('data:image/'):
                            faltantes.append(firma.replace('_', ' '))
                if faltantes:
                    return jsonify({'error': 'Completa responsable, supervisor y todas las firmas antes de guardar.'}), 400

            if tipo == 'diario' and codigo in ('R-10', 'R-39', 'R-50', 'R-53', 'R-74', 'R-71'):
                accion = request.form.get('accion', 'finalizar')
                if accion == 'borrador':
                    draft_id = request.form.get('borrador_id', type=int)
                    datos['estado'] = 'borrador'

                    if draft_id:
                        formulario_obj = Formulario.query.filter_by(
                            id=draft_id,
                            codigo=codigo,
                            usuario_id=current_user.id,
                        ).first_or_404()
                    else:
                        formulario_obj = Formulario(
                            codigo=codigo,
                            tipo=tipo,
                            modulo=entry.get('modulo'),
                            usuario_id=current_user.id,
                            datos_json='{}',
                        )
                        db.session.add(formulario_obj)
                        db.session.flush()

                    if codigo == 'R-10':
                        datos_previos = json.loads(formulario_obj.datos_json or '{}')
                        for clave, valor in datos_previos.items():
                            if clave.startswith('foto_') and clave not in datos:
                                datos[clave] = valor
                        carpeta_fotos = os.path.join(app.static_folder, 'uploads', 'r10')
                        os.makedirs(carpeta_fotos, exist_ok=True)
                        for indice in range(len(entry.get('horarios', []))):
                            archivo = request.files.get(f'foto_{indice}')
                            if archivo and archivo.filename:
                                extension = os.path.splitext(archivo.filename)[1].lower() or '.jpg'
                                nombre = f'r10_{formulario_obj.id}_{indice}_{ahora_guatemala().strftime("%Y%m%d%H%M%S")}{extension}'
                                archivo.save(os.path.join(carpeta_fotos, nombre))
                                datos[f'foto_{indice}'] = f'uploads/r10/{nombre}'

                    formulario_obj.datos_json = json.dumps(datos)
                    db.session.commit()
                    registrar_auditoria('guardar_borrador', 'formularios', formulario_obj.id)
                    return jsonify({
                        'success': True,
                        'estado': 'borrador',
                        'formulario_id': formulario_obj.id,
                        'mensaje': 'Borrador guardado correctamente.',
                        'pdf_url': None,
                        'redirect': url_for('formulario', tipo='diario', codigo=codigo, borrador=formulario_obj.id),
                    })

                if codigo == 'R-10':
                    draft_id = request.form.get('borrador_id', type=int)
                    datos['estado'] = 'completado'
                    carpeta_fotos = os.path.join(app.static_folder, 'uploads', 'r10')
                    os.makedirs(carpeta_fotos, exist_ok=True)

                    if draft_id:
                        formulario_obj = Formulario.query.filter_by(
                            id=draft_id,
                            codigo=codigo,
                            usuario_id=current_user.id,
                        ).first_or_404()
                        datos_previos = json.loads(formulario_obj.datos_json or '{}')
                        for clave, valor in datos_previos.items():
                            if clave.startswith('foto_') and clave not in datos:
                                datos[clave] = valor
                    else:
                        formulario_obj = Formulario(
                            codigo=codigo,
                            tipo=tipo,
                            modulo=entry.get('modulo'),
                            usuario_id=current_user.id,
                            datos_json='{}',
                        )
                        db.session.add(formulario_obj)
                        db.session.flush()

                    for indice in range(len(entry.get('horarios', []))):
                        archivo = request.files.get(f'foto_{indice}')
                        if archivo and archivo.filename:
                            extension = os.path.splitext(archivo.filename)[1].lower() or '.jpg'
                            nombre = f'r10_{formulario_obj.id}_{indice}_{ahora_guatemala().strftime("%Y%m%d%H%M%S")}{extension}'
                            archivo.save(os.path.join(carpeta_fotos, nombre))
                            datos[f'foto_{indice}'] = f'uploads/r10/{nombre}'

                    formulario_obj.datos_json = json.dumps(datos)
                    db.session.commit()

                    try:
                        pdf_url = pdf_generator.generar_pdf(codigo, tipo, entry, datos)
                        formulario_obj.pdf_url = pdf_url
                        db.session.commit()
                    except Exception as error:
                        db.session.rollback()
                        return jsonify({'error': f'No se pudo generar el PDF: {error}'}), 500

                    registrar_auditoria('crear_formulario', 'formularios', formulario_obj.id)
                    return jsonify({
                        'success': True,
                        'estado': datos['estado'],
                        'formulario_id': formulario_obj.id,
                        'mensaje': 'Registro R-10 completado.',
                        'pdf_url': url_for('descargar_pdf', formulario_id=formulario_obj.id),
                        'redirect': url_for('historial'),
                    })

                if codigo == 'R-39':
                    draft_id = request.form.get('borrador_id', type=int)
                    datos['estado'] = 'completado'
                    if draft_id:
                        formulario_obj = Formulario.query.filter_by(
                            id=draft_id,
                            codigo=codigo,
                            usuario_id=current_user.id,
                        ).first_or_404()
                    else:
                        formulario_obj = Formulario(
                            codigo=codigo,
                            tipo=tipo,
                            modulo=entry.get('modulo'),
                            usuario_id=current_user.id,
                            datos_json='{}',
                        )
                        db.session.add(formulario_obj)
                        db.session.flush()

                    formulario_obj.datos_json = json.dumps(datos)
                    db.session.commit()
                    pdf_url = pdf_generator.generar_pdf(codigo, tipo, entry, datos)
                    formulario_obj.pdf_url = pdf_url
                    db.session.commit()
                    registrar_auditoria('crear_formulario', 'formularios', formulario_obj.id)
                    return jsonify({
                        'success': True,
                        'estado': datos['estado'],
                        'formulario_id': formulario_obj.id,
                        'mensaje': 'Registro R-39 completado.',
                        'pdf_url': url_for('descargar_pdf', formulario_id=formulario_obj.id),
                        'redirect': url_for('historial'),
                    })
            
            formulario_obj = Formulario(
                codigo=codigo,
                tipo=tipo,
                modulo=entry.get('modulo'),
                usuario_id=current_user.id,
                datos_json='{}',
            )
            db.session.add(formulario_obj)
            db.session.flush()

            if tipo == 'medicion' and codigo == 'R-61':
                carpeta_fotos = os.path.join(app.static_folder, 'uploads', 'r61')
                os.makedirs(carpeta_fotos, exist_ok=True)
                extensiones_permitidas = {'.jpg', '.jpeg', '.png', '.webp'}

                for campo in ('foto_ingreso_previo', 'foto_atomizador'):
                    archivo = request.files.get(campo)
                    if not archivo or not archivo.filename:
                        raise ValueError('Debes tomar las dos fotografías antes de guardar.')

                    extension = os.path.splitext(archivo.filename)[1].lower()
                    if extension not in extensiones_permitidas:
                        raise ValueError('Las fotografías deben ser archivos JPG, PNG o WEBP.')

                    nombre = f'r61_{formulario_obj.id}_{campo}_{ahora_guatemala().strftime("%Y%m%d%H%M%S")}{extension}'
                    archivo.save(os.path.join(carpeta_fotos, nombre))
                    datos[campo] = f'uploads/r61/{nombre}'

            formulario_obj.datos_json = json.dumps(datos)
            db.session.commit()

            # Generar el PDF del chequeo (si el tipo ya está soportado)
            pdf_url = None
            try:
                pdf_url = pdf_generator.generar_pdf(codigo, tipo, entry, datos)
                formulario_obj.pdf_url = pdf_url
                db.session.commit()
            except NotImplementedError as e:
                # El tipo aún no tiene generador de PDF implementado
                print(f"⚠️  {e}")
            
            registrar_auditoria('crear_formulario', 'formularios', formulario_obj.id)
            
            return jsonify({
                'success': True,
                'mensaje': 'Formulario guardado correctamente' + ('' if pdf_url else ' (PDF pendiente de implementar para este tipo)'),
                'formulario_id': formulario_obj.id,
                'pdf_url': url_for('descargar_pdf', formulario_id=formulario_obj.id) if pdf_url else None,
                'redirect': url_for('historial')
            })
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    contexto = {
        'codigo': codigo,
        'tipo': tipo,
        'entry': entry,
        'usuario': current_user,
        'fecha_actual': ahora_guatemala().strftime('%d/%m/%Y %H:%M:%S'),
        'fecha_medicion_actual': ahora_guatemala().strftime('%Y-%m-%d'),
        'mes_actual': MESES_ES[ahora_guatemala().month - 1],
        'borrador': borrador,
        'borrador_id': borrador_id,
        'personal_fijo': ASIGNACION_PERSONAL.get(codigo),
    }
    
    return render_template(f'formularios/{tipo}.html', **contexto)

# ============================================================================
# DESCARGA DE PDF
# ============================================================================

@app.route('/descargar/<int:formulario_id>')
@login_required
def descargar_pdf(formulario_id):
    """Descargar el PDF generado de un formulario guardado"""
    formulario_obj = Formulario.query.get_or_404(formulario_id)

    if current_user.rol not in {'admin', 'supervisor'} and formulario_obj.usuario_id != current_user.id:
        abort(403)

    if not formulario_obj.pdf_url:
        return jsonify({'error': 'Este formulario no tiene PDF generado'}), 404

    # pdf_url guarda algo como "pdfs/R-12_20260917_203459.pdf"
    directorio_static = os.path.join(app.static_folder)
    carpeta, nombre_archivo = os.path.split(formulario_obj.pdf_url)

    return send_from_directory(
        os.path.join(app.root_path, 'static', carpeta),
        nombre_archivo,
        as_attachment=True
    )

# ============================================================================
# HISTORIAL
# ============================================================================

@app.route('/historial')
@login_required
def historial():
    """Ver historial de formularios, con filtros de fecha."""
    page = request.args.get('page', 1, type=int)
    anio = request.args.get('anio', type=int)
    mes = request.args.get('mes', type=int)
    dia = request.args.get('dia', type=int)
    agrupar = request.args.get('agrupar', 'dia')
    if agrupar not in {'anio', 'mes', 'dia'}:
        agrupar = 'dia'

    consulta = Formulario.query
    if current_user.rol not in {'admin', 'supervisor'}:
        consulta = consulta.filter(Formulario.usuario_id == current_user.id)

    if anio:
        consulta = consulta.filter(extract('year', Formulario.fecha_creacion) == anio)
    if mes and 1 <= mes <= 12:
        consulta = consulta.filter(extract('month', Formulario.fecha_creacion) == mes)
    if dia and 1 <= dia <= 31:
        consulta = consulta.filter(extract('day', Formulario.fecha_creacion) == dia)

    todos = consulta.order_by(Formulario.fecha_creacion.desc(), Formulario.id.desc()).all()
    for formulario_obj in todos:
        datos = json.loads(formulario_obj.datos_json or '{}')
        formulario_obj.estado = datos.get('estado', 'completado')
        formulario_obj.ubicacion = datos.get('ubicacion') or datos.get('lugar') or 'Comercializadora AZ'
    anios_disponibles = sorted({f.fecha_creacion.year for f in todos}, reverse=True)
    meses_disponibles = sorted({f.fecha_creacion.month for f in todos})
    dias_disponibles = sorted({f.fecha_creacion.day for f in todos})

    nombres_meses = (
        '', 'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
        'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
    )
    grupos = []
    grupos_por_anio = {}
    for formulario_obj in todos:
        fecha = formulario_obj.fecha_creacion
        grupo_anio = grupos_por_anio.setdefault(fecha.year, {
            'nombre': str(fecha.year), 'cantidad': 0, 'meses': [], '_meses': {}
        })
        grupo_anio['cantidad'] += 1
        grupo_mes = grupo_anio['_meses'].setdefault(fecha.month, {
            'nombre': f'{nombres_meses[fecha.month]} {fecha.year}',
            'cantidad': 0, 'dias': [], '_dias': {}
        })
        grupo_mes['cantidad'] += 1
        grupo_dia = grupo_mes['_dias'].setdefault(fecha.day, {
            'nombre': fecha.strftime('%d/%m/%Y'), 'cantidad': 0, 'formularios': []
        })
        grupo_dia['cantidad'] += 1
        grupo_dia['formularios'].append(formulario_obj)

    for grupo_anio in grupos_por_anio.values():
        for grupo_mes in grupo_anio['_meses'].values():
            grupo_mes['dias'] = list(grupo_mes['_dias'].values())
            del grupo_mes['_dias']
        grupo_anio['meses'] = list(grupo_anio['_meses'].values())
        del grupo_anio['_meses']
        grupos.append(grupo_anio)

    formularios = consulta.order_by(Formulario.fecha_creacion.desc(), Formulario.id.desc())\
        .paginate(page=page, per_page=10)

    return render_template(
        'historial.html',
        formularios=formularios,
        anio=anio,
        mes=mes,
        dia=dia,
        agrupar=agrupar,
        anios_disponibles=anios_disponibles,
        meses_disponibles=meses_disponibles,
        dias_disponibles=dias_disponibles,
        grupos=grupos,
        es_admin=current_user.rol == 'admin',
    )


def admin_required(view):
    """Restringe una vista a usuarios con rol administrador."""
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.rol != 'admin':
            abort(403)
        return view(*args, **kwargs)
    return wrapped


@app.route('/historial/eliminar/<int:formulario_id>', methods=['POST'])
@admin_required
def eliminar_formulario(formulario_id):
    """Eliminar un formulario y su PDF únicamente como administrador."""
    formulario_obj = Formulario.query.get_or_404(formulario_id)
    pdf_url = formulario_obj.pdf_url
    registrar_auditoria('eliminar_formulario', 'formularios', formulario_obj.id)
    db.session.delete(formulario_obj)
    db.session.commit()

    if pdf_url:
        ruta_pdf = os.path.join(app.static_folder, pdf_url)
        if os.path.isfile(ruta_pdf):
            os.remove(ruta_pdf)

    return redirect(request.form.get('next') or url_for('historial'))


@app.route('/historial/eliminar-multiples', methods=['POST'])
@admin_required
def eliminar_formularios_multiples():
    """Eliminar varios formularios y sus PDFs únicamente como administrador."""
    ids = request.form.getlist('formulario_ids')
    formularios = Formulario.query.filter(Formulario.id.in_(ids)).all() if ids else []

    for formulario_obj in formularios:
        pdf_url = formulario_obj.pdf_url
        registrar_auditoria('eliminar_formulario', 'formularios', formulario_obj.id)
        db.session.delete(formulario_obj)
        if pdf_url:
            ruta_pdf = os.path.join(app.static_folder, pdf_url)
            if os.path.isfile(ruta_pdf):
                os.remove(ruta_pdf)

    if formularios:
        db.session.commit()

    return redirect(request.form.get('next') or url_for('historial'))


@app.route('/historial/descargar-multiples', methods=['POST'])
@admin_required
def descargar_formularios_multiples():
    """Descargar en un ZIP los PDFs seleccionados por un administrador."""
    ids = request.form.getlist('formulario_ids')
    formularios = Formulario.query.filter(Formulario.id.in_(ids)).all() if ids else []
    archivo_zip = io.BytesIO()
    agregados = 0
    with zipfile.ZipFile(archivo_zip, 'w', zipfile.ZIP_DEFLATED) as paquete:
        nombres = set()
        for formulario_obj in formularios:
            if not formulario_obj.pdf_url:
                continue
            ruta_pdf = os.path.join(app.static_folder, formulario_obj.pdf_url)
            if not os.path.isfile(ruta_pdf):
                continue
            nombre = os.path.basename(ruta_pdf)
            nombre_base, extension = os.path.splitext(nombre)
            indice = 2
            while nombre in nombres:
                nombre = f'{nombre_base}_{indice}{extension}'
                indice += 1
            nombres.add(nombre)
            paquete.write(ruta_pdf, arcname=nombre)
            agregados += 1

    if agregados == 0:
        return jsonify({'error': 'No hay PDFs disponibles entre los registros seleccionados.'}), 404

    archivo_zip.seek(0)
    registrar_auditoria('descargar_formularios_multiples', 'formularios', None)
    return send_file(
        archivo_zip,
        mimetype='application/zip',
        as_attachment=True,
        download_name='formularios_seleccionados.zip',
    )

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
    """Crear usuarios iniciales solo cuando se configuran contraseñas seguras."""
    if Usuario.query.count() == 0:
        contrasenas = {
            'admin': os.getenv('BOOTSTRAP_ADMIN_PASSWORD'),
            'supervisor': os.getenv('BOOTSTRAP_SUPERVISOR_PASSWORD'),
            'operario': os.getenv('BOOTSTRAP_OPERARIO_PASSWORD'),
        }
        if not all(contrasenas.values()):
            print('\n⚠️ No se crearon usuarios iniciales.')
            print('Define BOOTSTRAP_ADMIN_PASSWORD, BOOTSTRAP_SUPERVISOR_PASSWORD y BOOTSTRAP_OPERARIO_PASSWORD.')
            return

        admin = Usuario(
            username='admin',
            email='admin@comercializadoraaz.com',
            nombre_completo='Administrador',
            rol='admin',
            modulo='PRODUCCION',
            activo=True
        )
        admin.set_password(contrasenas['admin'])
        
        supervisor = Usuario(
            username='supervisor',
            email='supervisor@comercializadoraaz.com',
            nombre_completo='Genesis Lopez',
            rol='supervisor',
            modulo='PRODUCCION',
            activo=True
        )
        supervisor.set_password(contrasenas['supervisor'])
        
        operario = Usuario(
            username='operario',
            email='operario@comercializadoraaz.com',
            nombre_completo='Operario Demo',
            rol='operario',
            modulo='PRODUCCION',
            activo=True
        )
        operario.set_password(contrasenas['operario'])
        
        db.session.add_all([admin, supervisor, operario])
        db.session.commit()
        
        print("\n✅ Usuarios de prueba creados:")
        print("   Usuarios iniciales creados con las contraseñas configuradas por entorno.\n")


def migrar_esquema():
    columnas = {columna['name'] for columna in inspect(db.engine).get_columns('usuarios')}
    if 'formularios_permitidos' not in columnas:
        with db.engine.begin() as conexion:
            conexion.execute(text('ALTER TABLE usuarios ADD COLUMN formularios_permitidos TEXT'))

# ============================================================================
# MAIN
# ============================================================================
@app.route('/modulo/calidad')
def modulo_calidad():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    if 'CALIDAD' not in modulos_usuario(current_user):
        return jsonify({'error': 'No tienes permiso para acceder a este módulo'}), 403
    formularios = catalogos_por_modulo('CALIDAD', current_user)
    return render_template('seleccionar_formato.html', modulo='CALIDAD', formularios=formularios)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        migrar_esquema()
        crear_usuarios_prueba()
    
    print("\n🚀 Aplicación iniciada!")
    print("📍 Accede a: http://localhost:5000")
    print("📝 Usa las credenciales de prueba mostradas arriba\n")
    
    app.run(
        debug=app.config['DEBUG'],
        host=os.getenv('APP_HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', '5000'))
    )