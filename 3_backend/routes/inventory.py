"""Inventory Routes
=================
Endpoints para gestión de inventario
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required
from middleware.role_middleware import admin_required
from services.inventory_service import InventoryService
from utils.decorators import validate_json
from utils.validators import validate_product_class, validate_quantity, validate_price

inventory_bp = Blueprint('inventory', __name__, url_prefix='/api/inventory')


@inventory_bp.route('', methods=['GET'])
@inventory_bp.route('/', methods=['GET'])
@token_required
def get_inventory(current_user):
    """
    Obtener todo el inventario
    
    Disponible para: admin y seller
    """
    items = InventoryService.get_all_inventory()
    
    return jsonify({
        'count': len(items),
        'items': [item.to_dict() for item in items]
    }), 200


@inventory_bp.route('/summary', methods=['GET'])
@token_required
def get_inventory_summary(current_user):
    """
    Obtener resumen del inventario con alertas
    """
    summary = InventoryService.get_inventory_summary()
    
    return jsonify(summary), 200


@inventory_bp.route('/<string:class_name>', methods=['GET'])
@token_required
def get_inventory_by_class(current_user, class_name):
    """
    Obtener inventario de una clase específica
    """
    # Validar clase
    valid, msg = validate_product_class(class_name)
    if not valid:
        return jsonify({'error': msg}), 400
    
    item = InventoryService.get_inventory_by_class(class_name)
    
    if not item:
        return jsonify({'error': 'Product not found'}), 404
    
    return jsonify(item.to_dict()), 200


@inventory_bp.route('/<string:class_name>/add', methods=['POST'])
@token_required
@admin_required
@validate_json(['quantity'])
def add_stock(current_user, class_name):
    """
    Agregar stock a un producto
    
    Body:
        quantity: Cantidad a agregar
        size: Talla (S, M, L, XL)
        reason: Razón (opcional)
    """
    data = request.get_json()
    quantity = data.get('quantity')
    size = data.get('size', '').upper()
    reason = data.get('reason', 'Restock')
    
    # Validar clase
    valid, msg = validate_product_class(class_name)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar cantidad
    valid, msg = validate_quantity(quantity, min_val=1)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar talla
    if size not in ['S', 'M', 'L', 'XL']:
        return jsonify({'error': 'Talla debe ser S, M, L o XL'}), 400
    
    # Agregar stock
    success, error, new_count = InventoryService.add_stock(
        class_name,
        int(quantity),
        current_user.id,
        reason,
        size
    )
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Stock added successfully',
        'new_count': new_count,
        'size': size
    }), 200


@inventory_bp.route('/<string:class_name>/remove', methods=['POST'])
@token_required
@admin_required
@validate_json(['quantity'])
def remove_stock(current_user, class_name):
    """
    Quitar stock de un producto
    
    Body:
        quantity: Cantidad a quitar
        size: Talla (S, M, L, XL)
        reason: Razón (opcional)
    """
    data = request.get_json()
    quantity = data.get('quantity')
    size = data.get('size', '').upper()
    reason = data.get('reason', 'Ajuste')
    
    # Validar
    valid, msg = validate_product_class(class_name)
    if not valid:
        return jsonify({'error': msg}), 400
    
    valid, msg = validate_quantity(quantity, min_val=1)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar talla
    if size not in ['S', 'M', 'L', 'XL']:
        return jsonify({'error': 'Talla debe ser S, M, L o XL'}), 400
    
    # Quitar stock
    success, error, new_count = InventoryService.remove_stock(
        class_name,
        int(quantity),
        current_user.id,
        reason,
        size
    )
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Stock removed successfully',
        'new_count': new_count,
        'size': size
    }), 200
    
    # Validar
    valid, msg = validate_product_class(class_name)
    if not valid:
        return jsonify({'error': msg}), 400
    
    valid, msg = validate_quantity(quantity, min_val=1)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Quitar stock
    success, error, new_count = InventoryService.remove_stock(
        class_name,
        int(quantity),
        current_user.id,
        reason
    )
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Stock removed successfully',
        'new_count': new_count
    }), 200


@inventory_bp.route('/<int:inventory_id>', methods=['PUT'])
@token_required
@admin_required
@validate_json()
def update_inventory_by_id(current_user, inventory_id):
    """
    Actualizar inventario por ID
    
    Body:
        count: Nueva cantidad
        min_stock: Nuevo stock mínimo
        unit_price: Nuevo precio unitario
    """
    from models.inventory import Inventory
    
    data = request.get_json()
    
    # Obtener inventario
    inventory = Inventory.query.get(inventory_id)
    if not inventory:
        return jsonify({'error': 'Inventory item not found'}), 404
    
    # Actualizar campos
    allowed_fields = {
        'count_s',
        'count_m',
        'count_l',
        'count_xl',
        'min_stock',
        'unit_price'
    }
    provided_fields = allowed_fields.intersection(data.keys())
    if not provided_fields:
        return jsonify({
            'error': 'No valid fields provided',
            'allowed_fields': sorted(allowed_fields)
        }), 400

    if 'count' in data:
        return jsonify({
            'error': 'Field count is not supported. Use count_s, count_m, count_l, count_xl.'
        }), 400

    size_fields = ['count_s', 'count_m', 'count_l', 'count_xl']
    for field in size_fields:
        if field in data:
            value = data.get(field)
            valid, msg = validate_quantity(value, min_val=0)
            if not valid:
                return jsonify({'error': f'Invalid {field}: {msg}'}), 400
            setattr(inventory, field, int(value))

    if 'min_stock' in data:
        min_stock = data.get('min_stock')
        valid, msg = validate_quantity(min_stock, min_val=0)
        if not valid:
            return jsonify({'error': f'Invalid min_stock: {msg}'}), 400
        inventory.min_stock = int(min_stock)

    if 'unit_price' in data:
        unit_price = data.get('unit_price')
        valid, msg = validate_price(unit_price)
        if not valid:
            return jsonify({'error': f'Invalid unit_price: {msg}'}), 400
        inventory.unit_price = float(unit_price)
    
    # Guardar
    try:
        from database.db import db
        inventory.updated_by = current_user.id
        db.session.flush()
        db.session.commit()
        db.session.refresh(inventory)
        return jsonify(inventory.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inventory_bp.route('/<string:class_name>/set', methods=['PUT'])
@token_required
@admin_required
@validate_json(['count'])
def set_inventory(current_user, class_name):
    """
    Establecer cantidad exacta en inventario
    
    Body:
        count: Nueva cantidad
        reason: Razón (opcional)
    """
    data = request.get_json()
    new_count = data.get('count')
    reason = data.get('reason', 'Actualización manual')
    
    # Validar
    valid, msg = validate_product_class(class_name)
    if not valid:
        return jsonify({'error': msg}), 400
    
    valid, msg = validate_quantity(new_count, min_val=0)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Actualizar
    success, error = InventoryService.set_inventory(
        class_name,
        int(new_count),
        current_user.id,
        reason
    )
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Inventory updated successfully',
        'new_count': new_count
    }), 200


@inventory_bp.route('/<string:class_name>/price', methods=['PUT'])
@token_required
@admin_required
@validate_json(['unit_price'])
def update_price(current_user, class_name):
    """
    Actualizar precio unitario
    
    Body:
        unit_price: Nuevo precio unitario
    """
    data = request.get_json()
    unit_price = data.get('unit_price')
    
    # Validar
    valid, msg = validate_product_class(class_name)
    if not valid:
        return jsonify({'error': msg}), 400
    
    valid, msg = validate_price(unit_price, min_val=0)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Actualizar precio
    success, error = InventoryService.update_prices(
        class_name,
        float(unit_price),
        current_user.id
    )
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Price updated successfully'
    }), 200


@inventory_bp.route('/<string:class_name>/limits', methods=['PUT'])
@token_required
@admin_required
def update_limits(current_user, class_name):
    """
    Actualizar límites de stock (min/max)
    
    Body:
        min_stock: Stock mínimo (opcional)
        max_stock: Stock máximo (opcional)
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Validar clase
    valid, msg = validate_product_class(class_name)
    if not valid:
        return jsonify({'error': msg}), 400
    
    min_stock = data.get('min_stock')
    max_stock = data.get('max_stock')
    
    # Validar valores si están presentes
    if min_stock is not None:
        valid, msg = validate_quantity(min_stock, min_val=0)
        if not valid:
            return jsonify({'error': f'min_stock: {msg}'}), 400
    
    if max_stock is not None:
        valid, msg = validate_quantity(max_stock, min_val=0)
        if not valid:
            return jsonify({'error': f'max_stock: {msg}'}), 400
    
    # Actualizar
    success, error = InventoryService.update_stock_limits(
        class_name,
        int(min_stock) if min_stock is not None else None,
        int(max_stock) if max_stock is not None else None,
        current_user.id
    )
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Stock limits updated successfully'
    }), 200


