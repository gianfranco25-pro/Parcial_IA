import api from './api';

/**
 * Servicio para gestión de ventas
 */
const salesService = {
  /**
   * Crear nueva venta
   */
  async create(saleData) {
    const response = await api.post('/sales', saleData);
    return response.data;
  },

  /**
   * Obtener todas las ventas
   */
  async getAll(filters = {}) {
    const params = new URLSearchParams();
    
    if (filters.startDate) params.append('start_date', filters.startDate);
    if (filters.endDate) params.append('end_date', filters.endDate);
    if (filters.userId) params.append('user_id', filters.userId);
    if (filters.limit) params.append('limit', filters.limit);
    
    const queryString = params.toString();
    const url = queryString ? `/sales?${queryString}` : '/sales';
    
    const response = await api.get(url);
    // El backend devuelve { count, sales }
    return response.data.sales || response.data;
  },

  /**
   * Obtener venta por ID
   */
  async getById(id) {
    const response = await api.get(`/sales/${id}`);
    return response.data;
  },

  /**
   * Obtener estadísticas de ventas
   */
  async getStatistics(days = 7) {
    const response = await api.get(`/sales/statistics?days=${days}`);
    // Mapear total_sales a total para consistencia
    return {
      ...response.data,
      total: response.data.total_sales
    };
  },

  /**
   * Obtener ventas por usuario
   */
  async getByUser(userId) {
    const response = await api.get(`/sales/user/${userId}`);
    return response.data;
  },

  /**
   * Obtener ventas por producto
   */
  async getByProduct(productType) {
    const response = await api.get(`/sales/product/${productType}`);
    return response.data;
  },

  /**
   * Cancelar venta
   */
  async cancel(id) {
    const response = await api.delete(`/sales/${id}`);
    return response.data;
  },
};

export default salesService;
