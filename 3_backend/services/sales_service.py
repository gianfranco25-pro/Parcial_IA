"""Sales Service
===============
Servicio para gestión de ventas
"""

from datetime import datetime, timedelta
from sqlalchemy import func

from database.db import db
from models.sale import Sale
from models.inventory import Inventory, InventoryHistory
from models.user import AuditLog
from config import ERROR_MESSAGES


class SalesService:
    """Servicio de ventas"""
    
    @staticmethod
    def create_sale(seller_id, product_class, quantity, unit_price, 
                   discount_percent=0, customer_name=None, customer_phone=None,
                   customer_email=None, payment_method='cash', notes=None, size=None):
        """
        Registrar una nueva venta
        
        Args:
            seller_id: ID del vendedor
            product_class: Clase del producto
            quantity: Cantidad vendida
            unit_price: Precio unitario
            discount_percent: Porcentaje de descuento
            customer_name: Nombre del cliente (opcional)
            customer_phone: Teléfono del cliente (opcional)
            customer_email: Email del cliente (opcional)
            payment_method: Método de pago
            notes: Notas adicionales
            size: Talla (S, M, L, XL) - requerido
            
        Returns:
            tuple: (sale, error_message)
        """
        # Validar talla
        if not size or size not in ['S', 'M', 'L', 'XL']:
            return None, 'Debe especificar una talla válida (S, M, L, XL)'
        
        # Validar stock disponible
        inventory_item = Inventory.query.filter_by(class_name=product_class).first()
        
        if not inventory_item:
            return None, 'Producto no encontrado'
        
        # Verificar stock de la talla específica
        size_field = f'count_{size.lower()}'
        available = getattr(inventory_item, size_field)
        
        if available < quantity:
            return None, f'Stock insuficiente de talla {size}. Disponible: {available}, Solicitado: {quantity}'
        
        # Calcular precios
        total_price = unit_price * quantity
        discount_amount = total_price * (discount_percent / 100)
        final_price = total_price - discount_amount
        
        try:
            # Crear venta
            sale = Sale(
                seller_id=seller_id,
                product_class=product_class,
                quantity=quantity,
                size=size,
                unit_price=unit_price,
                total_price=total_price,
                discount_percent=discount_percent,
                final_price=final_price,
                customer_name=customer_name,
                customer_phone=customer_phone,
                customer_email=customer_email,
                payment_method=payment_method,
                notes=notes
            )
            
            db.session.add(sale)
            
            # Actualizar inventario de la talla específica
            old_total = inventory_item.count_total
            old_size_count = getattr(inventory_item, size_field)
            new_size_count = old_size_count - quantity
            setattr(inventory_item, size_field, new_size_count)
            inventory_item.updated_by = seller_id
            
            db.session.flush()  # Para calcular count_total
            
            # Registrar en historial de inventario
            history = InventoryHistory(
                inventory_id=inventory_item.id,
                user_id=seller_id,
                action='sale',
                quantity_change=-quantity,
                count_before=old_total,
                count_after=inventory_item.count_total,
                reason=f'Venta #{sale.id} (Talla {size})',
                reference_type='sale',
                reference_id=sale.id
            )
            
            db.session.add(history)
            db.session.commit()
            
            # Log de auditoría
            AuditLog.log_action(
                user_id=seller_id,
                action='sale',
                entity_type='sale',
                entity_id=sale.id,
                details={
                    'product': product_class,
                    'quantity': quantity,
                    'total': final_price
                }
            )
            
            return sale, None
            
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def cancel_sale(sale_id, cancelled_by_user_id, reason=None):
        """
        Cancelar una venta y restaurar inventario
        
        Args:
            sale_id: ID de la venta
            cancelled_by_user_id: ID del usuario que cancela
            reason: Razón de cancelación
            
        Returns:
            tuple: (success, error_message)
        """
        sale = Sale.query.get(sale_id)
        
        if not sale:
            return False, 'Venta no encontrada'
        
        if sale.is_cancelled:
            return False, 'Venta ya cancelada'
        
        try:
            # Marcar como cancelada
            sale.is_cancelled = True
            sale.cancelled_at = datetime.utcnow()
            sale.cancelled_by = cancelled_by_user_id
            
            if reason:
                sale.notes = f"{sale.notes or ''}\nCancelada: {reason}"
            
            # Restaurar inventario
            inventory_item = Inventory.query.filter_by(class_name=sale.product_class).first()
            
            if inventory_item:
                old_count = inventory_item.count
                inventory_item.count += sale.quantity
                inventory_item.updated_by = cancelled_by_user_id
                
                # Registrar en historial
                history = InventoryHistory(
                    inventory_id=inventory_item.id,
                    user_id=cancelled_by_user_id,
                    action='return',
                    quantity_change=sale.quantity,
                    count_before=old_count,
                    count_after=inventory_item.count,
                    reason=f'Cancelación venta #{sale_id}',
                    reference_type='sale',
                    reference_id=sale_id
                )
                
                db.session.add(history)
            
            db.session.commit()
            
            # Log
            AuditLog.log_action(
                user_id=cancelled_by_user_id,
                action='cancel',
                entity_type='sale',
                entity_id=sale_id,
                details={'reason': reason}
            )
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def get_sale_by_id(sale_id):
        """
        Obtener venta por ID
        
        Args:
            sale_id: ID de la venta
            
        Returns:
            Sale o None
        """
        return Sale.query.get(sale_id)
    
    @staticmethod
    def get_seller_sales(seller_id, include_cancelled=False, limit=50):
        """
        Obtener ventas de un vendedor
        
        Args:
            seller_id: ID del vendedor
            include_cancelled: Incluir ventas canceladas
            limit: Límite de resultados
            
        Returns:
            Lista de ventas
        """
        query = Sale.query.filter_by(seller_id=seller_id)
        
        if not include_cancelled:
            query = query.filter_by(is_cancelled=False)
        
        return query.order_by(Sale.sale_date.desc())\
                    .limit(limit)\
                    .all()
    
    @staticmethod
    def get_all_sales(include_cancelled=False, limit=100):
        """
        Obtener todas las ventas
        
        Args:
            include_cancelled: Incluir ventas canceladas
            limit: Límite de resultados
            
        Returns:
            Lista de ventas
        """
        query = Sale.query
        
        if not include_cancelled:
            query = query.filter_by(is_cancelled=False)
        
        return query.order_by(Sale.sale_date.desc())\
                    .limit(limit)\
                    .all()
    
    @staticmethod
    def get_sales_by_date_range(start_date, end_date, seller_id=None):
        """
        Obtener ventas en un rango de fechas
        
        Args:
            start_date: Fecha inicial
            end_date: Fecha final
            seller_id: Filtrar por vendedor (opcional)
            
        Returns:
            Lista de ventas
        """
        query = Sale.query.filter(
            Sale.sale_date >= start_date,
            Sale.sale_date <= end_date,
            Sale.is_cancelled == False
        )
        
        if seller_id:
            query = query.filter_by(seller_id=seller_id)
        
        return query.order_by(Sale.sale_date.desc()).all()
    
    @staticmethod
    def get_today_sales(seller_id=None):
        """
        Obtener ventas de hoy
        
        Args:
            seller_id: Filtrar por vendedor (opcional)
            
        Returns:
            Lista de ventas
        """
        today = datetime.now().date()
        tomorrow = today + timedelta(days=1)
        
        return SalesService.get_sales_by_date_range(today, tomorrow, seller_id)
    
    @staticmethod
    def get_sales_statistics(seller_id=None, days=30):
        """
        Obtener estadísticas de ventas
        
        Args:
            seller_id: Filtrar por vendedor (opcional)
            days: Número de días atrás
            
        Returns:
            dict: Estadísticas
        """
        start_date = datetime.now() - timedelta(days=days)
        
        query = Sale.query.filter(
            Sale.sale_date >= start_date,
            Sale.is_cancelled == False
        )
        
        if seller_id:
            query = query.filter_by(seller_id=seller_id)
        
        sales = query.all()
        
        # Calcular estadísticas
        total_sales = len(sales)
        total_items = sum(sale.quantity for sale in sales)
        total_revenue = sum(sale.final_price for sale in sales)
        avg_sale_value = total_revenue / total_sales if total_sales > 0 else 0
        
        # Ventas por producto
        sales_by_product = {}
        for sale in sales:
            if sale.product_class not in sales_by_product:
                sales_by_product[sale.product_class] = {
                    'count': 0,
                    'quantity': 0,
                    'revenue': 0
                }
            
            sales_by_product[sale.product_class]['count'] += 1
            sales_by_product[sale.product_class]['quantity'] += sale.quantity
            sales_by_product[sale.product_class]['revenue'] += sale.final_price
        
        # Ventas por método de pago
        sales_by_payment = {}
        for sale in sales:
            if sale.payment_method not in sales_by_payment:
                sales_by_payment[sale.payment_method] = 0
            sales_by_payment[sale.payment_method] += 1
        
        return {
            'period_days': days,
            'total_sales': total_sales,
            'total_items_sold': total_items,
            'total_revenue': float(total_revenue),
            'avg_sale_value': float(avg_sale_value),
            'sales_by_product': sales_by_product,
            'sales_by_payment_method': sales_by_payment
        }
    
    @staticmethod
    def get_top_sellers(limit=10, days=30):
        """
        Obtener vendedores con más ventas
        
        Args:
            limit: Número de vendedores a retornar
            days: Días atrás
            
        Returns:
            Lista de vendedores con sus estadísticas
        """
        start_date = datetime.now() - timedelta(days=days)
        
        results = db.session.query(
            Sale.seller_id,
            func.count(Sale.id).label('total_sales'),
            func.sum(Sale.quantity).label('total_items'),
            func.sum(Sale.final_price).label('total_revenue')
        ).filter(
            Sale.sale_date >= start_date,
            Sale.is_cancelled == False
        ).group_by(Sale.seller_id)\
         .order_by(func.sum(Sale.final_price).desc())\
         .limit(limit)\
         .all()
        
        # Formatear resultados
        top_sellers = []
        for result in results:
            from models.user import User
            seller = User.query.get(result.seller_id)
            
            if seller:
                top_sellers.append({
                    'seller_id': result.seller_id,
                    'seller_name': f"{seller.first_name} {seller.last_name}" if seller.first_name else seller.username,
                    'total_sales': result.total_sales,
                    'total_items': result.total_items,
                    'total_revenue': float(result.total_revenue)
                })
        
        return top_sellers
    
    @staticmethod
    def get_best_selling_products(limit=10, days=30):
        """
        Obtener productos más vendidos
        
        Args:
            limit: Número de productos
            days: Días atrás
            
        Returns:
            Lista de productos con estadísticas
        """
        start_date = datetime.now() - timedelta(days=days)
        
        results = db.session.query(
            Sale.product_class,
            func.count(Sale.id).label('total_sales'),
            func.sum(Sale.quantity).label('total_quantity'),
            func.sum(Sale.final_price).label('total_revenue')
        ).filter(
            Sale.sale_date >= start_date,
            Sale.is_cancelled == False
        ).group_by(Sale.product_class)\
         .order_by(func.sum(Sale.quantity).desc())\
         .limit(limit)\
         .all()
        
        from config import CLASS_DISPLAY_NAMES
        
        products = []
        for result in results:
            products.append({
                'product_class': result.product_class,
                'display_name': CLASS_DISPLAY_NAMES.get(result.product_class, result.product_class),
                'total_sales': result.total_sales,
                'total_quantity': result.total_quantity,
                'total_revenue': float(result.total_revenue)
            })
        
        return products
