from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from time_utils import ahora_guatemala

db = SQLAlchemy()

class Usuario(UserMixin, db.Model):
    """Modelo de usuarios"""
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    nombre_completo = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), default='operario')  # admin, supervisor, operario
    modulo = db.Column(db.String(100))  # Uno o varios módulos separados por coma
    formularios_permitidos = db.Column(db.Text)
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=ahora_guatemala)
    
    # Relaciones
    formularios = db.relationship('Formulario', backref='usuario', lazy=True, cascade='all, delete-orphan')
    auditorias = db.relationship('Auditoria', backref='usuario', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<Usuario {self.username}>'

class Formulario(db.Model):
    """Modelo para formularios guardados"""
    __tablename__ = 'formularios'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(10), nullable=False)  # R-41, R-42, etc
    tipo = db.Column(db.String(20), nullable=False)  # grid, medicion, tabla, personal, secciones
    modulo = db.Column(db.String(20), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    datos_json = db.Column(db.Text, nullable=False)  # JSON con los datos del formulario
    pdf_url = db.Column(db.String(255))  # URL o ruta del PDF generado
    fecha_creacion = db.Column(db.DateTime, default=ahora_guatemala)
    fecha_modificacion = db.Column(db.DateTime, default=ahora_guatemala, onupdate=ahora_guatemala)
    
    def __repr__(self):
        return f'<Formulario {self.codigo} - {self.fecha_creacion}>'


class FormatoPersonalizado(db.Model):
    """PDF original and field configuration for administrator-created R forms."""
    __tablename__ = 'formatos_personalizados'

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    titulo = db.Column(db.String(120), nullable=False)
    modulo = db.Column(db.String(20))
    archivo_pdf = db.Column(db.LargeBinary, nullable=False)
    nombre_archivo = db.Column(db.String(255), nullable=False)
    campos_json = db.Column(db.Text, nullable=False, default='[]')
    responsables_json = db.Column(db.Text, nullable=False, default='[]')
    supervisores_json = db.Column(db.Text, nullable=False, default='[]')
    activo = db.Column(db.Boolean, nullable=False, default=False)
    creado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=ahora_guatemala)

    def __repr__(self):
        return f'<FormatoPersonalizado {self.codigo}>'


class Auditoria(db.Model):
    """Modelo para auditoría de acciones"""
    __tablename__ = 'auditorias'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    accion = db.Column(db.String(50), nullable=False)  # crear, actualizar, eliminar, descargar, etc
    tabla = db.Column(db.String(50), nullable=False)  # formularios, usuarios, etc
    id_registro = db.Column(db.Integer)  # ID del registro afectado
    cambios = db.Column(db.Text)  # JSON con cambios realizados
    ip_address = db.Column(db.String(50))
    fecha = db.Column(db.DateTime, default=ahora_guatemala)
    
    def __repr__(self):
        return f'<Auditoria {self.accion} - {self.fecha}>'
