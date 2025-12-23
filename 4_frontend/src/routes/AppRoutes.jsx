import { Routes, Route, Navigate } from 'react-router-dom';
import ProtectedRoute from './ProtectedRoute';
import AdminRoute from './AdminRoute';
import SellerRoute from './SellerRoute';
import Layout from '../components/layout/Layout';
import LoginPage from '../pages/LoginPage';
import RegisterPage from '../pages/RegisterPage';

// Shared pages (used by both roles with role-based adaptation)
import Dashboard from '../pages/admin/Dashboard';
import InventoryPage from '../pages/shared/InventoryPage';
import HistoryPage from '../pages/shared/HistoryPage';
import ProfilePage from '../pages/shared/ProfilePage';

// Admin-specific pages
import AnalyzePage from '../pages/admin/AnalyzePage';
import UsersPage from '../pages/admin/UsersPage';

// Seller-specific pages
import SalesPage from '../pages/seller/SalesPage';

/**
 * Configuración de rutas de la aplicación
 */
const AppRoutes = () => {
  return (
    <Routes>
      {/* Rutas públicas */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      {/* Rutas de administrador con Layout */}
      <Route
        path="/admin"
        element={
          <ProtectedRoute>
            <AdminRoute>
              <Layout />
            </AdminRoute>
          </ProtectedRoute>
        }
      >
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="analyze" element={<AnalyzePage />} />
        <Route path="inventory" element={<InventoryPage />} />
        <Route path="history" element={<HistoryPage />} />
        <Route path="users" element={<UsersPage />} />
        <Route path="profile" element={<ProfilePage />} />
      </Route>

      {/* Rutas de vendedor con Layout */}
      <Route
        path="/seller"
        element={
          <ProtectedRoute>
            <SellerRoute>
              <Layout />
            </SellerRoute>
          </ProtectedRoute>
        }
      >
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="inventory" element={<InventoryPage />} />
        <Route path="sales" element={<SalesPage />} />
        <Route path="profile" element={<ProfilePage />} />
      </Route>

      {/* Redirección raíz */}
      <Route path="/" element={<Navigate to="/login" replace />} />
      
      {/* Ruta 404 */}
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
};

export default AppRoutes;
