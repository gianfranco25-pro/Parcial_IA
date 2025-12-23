"""User Routes
============
Endpoints para gestión de usuarios (solo admin)
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required
from middleware.role_middleware import admin_required
from models.user import User, AuditLog
from database.db import db
from utils.decorators import validate_json
from utils.validators import validate_email, validate_username, validate_role

user_bp = Blueprint('user', __name__, url_prefix='/api/users')


@user_bp.route('/', methods=['GET'])
@token_required
@admin_required
def get_all_users(current_user):
    """
    Obtener todos los usuarios
    
    Query params:
        role: Filtrar por rol (opcional)
        is_active: Filtrar por estado (optional)
        limit: Límite de resultados (default=100)
    """
    role = request.args.get('role')
    is_active = request.args.get('is_active')
    limit = request.args.get('limit', 100, type=int)
    
    query = User.query
    
    if role:
        query = query.filter_by(role=role)
    
    if is_active is not None:
        active = is_active.lower() == 'true'
        query = query.filter_by(is_active=active)
    
    users = query.limit(min(limit, 500)).all()
    
    return jsonify({
        'count': len(users),
        'users': [u.to_dict() for u in users]
    }), 200


@user_bp.route('/<int:user_id>', methods=['GET'])
@token_required
@admin_required
def get_user(current_user, user_id):
    """
    Obtener usuario por ID
    """
    user = User.find_by_id(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user.to_dict()), 200


@user_bp.route('/<int:user_id>', methods=['PUT'])
@token_required
@admin_required
def update_user(current_user, user_id):
    """
    Actualizar usuario
    
    Body:
        username: Nombre de usuario (opcional)
        email: Email (opcional)
        first_name: Nombre (opcional)
        last_name: Apellido (opcional)
        phone: Teléfono (opcional)
        role: Rol (opcional)
        is_active: Estado activo/inactivo (opcional)
    """
    user = User.find_by_id(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # No permitir que un admin se desactive a sí mismo
    if user_id == current_user.id and 'is_active' in data and not data['is_active']:
        return jsonify({'error': 'Cannot deactivate your own account'}), 400
    
    try:
        # Actualizar campos
        if 'username' in data:
            valid, msg = validate_username(data['username'])
            if not valid:
                return jsonify({'error': msg}), 400
            
            # Verificar que no exista otro usuario con ese username
            existing = User.find_by_username(data['username'])
            if existing and existing.id != user_id:
                return jsonify({'error': 'Username already exists'}), 400
            
            user.username = data['username']
        
        if 'email' in data:
            valid, msg = validate_email(data['email'])
            if not valid:
                return jsonify({'error': msg}), 400
            
            # Verificar que no exista otro usuario con ese email
            existing = User.find_by_email(data['email'])
            if existing and existing.id != user_id:
                return jsonify({'error': 'Email already exists'}), 400
            
            user.email = data['email']
        
        if 'first_name' in data:
            user.first_name = data['first_name']
        
        if 'last_name' in data:
            user.last_name = data['last_name']
        
        if 'phone' in data:
            user.phone = data['phone']
        
        if 'role' in data:
            valid, msg = validate_role(data['role'])
            if not valid:
                return jsonify({'error': msg}), 400
            user.role = data['role']
        
        if 'is_active' in data:
            user.is_active = bool(data['is_active'])
        
        db.session.commit()
        
        # Log de auditoría
        AuditLog.log_action(
            user_id=current_user.id,
            action='update',
            entity_type='user',
            entity_id=user_id,
            details={'updated_fields': list(data.keys())}
        )
        
        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@user_bp.route('/<int:user_id>', methods=['DELETE'])
@token_required
@admin_required
def delete_user(current_user, user_id):
    """
    Eliminar usuario
    
    No se puede eliminar a sí mismo
    """
    if user_id == current_user.id:
        return jsonify({'error': 'Cannot delete your own account'}), 400
    
    user = User.find_by_id(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        db.session.delete(user)
        db.session.commit()
        
        # Log
        AuditLog.log_action(
            user_id=current_user.id,
            action='delete',
            entity_type='user',
            entity_id=user_id,
            details={'username': user.username}
        )
        
        return jsonify({
            'message': 'User deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@user_bp.route('/<int:user_id>/toggle-status', methods=['PUT'])
@token_required
@admin_required
def toggle_user_status(current_user, user_id):
    """
    Activar/desactivar usuario
    """
    if user_id == current_user.id:
        return jsonify({'error': 'Cannot change your own status'}), 400
    
    user = User.find_by_id(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        user.is_active = not user.is_active
        db.session.commit()
        
        # Log
        AuditLog.log_action(
            user_id=current_user.id,
            action='toggle_status',
            entity_type='user',
            entity_id=user_id,
            details={'new_status': 'active' if user.is_active else 'inactive'}
        )
        
        return jsonify({
            'message': f"User {'activated' if user.is_active else 'deactivated'} successfully",
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@user_bp.route('/<int:user_id>/reset-password', methods=['POST'])
@token_required
@admin_required
@validate_json(['new_password'])
def reset_user_password(current_user, user_id):
    """
    Resetear contraseña de un usuario (solo admin)
    
    Body:
        new_password: Nueva contraseña
    """
    user = User.find_by_id(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    new_password = data.get('new_password')
    
    # Validar nueva contraseña
    from utils.validators import validate_password
    valid, msg = validate_password(new_password)
    if not valid:
        return jsonify({'error': msg}), 400
    
    try:
        user.set_password(new_password)
        db.session.commit()
        
        # Log
        AuditLog.log_action(
            user_id=current_user.id,
            action='reset_password',
            entity_type='user',
            entity_id=user_id,
            details={'reset_by_admin': True}
        )
        
        return jsonify({
            'message': 'Password reset successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
