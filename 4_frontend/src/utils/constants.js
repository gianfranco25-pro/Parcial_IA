/**
 * Constantes de la aplicación
 */

// Tipos de productos
export const PRODUCT_TYPES = {
  BUZO_MUJER_JOGGER: 'buzo_mujer_jogger',
  BUZO_MUJER_PALAZZO: 'buzo_mujer_palazzo',
  BUZO_VARON: 'buzo_varon',
  POLERA_UNISEX: 'polera_unisex',
};

// Labels de productos
export const PRODUCT_LABELS = {
  [PRODUCT_TYPES.BUZO_MUJER_JOGGER]: 'Buzo Mujer Jogger',
  [PRODUCT_TYPES.BUZO_MUJER_PALAZZO]: 'Buzo Mujer Palazzo',
  [PRODUCT_TYPES.BUZO_VARON]: 'Buzo Varón',
  [PRODUCT_TYPES.POLERA_UNISEX]: 'Polera Unisex',
};

// Tallas disponibles
export const SIZES = ['S', 'M', 'L', 'XL'];

// Roles de usuario
export const ROLES = {
  ADMIN: 'admin',
  SELLER: 'seller',
};

// Labels de roles
export const ROLE_LABELS = {
  [ROLES.ADMIN]: 'Administrador',
  [ROLES.SELLER]: 'Vendedor',
};

// Estados de confianza
export const CONFIDENCE_LEVELS = {
  HIGH: { min: 90, label: 'Alta', color: 'green' },
  MEDIUM: { min: 70, label: 'Media', color: 'yellow' },
  LOW: { min: 0, label: 'Baja', color: 'red' },
};

// Umbrales
export const CONFIDENCE_THRESHOLD = 90;
export const LOW_STOCK_THRESHOLD = 20;

// Colores de estado
export const STATUS_COLORS = {
  success: 'green',
  warning: 'yellow',
  error: 'red',
  info: 'blue',
};

// Configuración de paginación
export const PAGINATION = {
  DEFAULT_PAGE_SIZE: 10,
  PAGE_SIZE_OPTIONS: [10, 25, 50, 100],
};

// Formato de fechas
export const DATE_FORMATS = {
  SHORT: 'DD/MM/YYYY',
  LONG: 'DD/MM/YYYY HH:mm',
  TIME: 'HH:mm:ss',
};

// Rutas de navegación
export const ROUTES = {
  // Públicas
  LOGIN: '/login',
  REGISTER: '/register',
  
  // Admin
  ADMIN_DASHBOARD: '/admin/dashboard',
  ADMIN_ANALYZE: '/admin/analyze',
  ADMIN_INVENTORY: '/admin/inventory',
  ADMIN_HISTORY: '/admin/history',
  ADMIN_USERS: '/admin/users',
  ADMIN_PROFILE: '/admin/profile',
  
  // Seller
  SELLER_DASHBOARD: '/seller/dashboard',
  SELLER_INVENTORY: '/seller/inventory',
  SELLER_SALES: '/seller/sales',
  SELLER_PROFILE: '/seller/profile',
};

// Mensajes de error comunes
export const ERROR_MESSAGES = {
  GENERIC: 'Ha ocurrido un error. Por favor, intente nuevamente.',
  NETWORK: 'Error de conexión. Verifique su conexión a internet.',
  UNAUTHORIZED: 'No tiene permisos para realizar esta acción.',
  NOT_FOUND: 'El recurso solicitado no fue encontrado.',
  VALIDATION: 'Por favor, verifique los datos ingresados.',
};

// Mensajes de éxito
export const SUCCESS_MESSAGES = {
  SAVE: 'Guardado exitosamente',
  UPDATE: 'Actualizado exitosamente',
  DELETE: 'Eliminado exitosamente',
  CREATE: 'Creado exitosamente',
};

// Configuración de archivos
export const FILE_CONFIG = {
  MAX_SIZE: 5 * 1024 * 1024, // 5MB
  ALLOWED_TYPES: ['image/jpeg', 'image/jpg', 'image/png'],
  ALLOWED_EXTENSIONS: ['.jpg', '.jpeg', '.png'],
};
