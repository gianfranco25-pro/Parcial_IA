"""Auth Routes
============
Endpoints de autenticación y gestión de usuarios
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required
from services.auth_service import AuthService
from utils.decorators import validate_json
from utils.validators import validate_email, validate_password, validate_username

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
@validate_json(['username', 'email', 'password'])
def register():
    """
    Registrar nuevo usuario
    
    Body:
        username: Nombre de usuario
        email: Email
        password: Contraseña
        role: Rol (admin o seller, default=seller)
        first_name: Nombre (opcional)
        last_name: Apellido (opcional)
        phone: Teléfono (opcional)
    """
    data = request.get_json()
    
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'seller')  # Default to 'seller' if not provided
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    phone = data.get('phone')
    
    # Validar username
    valid, msg = validate_username(username)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar email
    valid, msg = validate_email(email)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar password
    valid, msg = validate_password(password)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar rol
    if role not in ['admin', 'seller']:
        return jsonify({'error': 'Invalid role. Must be admin or seller'}), 400
    
    # Registrar usuario
    user, error = AuthService.register_user(
        username=username,
        email=email,
        password=password,
        role=role,
        first_name=first_name,
        last_name=last_name,
        phone=phone
    )
    
    if error:
        return jsonify({'message': error}), 400
    
    return jsonify({
        'message': 'User registered successfully',
        'user': user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
@validate_json(['username', 'password'])
def login():
    """
    Iniciar sesión
    
    Body:
        username: Nombre de usuario o email
        password: Contraseña
    """
    data = request.get_json()
    
    username = data.get('username')
    password = data.get('password')
    
    # Login
    token, user, error = AuthService.login(username, password)
    
    if error:
        return jsonify({'error': error}), 401
    
    return jsonify({
        'token': token,
        'user': user.to_dict()
    }), 200


@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user):
    """
    Cerrar sesión
    """
    AuthService.logout(current_user.id)
    
    return jsonify({
        'message': 'Logged out successfully'
    }), 200


@auth_bp.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """
    Obtener perfil del usuario actual
    """
    return jsonify(current_user.to_dict()), 200


@auth_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """
    Actualizar perfil del usuario
    
    Body:
        first_name: Nombre (opcional)
        last_name: Apellido (opcional)
        phone: Teléfono (opcional)
        email: Email (opcional)
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Actualizar campos permitidos
    if 'first_name' in data:
        current_user.first_name = data['first_name']
    
    if 'last_name' in data:
        current_user.last_name = data['last_name']
    
    if 'phone' in data:
        current_user.phone = data['phone']
    
    if 'email' in data:
        # Validar email
        valid, msg = validate_email(data['email'])
        if not valid:
            return jsonify({'error': msg}), 400
        current_user.email = data['email']
    
    try:
        from database.db import db
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': current_user.to_dict()
        }), 200
        
    except Exception as e:
        from database.db import db
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/change-password', methods=['POST'])
@token_required
@validate_json(['old_password', 'new_password'])
def change_password(current_user):
    """
    Cambiar contraseña
    
    Body:
        old_password: Contraseña actual
        new_password: Nueva contraseña
    """
    data = request.get_json()
    
    old_password = data.get('old_password')
    new_password = data.get('new_password')
    
    # Validar nueva contraseña
    valid, msg = validate_password(new_password)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Cambiar contraseña
    success, error = AuthService.change_password(
        current_user.id,
        old_password,
        new_password
    )
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Password changed successfully'
    }), 200


@auth_bp.route('/verify-token', methods=['POST'])
def verify_token():
    """
    Verificar si un token es válido
    
    Body:
        token: JWT token
    """
    data = request.get_json()
    
    if not data or 'token' not in data:
        return jsonify({'error': 'Token required'}), 400
    
    token = data['token']
    
    # Verificar token
    user_data = AuthService.verify_token(token)
    
    if user_data is None:
        return jsonify({
            'valid': False,
            'error': 'Invalid or expired token'
        }), 401
    
    return jsonify({
        'valid': True,
        'user': user_data
    }), 200
