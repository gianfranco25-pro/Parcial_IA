import api from './api';

const debugService = {
  async checkHeaders() {
    console.log('\n🔍 INICIANDO DEBUG DE HEADERS...\n');
    
    try {
      const response = await api.get('/debug/headers');
      console.log('\n✅ RESPUESTA DEL SERVIDOR:\n', response.data);
      return response.data;
    } catch (error) {
      console.error('\n❌ ERROR EN LLAMADA A DEBUG:\n', error.response?.data || error.message);
      return null;
    }
  }
};

export default debugService;
