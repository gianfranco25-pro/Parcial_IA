import { createContext, useContext, useState, useEffect } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [token, setToken] = useState(localStorage.getItem('token'));

  const fetchProfile = async () => {
    try {
      console.log('📋 Intentando cargar perfil del usuario...');
      const response = await api.get('/auth/profile');
      console.log('✅ Perfil cargado:', response.data.username);
      setUser(response.data);
      setLoading(false);
    } catch (error) {
      console.error('❌ Error fetching profile:', error.response?.status, error.message);
      // El token almacenado es inválido o expirado, limpiar
      console.warn('⚠️ Token inválido, limpiando localStorage');
      localStorage.removeItem('token');
      setToken(null);
      setUser(null);
      setLoading(false);
    }
  };

  useEffect(() => {
    console.log('🔐 AuthContext useEffect: Verificando token en localStorage');
    const storedToken = localStorage.getItem('token');
    console.log('   Token encontrado:', storedToken ? 'SÍ' : 'NO');
    
    if (storedToken) {
      console.log('   Token existe, cargando perfil...');
      setToken(storedToken);
      fetchProfile();
    } else {
      console.log('   No hay token, liberando loading');
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const login = async (username, password) => {
    try {
      console.log('🔑 Iniciando login con username:', username);
      const response = await api.post('/auth/login', { username, password });
      const { token: newToken, user: userData } = response.data;
      
      console.log('✅ Login exitoso, token recibido');
      console.log('   Token:', newToken.substring(0, 30) + '...');
      
      // Guardar token en localStorage
      localStorage.setItem('token', newToken);
      console.log('✅ Token guardado en localStorage');
      console.log('   Verificando: localStorage.getItem("token") =', localStorage.getItem('token') ? localStorage.getItem('token').substring(0, 30) + '...' : 'NULL');
      
      // Actualizar estado - NO llamar fetchProfile, el login ya devuelve los datos
      setToken(newToken);
      setUser(userData);
      setLoading(false);
      console.log('✅ Estado actualizado: user =', userData.username, ', loading = false');
      
      return userData;
    } catch (error) {
      console.error('❌ Error en login:', error.response?.data);
      setLoading(false);
      throw error;
    }
  };

  const logout = () => {
    console.log('🚪 Ejecutando logout');
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    setLoading(false);
  };

  const value = {
    user,
    token,
    loading,
    login,
    logout,
    isAuthenticated: !!user,
    isAdmin: user?.role === 'admin',
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export { AuthContext };
