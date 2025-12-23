"""Image Processing
=================
Utilidades para procesamiento de imágenes
"""

import os
import uuid
from PIL import Image
from datetime import datetime
from werkzeug.utils import secure_filename
from typing import Tuple, Optional


def allowed_file(filename: str, allowed_extensions: set = None) -> bool:
    """
    Verificar si la extensión del archivo es permitida
    
    Args:
        filename: Nombre del archivo
        allowed_extensions: Set de extensiones permitidas
        
    Returns:
        bool: True si es permitido
    """
    if allowed_extensions is None:
        allowed_extensions = {'jpg', 'jpeg', 'png', 'gif', 'bmp'}
    
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def generate_unique_filename(original_filename: str) -> str:
    """
    Generar nombre de archivo único
    
    Args:
        original_filename: Nombre original
        
    Returns:
        str: Nombre único con timestamp y UUID
    """
    # Obtener extensión
    ext = ''
    if '.' in original_filename:
        ext = '.' + original_filename.rsplit('.', 1)[1].lower()
    
    # Generar nombre único: timestamp_uuid.ext
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    
    return f"{timestamp}_{unique_id}{ext}"


def save_upload_file(file, upload_folder: str, 
                    allowed_extensions: set = None,
                    max_size_mb: float = 16) -> Tuple[bool, str, Optional[str]]:
    """
    Guardar archivo subido
    
    Args:
        file: Archivo de Flask request.files
        upload_folder: Carpeta de destino
        allowed_extensions: Extensiones permitidas
        max_size_mb: Tamaño máximo en MB
        
    Returns:
        tuple: (success, message, filepath)
    """
    try:
        # Verificar que hay archivo
        if not file or file.filename == '':
            return False, 'No file provided', None
        
        # Verificar extensión
        if not allowed_file(file.filename, allowed_extensions):
            return False, 'Invalid file type', None
        
        # Verificar tamaño
        file.seek(0, 2)
        size_mb = file.tell() / (1024 * 1024)
        file.seek(0)
        
        if size_mb > max_size_mb:
            return False, f'File too large. Max {max_size_mb}MB', None
        
        # Crear carpeta si no existe
        os.makedirs(upload_folder, exist_ok=True)
        
        # Generar nombre único
        filename = generate_unique_filename(file.filename)
        filepath = os.path.join(upload_folder, filename)
        
        # Guardar archivo
        file.save(filepath)
        
        return True, 'File saved successfully', filepath
        
    except Exception as e:
        return False, str(e), None


def validate_image(filepath: str, 
                  min_width: int = 50, 
                  min_height: int = 50,
                  max_width: int = 4096,
                  max_height: int = 4096) -> Tuple[bool, str]:
    """
    Validar que el archivo es una imagen válida
    
    Args:
        filepath: Ruta del archivo
        min_width: Ancho mínimo
        min_height: Alto mínimo
        max_width: Ancho máximo
        max_height: Alto máximo
        
    Returns:
        tuple: (es_valida, mensaje)
    """
    try:
        # Abrir imagen
        img = Image.open(filepath)
        
        # Verificar formato
        if img.format not in ['JPEG', 'PNG', 'GIF', 'BMP']:
            return False, f'Unsupported image format: {img.format}'
        
        # Verificar dimensiones
        width, height = img.size
        
        if width < min_width or height < min_height:
            return False, f'Image too small. Min: {min_width}x{min_height}px'
        
        if width > max_width or height > max_height:
            return False, f'Image too large. Max: {max_width}x{max_height}px'
        
        return True, 'Valid image'
        
    except Exception as e:
        return False, f'Invalid image file: {str(e)}'


def resize_image(filepath: str, 
                output_path: str,
                target_size: tuple = (224, 224),
                maintain_aspect: bool = False) -> Tuple[bool, str]:
    """
    Redimensionar imagen
    
    Args:
        filepath: Ruta de la imagen original
        output_path: Ruta de salida
        target_size: Tamaño objetivo (width, height)
        maintain_aspect: Mantener aspect ratio
        
    Returns:
        tuple: (success, message)
    """
    try:
        # Abrir imagen
        img = Image.open(filepath)
        
        # Convertir a RGB si es necesario
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        if maintain_aspect:
            # Mantener aspect ratio
            img.thumbnail(target_size, Image.Resampling.LANCZOS)
        else:
            # Redimensionar exacto
            img = img.resize(target_size, Image.Resampling.LANCZOS)
        
        # Guardar
        img.save(output_path, quality=95)
        
        return True, 'Image resized successfully'
        
    except Exception as e:
        return False, str(e)


def generate_thumbnail(filepath: str, 
                      output_path: str,
                      size: tuple = (150, 150)) -> Tuple[bool, str]:
    """
    Generar thumbnail de imagen
    
    Args:
        filepath: Ruta de la imagen original
        output_path: Ruta del thumbnail
        size: Tamaño del thumbnail
        
    Returns:
        tuple: (success, message)
    """
    try:
        img = Image.open(filepath)
        
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Generar thumbnail (mantiene aspect ratio)
        img.thumbnail(size, Image.Resampling.LANCZOS)
        img.save(output_path, quality=85)
        
        return True, 'Thumbnail created'
        
    except Exception as e:
        return False, str(e)


def get_image_info(filepath: str) -> dict:
    """
    Obtener información de una imagen
    
    Args:
        filepath: Ruta de la imagen
        
    Returns:
        dict: Información de la imagen
    """
    try:
        img = Image.open(filepath)
        
        return {
            'format': img.format,
            'mode': img.mode,
            'size': img.size,
            'width': img.size[0],
            'height': img.size[1],
            'file_size_bytes': os.path.getsize(filepath)
        }
        
    except Exception as e:
        return {'error': str(e)}


def delete_file(filepath: str) -> bool:
    """
    Eliminar archivo de forma segura
    
    Args:
        filepath: Ruta del archivo
        
    Returns:
        bool: True si se eliminó exitosamente
    """
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False
    except:
        return False


def preprocess_for_prediction(filepath: str, target_size: tuple = (224, 224)):
    """
    Preprocesar imagen para predicción del modelo
    
    Args:
        filepath: Ruta de la imagen
        target_size: Tamaño objetivo
        
    Returns:
        PIL.Image: Imagen preprocesada
    """
    img = Image.open(filepath)
    
    # Convertir a RGB
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Redimensionar
    img = img.resize(target_size, Image.Resampling.LANCZOS)
    
    return img
