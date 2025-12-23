"""
Authentication Middleware
=========================
Middleware para verificación de JWT tokens
"""

import jwt
from functools import wraps
from flask import request, jsonify, current_app
from models.user import User


def token_required(f):
    """
    Decorador para requerir autenticación JWT
    
    Usage:
        @app.route('/protected')
        @token_required
        def protected_route(current_user):
            return {'message': f'Hello {current_user.username}'}
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        print(f"\n🔐 VERIFICANDO AUTENTICACIÓN para {request.method} {request.path}")
        print(f"   Headers recibidos: {dict(request.headers)}")
        
        # Obtener token del header (buscar case-insensitive)
        auth_header = request.headers.get('Authorization') or request.headers.get('authorization')
        
        if auth_header:
            print(f"   Authorization header encontrado: {auth_header[:50]}...")
            try:
                # Formato: "Bearer <token>"
                parts = auth_header.split()
                if len(parts) == 2 and parts[0].lower() == 'bearer':
                    token = parts[1]
                    print(f"   ✅ Token extraído: {token[:20]}...")
                else:
                    print(f"   ❌ Formato de token inválido: {auth_header}")
                    return jsonify({'error': 'Token format invalid. Use: Bearer <token>'}), 401
            except Exception as e:
                print(f"   ❌ Error al extraer token: {e}")
                return jsonify({'error': 'Token format invalid'}), 401
        else:
            print(f"   ❌ No hay header Authorization")
            print(f"   Headers disponibles: {list(request.headers.keys())}")
        
        if not token:
            print(f"   ❌ Token is missing")
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            # Decodificar token
            data = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=["HS256"]
            )
            
            # Buscar usuario
            current_user = User.find_by_id(data['user_id'])
            
            if not current_user:
                return jsonify({'error': 'User not found'}), 401
            
            if not current_user.is_active:
                return jsonify({'error': 'User account is deactivated'}), 403
            
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Token is invalid'}), 401
        except Exception as e:
            return jsonify({'error': f'Authentication error: {str(e)}'}), 401
        
        # Pasar el usuario al endpoint
        return f(current_user, *args, **kwargs)
    
    return decorated


def optional_token(f):
    """
    Decorador para autenticación opcional
    Si hay token, lo valida. Si no hay, current_user=None
    
    Usage:
        @app.route('/public')
        @optional_token
        def public_route(current_user):
            if current_user:
                return {'message': f'Hello {current_user.username}'}
            return {'message': 'Hello guest'}
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        current_user = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
                
                data = jwt.decode(
                    token,
                    current_app.config['SECRET_KEY'],
                    algorithms=["HS256"]
                )
                
                current_user = User.find_by_id(data['user_id'])
                
                if current_user and not current_user.is_active:
                    current_user = None
                    
            except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, IndexError):
                pass  # Token inválido, continuar sin usuario
        
        return f(current_user, *args, **kwargs)
    
    return decorated


def get_current_user_from_token():
    """
    Obtener usuario actual del token sin decorador
    
    Returns:
        User o None
    """
    token = None
    
    if 'Authorization' in request.headers:
        auth_header = request.headers['Authorization']
        try:
            token = auth_header.split(" ")[1]
        except IndexError:
            return None
    
    if not token:
        return None
    
    try:
        data = jwt.decode(
            token,
            current_app.config['SECRET_KEY'],
            algorithms=["HS256"]
        )
        
        user = User.find_by_id(data['user_id'])
        
        if user and user.is_active:
            return user
            
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        pass
    
    return None
