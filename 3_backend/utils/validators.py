"""Validators
===========
Funciones de validación de datos
"""

import re
from typing import Tuple


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validar formato de email
    
    Args:
        email: Email a validar
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    if not email:
        return False, 'Email is required'
    
    # Patrón de email
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(pattern, email):
        return False, 'Invalid email format'
    
    return True, ''


def validate_password(password: str, min_length: int = 8) -> Tuple[bool, str]:
    """
    Validar fortaleza de contraseña
    
    Args:
        password: Contraseña a validar
        min_length: Longitud mínima
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    if not password:
        return False, 'Password is required'
    
    if len(password) < min_length:
        return False, f'Password must be at least {min_length} characters'
    
    # Verificar mayúsculas
    if not re.search(r'[A-Z]', password):
        return False, 'Password must contain at least one uppercase letter'
    
    # Verificar minúsculas
    if not re.search(r'[a-z]', password):
        return False, 'Password must contain at least one lowercase letter'
    
    # Verificar números
    if not re.search(r'\d', password):
        return False, 'Password must contain at least one number'
    
    # Verificar caracteres especiales
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, 'Password must contain at least one special character'
    
    return True, ''


def validate_username(username: str, min_length: int = 3, max_length: int = 50) -> Tuple[bool, str]:
    """
    Validar nombre de usuario
    
    Args:
        username: Nombre de usuario
        min_length: Longitud mínima
        max_length: Longitud máxima
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    if not username:
        return False, 'Username is required'
    
    if len(username) < min_length:
        return False, f'Username must be at least {min_length} characters'
    
    if len(username) > max_length:
        return False, f'Username must be at most {max_length} characters'
    
    # Solo alfanumérico y guiones bajos
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, 'Username can only contain letters, numbers, and underscores'
    
    return True, ''


def validate_phone(phone: str) -> Tuple[bool, str]:
    """
    Validar número de teléfono
    
    Args:
        phone: Teléfono a validar
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    if not phone:
        return False, 'Phone number is required'
    
    # Remover espacios y guiones
    cleaned = re.sub(r'[\s-]', '', phone)
    
    # Permitir + al inicio (código de país)
    if cleaned.startswith('+'):
        cleaned = cleaned[1:]
    
    # Debe ser solo números
    if not cleaned.isdigit():
        return False, 'Phone number must contain only digits'
    
    # Longitud entre 8 y 15 dígitos
    if len(cleaned) < 8 or len(cleaned) > 15:
        return False, 'Phone number must be between 8 and 15 digits'
    
    return True, ''


def validate_image_file(filename: str) -> Tuple[bool, str]:
    """
    Validar extensión de archivo de imagen
    
    Args:
        filename: Nombre del archivo
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    if not filename:
        return False, 'Filename is required'
    
    allowed_extensions = {'jpg', 'jpeg', 'png', 'gif', 'bmp'}
    
    if '.' not in filename:
        return False, 'File has no extension'
    
    ext = filename.rsplit('.', 1)[1].lower()
    
    if ext not in allowed_extensions:
        return False, f'Invalid file type. Allowed: {allowed_extensions}'
    
    return True, ''


def validate_product_class(class_name: str) -> Tuple[bool, str]:
    """
    Validar que la clase de producto es válida
    
    Args:
        class_name: Nombre de la clase
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    from config import CLOTHING_CLASSES
    
    if not class_name:
        return False, 'Product class is required'
    
    if class_name not in CLOTHING_CLASSES:
        return False, f'Invalid product class. Must be one of: {CLOTHING_CLASSES}'
    
    return True, ''


def validate_role(role: str) -> Tuple[bool, str]:
    """
    Validar que el rol es válido
    
    Args:
        role: Rol del usuario
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    valid_roles = ['admin', 'seller']
    
    if not role:
        return False, 'Role is required'
    
    if role not in valid_roles:
        return False, f'Invalid role. Must be one of: {valid_roles}'
    
    return True, ''


def validate_payment_method(method: str) -> Tuple[bool, str]:
    """
    Validar método de pago
    
    Args:
        method: Método de pago
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    valid_methods = ['cash', 'card', 'transfer', 'other']
    
    if not method:
        return False, 'Payment method is required'
    
    if method not in valid_methods:
        return False, f'Invalid payment method. Must be one of: {valid_methods}'
    
    return True, ''


def validate_quantity(quantity: int, min_val: int = 1) -> Tuple[bool, str]:
    """
    Validar cantidad
    
    Args:
        quantity: Cantidad a validar
        min_val: Valor mínimo permitido
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    if quantity is None:
        return False, 'Quantity is required'
    
    try:
        qty = int(quantity)
        
        if qty < min_val:
            return False, f'Quantity must be at least {min_val}'
        
        return True, ''
        
    except (ValueError, TypeError):
        return False, 'Quantity must be a valid integer'


def validate_price(price: float, min_val: float = 0) -> Tuple[bool, str]:
    """
    Validar precio
    
    Args:
        price: Precio a validar
        min_val: Valor mínimo permitido
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    if price is None:
        return False, 'Price is required'
    
    try:
        p = float(price)
        
        if p < min_val:
            return False, f'Price must be at least {min_val}'
        
        return True, ''
        
    except (ValueError, TypeError):
        return False, 'Price must be a valid number'


def validate_discount(discount: float) -> Tuple[bool, str]:
    """
    Validar porcentaje de descuento
    
    Args:
        discount: Porcentaje de descuento (0-100)
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    try:
        d = float(discount)
        
        if d < 0 or d > 100:
            return False, 'Discount must be between 0 and 100'
        
        return True, ''
        
    except (ValueError, TypeError):
        return False, 'Discount must be a valid number'
