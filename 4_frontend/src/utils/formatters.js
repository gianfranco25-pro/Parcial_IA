/**
 * Funciones de formateo
 */

/**
 * Formatear fecha
 * Convierte fechas UTC del backend a la hora local del usuario
 */
export const formatDate = (date, includeTime = false) => {
  if (!date) return '';
  
  // Si la fecha no termina en 'Z', agregarla para indicar que es UTC
  let dateString = date;
  if (typeof date === 'string' && !date.endsWith('Z') && !date.includes('+')) {
    dateString = date + 'Z';
  }
  
  const d = new Date(dateString);
  const day = String(d.getDate()).padStart(2, '0');
  const month = String(d.getMonth() + 1).padStart(2, '0');
  const year = d.getFullYear();
  
  const formatted = `${day}/${month}/${year}`;
  
  if (includeTime) {
    const hours = String(d.getHours()).padStart(2, '0');
    const minutes = String(d.getMinutes()).padStart(2, '0');
    return `${formatted} ${hours}:${minutes}`;
  }
  
  return formatted;
};

/**
 * Formatear fecha relativa (hace X tiempo)
 * Convierte fechas UTC del backend a la hora local del usuario
 */
export const formatRelativeDate = (date) => {
  if (!date) return '';
  
  // Si la fecha no termina en 'Z', agregarla para indicar que es UTC
  let dateString = date;
  if (typeof date === 'string' && !date.endsWith('Z') && !date.includes('+')) {
    dateString = date + 'Z';
  }
  
  const now = new Date();
  const d = new Date(dateString);
  const diffMs = now - d;
  const diffSec = Math.floor(diffMs / 1000);
  const diffMin = Math.floor(diffSec / 60);
  const diffHour = Math.floor(diffMin / 60);
  const diffDay = Math.floor(diffHour / 24);
  
  if (diffSec < 60) return 'Hace unos segundos';
  if (diffMin < 60) return `Hace ${diffMin} minuto${diffMin !== 1 ? 's' : ''}`;
  if (diffHour < 24) return `Hace ${diffHour} hora${diffHour !== 1 ? 's' : ''}`;
  if (diffDay < 7) return `Hace ${diffDay} día${diffDay !== 1 ? 's' : ''}`;
  
  return formatDate(date);
};

/**
 * Formatear porcentaje
 */
export const formatPercentage = (value, decimals = 0) => {
  if (typeof value !== 'number') return '0%';
  return `${value.toFixed(decimals)}%`;
};

/**
 * Formatear número con separadores de miles
 */
export const formatNumber = (value, decimals = 0) => {
  if (typeof value !== 'number') return '0';
  
  return value.toLocaleString('es-CL', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
};

/**
 * Formatear moneda (pesos chilenos)
 */
export const formatCurrency = (value) => {
  if (typeof value !== 'number') return '$0';
  
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    minimumFractionDigits: 0,
  }).format(value);
};

/**
 * Formatear confianza como porcentaje
 */
export const formatConfidence = (confidence) => {
  if (typeof confidence !== 'number') return '0%';
  return `${(confidence * 100).toFixed(1)}%`;
};

/**
 * Formatear nombre completo
 */
export const formatFullName = (firstName, lastName) => {
  const parts = [];
  if (firstName) parts.push(firstName);
  if (lastName) parts.push(lastName);
  return parts.join(' ') || 'Sin nombre';
};

/**
 * Formatear tipo de producto
 */
export const formatProductType = (type) => {
  const types = {
    buzo_mujer_jogger: 'Buzo Mujer Jogger',
    buzo_mujer_palazzo: 'Buzo Mujer Palazzo',
    buzo_varon: 'Buzo Varón',
    polera_unisex: 'Polera Unisex',
  };
  
  return types[type] || type;
};

/**
 * Formatear rol de usuario
 */
export const formatRole = (role) => {
  const roles = {
    admin: 'Administrador',
    seller: 'Vendedor',
  };
  
  return roles[role] || role;
};

/**
 * Truncar texto
 */
export const truncateText = (text, maxLength = 50) => {
  if (!text) return '';
  if (text.length <= maxLength) return text;
  return `${text.substring(0, maxLength)}...`;
};

/**
 * Formatear tamaño de archivo
 */
export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes';
  
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
};

/**
 * Capitalizar primera letra
 */
export const capitalize = (text) => {
  if (!text) return '';
  return text.charAt(0).toUpperCase() + text.slice(1).toLowerCase();
};

/**
 * Formatear nombre de usuario (username)
 */
export const formatUsername = (username) => {
  if (!username) return '';
  return username.toLowerCase().replace(/\s+/g, '');
};
