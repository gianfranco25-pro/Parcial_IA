"""Settings Routes
================
Endpoints para configuración del sistema
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required
from middleware.role_middleware import admin_required
from models.settings import Settings
from database.db import db

settings_bp = Blueprint('settings', __name__, url_prefix='/api/settings')


@settings_bp.route('', methods=['GET'])
@settings_bp.route('/', methods=['GET'])
@token_required
def get_settings(current_user):
    """
    Obtener todas las configuraciones
    
    Disponible para: usuarios autenticados
    """
    # Obtener configuraciones clave
    confidence_threshold = Settings.get_value('confidence_threshold', '85')
    auto_register = Settings.get_value('auto_register', 'true')
    
    return jsonify({
        'confidence_threshold': int(confidence_threshold),
        'auto_register': auto_register.lower() == 'true'
    }), 200


@settings_bp.route('', methods=['PUT'])
@settings_bp.route('/', methods=['PUT'])
@token_required
@admin_required
def update_settings(current_user):
    """
    Actualizar configuraciones
    
    Disponible para: solo admin
    
    Body:
        confidence_threshold: Umbral de confianza (50-100)
        auto_register: Registro automático (boolean)
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        # Actualizar umbral de confianza
        if 'confidence_threshold' in data:
            threshold = data['confidence_threshold']
            if not isinstance(threshold, (int, float)) or threshold < 50 or threshold > 100:
                return jsonify({'error': 'Confidence threshold must be between 50 and 100'}), 400
            
            Settings.set_value(
                'confidence_threshold',
                str(int(threshold)),
                'Umbral de confianza para clasificación automática (%)',
                current_user.id
            )
        
        # Actualizar registro automático
        if 'auto_register' in data:
            auto_register = data['auto_register']
            if not isinstance(auto_register, bool):
                return jsonify({'error': 'Auto register must be a boolean'}), 400
            
            Settings.set_value(
                'auto_register',
                'true' if auto_register else 'false',
                'Registrar automáticamente prendas que superen el umbral',
                current_user.id
            )
        
        # Devolver configuración actualizada
        confidence_threshold = Settings.get_value('confidence_threshold', '85')
        auto_register = Settings.get_value('auto_register', 'true')
        
        return jsonify({
            'message': 'Settings updated successfully',
            'settings': {
                'confidence_threshold': int(confidence_threshold),
                'auto_register': auto_register.lower() == 'true'
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@settings_bp.route('/reset', methods=['POST'])
@token_required
@admin_required
def reset_settings(current_user):
    """
    Restablecer configuraciones a valores por defecto
    
    Disponible para: solo admin
    """
    try:
        Settings.set_value('confidence_threshold', '85', user_id=current_user.id)
        Settings.set_value('auto_register', 'true', user_id=current_user.id)
        
        return jsonify({
            'message': 'Settings reset to defaults',
            'settings': {
                'confidence_threshold': 85,
                'auto_register': True
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
