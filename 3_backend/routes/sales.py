"""Sales Routes
=============
Endpoints para gestión de ventas
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required
from middleware.role_middleware import admin_required
from services.sales_service import SalesService
from utils.decorators import validate_json
from utils.validators import (
    validate_product_class,
    validate_quantity,
    validate_price,
    validate_discount,
    validate_payment_method,
    validate_email,
    validate_phone
)

sales_bp = Blueprint('sales', __name__, url_prefix='/api/sales')


# Handler explícito para preflight CORS
@sales_bp.route('', methods=['OPTIONS'])
@sales_bp.route('/', methods=['OPTIONS'])
def handle_preflight():
    """Handle preflight CORS requests"""
    from flask import make_response
    response = make_response()
    response.headers['Access-Control-Allow-Origin'] = 'http://localhost:3000'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, Accept'
    response.headers['Access-Control-Allow-Credentials'] = 'true'
    response.headers['Access-Control-Max-Age'] = '3600'
    return response, 200


@sales_bp.route('', methods=['POST'])
@sales_bp.route('/', methods=['POST'])
@token_required
@validate_json(['product_class', 'quantity', 'unit_price', 'size'])
def create_sale(current_user):
    """
    Registrar una nueva venta
    
    Body:
        product_class: Clase del producto
        quantity: Cantidad
        unit_price: Precio unitario
        size: Talla (S, M, L, XL)
        discount_percent: Descuento en % (opcional, default=0)
        customer_name: Nombre del cliente (opcional)
        customer_phone: Teléfono del cliente (opcional)
        customer_email: Email del cliente (opcional)
        payment_method: Método de pago (opcional, default=cash)
        notes: Notas adicionales (opcional)
    
    Disponible para: admin y seller
    """
    data = request.get_json()
    
    product_class = data.get('product_class')
    quantity = data.get('quantity')
    unit_price = data.get('unit_price')
    size = data.get('size', '').upper()
    discount_percent = data.get('discount_percent', 0)
    customer_name = data.get('customer_name')
    customer_phone = data.get('customer_phone')
    customer_email = data.get('customer_email')
    payment_method = data.get('payment_method', 'cash')
    notes = data.get('notes')
    
    # Validar clase de producto
    valid, msg = validate_product_class(product_class)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar cantidad
    valid, msg = validate_quantity(quantity, min_val=1)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar precio
    valid, msg = validate_price(unit_price, min_val=0)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar talla
    if size not in ['S', 'M', 'L', 'XL']:
        return jsonify({'error': 'Talla debe ser S, M, L o XL'}), 400
    
    # Validar descuento
    valid, msg = validate_discount(discount_percent)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar método de pago
    valid, msg = validate_payment_method(payment_method)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Validar email si está presente
    if customer_email:
        valid, msg = validate_email(customer_email)
        if not valid:
            return jsonify({'error': f'customer_email: {msg}'}), 400
    
    # Validar teléfono si está presente
    if customer_phone:
        valid, msg = validate_phone(customer_phone)
        if not valid:
            return jsonify({'error': f'customer_phone: {msg}'}), 400
    
    # Crear venta
    sale, error = SalesService.create_sale(
        seller_id=current_user.id,
        product_class=product_class,
        quantity=int(quantity),
        unit_price=float(unit_price),
        discount_percent=float(discount_percent),
        customer_name=customer_name,
        customer_phone=customer_phone,
        customer_email=customer_email,
        payment_method=payment_method,
        notes=notes,
        size=size
    )
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Sale created successfully',
        'sale': sale.to_dict()
    }), 201


@sales_bp.route('', methods=['GET'])
@sales_bp.route('/', methods=['GET'])
@token_required
def get_sales(current_user):
    """
    Obtener ventas
    
    Query params:
        limit: Límite de resultados (default=50)
        include_cancelled: Incluir canceladas (default=false)
    
    - Admin: ve todas las ventas
    - Seller: ve solo sus ventas
    """
    limit = request.args.get('limit', 50, type=int)
    include_cancelled = request.args.get('include_cancelled', 'false').lower() == 'true'
    
    limit = min(limit, 200)
    
    if current_user.is_admin():
        sales = SalesService.get_all_sales(include_cancelled, limit)
    else:
        sales = SalesService.get_seller_sales(current_user.id, include_cancelled, limit)
    
    return jsonify({
        'count': len(sales),
        'sales': [s.to_dict() for s in sales]
    }), 200


@sales_bp.route('/today', methods=['GET'])
@token_required
def get_today_sales(current_user):
    """
    Obtener ventas de hoy
    
    - Admin: ve todas las ventas de hoy
    - Seller: ve solo sus ventas de hoy
    """
    if current_user.is_admin():
        sales = SalesService.get_today_sales()
    else:
        sales = SalesService.get_today_sales(current_user.id)
    
    return jsonify({
        'count': len(sales),
        'sales': [s.to_dict() for s in sales]
    }), 200


@sales_bp.route('/<int:sale_id>', methods=['GET'])
@token_required
def get_sale(current_user, sale_id):
    """
    Obtener venta por ID
    """
    sale = SalesService.get_sale_by_id(sale_id)
    
    if not sale:
        return jsonify({'error': 'Sale not found'}), 404
    
    # Solo admin o el vendedor puede ver la venta
    if not current_user.is_admin() and sale.seller_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify(sale.to_dict()), 200


@sales_bp.route('/<int:sale_id>/cancel', methods=['PUT'])
@token_required
@admin_required
def cancel_sale(current_user, sale_id):
    """
    Cancelar una venta
    
    Body:
        reason: Razón de cancelación (opcional)
    
    Solo admin puede cancelar ventas
    """
    data = request.get_json() or {}
    reason = data.get('reason')
    
    success, error = SalesService.cancel_sale(
        sale_id,
        current_user.id,
        reason
    )
    
    if not success:
        return jsonify({'error': error}), 400 if 'not found' not in error else 404
    
    return jsonify({
        'message': 'Sale cancelled successfully'
    }), 200


@sales_bp.route('/statistics', methods=['GET'])
@token_required
def get_statistics(current_user):
    """
    Obtener estadísticas de ventas
    
    Query params:
        days: Número de días atrás (default=30)
    
    - Admin: estadísticas de todas las ventas
    - Seller: estadísticas de sus ventas
    """
    days = request.args.get('days', 30, type=int)
    
    if current_user.is_admin():
        stats = SalesService.get_sales_statistics(None, days)
    else:
        stats = SalesService.get_sales_statistics(current_user.id, days)
    
    return jsonify(stats), 200


@sales_bp.route('/top-sellers', methods=['GET'])
@token_required
@admin_required
def get_top_sellers(current_user):
    """
    Obtener vendedores con más ventas
    
    Query params:
        limit: Número de vendedores (default=10)
        days: Días atrás (default=30)
    
    Solo admin
    """
    limit = request.args.get('limit', 10, type=int)
    days = request.args.get('days', 30, type=int)
    
    top_sellers = SalesService.get_top_sellers(limit, days)
    
    return jsonify({
        'count': len(top_sellers),
        'top_sellers': top_sellers
    }), 200


@sales_bp.route('/best-products', methods=['GET'])
@token_required
def get_best_products(current_user):
    """
    Obtener productos más vendidos
    
    Query params:
        limit: Número de productos (default=10)
        days: Días atrás (default=30)
    """
    limit = request.args.get('limit', 10, type=int)
    days = request.args.get('days', 30, type=int)
    
    products = SalesService.get_best_selling_products(limit, days)
    
    return jsonify({
        'count': len(products),
        'best_products': products
    }), 200
