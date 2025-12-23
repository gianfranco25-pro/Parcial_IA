/**
 * Funciones de validación
 */

/**
 * Validar email
 */
export const validateEmail = (email) => {
  if (!email) return 'El email es requerido';
  
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    return 'Email inválido';
  }
  
  return null;
};

/**
 * Validar contraseña
 */
export const validatePassword = (password) => {
  if (!password) return 'La contraseña es requerida';
  
  if (password.length < 6) {
    return 'La contraseña debe tener al menos 6 caracteres';
  }
  
  return null;
};

/**
 * Validar confirmación de contraseña
 */
export const validatePasswordConfirmation = (password, confirmation) => {
  if (!confirmation) return 'Debe confirmar la contraseña';
  
  if (password !== confirmation) {
    return 'Las contraseñas no coinciden';
  }
  
  return null;
};

/**
 * Validar username
 */
export const validateUsername = (username) => {
  if (!username) return 'El nombre de usuario es requerido';
  
  if (username.length < 3) {
    return 'El nombre de usuario debe tener al menos 3 caracteres';
  }
  
  if (username.length > 50) {
    return 'El nombre de usuario no puede tener más de 50 caracteres';
  }
  
  const usernameRegex = /^[a-zA-Z0-9_]+$/;
  if (!usernameRegex.test(username)) {
    return 'El nombre de usuario solo puede contener letras, números y guiones bajos';
  }
  
  return null;
};

/**
 * Validar nombre
 */
export const validateName = (name, fieldName = 'nombre') => {
  if (!name) return `El ${fieldName} es requerido`;
  
  if (name.length < 2) {
    return `El ${fieldName} debe tener al menos 2 caracteres`;
  }
  
  if (name.length > 50) {
    return `El ${fieldName} no puede tener más de 50 caracteres`;
  }
  
  return null;
};

/**
 * Validar número requerido
 */
export const validateRequired = (value, fieldName = 'campo') => {
  if (value === null || value === undefined || value === '') {
    return `El ${fieldName} es requerido`;
  }
  
  return null;
};

/**
 * Validar número positivo
 */
export const validatePositiveNumber = (value, fieldName = 'valor') => {
  if (value === null || value === undefined || value === '') {
    return `El ${fieldName} es requerido`;
  }
  
  const num = Number(value);
  
  if (isNaN(num)) {
    return `El ${fieldName} debe ser un número`;
  }
  
  if (num < 0) {
    return `El ${fieldName} debe ser positivo`;
  }
  
  return null;
};

/**
 * Validar rango de número
 */
export const validateNumberRange = (value, min, max, fieldName = 'valor') => {
  if (value === null || value === undefined || value === '') {
    return `El ${fieldName} es requerido`;
  }
  
  const num = Number(value);
  
  if (isNaN(num)) {
    return `El ${fieldName} debe ser un número`;
  }
  
  if (num < min || num > max) {
    return `El ${fieldName} debe estar entre ${min} y ${max}`;
  }
  
  return null;
};

/**
 * Validar archivo de imagen
 */
export const validateImageFile = (file) => {
  if (!file) return 'Debe seleccionar un archivo';
  
  // Validar tipo
  const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png'];
  if (!allowedTypes.includes(file.type)) {
    return 'Solo se permiten archivos JPG, JPEG o PNG';
  }
  
  // Validar tamaño (máximo 5MB)
  const maxSize = 5 * 1024 * 1024; // 5MB
  if (file.size > maxSize) {
    return 'El archivo no puede superar los 5MB';
  }
  
  return null;
};

/**
 * Validar selección
 */
export const validateSelect = (value, fieldName = 'opción') => {
  if (!value || value === '') {
    return `Debe seleccionar una ${fieldName}`;
  }
  
  return null;
};

/**
 * Validar fecha
 */
export const validateDate = (date, fieldName = 'fecha') => {
  if (!date) return `La ${fieldName} es requerida`;
  
  const d = new Date(date);
  if (isNaN(d.getTime())) {
    return `La ${fieldName} no es válida`;
  }
  
  return null;
};

/**
 * Validar rango de fechas
 */
export const validateDateRange = (startDate, endDate) => {
  if (!startDate) return 'La fecha de inicio es requerida';
  if (!endDate) return 'La fecha de fin es requerida';
  
  const start = new Date(startDate);
  const end = new Date(endDate);
  
  if (isNaN(start.getTime())) return 'La fecha de inicio no es válida';
  if (isNaN(end.getTime())) return 'La fecha de fin no es válida';
  
  if (start > end) {
    return 'La fecha de inicio no puede ser posterior a la fecha de fin';
  }
  
  return null;
};

/**
 * Validar formulario completo
 */
export const validateForm = (fields) => {
  const errors = {};
  let isValid = true;
  
  Object.keys(fields).forEach(key => {
    const field = fields[key];
    const error = field.validator ? field.validator(field.value) : null;
    
    if (error) {
      errors[key] = error;
      isValid = false;
    }
  });
  
  return { isValid, errors };
};

/**
 * Validar cantidad de stock
 */
export const validateStock = (value) => {
  const error = validatePositiveNumber(value, 'cantidad');
  if (error) return error;
  
  const num = Number(value);
  if (num > 10000) {
    return 'La cantidad no puede superar 10,000';
  }
  
  return null;
};

/**
 * Validar precio
 */
export const validatePrice = (value) => {
  const error = validatePositiveNumber(value, 'precio');
  if (error) return error;
  
  const num = Number(value);
  if (num > 10000000) {
    return 'El precio es demasiado alto';
  }
  
  return null;
};
