import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuración base de la aplicación"""
    SECRET_KEY = os.getenv('SECRET_KEY') or 'dev-only-change-this-key'
    _is_production = os.getenv('RENDER') or os.getenv('FLASK_ENV') == 'production'
    _database_url = os.getenv('DATABASE_URL')
    if _is_production and not _database_url:
        raise RuntimeError('DATABASE_URL debe configurarse con una base PostgreSQL persistente en producción.')
    if _is_production and _database_url.startswith('sqlite:'):
        raise RuntimeError('SQLite no es persistente en Render; configura DATABASE_URL con PostgreSQL.')
    if _database_url and _database_url.startswith('postgres://'):
        _database_url = _database_url.replace('postgres://', 'postgresql+psycopg2://', 1)
    elif _database_url and _database_url.startswith('postgresql://'):
        _database_url = _database_url.replace('postgresql://', 'postgresql+psycopg2://', 1)
    if not _database_url:
        _database_url = 'sqlite:///sqf_chequeos.db'
    if _database_url == 'sqlite:///sqf_chequeos.db':
        _database_path = os.path.join(os.path.dirname(__file__), 'instance', 'sqf_chequeos.db')
        os.makedirs(os.path.dirname(_database_path), exist_ok=True)
        _database_url = f"sqlite:///{_database_path}"
    SQLALCHEMY_DATABASE_URI = _database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class DevelopmentConfig(Config):
    """Configuración para desarrollo"""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False

class ProductionConfig(Config):
    """Configuración para producción"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True

class TestingConfig(Config):
    """Configuración para testing"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
