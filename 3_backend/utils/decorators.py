"""Decorators
===========
Decoradores personalizados para validación y autorización
"""

from functools import wraps
from flask import request, jsonify
from config import ROLE_PERMISSIONS


def validate_json(required_fields=None):
    """
    Decorador para validar que el request tenga JSON y campos requeridos
    
    Args:
        required_fields: Lista de campos requeridos en el JSON
        
    Usage:
        @app.route('/api/endpoint', methods=['POST'])
        @validate_json(['username', 'password'])
        def my_endpoint():
            data = request.get_json()
            return {'success': True}
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            # Verificar que hay JSON
            if not request.is_json:
                return jsonify({
                    'error': 'Content-Type must be application/json'
                }), 400
            
            data = request.get_json()
            
            if data is None:
                return jsonify({
                    'error': 'Invalid JSON in request body'
                }), 400
            
            # Verificar campos requeridos
            if required_fields:
                missing = [field for field in required_fields if field not in data]
                
                if missing:
                    return jsonify({
                        'error': 'Missing required fields',
                        'missing_fields': missing
                    }), 400
            
            return f(*args, **kwargs)
        
        return decorated
    return decorator


def validate_file_upload(allowed_extensions=None, max_size_mb=None):
    """
    Decorador para validar archivos subidos
    
    Args:
        allowed_extensions: Lista de extensiones permitidas (ej: ['jpg', 'png'])
        max_size_mb: Tamaño máximo en MB
        
    Usage:
        @app.route('/upload', methods=['POST'])
        @validate_file_upload(['jpg', 'png'], max_size_mb=5)
        def upload_file():
            file = request.files['file']
            return {'success': True}
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if 'file' not in request.files:
                return jsonify({
                    'error': 'No file provided'
                }), 400
            
            file = request.files['file']
            
            if file.filename == '':
                return jsonify({
                    'error': 'No file selected'
                }), 400
            
            # Validar extensión
            if allowed_extensions:
                ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
                
                if ext not in allowed_extensions:
                    return jsonify({
                        'error': f'Invalid file type. Allowed: {allowed_extensions}'
                    }), 400
            
            # Validar tamaño
            if max_size_mb:
                # Obtener tamaño
                file.seek(0, 2)  # Ir al final
                size = file.tell()
                file.seek(0)  # Volver al inicio
                
                max_bytes = max_size_mb * 1024 * 1024
                
                if size > max_bytes:
                    return jsonify({
                        'error': f'File too large. Max size: {max_size_mb}MB'
                    }), 400
            
            return f(*args, **kwargs)
        
        return decorated
    return decorator


def permission_required(permission):
    """
    Decorador para verificar permisos específicos
    Debe usarse DESPUÉS de @token_required
    
    Args:
        permission: Nombre del permiso requerido
        
    Usage:
        @app.route('/analysis/new', methods=['POST'])
        @token_required
        @permission_required('ai_analysis')
        def analyze(current_user):
            return {'success': True}
    """
    def decorator(f):
        @wraps(f)
        def decorated(current_user, *args, **kwargs):
            # Obtener permisos del rol
            user_permissions = ROLE_PERMISSIONS.get(current_user.role, [])
            
            if permission not in user_permissions:
                return jsonify({
                    'error': 'Permission denied',
                    'required_permission': permission,
                    'message': f'Your role does not have {permission} permission'
                }), 403
            
            return f(current_user, *args, **kwargs)
        
        return decorated
    return decorator


def validate_query_params(required_params=None, optional_params=None):
    """
    Decorador para validar parámetros de query string
    
    Args:
        required_params: Lista de parámetros requeridos
        optional_params: Lista de parámetros opcionales
        
    Usage:
        @app.route('/api/search')
        @validate_query_params(['query'], ['page', 'limit'])
        def search():
            query = request.args.get('query')
            return {'results': []}
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            # Verificar parámetros requeridos
            if required_params:
                missing = [param for param in required_params 
                          if param not in request.args]
                
                if missing:
                    return jsonify({
                        'error': 'Missing required query parameters',
                        'missing': missing
                    }), 400
            
            # Verificar que no haya parámetros extraños
            if optional_params is not None:
                allowed = set(required_params or []) | set(optional_params)
                extra = set(request.args.keys()) - allowed
                
                if extra:
                    return jsonify({
                        'error': 'Unknown query parameters',
                        'unknown': list(extra)
                    }), 400
            
            return f(*args, **kwargs)
        
        return decorated
    return decorator


def handle_exceptions(f):
    """
    Decorador para manejo genérico de excepciones
    
    Usage:
        @app.route('/api/endpoint')
        @handle_exceptions
        def my_endpoint():
            # Si hay excepción, se devuelve error 500 automático
            result = risky_operation()
            return {'result': result}
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    return decorated
