"""
Sale Model
==========
Modelo de ventas
"""

from datetime import datetime
from database.db import db


class Sale(db.Model):
    """Registro de ventas"""
    
    __tablename__ = 'sales'
    
    # Campos
    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Producto
    product_class = db.Column(
        db.Enum('polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo',
                name='clothing_classes'),
        nullable=False,
        index=True
    )
    quantity = db.Column(db.Integer, nullable=False, default=1)
    size = db.Column(
        db.Enum('S', 'M', 'L', 'XL', name='clothing_sizes'),
        nullable=True  # Nullable por compatibilidad con ventas antiguas
    )
    
    # Precios
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    total_price = db.Column(db.Numeric(10, 2), nullable=False)
    discount_percent = db.Column(db.Numeric(5, 2), default=0.00)
    final_price = db.Column(db.Numeric(10, 2), nullable=False)
    
    # Cliente
    customer_name = db.Column(db.String(100))
    customer_phone = db.Column(db.String(20))
    customer_email = db.Column(db.String(120))
    
    # Pago
    payment_method = db.Column(
        db.Enum('cash', 'card', 'transfer', 'other', name='payment_methods'),
        default='cash'
    )
    
    # Metadata
    notes = db.Column(db.Text)
    
    # Cancelación
    is_cancelled = db.Column(db.Boolean, default=False, nullable=False, index=True)
    cancelled_at = db.Column(db.DateTime)
    cancelled_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    
    # Timestamp
    sale_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relaciones
    canceller = db.relationship('User', foreign_keys=[cancelled_by], backref='cancelled_sales')
    
    def __repr__(self):
        size_str = f' ({self.size})' if self.size else ''
        return f'<Sale {self.id}: {self.product_class}{size_str} x{self.quantity} = ${self.final_price}>'
    
    def to_dict(self):
        """Convertir venta a diccionario"""
        return {
            'id': self.id,
            'seller_id': self.seller_id,
            'seller_name': self.seller.get_full_name() if self.seller else None,
            'product_class': self.product_class,
            'product_display_name': self.get_product_display_name(),
            'quantity': self.quantity,
            'size': self.size,
            'unit_price': float(self.unit_price),
            'total_price': float(self.total_price),
            'discount_percent': float(self.discount_percent),
            'final_price': float(self.final_price),
            'customer_name': self.customer_name,
            'customer_phone': self.customer_phone,
            'customer_email': self.customer_email,
            'payment_method': self.payment_method,
            'notes': self.notes,
            'is_cancelled': self.is_cancelled,
            'cancelled_at': self.cancelled_at.isoformat() if self.cancelled_at else None,
            'cancelled_by': self.cancelled_by,
            'sale_date': self.sale_date.isoformat()
        }
    
    def get_product_display_name(self):
        """Obtener nombre de visualización del producto"""
        display_names = {
            'polera_unisex': 'Polera Unisex',
            'buzo_mujer_jogger': 'Buzo Mujer Jogger',
            'buzo_varon': 'Buzo Varón',
            'buzo_mujer_palazzo': 'Buzo Mujer Palazzo'
        }
        return display_names.get(self.product_class, self.product_class)
    
    def calculate_final_price(self):
        """Calcular precio final con descuento"""
        discount_amount = self.total_price * (self.discount_percent / 100)
        return self.total_price - discount_amount
    
    def cancel(self, cancelled_by_user_id, restore_inventory=True):
        """
        Cancelar venta
        
        Args:
            cancelled_by_user_id: ID del usuario que cancela
            restore_inventory: Si restaurar el inventario
        """
        if self.is_cancelled:
            raise ValueError("Esta venta ya está cancelada")
        
        self.is_cancelled = True
        self.cancelled_at = datetime.utcnow()
        self.cancelled_by = cancelled_by_user_id
        
        # Restaurar inventario
        if restore_inventory and self.size:
            from models.inventory import Inventory
            inventory = Inventory.get_by_class_name(self.product_class)
            if inventory:
                inventory.add_stock(self.quantity, cancelled_by_user_id, self.size)
        
        db.session.commit()
    
    @staticmethod
    def create_sale(seller_id, product_class, quantity, unit_price, discount_percent=0,
                   customer_name=None, customer_phone=None, customer_email=None,
                   payment_method='cash', notes=None, size=None, update_inventory=True):
        """
        Crear una nueva venta
        
        Args:
            seller_id: ID del vendedor
            product_class: Clase del producto
            quantity: Cantidad
            unit_price: Precio unitario
            discount_percent: Porcentaje de descuento
            customer_name: Nombre del cliente
            customer_phone: Teléfono del cliente
            customer_email: Email del cliente
            payment_method: Método de pago
            notes: Notas adicionales
            size: Talla (S, M, L, XL) - requerido si update_inventory=True
            update_inventory: Si actualizar el inventario
            
        Returns:
            Sale: Venta creada
            
        Raises:
            ValueError: Si no hay suficiente stock o falta talla
        """
        # Validar talla si se actualiza inventario
        if update_inventory and not size:
            raise ValueError("Debe especificar una talla (S, M, L, XL)")
        
        if size and size not in ['S', 'M', 'L', 'XL']:
            raise ValueError("Talla debe ser S, M, L o XL")
        
        # Verificar inventario
        if update_inventory:
            from models.inventory import Inventory
            inventory = Inventory.get_by_class_name(product_class)
            if not inventory:
                raise ValueError(f"Producto no encontrado: {product_class}")
            if not inventory.can_sell(quantity, size):
                size_field = f'count_{size.lower()}'
                available = getattr(inventory, size_field)
                raise ValueError(f"Stock insuficiente de talla {size}. Disponible: {available}, Solicitado: {quantity}")
        
        # Calcular precios
        total_price = unit_price * quantity
        discount_amount = total_price * (discount_percent / 100)
        final_price = total_price - discount_amount
        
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
        
        # Actualizar inventario
        if update_inventory:
            inventory.remove_stock(quantity, seller_id, size)
        
        db.session.commit()
        
        return sale
    
    @staticmethod
    def get_by_seller(seller_id, include_cancelled=False, limit=None):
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
        
        query = query.order_by(Sale.sale_date.desc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    @staticmethod
    def get_by_date_range(start_date, end_date, include_cancelled=False):
        """
        Obtener ventas en un rango de fechas
        
        Args:
            start_date: Fecha de inicio
            end_date: Fecha de fin
            include_cancelled: Incluir ventas canceladas
            
        Returns:
            Lista de ventas
        """
        query = Sale.query.filter(
            Sale.sale_date >= start_date,
            Sale.sale_date <= end_date
        )
        
        if not include_cancelled:
            query = query.filter_by(is_cancelled=False)
        
        return query.order_by(Sale.sale_date.desc()).all()
    
    @staticmethod
    def get_statistics(seller_id=None, start_date=None, end_date=None):
        """
        Obtener estadísticas de ventas
        
        Args:
            seller_id: ID del vendedor (opcional)
            start_date: Fecha de inicio (opcional)
            end_date: Fecha de fin (opcional)
            
        Returns:
            dict: Estadísticas
        """
        from sqlalchemy import func
        
        query = Sale.query.filter_by(is_cancelled=False)
        
        if seller_id:
            query = query.filter_by(seller_id=seller_id)
        
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)
        
        # Estadísticas totales
        result = query.with_entities(
            func.count(Sale.id).label('total_sales'),
            func.sum(Sale.quantity).label('total_items'),
            func.sum(Sale.final_price).label('total_revenue'),
            func.avg(Sale.final_price).label('avg_sale_value')
        ).first()
        
        return {
            'total_sales': result.total_sales or 0,
            'total_items': result.total_items or 0,
            'total_revenue': float(result.total_revenue) if result.total_revenue else 0.0,
            'avg_sale_value': float(result.avg_sale_value) if result.avg_sale_value else 0.0
        }
