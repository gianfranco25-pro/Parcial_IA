import api from './api';
import axios from 'axios';

/**
 * Servicio para gestión de análisis
 */
const analysisService = {
  /**
   * Analizar imagen - USA LA NUEVA RUTA /analyze-image (sin prefijo /api)
   */
  async analyzeImage(formData) {
    // Usar axios directamente con URL completa del backend
    const token = localStorage.getItem('token');
    const backendURL = 'http://localhost:5000/analyze-image';
    
    const response = await axios.post(backendURL, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
        'Authorization': token ? `Bearer ${token}` : '',
      },
    });
    
    // El backend devuelve { message, analysis: {...} }
    const analysis = response.data.analysis || response.data;
    
    // Verificar si el análisis fue exitoso
    if (!analysis.success) {
      throw new Error(analysis.error || 'Error en el análisis');
    }
    
    // Devolver los datos del análisis
    return analysis;
  },

  /**
   * Obtener historial de análisis
   */
  async getHistory(filters = {}) {
    const params = new URLSearchParams();
    
    if (filters.type) params.append('type', filters.type);
    if (filters.startDate) params.append('start_date', filters.startDate);
    if (filters.endDate) params.append('end_date', filters.endDate);
    if (filters.limit) params.append('limit', filters.limit);
    
    const response = await api.get(`/analysis/history?${params.toString()}`);
    // El backend devuelve el array directamente, no dentro de un objeto
    return Array.isArray(response.data) ? response.data : (response.data.analyses || []);
  },

  /**
   * Obtener análisis por ID
   */
  async getById(id) {
    const response = await api.get(`/analysis/${id}`);
    return response.data;
  },

  /**
   * Obtener estadísticas de análisis
   */
  async getStatistics(days = 7) {
    const response = await api.get(`/analysis/statistics?days=${days}`);
    // Mapear total_analyses a total para consistencia
    return {
      ...response.data,
      total: response.data.total_analyses
    };
  },

  /**
   * Eliminar análisis
   */
  async delete(id) {
    const response = await api.delete(`/analysis/${id}`);
    return response.data;
  },

  /**
   * Confirmar/corregir tipo final de análisis
   */
  async confirmAnalysis(id, finalClass) {
    const response = await api.patch(`/analysis/${id}/confirm`, { final_class: finalClass });
    return response.data;
  },
};

export default analysisService;
