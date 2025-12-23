import { useState, useCallback } from 'react';
import { useToast } from './useToast';

/**
 * Hook personalizado para llamadas a API
 * Maneja loading, error y éxito automáticamente
 */
export const useApi = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const { showError } = useToast();

  const execute = useCallback(async (apiFunction, options = {}) => {
    const {
      onSuccess,
      onError,
      showSuccessToast = false,
      showErrorToast = true,
      successMessage = 'Operación exitosa',
    } = options;

    try {
      setLoading(true);
      setError(null);
      
      const response = await apiFunction();
      
      if (showSuccessToast && successMessage) {
        // showSuccess(successMessage);
      }
      
      if (onSuccess) {
        onSuccess(response);
      }
      
      return response;
    } catch (err) {
      const errorMessage = err.response?.data?.message || err.message || 'Error al procesar la solicitud';
      setError(errorMessage);
      
      if (showErrorToast) {
        showError(errorMessage);
      }
      
      if (onError) {
        onError(err);
      }
      
      throw err;
    } finally {
      setLoading(false);
    }
  }, [showError]);

  const reset = useCallback(() => {
    setLoading(false);
    setError(null);
  }, []);

  return {
    loading,
    error,
    execute,
    reset,
  };
};
