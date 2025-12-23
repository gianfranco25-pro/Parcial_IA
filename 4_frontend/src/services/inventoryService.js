import api from './api';

/**
 * Servicio para gestión de inventario
 */
const inventoryService = {
  /**
   * Obtener todo el inventario
   */
  async getAll() {
    const response = await api.get('/inventory');
    return response.data.items || [];
  },

  /**
   * Obtener inventario por tipo
   */
  async getByType(type) {
    const response = await api.get(`/inventory/type/${type}`);
    return response.data;
  },

  /**
   * Obtener inventario por ID
   */
  async getById(id) {
    const response = await api.get(`/inventory/${id}`);
    return response.data;
  },

  /**
   * Actualizar cantidades de inventario
   */
  async update(id, data) {
    const response = await api.put(`/inventory/${id}`, data);
    return response.data;
  },

  /**
   * Agregar stock a un producto por class_name
   */
  async addStock(className, quantity, reason = 'Análisis IA', size = null) {
    const payload = {
      quantity,
      reason
    };
    
    if (size) {
      payload.size = size;
    }
    
    const response = await api.post(`/inventory/${className}/add`, payload);
    return response.data;
  },

  /**
   * Obtener alertas de inventario bajo
   */
  async getAlerts() {
    const response = await api.get('/inventory/alerts');
    return response.data.alerts || [];
  },

  /**
   * Obtener estadísticas de inventario
   */
  async getStatistics() {
    const response = await api.get('/inventory/statistics');
    return response.data;
  },

  /**
   * Obtener historial de movimientos
   */
  async getHistory(id) {
    const response = await api.get(`/inventory/${id}/history`);
    return response.data;
  },

  /**
   * Buscar inventario
   */
  async search(query) {
    const response = await api.get(`/inventory/search?q=${query}`);
    return response.data;
  },
};

export default inventoryService;
