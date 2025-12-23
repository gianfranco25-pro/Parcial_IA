"""Inventory Service
==================
Servicio para gestión de inventario
"""

from database.db import db
from models.inventory import Inventory, InventoryHistory
from models.user import AuditLog
from config import CLOTHING_CLASSES, CLASS_DISPLAY_NAMES


class InventoryService:
    """Servicio de inventario"""
    
    @staticmethod
    def get_all_inventory():
        """
        Obtener todo el inventario
        
        Returns:
            Lista de items de inventario
        """
        return Inventory.query.all()
    
    @staticmethod
    def get_inventory_by_class(class_name):
        """
        Obtener inventario de una clase específica
        
        Args:
            class_name: Nombre de la clase
            
        Returns:
            Inventory o None
        """
        return Inventory.query.filter_by(class_name=class_name).first()
    
    @staticmethod
    def get_inventory_summary():
        """
        Obtener resumen del inventario con alertas
        
        Returns:
            dict: Resumen del inventario
        """
        items = Inventory.query.all()
        
        total_items = sum(item.count_total for item in items)
        low_stock_items = [item for item in items if item.count_total <= item.min_stock]
        out_of_stock = [item for item in items if item.count_total == 0]
        
        return {
            'total_items': total_items,
            'total_classes': len(items),
            'low_stock_count': len(low_stock_items),
            'out_of_stock_count': len(out_of_stock),
            'low_stock_items': [item.to_dict() for item in low_stock_items],
            'out_of_stock_items': [item.to_dict() for item in out_of_stock],
            'items': [item.to_dict() for item in items]
        }
    
    @staticmethod
    def update_inventory(class_name, quantity_change, user_id, reason=None, size=None):
        """
        Actualizar cantidad en inventario
        
        Args:
            class_name: Nombre de la clase
            quantity_change: Cambio en cantidad (puede ser negativo)
            user_id: ID del usuario que hace el cambio
            reason: Razón del cambio
            size: Talla (S, M, L, XL) - requerido
            
        Returns:
            tuple: (success, error_message, new_count)
        """
        if not size or size not in ['S', 'M', 'L', 'XL']:
            return False, 'Debe especificar una talla válida: S, M, L o XL', None
        
        item = Inventory.query.filter_by(class_name=class_name).first()
        
        if not item:
            return False, 'Producto no encontrado', None
        
        # Obtener count actual de la talla
        size_field = f'count_{size.lower()}'
        old_size_count = getattr(item, size_field)
        new_size_count = old_size_count + quantity_change
        
        # Validar que no sea negativo
        if new_size_count < 0:
            return False, f'Stock insuficiente de talla {size}', None
        
        try:
            # Guardar estado anterior del total
            old_total = item.count_total
            
            # Actualizar talla específica
            setattr(item, size_field, new_size_count)
            item.updated_by = user_id
            
            db.session.flush()  # Para calcular count_total
            
            # Registrar en historial
            action = 'add' if quantity_change > 0 else 'remove'
            
            history = InventoryHistory(
                inventory_id=item.id,
                user_id=user_id,
                action=action,
                quantity_change=quantity_change,
                count_before=old_total,
                count_after=item.count_total,
                reason=f'{reason} (Talla {size})' if reason else f'Talla {size}'
            )
            
            db.session.add(history)
            db.session.commit()
            
            # Log de auditoría
            AuditLog.log_action(
                user_id=user_id,
                action='update',
                entity_type='inventory',
                entity_id=item.id,
                details={
                    'class_name': class_name,
                    'size': size,
                    'old_count': old_size_count,
                    'new_count': new_size_count,
                    'change': quantity_change,
                    'old_total': old_total,
                    'new_total': item.count_total
                }
            )
            
            return True, None, item.count_total
            
        except Exception as e:
            db.session.rollback()
            return False, str(e), None
    
    @staticmethod
    def set_inventory(class_name, new_count, user_id, reason=None, size=None):
        """
        Establecer cantidad exacta en inventario
        [DEPRECATED] Usar update_inventory con talla específica
        
        Args:
            class_name: Nombre de la clase
            new_count: Nueva cantidad
            user_id: ID del usuario
            reason: Razón del cambio
            size: Talla (S, M, L, XL) - requerido
            
        Returns:
            tuple: (success, error_message)
        """
        if not size or size not in ['S', 'M', 'L', 'XL']:
            return False, 'Debe especificar una talla válida: S, M, L o XL'
        
        item = Inventory.query.filter_by(class_name=class_name).first()
        
        if not item:
            return False, 'Producto no encontrado'
        
        if new_count < 0:
            return False, 'Cantidad no puede ser negativa'
        
        # Obtener count actual de la talla
        size_field = f'count_{size.lower()}'
        old_count = getattr(item, size_field)
        quantity_change = new_count - old_count
        
        return InventoryService.update_inventory(
            class_name, quantity_change, user_id, reason, size
        )
    
    @staticmethod
    def add_stock(class_name, quantity, user_id, reason='Restock', size=None):
        """
        Agregar stock
        
        Args:
            class_name: Nombre de la clase
            quantity: Cantidad a agregar
            user_id: ID del usuario
            reason: Razón
            size: Talla (S, M, L, XL) - requerido
            
        Returns:
            tuple: (success, error_message, new_count)
        """
        if quantity <= 0:
            return False, 'Cantidad debe ser positiva', None
        
        if not size or size not in ['S', 'M', 'L', 'XL']:
            return False, 'Debe especificar una talla válida: S, M, L o XL', None
        
        return InventoryService.update_inventory(
            class_name, quantity, user_id, reason, size
        )
    
    @staticmethod
    def remove_stock(class_name, quantity, user_id, reason='Ajuste', size=None):
        """
        Quitar stock
        
        Args:
            class_name: Nombre de la clase
            quantity: Cantidad a quitar
            user_id: ID del usuario
            reason: Razón
            size: Talla (S, M, L, XL) - requerido
            
        Returns:
            tuple: (success, error_message, new_count)
        """
        if quantity <= 0:
            return False, 'Cantidad debe ser positiva', None
        
        if not size or size not in ['S', 'M', 'L', 'XL']:
            return False, 'Debe especificar una talla válida: S, M, L o XL', None
        
        return InventoryService.update_inventory(
            class_name, -quantity, user_id, reason, size
        )
    
    @staticmethod
    def update_prices(class_name, unit_price, user_id):
        """
        Actualizar precio unitario
        
        Args:
            class_name: Nombre de la clase
            unit_price: Nuevo precio unitario
            user_id: ID del usuario
            
        Returns:
            tuple: (success, error_message)
        """
        item = Inventory.query.filter_by(class_name=class_name).first()
        
        if not item:
            return False, 'Producto no encontrado'
        
        if unit_price < 0:
            return False, 'Precio no puede ser negativo'
        
        try:
            old_price = item.unit_price
            item.unit_price = unit_price
            item.updated_by = user_id
            db.session.commit()
            
            # Log
            AuditLog.log_action(
                user_id=user_id,
                action='update',
                entity_type='inventory',
                entity_id=item.id,
                details={
                    'class_name': class_name,
                    'old_price': old_price,
                    'new_price': unit_price
                }
            )
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def update_stock_limits(class_name, min_stock=None, max_stock=None, user_id=None):
        """
        Actualizar límites de stock
        
        Args:
            class_name: Nombre de la clase
            min_stock: Stock mínimo
            max_stock: Stock máximo
            user_id: ID del usuario
            
        Returns:
            tuple: (success, error_message)
        """
        item = Inventory.query.filter_by(class_name=class_name).first()
        
        if not item:
            return False, 'Producto no encontrado'
        
        try:
            if min_stock is not None:
                item.min_stock = min_stock
            
            if max_stock is not None:
                item.max_stock = max_stock
            
            if user_id:
                item.updated_by = user_id
            
            db.session.commit()
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def get_inventory_history(class_name=None, limit=50):
        """
        Obtener historial de cambios en inventario
        
        Args:
            class_name: Filtrar por clase (opcional)
            limit: Límite de resultados
            
        Returns:
            Lista de cambios
        """
        query = InventoryHistory.query
        
        if class_name:
            item = Inventory.query.filter_by(class_name=class_name).first()
            if item:
                query = query.filter_by(inventory_id=item.id)
        
        return query.order_by(InventoryHistory.created_at.desc())\
                    .limit(limit)\
                    .all()
    
    @staticmethod
    def get_low_stock_alerts():
        """
        Obtener alertas de stock bajo
        
        Returns:
            Lista de items con stock bajo
        """
        items = Inventory.query.all()
        alerts = []
        
        for item in items:
            if item.count_total == 0:
                alerts.append({
                    'severity': 'critical',
                    'message': f'{item.display_name} está agotado',
                    'item': item.to_dict()
                })
            elif item.count_total <= item.min_stock:
                alerts.append({
                    'severity': 'warning',
                    'message': f'{item.display_name} tiene stock bajo ({item.count_total} unidades)',
                    'item': item.to_dict()
                })
        
        return alerts
    
    @staticmethod
    def initialize_inventory():
        """
        Inicializar inventario con las 4 clases si no existe
        """
        for class_name in CLOTHING_CLASSES:
            existing = Inventory.query.filter_by(class_name=class_name).first()
            
            if not existing:
                item = Inventory(
                    class_name=class_name,
                    display_name=CLASS_DISPLAY_NAMES.get(class_name, class_name),
                    count_s=0,
                    count_m=0,
                    count_l=0,
                    count_xl=0,
                    min_stock=10,
                    max_stock=1000,
                    unit_price=0.0
                )
                db.session.add(item)
        
        db.session.commit()
        print("✅ Inventario inicializado")
