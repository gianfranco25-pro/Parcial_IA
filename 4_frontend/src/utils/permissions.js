/**
 * Sistema de permisos
 */

import { ROLES } from './constants';

// Definición de permisos por rol
const PERMISSIONS = {
  [ROLES.ADMIN]: [
    // Dashboard
    'view:admin_dashboard',
    'view:seller_dashboard',
    
    // Análisis
    'create:analysis',
    'view:analysis',
    'view:all_analysis',
    'delete:analysis',
    
    // Inventario
    'view:inventory',
    'edit:inventory',
    'view:inventory_alerts',
    
    // Usuarios
    'view:users',
    'create:users',
    'edit:users',
    'delete:users',
    
    // Ventas
    'create:sales',
    'view:sales',
    'view:all_sales',
    'cancel:sales',
    
    // Configuración
    'view:config',
    'edit:config',
    
    // Reportes
    'view:reports',
    'export:reports',
    
    // Auditoría
    'view:audit_logs',
  ],
  
  [ROLES.SELLER]: [
    // Dashboard
    'view:seller_dashboard',
    
    // Análisis
    'create:analysis',
    'view:analysis',
    
    // Inventario
    'view:inventory',
    
    // Ventas
    'create:sales',
    'view:sales',
    
    // Perfil
    'edit:own_profile',
  ],
};

/**
 * Verificar si un usuario tiene un permiso específico
 */
export const hasPermission = (user, permission) => {
  if (!user || !user.role) return false;
  
  const rolePermissions = PERMISSIONS[user.role] || [];
  return rolePermissions.includes(permission);
};

/**
 * Verificar si un usuario tiene al menos uno de varios permisos
 */
export const hasAnyPermission = (user, permissions) => {
  if (!user || !permissions || permissions.length === 0) return false;
  
  return permissions.some(permission => hasPermission(user, permission));
};

/**
 * Verificar si un usuario tiene todos los permisos especificados
 */
export const hasAllPermissions = (user, permissions) => {
  if (!user || !permissions || permissions.length === 0) return false;
  
  return permissions.every(permission => hasPermission(user, permission));
};

/**
 * Obtener todos los permisos de un rol
 */
export const getRolePermissions = (role) => {
  return PERMISSIONS[role] || [];
};

/**
 * Verificar si es administrador
 */
export const isAdmin = (user) => {
  return user?.role === ROLES.ADMIN;
};

/**
 * Verificar si es vendedor
 */
export const isSeller = (user) => {
  return user?.role === ROLES.SELLER;
};

/**
 * Verificar si puede ver el dashboard de admin
 */
export const canViewAdminDashboard = (user) => {
  return hasPermission(user, 'view:admin_dashboard');
};

/**
 * Verificar si puede gestionar usuarios
 */
export const canManageUsers = (user) => {
  return hasPermission(user, 'create:users');
};

/**
 * Verificar si puede editar inventario
 */
export const canEditInventory = (user) => {
  return hasPermission(user, 'edit:inventory');
};

/**
 * Verificar si puede ver todas las ventas
 */
export const canViewAllSales = (user) => {
  return hasPermission(user, 'view:all_sales');
};

/**
 * Verificar si puede ver configuración
 */
export const canViewConfig = (user) => {
  return hasPermission(user, 'view:config');
};

/**
 * Verificar si puede editar análisis de otros usuarios
 */
export const canEditOtherAnalysis = (user, analysisUserId) => {
  if (!user) return false;
  
  // Admin puede editar cualquier análisis
  if (isAdmin(user)) return true;
  
  // Seller solo puede editar sus propios análisis
  return user.id === analysisUserId;
};

/**
 * Verificar si puede eliminar un recurso
 */
export const canDeleteResource = (user, resourceUserId) => {
  if (!user) return false;
  
  // Admin puede eliminar cualquier recurso
  if (isAdmin(user)) return true;
  
  // Seller solo puede eliminar sus propios recursos
  return user.id === resourceUserId;
};
