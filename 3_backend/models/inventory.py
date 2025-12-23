"""
Inventory Model
===============
Modelo de inventario de prendas
"""

from datetime import datetime
from database.db import db


class Inventory(db.Model):
    """Inventario de prendas por clase"""
    
    __tablename__ = 'inventory'
    
    # Campos
    id = db.Column(db.Integer, primary_key=True)
    class_name = db.Column(
        db.Enum('polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo',
                name='clothing_classes'),
        unique=True,
        nullable=False,
        index=True
    )
    display_name = db.Column(db.String(100), nullable=False)
    
    # Stock por tallas
    count_s = db.Column(db.Integer, default=0, nullable=False)
    count_m = db.Column(db.Integer, default=0, nullable=False)
    count_l = db.Column(db.Integer, default=0, nullable=False)
    count_xl = db.Column(db.Integer, default=0, nullable=False)
    count_total = db.Column(db.Integer, nullable=False, server_default=db.text('0'))  # Calculado automáticamente en DB
    
    min_stock = db.Column(db.Integer, default=10, nullable=False)
    max_stock = db.Column(db.Integer, default=1000, nullable=False)
    
    # Precio
    unit_price = db.Column(db.Numeric(10, 2), default=0.00)
    
    # Metadata
    description = db.Column(db.Text)
    
    # Timestamps
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    
    def __repr__(self):
        return f'<Inventory {self.class_name}: {self.count_total} units (S:{self.count_s} M:{self.count_m} L:{self.count_l} XL:{self.count_xl})>'
    
    def to_dict(self):
        """Convertir inventario a diccionario"""
        return {
            'id': self.id,
            'class_name': self.class_name,
            'display_name': self.display_name,
            'count_s': self.count_s,
            'count_m': self.count_m,
            'count_l': self.count_l,
            'count_xl': self.count_xl,
            'count_total': self.count_total,
            'count': self.count_total,  # Alias para retrocompatibilidad
            'min_stock': self.min_stock,
            'max_stock': self.max_stock,
            'unit_price': float(self.unit_price) if self.unit_price else 0.0,
            'description': self.description,
            'stock_status': self.get_stock_status(),
            'last_updated': self.last_updated.isoformat() if self.last_updated else None,
            'updated_by': self.updated_by
        }
    
    def get_stock_status(self):
        """
        Obtener estado del stock
        
        Returns:
            str: 'OUT_OF_STOCK', 'LOW', 'WARNING', 'OK', 'OVERSTOCK'
        """
        if self.count_total == 0:
            return 'OUT_OF_STOCK'
        elif self.count_total <= self.min_stock:
            return 'LOW'
        elif self.count_total <= self.min_stock * 1.5:
            return 'WARNING'
        elif self.count_total >= self.max_stock:
            return 'OVERSTOCK'
        return 'OK'
    
    def is_low_stock(self):
        """Verificar si hay stock bajo"""
        return self.count_total <= self.min_stock
    
    def is_out_of_stock(self):
        """Verificar si está agotado"""
        return self.count_total == 0
    
    def can_sell(self, quantity, size=None):
        """
        Verificar si se puede vender una cantidad
        
        Args:
            quantity: Cantidad a vender
            size: Talla específica (S, M, L, XL) o None para total
            
        Returns:
            bool
        """
        if size:
            size_map = {'S': self.count_s, 'M': self.count_m, 'L': self.count_l, 'XL': self.count_xl}
            return size_map.get(size, 0) >= quantity
        return self.count_total >= quantity
    
    def add_stock(self, quantity, user_id=None, size=None):
        """
        Agregar stock
        
        Args:
            quantity: Cantidad a agregar
            user_id: ID del usuario que hace el cambio
            size: Talla (S, M, L, XL) - requerido
        """
        if not size or size not in ['S', 'M', 'L', 'XL']:
            raise ValueError("Debe especificar una talla válida: S, M, L o XL")
        
        size_field = f'count_{size.lower()}'
        current_value = getattr(self, size_field)
        setattr(self, size_field, current_value + quantity)
        
        if user_id:
            self.updated_by = user_id
        db.session.commit()
    
    def remove_stock(self, quantity, user_id=None, size=None):
        """
        Quitar stock
        
        Args:
            quantity: Cantidad a quitar
            user_id: ID del usuario que hace el cambio
            size: Talla (S, M, L, XL) - requerido
            
        Raises:
            ValueError: Si no hay suficiente stock
        """
        if not size or size not in ['S', 'M', 'L', 'XL']:
            raise ValueError("Debe especificar una talla válida: S, M, L o XL")
        
        if not self.can_sell(quantity, size):
            size_field = f'count_{size.lower()}'
            available = getattr(self, size_field)
            raise ValueError(f"Stock insuficiente de talla {size}. Disponible: {available}, Solicitado: {quantity}")
        
        size_field = f'count_{size.lower()}'
        current_value = getattr(self, size_field)
        setattr(self, size_field, current_value - quantity)
        
        if user_id:
            self.updated_by = user_id
        db.session.commit()
    
    def set_stock(self, new_count, user_id=None, size=None):
        """
        Establecer stock directamente
        
        Args:
            new_count: Nuevo valor de stock
            user_id: ID del usuario que hace el cambio
            size: Talla (S, M, L, XL) - requerido
        """
        if new_count < 0:
            raise ValueError("El stock no puede ser negativo")
        
        if not size or size not in ['S', 'M', 'L', 'XL']:
            raise ValueError("Debe especificar una talla válida: S, M, L o XL")
        
        size_field = f'count_{size.lower()}'
        setattr(self, size_field, new_count)
        
        if user_id:
            self.updated_by = user_id
        db.session.commit()
    
    @staticmethod
    def get_by_class_name(class_name):
        """
        Obtener inventario por nombre de clase
        
        Args:
            class_name: Nombre de la clase
            
        Returns:
            Inventory o None
        """
        return Inventory.query.filter_by(class_name=class_name).first()
    
    @staticmethod
    def get_all():
        """Obtener todo el inventario"""
        return Inventory.query.all()
    
    @staticmethod
    def get_low_stock_items():
        """Obtener items con stock bajo"""
        return Inventory.query.filter(
            Inventory.count_total <= Inventory.min_stock
        ).all()
    
    @staticmethod
    def get_out_of_stock_items():
        """Obtener items agotados"""
        return Inventory.query.filter_by(count_total=0).all()
    
    @staticmethod
    def get_total_value():
        """Calcular valor total del inventario"""
        from sqlalchemy import func
        result = db.session.query(
            func.sum(Inventory.count_total * Inventory.unit_price)
        ).scalar()
        return float(result) if result else 0.0
    
    @staticmethod
    def initialize_inventory():
        """Inicializar inventario con las 4 clases"""
        classes = [
            {
                'class_name': 'polera_unisex',
                'display_name': 'Polera Unisex',
                'unit_price': 25.00,
                'description': 'Polera de algodón unisex, disponible en varios colores'
            },
            {
                'class_name': 'buzo_mujer_jogger',
                'display_name': 'Buzo Mujer Jogger',
                'unit_price': 75.00,
                'description': 'Buzo deportivo para mujer estilo jogger'
            },
            {
                'class_name': 'buzo_varon',
                'display_name': 'Buzo Varón',
                'unit_price': 70.00,
                'description': 'Buzo casual para hombre'
            },
            {
                'class_name': 'buzo_mujer_palazzo',
                'display_name': 'Buzo Mujer Palazzo',
                'unit_price': 85.00,
                'description': 'Buzo elegante para mujer estilo palazzo'
            }
        ]
        
        for cls in classes:
            existing = Inventory.query.filter_by(class_name=cls['class_name']).first()
            if not existing:
                item = Inventory(**cls)
                db.session.add(item)
        
        db.session.commit()
        print("✅ Inventario inicializado")


