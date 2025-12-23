"""Routes Package
================
Blueprintsde la API
"""

from .auth import auth_bp
from .analysis import analysis_bp
from .inventory import inventory_bp
from .sales import sales_bp
from .user import user_bp
from .admin import admin_bp

__all__ = [
    'auth_bp',
    'analysis_bp',
    'inventory_bp',
    'sales_bp',
    'user_bp',
    'admin_bp'
]
