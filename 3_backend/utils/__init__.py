"""Utils Package
==============
Utilidades y funciones helper
"""

from .decorators import (
    validate_json,
    validate_file_upload,
    permission_required,
    validate_query_params,
    handle_exceptions
)

from .validators import (
    validate_email,
    validate_password,
    validate_username,
    validate_phone,
    validate_image_file,
    validate_product_class,
    validate_role,
    validate_payment_method,
    validate_quantity,
    validate_price,
    validate_discount
)

from .image_processing import (
    allowed_file,
    generate_unique_filename,
    save_upload_file,
    validate_image,
    resize_image,
    generate_thumbnail,
    get_image_info,
    delete_file,
    preprocess_for_prediction
)

from .model_loader import (
    ModelLoader,
    model_loader,
    get_model,
    preload_model
)

__all__ = [
    # Decorators
    'validate_json',
    'validate_file_upload',
    'permission_required',
    'validate_query_params',
    'handle_exceptions',
    # Validators
    'validate_email',
    'validate_password',
    'validate_username',
    'validate_phone',
    'validate_image_file',
    'validate_product_class',
    'validate_role',
    'validate_payment_method',
    'validate_quantity',
    'validate_price',
    'validate_discount',
    # Image processing
    'allowed_file',
    'generate_unique_filename',
    'save_upload_file',
    'validate_image',
    'resize_image',
    'generate_thumbnail',
    'get_image_info',
    'delete_file',
    'preprocess_for_prediction',
    # Model loader
    'ModelLoader',
    'model_loader',
    'get_model',
    'preload_model'
]
