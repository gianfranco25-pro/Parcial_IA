"""
Role Middleware
===============
Middleware para verificación de roles (admin/seller)
"""

from functools import wraps
from flask import jsonify


def admin_required(f):
    """
    Decorador para endpoints que requieren rol de administrador
    Debe usarse DESPUÉS de @token_required
    
    Usage:
        @app.route('/admin/users')
        @token_required
        @admin_required
        def admin_only(current_user):
            return {'message': 'Admin area'}
    """
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if not current_user.is_admin():
            return jsonify({
                'error': 'Admin access required',
                'message': 'You do not have permission to access this resource'
            }), 403
        
        return f(current_user, *args, **kwargs)
    
    return decorated


def seller_required(f):
    """
    Decorador para endpoints que requieren rol de vendedor
    Debe usarse DESPUÉS de @token_required
    
    Usage:
        @app.route('/sales/new')
        @token_required
        @seller_required
        def seller_only(current_user):
            return {'message': 'Seller area'}
    """
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if not current_user.is_seller():
            return jsonify({
                'error': 'Seller access required',
                'message': 'You do not have permission to access this resource'
            }), 403
        
        return f(current_user, *args, **kwargs)
    
    return decorated


def admin_or_seller(f):
    """
    Decorador para endpoints accesibles por admin O seller
    Debe usarse DESPUÉS de @token_required
    
    Usage:
        @app.route('/inventory')
        @token_required
        @admin_or_seller
        def inventory(current_user):
            return {'message': 'Inventory'}
    """
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if not (current_user.is_admin() or current_user.is_seller()):
            return jsonify({
                'error': 'Access denied',
                'message': 'You must be an admin or seller to access this resource'
            }), 403
        
        return f(current_user, *args, **kwargs)
    
    return decorated


def role_required(allowed_roles):
    """
    Decorador flexible para requerir roles específicos
    
    Args:
        allowed_roles: Lista de roles permitidos (['admin', 'seller'])
    
    Usage:
        @app.route('/resource')
        @token_required
        @role_required(['admin'])
        def resource(current_user):
            return {'message': 'Resource'}
    """
    def decorator(f):
        @wraps(f)
        def decorated(current_user, *args, **kwargs):
            if current_user.role not in allowed_roles:
                return jsonify({
                    'error': 'Access denied',
                    'message': f'This resource requires one of these roles: {", ".join(allowed_roles)}'
                }), 403
            
            return f(current_user, *args, **kwargs)
        
        return decorated
    return decorator


def check_resource_owner(resource_user_id):
    """
    Verificar si el usuario actual es el dueño del recurso o es admin
    
    Args:
        resource_user_id: ID del usuario dueño del recurso
        
    Returns:
        tuple: (is_authorized, error_response)
    """
    from middleware.auth_middleware import get_current_user_from_token
    
    current_user = get_current_user_from_token()
    
    if not current_user:
        return False, jsonify({'error': 'Authentication required'}), 401
    
    # Admin puede acceder a todo
    if current_user.is_admin():
        return True, None
    
    # Usuario solo puede acceder a sus propios recursos
    if current_user.id == resource_user_id:
        return True, None
    
    return False, jsonify({
        'error': 'Access denied',
        'message': 'You can only access your own resources'
    }), 403
