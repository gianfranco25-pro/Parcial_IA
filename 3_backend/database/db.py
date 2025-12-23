"""
Database Configuration
======================
Configuración de SQLAlchemy y conexión a la base de datos
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    """
    Inicializar la base de datos
    
    Args:
        app: Instancia de Flask
    """
    db.init_app(app)
    
    with app.app_context():
        # Crear todas las tablas
        db.create_all()
        print("✅ Base de datos inicializada")


def reset_db(app):
    """
    Resetear la base de datos (CUIDADO: elimina todos los datos)
    
    Args:
        app: Instancia de Flask
    """
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("⚠️  Base de datos reseteada")
