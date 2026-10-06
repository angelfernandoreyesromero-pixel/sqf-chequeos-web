import os
import tempfile
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuración base de la aplicación"""
    SECRET_KEY = os.getenv('SECRET_KEY') or 'dev-only-change-this-key'
    _database_url = os.getenv('DATABASE_URL', 'sqlite:///sqf_chequeos.db')
    _is_production = os.getenv('RENDER') or os.getenv('FLASK_ENV') == 'production'
    if _is_production and _database_url.startswith('sqlite:'):
        _database_path = os.path.join(tempfile.gettempdir(), 'sqf_chequeos.db')
        os.makedirs(os.path.dirname(_database_path), exist_ok=True)
        _database_url = f"sqlite:///{_database_path}"
    elif _database_url == 'sqlite:///sqf_chequeos.db':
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
