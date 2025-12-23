"""Authentication Service
======================
Lógica de negocio para autenticación y autorización
"""

from datetime import datetime, timedelta
import jwt
from flask import current_app
from werkzeug.security import generate_password_hash

from database.db import db
from models.user import User, AuditLog
from config import ERROR_MESSAGES


class AuthService:
    """Servicio de autenticación"""
    
    @staticmethod
    def register_user(username, email, password, role='seller', **kwargs):
        """
        Registrar nuevo usuario
        
        Args:
            username: Nombre de usuario
            email: Email
            password: Contraseña
            role: Rol (admin/seller)
            **kwargs: Datos adicionales
            
        Returns:
            tuple: (user, error_message)
        """
        # Validar que no existe el usuario
        if User.find_by_username(username):
            return None, ERROR_MESSAGES['USERNAME_EXISTS']
        
        if User.find_by_email(email):
            return None, ERROR_MESSAGES['EMAIL_EXISTS']
        
        # Validar rol
        if role not in ['admin', 'seller']:
            return None, ERROR_MESSAGES['INVALID_ROLE']
        
        try:
            # Crear usuario
            user = User(
                username=username,
                email=email,
                role=role,
                **kwargs
            )
            
            # Set password using the method
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            # Log de auditoría
            AuditLog.log_action(
                user_id=user.id,
                action='register',
                details={'role': role}
            )
            
            return user, None
            
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def login(username_or_email, password, ip_address=None):
        """
        Iniciar sesión
        
        Args:
            username_or_email: Username o email
            password: Contraseña
            ip_address: IP del cliente
            
        Returns:
            tuple: (token, user, error_message)
        """
        # Buscar usuario por username o email
        user = User.find_by_username(username_or_email)
        if not user:
            user = User.find_by_email(username_or_email)
        
        # Validar existencia y contraseña
        if not user or not user.check_password(password):
            return None, None, ERROR_MESSAGES['INVALID_CREDENTIALS']
        
        # Validar que esté activo
        if not user.is_active:
            return None, None, 'Usuario inactivo'
        
        # Generar token JWT
        token = AuthService.generate_token(user)
        
        # Actualizar último login
        user.update_last_login()
        
        # Log de auditoría
        AuditLog.log_action(
            user_id=user.id,
            action='login',
            ip_address=ip_address,
            details={'success': True}
        )
        
        return token, user, None
    
    @staticmethod
    def generate_token(user):
        """
        Generar token JWT
        
        Args:
            user: Usuario
            
        Returns:
            str: Token JWT
        """
        payload = {
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'exp': datetime.utcnow() + current_app.config['JWT_ACCESS_TOKEN_EXPIRES'],
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(
            payload,
            current_app.config['JWT_SECRET_KEY'],
            algorithm='HS256'
        )
        
        return token
    
    @staticmethod
    def verify_token(token):
        """
        Verificar y decodificar token JWT
        
        Args:
            token: Token JWT
            
        Returns:
            dict: Payload del token o None si es inválido
        """
        try:
            payload = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=['HS256']
            )
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    @staticmethod
    def change_password(user_id, old_password, new_password):
        """
        Cambiar contraseña
        
        Args:
            user_id: ID del usuario
            old_password: Contraseña actual
            new_password: Nueva contraseña
            
        Returns:
            tuple: (success, error_message)
        """
        user = User.find_by_id(user_id)
        
        if not user:
            return False, ERROR_MESSAGES['USER_NOT_FOUND']
        
        # Verificar contraseña actual
        if not user.check_password(old_password):
            return False, 'Contraseña actual incorrecta'
        
        # Actualizar contraseña
        user.set_password(new_password)
        db.session.commit()
        
        # Log
        AuditLog.log_action(
            user_id=user.id,
            action='change_password'
        )
        
        return True, None
    
    @staticmethod
    def reset_password(email, new_password):
        """
        Resetear contraseña (admin only)
        
        Args:
            email: Email del usuario
            new_password: Nueva contraseña
            
        Returns:
            tuple: (success, error_message)
        """
        user = User.find_by_email(email)
        
        if not user:
            return False, ERROR_MESSAGES['USER_NOT_FOUND']
        
        user.set_password(new_password)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_current_user(user_id):
        """
        Obtener usuario actual
        
        Args:
            user_id: ID del usuario
            
        Returns:
            User o None
        """
        return User.find_by_id(user_id)
    
    @staticmethod
    def logout(user_id, ip_address=None):
        """
        Cerrar sesión
        
        Args:
            user_id: ID del usuario
            ip_address: IP del cliente
        """
        # Log de auditoría
        AuditLog.log_action(
            user_id=user_id,
            action='logout',
            ip_address=ip_address
        )
        
        return True