class InventoryHistory(db.Model):
    """Historial de cambios en el inventario"""
    
    __tablename__ = 'inventory_history'
    
    # Campos
    id = db.Column(db.Integer, primary_key=True)
    inventory_id = db.Column(db.Integer, db.ForeignKey('inventory.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    action = db.Column(
        db.Enum('add', 'remove', 'adjust', 'sale', 'return', name='inventory_actions'),
        nullable=False,
        index=True
    )
    quantity_change = db.Column(db.Integer, nullable=False)
    count_before = db.Column(db.Integer, nullable=False)
    count_after = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(255))
    reference_type = db.Column(db.String(50))
    reference_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relaciones
    inventory = db.relationship('Inventory', backref='history')
    user = db.relationship('User', backref='inventory_changes')
    
    def __repr__(self):
        return f'<InventoryHistory {self.action} {self.quantity_change} units>'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'inventory_id': self.inventory_id,
            'user_id': self.user_id,
            'action': self.action,
            'quantity_change': self.quantity_change,
            'count_before': self.count_before,
            'count_after': self.count_after,
            'reason': self.reason,
            'reference_type': self.reference_type,
            'reference_id': self.reference_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @staticmethod
    def create_entry(inventory_id, user_id, action, quantity_change, count_before, count_after, reason=None, reference_type=None, reference_id=None):
        """
        Crear entrada en el historial
        
        Args:
            inventory_id: ID del inventario
            user_id: ID del usuario
            action: Tipo de acción
            quantity_change: Cambio en cantidad
            count_before: Cantidad antes
            count_after: Cantidad después
            reason: Razón del cambio
            reference_type: Tipo de referencia (sale, analysis, etc.)
            reference_id: ID de la referencia
            
        Returns:
            InventoryHistory
        """
        entry = InventoryHistory(
            inventory_id=inventory_id,
            user_id=user_id,
            action=action,
            quantity_change=quantity_change,
            count_before=count_before,
            count_after=count_after,
            reason=reason,
            reference_type=reference_type,
            reference_id=reference_id
        )
        db.session.add(entry)
        db.session.commit()
        return entry