@inventory_bp.route('/alerts', methods=['GET'])
@token_required
def get_alerts(current_user):
    """
    Obtener alertas de stock bajo
    """
    alerts = InventoryService.get_low_stock_alerts()
    
    return jsonify({
        'count': len(alerts),
        'alerts': alerts
    }), 200


@inventory_bp.route('/history', methods=['GET'])
@token_required
def get_history(current_user):
    """
    Obtener historial de cambios en inventario
    
    Query params:
        class_name: Filtrar por clase (opcional)
        limit: Límite de resultados (default=50)
    """
    class_name = request.args.get('class_name')
    limit = request.args.get('limit', 50, type=int)
    
    limit = min(limit, 200)
    
    history = InventoryService.get_inventory_history(class_name, limit)
    
    return jsonify({
        'count': len(history),
        'history': [h.to_dict() for h in history]
    }), 200


@inventory_bp.route('/statistics', methods=['GET'])
@token_required
def get_inventory_statistics(current_user):
    """
    Obtener estadísticas generales del inventario
    
    Returns:
        - total_items: Total de unidades en inventario
        - total_value: Valor total del inventario
        - items_by_class: Desglose por clase
        - low_stock_count: Cantidad de productos con stock bajo
        - out_of_stock_count: Cantidad de productos agotados
    """
    from models.inventory import Inventory
    from sqlalchemy import func
    from database.db import db
    
    # Total de items
    total_items = db.session.query(func.sum(Inventory.count_total)).scalar() or 0
    
    # Valor total
    total_value = db.session.query(
        func.sum(Inventory.count_total * Inventory.unit_price)
    ).scalar() or 0.0
    
    # Items por clase
    items_by_class = db.session.query(
        Inventory.class_name,
        Inventory.display_name,
        Inventory.count_total,
        Inventory.unit_price
    ).all()
    
    # Contar stock bajo y agotado
    all_items = Inventory.query.all()
    low_stock_count = sum(1 for item in all_items if item.is_low_stock())
    out_of_stock_count = sum(1 for item in all_items if item.is_out_of_stock())
    
    return jsonify({
        'total_items': int(total_items),
        'total_value': float(total_value),
        'items_by_class': [
            {
                'class': item.class_name,
                'display_name': item.display_name,
                'count': item.count_total,
                'unit_price': float(item.unit_price)
            }
            for item in items_by_class
        ],
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock_count
    }), 200
