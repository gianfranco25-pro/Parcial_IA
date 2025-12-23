"""
Settings Model
==============
Modelo para configuración del sistema
"""

from datetime import datetime
from database.db import db


class Settings(db.Model):
    """Configuración del sistema"""
    
    __tablename__ = 'settings'
    
    # Campos
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False, index=True)
    value = db.Column(db.Text, nullable=False)
    description = db.Column(db.String(255))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    
    def __repr__(self):
        return f'<Settings {self.key}: {self.value}>'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'key': self.key,
            'value': self.value,
            'description': self.description,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def get_value(key, default=None):
        """Obtener valor de configuración"""
        setting = Settings.query.filter_by(key=key).first()
        return setting.value if setting else default
    
    @staticmethod
    def set_value(key, value, description=None, user_id=None):
        """Establecer valor de configuración"""
        setting = Settings.query.filter_by(key=key).first()
        
        if setting:
            setting.value = str(value)
            if description:
                setting.description = description
            if user_id:
                setting.updated_by = user_id
            setting.updated_at = datetime.utcnow()
        else:
            setting = Settings(
                key=key,
                value=str(value),
                description=description,
                updated_by=user_id
            )
            db.session.add(setting)
        
        db.session.commit()
        return setting
    
    @staticmethod
    def initialize_defaults():
        """Inicializar configuración por defecto"""
        defaults = {
            'confidence_threshold': ('85', 'Umbral de confianza para clasificación automática (%)'),
            'auto_register': ('true', 'Registrar automáticamente prendas que superen el umbral'),
        }
        
        for key, (value, description) in defaults.items():
            existing = Settings.query.filter_by(key=key).first()
            if not existing:
                setting = Settings(key=key, value=value, description=description)
                db.session.add(setting)
        
        db.session.commit()
