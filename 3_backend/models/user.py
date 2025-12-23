"""
User Model
==========
Modelo de usuario con sistema de roles
"""

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from bcrypt import checkpw, hashpw, gensalt
import bcrypt
from database.db import db


class User(db.Model):
    """Modelo de usuario con roles (admin/seller)"""
    
    __tablename__ = 'users'
    
    # Campos
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('admin', 'seller', name='user_roles'), default='seller', nullable=False, index=True)
    
    # Información personal
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    
    # Estado
    is_active = db.Column(db.Boolean, default=True, nullable=False, index=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relaciones
    analyses = db.relationship('Analysis', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    sales = db.relationship('Sale', backref='seller', lazy='dynamic', foreign_keys='Sale.seller_id')
    audit_logs = db.relationship('AuditLog', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'
    
    def set_password(self, password):
        """
        Hashear y guardar contraseña
        
        Args:
            password: Contraseña en texto plano
        """
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """
        Verificar contraseña
        
        Args:
            password: Contraseña a verificar
            
        Returns:
            bool: True si la contraseña es correcta
        """
        if not self.password_hash:
            return False
        
        # Intentar con bcrypt primero (si el hash empieza con $2a$ o $2b$)
        if self.password_hash.startswith('$2a$') or self.password_hash.startswith('$2b$'):
            try:
                return bcrypt.checkpw(
                    password.encode('utf-8'),
                    self.password_hash.encode('utf-8')
                )
            except Exception as e:
                print(f"❌ Error checking bcrypt password: {e}")
                return False
        
        # Fallback a werkzeug check_password_hash para hashes antiguos
        try:
            return check_password_hash(self.password_hash, password)
        except Exception as e:
            print(f"❌ Error checking werkzeug password: {e}")
            return False
    
    def is_admin(self):
        """Verificar si el usuario es administrador"""
        return self.role == 'admin'
    
    def is_seller(self):
        """Verificar si el usuario es vendedor"""
        return self.role == 'seller'
    
    def update_last_login(self):
        """Actualizar timestamp del último login"""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self, include_sensitive=False):
        """
        Convertir usuario a diccionario
        
        Args:
            include_sensitive: Incluir información sensible
            
        Returns:
            dict: Datos del usuario
        """
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
        
        if include_sensitive:
            data['updated_at'] = self.updated_at.isoformat() if self.updated_at else None
        
        return data
    
    def get_full_name(self):
        """Obtener nombre completo"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    @staticmethod
    def find_by_username(username):
        """
        Buscar usuario por username
        
        Args:
            username: Username a buscar
            
        Returns:
            User o None
        """
        return User.query.filter_by(username=username).first()
    
    @staticmethod
    def find_by_email(email):
        """
        Buscar usuario por email
        
        Args:
            email: Email a buscar
            
        Returns:
            User o None
        """
        return User.query.filter_by(email=email).first()
    
    @staticmethod
    def find_by_id(user_id):
        """
        Buscar usuario por ID
        
        Args:
            user_id: ID del usuario
            
        Returns:
            User o None
        """
        return User.query.get(user_id)
    
    @staticmethod
    def get_all_active():
        """Obtener todos los usuarios activos"""
        return User.query.filter_by(is_active=True).all()
    
    @staticmethod
    def get_by_role(role):
        """
        Obtener usuarios por rol
        
        Args:
            role: 'admin' o 'seller'
            
        Returns:
            Lista de usuarios
        """
        return User.query.filter_by(role=role, is_active=True).all()


class AuditLog(db.Model):
    """Registro de auditoría de acciones de usuarios"""
    
    __tablename__ = 'audit_log'
    
    # Campos
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    action = db.Column(db.String(50), nullable=False, index=True)
    entity_type = db.Column(db.String(50), index=True)
    entity_id = db.Column(db.Integer)
    details = db.Column(db.JSON)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def __repr__(self):
        return f'<AuditLog {self.action} by User {self.user_id}>'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'details': self.details,
            'ip_address': self.ip_address,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @staticmethod
    def create_log(user_id, action, entity_type=None, entity_id=None, details=None, ip_address=None, user_agent=None):
        """
        Crear un nuevo registro de auditoría
        
        Args:
            user_id: ID del usuario
            action: Acción realizada (login, logout, create, update, delete, etc.)
            entity_type: Tipo de entidad afectada
            entity_id: ID de la entidad
            details: Detalles adicionales en formato JSON
            ip_address: Dirección IP
            user_agent: User agent del navegador
            
        Returns:
            AuditLog: Registro creado
        """
        log = AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(log)
        db.session.commit()
        return log
    
    @staticmethod
    def log_action(user_id, action, entity_type=None, entity_id=None, details=None, ip_address=None, user_agent=None):
        """
        Alias para create_log - compatibilidad con código existente
        """
        return AuditLog.create_log(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent
        )
