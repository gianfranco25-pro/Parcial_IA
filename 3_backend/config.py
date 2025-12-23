"""
Clothing AI Classifier - Backend Configuration
===============================================
Configuración central del backend Flask
"""

import os
from datetime import timedelta
from pathlib import Path

# Directorio base del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent

# Variables de módulo para acceso directo
MODEL_PATH = BASE_DIR / '2_model' / 'trained_model' / 'clothing_classifier.h5'
UPLOAD_FOLDER = BACKEND_DIR / 'uploads'

# ============================================
# FLASK CONFIGURATION
# ============================================

class Config:
    """Configuración base"""
    
    # Secret Key (cambiar en producción)
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:123456789@127.0.0.1:3306/clothing_ai_db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # Cambiar a True para debug SQL
    
    # JWT
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', SECRET_KEY)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    CORS_ALLOW_HEADERS = ['Content-Type', 'Authorization']
    CORS_METHODS = ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS', 'PATCH']
    
    # File Upload
    UPLOAD_FOLDER = BACKEND_DIR / 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    
    # Model Path
    MODEL_PATH = BASE_DIR / '2_model' / 'trained_model' / 'clothing_classifier.h5'
    
    # Pagination
    ITEMS_PER_PAGE = 20
    MAX_ITEMS_PER_PAGE = 100
    
    # Rate Limiting (opcional)
    RATELIMIT_ENABLED = os.getenv('RATELIMIT_ENABLED', 'False') == 'True'
    RATELIMIT_DEFAULT = "100 per hour"
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = BACKEND_DIR / 'logs' / 'app.log'
    
    # Session
    SESSION_COOKIE_SECURE = False  # True en producción con HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # AI Configuration
    CONFIDENCE_THRESHOLD = int(os.getenv('CONFIDENCE_THRESHOLD', '85'))
    AUTO_REGISTER = os.getenv('AUTO_REGISTER', 'True') == 'True'
    MIN_STOCK_ALERT = int(os.getenv('MIN_STOCK_ALERT', '20'))


class DevelopmentConfig(Config):
    """Configuración para desarrollo"""
    DEBUG = True
    TESTING = False
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    """Configuración para producción"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    
    def __init__(self):
        # Validar variables de entorno en producción
        self.SECRET_KEY = os.getenv('SECRET_KEY')
        self.JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
        
        if not self.SECRET_KEY:
            raise ValueError("SECRET_KEY must be set in production")


class TestingConfig(Config):
    """Configuración para testing"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# Diccionario de configuraciones
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

config = config_by_name  # Alias para compatibilidad

# ============================================
# CLOTHING CLASSES
# ============================================

CLOTHING_CLASSES = [
    'polera_unisex',
    'buzo_mujer_jogger',
    'buzo_varon',
    'buzo_mujer_palazzo'
]

CLASS_DISPLAY_NAMES = {
    'polera_unisex': 'Polera Unisex',
    'buzo_mujer_jogger': 'Buzo Mujer Jogger',
    'buzo_varon': 'Buzo Varón',
    'buzo_mujer_palazzo': 'Buzo Mujer Palazzo'
}

# ============================================
# ERROR MESSAGES
# ============================================

ERROR_MESSAGES = {
    'USERNAME_EXISTS': 'El nombre de usuario ya existe',
    'EMAIL_EXISTS': 'El email ya está registrado',
    'INVALID_ROLE': 'Rol inválido',
    'INSUFFICIENT_STOCK': 'Stock insuficiente para completar la venta',
    'INVALID_CREDENTIALS': 'Usuario o contraseña incorrectos',
    'USER_NOT_FOUND': 'Usuario no encontrado',
    'UNAUTHORIZED': 'No tiene permisos para realizar esta acción',
    'PRODUCT_NOT_FOUND': 'Producto no encontrado',
    'SALE_NOT_FOUND': 'Venta no encontrada',
    'ANALYSIS_NOT_FOUND': 'Análisis no encontrado'
}

# ============================================
# USER ROLES
# ============================================

ROLES = {
    'ADMIN': 'admin',
    'SELLER': 'seller'
}

# Permisos por rol
ROLE_PERMISSIONS = {
    'admin': [
        'analyze_image',
        'view_all_analyses',
        'manage_inventory',
        'view_all_sales',
        'manage_users',
        'view_reports',
        'register_sale',
        'cancel_sale'
    ],
    'seller': [
        'view_inventory',
        'register_sale',
        'view_own_sales'
    ]
}

# ============================================
# PAYMENT METHODS
# ============================================

PAYMENT_METHODS = ['cash', 'card', 'transfer', 'other']

# ============================================
# HELPER FUNCTIONS
# ============================================

def get_config(env=None):
    """
    Obtener configuración según el entorno
    
    Args:
        env: Nombre del entorno (development, production, testing)
        
    Returns:
        Config class
    """
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')
    
    return config.get(env, config['default'])


def allowed_file(filename):
    """
    Verificar si un archivo tiene extensión permitida
    
    Args:
        filename: Nombre del archivo
        
    Returns:
        bool
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


def create_upload_folder():
    """Crear carpeta de uploads si no existe"""
    Config.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    (Config.UPLOAD_FOLDER / 'temp').mkdir(exist_ok=True)


def create_log_folder():
    """Crear carpeta de logs si no existe"""
    Config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
