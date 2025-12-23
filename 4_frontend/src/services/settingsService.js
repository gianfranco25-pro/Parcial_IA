import api from './api';

/**
 * Servicio para gestión de configuración del sistema
 */
const settingsService = {
  /**
   * Obtener configuración actual
   */
  async getSettings() {
    const response = await api.get('/settings');
    return response.data;
  },

  /**
   * Actualizar configuración
   */
  async updateSettings(settings) {
    const response = await api.put('/settings', settings);
    return response.data;
  },

  /**
   * Restablecer configuración a valores por defecto
   */
  async resetSettings() {
    const response = await api.post('/settings/reset');
    return response.data;
  },
};

export default settingsService;
