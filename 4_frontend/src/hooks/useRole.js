import { useAuth } from './useAuth';

/**
 * Hook para verificar roles y permisos
 */
export const useRole = () => {
  const { user } = useAuth();

  const isAdmin = () => {
    return user?.role === 'admin';
  };

  const isSeller = () => {
    return user?.role === 'seller';
  };

  const hasRole = (role) => {
    return user?.role === role;
  };

  const hasAnyRole = (roles) => {
    return roles.includes(user?.role);
  };

  return {
    isAdmin: isAdmin(),
    isSeller: isSeller(),
    hasRole,
    hasAnyRole,
    currentRole: user?.role,
  };
};
