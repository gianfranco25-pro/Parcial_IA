import { Navigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import Loading from '../components/common/Loading';

/**
 * Componente para rutas protegidas que requieren autenticación
 * 
 * Este componente:
 * 1. Espera a que authLoading sea false (para saber si hay usuario o no)
 * 2. Si no hay usuario autenticado, redirige a /login
 * 3. Solo renderiza los children si el usuario está completamente autenticado
 */
const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();

  // Mientras está cargando la autenticación, mostrar Loading
  if (loading) {
    console.log('🔐 ProtectedRoute: Autenticación cargando...');
    return <Loading />;
  }

  // Si no hay usuario después de cargar, redirigir a login
  if (!user) {
    console.log('🔐 ProtectedRoute: No hay usuario, redirigiendo a /login');
    return <Navigate to="/login" replace />;
  }

  // Usuario autenticado, renderizar children
  console.log('🔐 ProtectedRoute: Usuario autenticado:', user.username);
  return children;
};

export default ProtectedRoute;
