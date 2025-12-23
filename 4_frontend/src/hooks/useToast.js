import { useContext } from 'react';
import { ToastContext } from '../context/ToastContext';

/**
 * Hook para mostrar notificaciones toast
 */
export const useToast = () => {
  const context = useContext(ToastContext);
  
  if (!context) {
    throw new Error('useToast debe ser usado dentro de un ToastProvider');
  }
  
  return context;
};
