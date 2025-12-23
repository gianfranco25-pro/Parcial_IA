"""Admin Routes
=============
Endpoints administrativos especiales
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required
from middleware.role_middleware import admin_required
from models.user import User, AuditLog
from models.analysis import Analysis
from models.inventory import Inventory, InventoryHistory
from models.sale import Sale
from database.db import db
from datetime import datetime, timedelta
from sqlalchemy import func, desc

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


@admin_bp.route('/users', methods=['GET'])
@token_required
@admin_required
def get_users(current_user):
    """
    Obtener lista de usuarios (solo admin)
    
    Query params:
        role: Filtrar por rol (admin o seller)
        is_active: Filtrar por estado activo (true/false)
    """
    role = request.args.get('role')
    is_active = request.args.get('is_active')
    
    query = User.query
    
    if role:
        query = query.filter_by(role=role)
    
    if is_active is not None:
        is_active = is_active.lower() == 'true'
        query = query.filter_by(is_active=is_active)
    
    users = query.all()
    
    return jsonify([user.to_dict() for user in users]), 200


@admin_bp.route('/users', methods=['POST'])
@token_required
@admin_required
def create_user(current_user):
    """
    Crear nuevo usuario (solo admin)
    
    Body:
        username: Nombre de usuario
        email: Email
        password: Contraseña
        role: Rol (admin o seller)
        first_name: Nombre (opcional)
        last_name: Apellido (opcional)
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role')
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    
    # Validar campos requeridos
    if not all([username, email, password, role]):
        missing = [field for field in ['username', 'email', 'password', 'role']
                   if not data.get(field)]
        return jsonify({
            'error': 'Missing required fields',
            'missing_fields': missing
        }), 400
    
    # Validar rol
    if role not in ['admin', 'seller']:
        return jsonify({'error': 'Invalid role. Must be admin or seller'}), 400
    
    # Verificar si username ya existe
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    # Verificar si email ya existe
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    try:
        # Crear usuario
        user = User(
            username=username,
            email=email,
            role=role,
            first_name=first_name,
            last_name=last_name
        )
        user.set_password(password)
        
        # Log de auditoría
        import json
        log = AuditLog(
            user_id=current_user.id,
            action='create_user',
            entity_type='user',
            entity_id=None,  # Se actualizará después
            details={'new': {
                'username': username,
                'email': email,
                'role': role,
                'first_name': first_name,
                'last_name': last_name
            }}
        )
        
        db.session.add(user)
        db.session.flush()  # Obtener el ID sin hacer commit
        log.entity_id = user.id
        db.session.add(log)
        db.session.commit()
        
        # Refrescar el usuario desde la base de datos
        db.session.refresh(user)
        
        return jsonify({
            'message': 'User created successfully',
            'user': user.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        print(f"Error creando usuario: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@token_required
@admin_required
def get_user(current_user, user_id):
    """
    Obtener datos de un usuario específico
    """
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user.to_dict()), 200


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@token_required
@admin_required
def update_user(current_user, user_id):
    """
    Actualizar usuario (solo admin)
    
    Body:
        first_name, last_name, email, role, is_active
    """
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    old_values = user.to_dict()
    
    try:
        # Actualizar campos permitidos
        if 'first_name' in data:
            user.first_name = data['first_name']
        
        if 'last_name' in data:
            user.last_name = data['last_name']
        
        if 'email' in data:
            # Verificar que no exista otro usuario con este email
            existing = User.query.filter(
                User.email == data['email'],
                User.id != user_id
            ).first()
            if existing:
                return jsonify({'error': 'Email already in use'}), 400
            user.email = data['email']
        
        if 'role' in data:
            if data['role'] not in ['admin', 'seller']:
                return jsonify({'error': 'Invalid role'}), 400
            user.role = data['role']
        
        if 'is_active' in data:
            user.is_active = bool(data['is_active'])
        
        user.updated_at = datetime.utcnow()
        
        # Log de auditoría
        import json
        log = AuditLog(
            user_id=current_user.id,
            action='update_user',
            entity_type='user',
            entity_id=user_id,
            details={'old': old_values, 'new': data}
        )
        db.session.add(log)
        db.session.commit()
        
        # Refrescar el usuario desde la base de datos
        db.session.refresh(user)
        
        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        print(f"Error actualizando usuario: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@token_required
@admin_required
def delete_user(current_user, user_id):
    """
    Eliminar usuario (solo admin)
    """
    # No permitir auto-eliminación
    if user_id == current_user.id:
        return jsonify({'error': 'Cannot delete your own user account'}), 400
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        user_dict = user.to_dict()
        
        # Log de auditoría
        import json
        log = AuditLog(
            user_id=current_user.id,
            action='delete_user',
            entity_type='user',
            entity_id=user_id,
            details={'deleted': user_dict}
        )
        
        db.session.delete(user)
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'message': 'User deleted successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        print(f"Error eliminando usuario: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/audit-logs', methods=['GET'])
@token_required
@admin_required
def get_audit_logs(current_user):
    """
    Obtener logs de auditoría (alias para /audit-log)
    
    Query params:
        limit: Límite de resultados (default=100)
        user_id: Filtrar por usuario (opcional)
        action: Filtrar por acción (opcional)
    """
    limit = request.args.get('limit', 100, type=int)
    user_id = request.args.get('user_id', type=int)
    action = request.args.get('action')
    
    query = AuditLog.query
    
    if user_id:
        query = query.filter_by(user_id=user_id)
    
    if action:
        query = query.filter_by(action=action)
    
    logs = query.order_by(desc(AuditLog.created_at))\
               .limit(min(limit, 500))\
               .all()
    
    return jsonify({
        'count': len(logs),
        'logs': [log.to_dict() for log in logs]
    }), 200


@admin_bp.route('/dashboard', methods=['GET'])
@token_required
@admin_required
def get_dashboard(current_user):
    """
    Obtener datos para el dashboard de administrador
    """
    # Últimos 30 días
    start_date = datetime.now() - timedelta(days=30)
    
    # Estadísticas de usuarios
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    admin_count = User.query.filter_by(role='admin').count()
    seller_count = User.query.filter_by(role='seller').count()
    
    # Estadísticas de inventario
    inventory_items = Inventory.query.all()
    total_stock = sum(item.count for item in inventory_items)
    low_stock_count = sum(1 for item in inventory_items if item.count <= item.min_stock)
    out_of_stock = sum(1 for item in inventory_items if item.count == 0)
    
    # Estadísticas de ventas
    recent_sales = Sale.query.filter(
        Sale.sale_date >= start_date,
        Sale.is_cancelled == False
    ).all()
    
    total_sales = len(recent_sales)
    total_revenue = sum(sale.final_price for sale in recent_sales)
    total_items_sold = sum(sale.quantity for sale in recent_sales)
    
    # Ventas de hoy
    today = datetime.now().date()
    tomorrow = today + timedelta(days=1)
    today_sales = Sale.query.filter(
        Sale.sale_date >= today,
        Sale.sale_date < tomorrow,
        Sale.is_cancelled == False
    ).all()
    
    today_revenue = sum(sale.final_price for sale in today_sales)
    
    # Análisis con IA
    total_analyses = Analysis.query.filter(
        Analysis.created_at >= start_date
    ).count()
    
    # Actividad reciente (audit log)
    recent_activity = AuditLog.query.order_by(
        desc(AuditLog.created_at)
    ).limit(10).all()
    
    return jsonify({
        'users': {
            'total': total_users,
            'active': active_users,
            'admins': admin_count,
            'sellers': seller_count
        },
        'inventory': {
            'total_items': len(inventory_items),
            'total_stock': total_stock,
            'low_stock_count': low_stock_count,
            'out_of_stock': out_of_stock
        },
        'sales': {
            'total_last_30_days': total_sales,
            'revenue_last_30_days': float(total_revenue),
            'items_sold_last_30_days': total_items_sold,
            'today_sales': len(today_sales),
            'today_revenue': float(today_revenue)
        },
        'analysis': {
            'total_last_30_days': total_analyses
        },
        'recent_activity': [activity.to_dict() for activity in recent_activity]
    }), 200


@admin_bp.route('/reports/sales', methods=['GET'])
@token_required
@admin_required
def get_sales_report(current_user):
    """
    Reporte detallado de ventas
    
    Query params:
        start_date: Fecha inicial (YYYY-MM-DD)
        end_date: Fecha final (YYYY-MM-DD)
        seller_id: Filtrar por vendedor (opcional)
    """
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')
    seller_id = request.args.get('seller_id', type=int)
    
    # Fechas por defecto: últimos 30 días
    if not start_date_str:
        start_date = datetime.now() - timedelta(days=30)
    else:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    
    if not end_date_str:
        end_date = datetime.now()
    else:
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
    
    # Consulta base
    query = Sale.query.filter(
        Sale.sale_date >= start_date,
        Sale.sale_date <= end_date
    )
    
    if seller_id:
        query = query.filter_by(seller_id=seller_id)
    
    # Ventas activas y canceladas
    all_sales = query.all()
    active_sales = [s for s in all_sales if not s.is_cancelled]
    cancelled_sales = [s for s in all_sales if s.is_cancelled]
    
    # Estadísticas
    total_revenue = sum(sale.final_price for sale in active_sales)
    total_items = sum(sale.quantity for sale in active_sales)
    
    # Por producto
    sales_by_product = {}
    for sale in active_sales:
        if sale.product_class not in sales_by_product:
            sales_by_product[sale.product_class] = {
                'count': 0,
                'quantity': 0,
                'revenue': 0
            }
        
        sales_by_product[sale.product_class]['count'] += 1
        sales_by_product[sale.product_class]['quantity'] += sale.quantity
        sales_by_product[sale.product_class]['revenue'] += float(sale.final_price)
    
    # Por método de pago
    by_payment = {}
    for sale in active_sales:
        if sale.payment_method not in by_payment:
            by_payment[sale.payment_method] = {'count': 0, 'revenue': 0}
        by_payment[sale.payment_method]['count'] += 1
        by_payment[sale.payment_method]['revenue'] += float(sale.final_price)
    
    return jsonify({
        'period': {
            'start': start_date.isoformat(),
            'end': end_date.isoformat()
        },
        'summary': {
            'total_sales': len(active_sales),
            'cancelled_sales': len(cancelled_sales),
            'total_revenue': float(total_revenue),
            'total_items_sold': total_items,
            'avg_sale_value': float(total_revenue / len(active_sales)) if active_sales else 0
        },
        'by_product': sales_by_product,
        'by_payment_method': by_payment,
        'sales': [s.to_dict() for s in active_sales]
    }), 200


@admin_bp.route('/reports/inventory', methods=['GET'])
@token_required
@admin_required
def get_inventory_report(current_user):
    """
    Reporte de inventario
    """
    items = Inventory.query.all()
    
    # Calcular valor total
    total_value = sum(item.count * item.unit_price for item in items)
    
    # Alertas
    low_stock = [item for item in items if item.count <= item.min_stock]
    out_of_stock = [item for item in items if item.count == 0]
    
    return jsonify({
        'summary': {
            'total_items': len(items),
            'total_stock': sum(item.count for item in items),
            'total_value': float(total_value),
            'low_stock_count': len(low_stock),
            'out_of_stock_count': len(out_of_stock)
        },
        'items': [item.to_dict() for item in items],
        'alerts': {
            'low_stock': [item.to_dict() for item in low_stock],
            'out_of_stock': [item.to_dict() for item in out_of_stock]
        }
    }), 200


@admin_bp.route('/reports/analysis', methods=['GET'])
@token_required
@admin_required
def get_analysis_report(current_user):
    """
    Reporte de análisis con IA
    
    Query params:
        days: Días atrás (default=30)
    """
    days = request.args.get('days', 30, type=int)
    start_date = datetime.now() - timedelta(days=days)
    
    analyses = Analysis.query.filter(
        Analysis.created_at >= start_date
    ).all()
    
    # Por clase predicha
    by_class = {}
    for analysis in analyses:
        if analysis.predicted_class not in by_class:
            by_class[analysis.predicted_class] = {
                'count': 0,
                'avg_confidence': 0,
                'confidences': []
            }
        
        by_class[analysis.predicted_class]['count'] += 1
        by_class[analysis.predicted_class]['confidences'].append(analysis.confidence)
    
    # Calcular promedios
    for class_name in by_class:
        confidences = by_class[class_name]['confidences']
        by_class[class_name]['avg_confidence'] = sum(confidences) / len(confidences)
        del by_class[class_name]['confidences']
    
    # Por usuario
    by_user = db.session.query(
        Analysis.user_id,
        func.count(Analysis.id).label('count')
    ).filter(
        Analysis.created_at >= start_date
    ).group_by(Analysis.user_id).all()
    
    return jsonify({
        'period_days': days,
        'total_analyses': len(analyses),
        'by_class': by_class,
        'by_user': [
            {'user_id': item[0], 'count': item[1]}
            for item in by_user
        ]
    }), 200


@admin_bp.route('/audit-log', methods=['GET'])
@token_required
@admin_required
def get_audit_log(current_user):
    """
    Obtener log de auditoría
    
    Query params:
        limit: Límite de resultados (default=100)
        user_id: Filtrar por usuario (opcional)
        action: Filtrar por acción (opcional)
    """
    limit = request.args.get('limit', 100, type=int)
    user_id = request.args.get('user_id', type=int)
    action = request.args.get('action')
    
    query = AuditLog.query
    
    if user_id:
        query = query.filter_by(user_id=user_id)
    
    if action:
        query = query.filter_by(action=action)
    
    logs = query.order_by(desc(AuditLog.created_at))\
               .limit(min(limit, 500))\
               .all()
    
    return jsonify({
        'count': len(logs),
        'logs': [log.to_dict() for log in logs]
    }), 200


@admin_bp.route('/system-info', methods=['GET'])
@token_required
@admin_required
def get_system_info(current_user):
    """
    Información del sistema
    """
    import sys
    import platform
    
    # Info del modelo
    from utils.model_loader import model_loader
    model_info = model_loader.get_model_info()
    
    return jsonify({
        'python_version': sys.version,
        'platform': platform.platform(),
        'database': {
            'total_users': User.query.count(),
            'total_analyses': Analysis.query.count(),
            'total_sales': Sale.query.count(),
            'total_audit_logs': AuditLog.query.count()
        },
        'model': model_info
    }), 200


@admin_bp.route('/config', methods=['GET'])
@token_required
@admin_required
def get_config(current_user):
    """
    Obtener configuración del sistema
    """
    from flask import current_app
    
    # Obtener configuración almacenada en la base de datos o archivo
    # Por ahora, usar valores predeterminados
    config = {
        'confidence_threshold': current_app.config.get('CONFIDENCE_THRESHOLD', 85),
        'auto_register': current_app.config.get('AUTO_REGISTER', True),
        'min_stock_alert': current_app.config.get('MIN_STOCK_ALERT', 20),
    }
    
    return jsonify(config), 200


@admin_bp.route('/config', methods=['PUT'])
@token_required
@admin_required
def update_config(current_user):
    """
    Actualizar configuración del sistema
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'message': 'No data provided'}), 400
    
    from flask import current_app
    import json
    import os
    
    # Actualizar configuración en archivo
    config_file = os.path.join(os.path.dirname(__file__), '..', 'app_config.json')
    
    try:
        # Leer configuración existente
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
        else:
            config = {}
        
        # Actualizar valores
        if 'confidence_threshold' in data:
            threshold = int(data['confidence_threshold'])
            if threshold < 0 or threshold > 100:
                return jsonify({'message': 'Confidence threshold must be between 0 and 100'}), 400
            config['confidence_threshold'] = threshold
            current_app.config['CONFIDENCE_THRESHOLD'] = threshold
        
        if 'auto_register' in data:
            config['auto_register'] = bool(data['auto_register'])
            current_app.config['AUTO_REGISTER'] = bool(data['auto_register'])
        
        if 'min_stock_alert' in data:
            config['min_stock_alert'] = int(data['min_stock_alert'])
            current_app.config['MIN_STOCK_ALERT'] = int(data['min_stock_alert'])
        
        # Guardar configuración
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        # Log de auditoría
        log = AuditLog(
            user_id=current_user.id,
            action='update_config',
            table_name='system',
            record_id=None,
            changes=json.dumps({
                'old_config': {},
                'new_config': config
            })
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Configuration updated successfully',
            'config': config
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

