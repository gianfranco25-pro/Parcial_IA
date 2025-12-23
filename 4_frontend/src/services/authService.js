import api from './api';

/**
 * Servicio de autenticación
 */
const authService = {
  /**
   * Iniciar sesión
   */
  async login(credentials) {
    const response = await api.post('/auth/login', credentials);
    
    if (response.data.token) {
      localStorage.setItem('token', response.data.token);
    }
    
    return response.data;
  },

  /**
   * Registrar nuevo usuario
   */
  async register(userData) {
    const response = await api.post('/auth/register', userData);
    return response.data;
  },

  /**
   * Cerrar sesión
   */
  async logout() {
    try {
      await api.post('/auth/logout');
    } finally {
      localStorage.removeItem('token');
    }
  },

  /**
   * Obtener perfil del usuario actual
   */
  async getProfile() {
    const response = await api.get('/auth/profile');
    return response.data;
  },

  /**
   * Actualizar perfil del usuario
   */
  async updateProfile(userData) {
    const response = await api.put('/auth/profile', userData);
    return response.data;
  },

  /**
   * Cambiar contraseña
   */
  async changePassword(passwordData) {
    const response = await api.put('/auth/password', passwordData);
    return response.data;
  },

  /**
   * Verificar si hay token
   */
  hasToken() {
    return !!localStorage.getItem('token');
  },

  /**
   * Obtener token
   */
  getToken() {
    return localStorage.getItem('token');
  },
};

export default authService;
