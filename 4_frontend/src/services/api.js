import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

console.log('🔧 API interceptor siendo registrado');

// Request interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    console.log('📤 REQUEST INTERCEPTOR:', config.method.toUpperCase(), config.url);
    console.log('   localStorage.token:', token ? `${token.substring(0, 20)}...` : 'NULL - VACÍO!');
    console.log('   keys en localStorage:', Object.keys(localStorage));
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
      console.log('   ✅ Authorization header AGREGADO al config');
      console.log('   config.headers.Authorization =', config.headers.Authorization);
    } else {
      console.warn('   ⚠️ NO HAY TOKEN EN LOCALSTORAGE!');
    }
    
    console.log('   Finalizando interceptor, retornando config');
    return config;
  },
  (error) => {
    console.error('❌ Error en request interceptor:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    console.log('✅ Respuesta exitosa:', response.status, response.config.url);
    console.log('   Headers enviados:', response.config.headers);
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      console.error('❌ 401 Unauthorized en:', error.response.config.url);
      console.error('   Headers que se enviaron:', error.response.config.headers);
      console.error('   Response data:', error.response.data);
      // IMPORTANTE: NO limpiar token aquí, para debugging
      // localStorage.removeItem('token');
      // window.location.href = '/login';
    } else if (error.response) {
      console.error('❌ Error en respuesta:', error.response.status, error.response.config.url, error.response.data);
    } else {
      console.error('❌ Error sin respuesta:', error.message);
    }
    return Promise.reject(error);
  }
);

// Función de diagnóstico
export const diagnoseRequest = async (endpoint = '/debug/headers') => {
  console.log('\n🔍 INICIANDO DIAGNÓSTICO DE REQUEST...\n');
  console.log('Paso 1: Verificar localStorage');
  const token = localStorage.getItem('token');
  console.log('  Token en localStorage:', token ? `${token.substring(0, 30)}...` : 'NO EXISTE');
  
  console.log('\nPaso 2: Crear config manual y verificar headers');
  const testConfig = {
    method: 'GET',
    url: endpoint,
    baseURL: api.defaults.baseURL,
    headers: {
      'Content-Type': 'application/json'
    }
  };
  
  if (token) {
    testConfig.headers.Authorization = `Bearer ${token}`;
    console.log('  ✅ Authorization header agregado manualmente al testConfig');
  }
  
  console.log('  testConfig.headers:', testConfig.headers);
  
  console.log('\nPaso 3: Intentar GET request a', endpoint);
  try {
    const response = await api.get(endpoint);
    console.log('  ✅ Response recibido:', response.data);
    return response.data;
  } catch (error) {
    console.error('  ❌ Error:', error.message);
    if (error.response) {
      console.error('  Response status:', error.response.status);
      console.error('  Response data:', error.response.data);
    }
    return null;
  }
};

// Auth endpoints
export const authAPI = {
  login: (username, password) => api.post('/auth/login', { username, password }),
  logout: () => api.post('/auth/logout'),
  profile: () => api.get('/auth/profile'),
  register: (data) => api.post('/auth/register', data),
};

// Analysis endpoints
export const analysisAPI = {
  analyze: (file, manual_type = null) => {
    const formData = new FormData();
    formData.append('image', file);
    if (manual_type) {
      formData.append('manual_type', manual_type);
    }
    return api.post('/analysis/analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  history: (params) => api.get('/analysis/history', { params }),
  statistics: (params) => api.get('/analysis/statistics', { params }),
  getById: (id) => api.get(`/analysis/${id}`),
};

// Inventory endpoints
export const inventoryAPI = {
  getAll: () => api.get('/inventory'),
  getByType: (type) => api.get(`/inventory/${type}`),
  update: (type, size, quantity) => api.put('/inventory/update', { type, size, quantity }),
  alerts: () => api.get('/inventory/alerts'),
  statistics: () => api.get('/inventory/statistics'),
};

// Sales endpoints
export const salesAPI = {
  create: (data) => api.post('/sales', data),
  list: (params) => api.get('/sales', { params }),
  statistics: (params) => api.get('/sales/statistics', { params }),
  getById: (id) => api.get(`/sales/${id}`),
};

// User endpoints (admin only)
export const userAPI = {
  list: () => api.get('/admin/users'),
  create: (data) => api.post('/admin/users', data),
  update: (id, data) => api.put(`/admin/users/${id}`, data),
  delete: (id) => api.delete(`/admin/users/${id}`),
};

// Configuration endpoints (admin only)
export const configAPI = {
  get: () => api.get('/admin/config'),
  update: (data) => api.put('/admin/config', data),
};

export default api;
