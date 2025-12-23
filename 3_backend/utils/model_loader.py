"""Model Loader
=============
Carga del modelo TensorFlow como singleton
"""

import os
import tensorflow as tf
from config import MODEL_PATH


class ModelLoader:
    """
    Singleton para cargar el modelo de TensorFlow una sola vez
    """
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
        return cls._instance
    
    def load_model(self, model_path: str = None):
        """
        Cargar modelo TensorFlow
        
        Args:
            model_path: Ruta del modelo (usa MODEL_PATH de config por defecto)
            
        Returns:
            Modelo cargado
        """
        if self._model is not None:
            print("♻️  Usando modelo ya cargado")
            return self._model
        
        if model_path is None:
            model_path = MODEL_PATH
        
        print(f"🔄 Cargando modelo desde: {model_path}")
        
        try:
            # Verificar que existe
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Modelo no encontrado: {model_path}")
            
            # Cargar modelo
            self._model = tf.keras.models.load_model(model_path)
            
            print("✅ Modelo cargado exitosamente")
            print(f"   Input shape: {self._model.input_shape}")
            print(f"   Output shape: {self._model.output_shape}")
            
            return self._model
            
        except Exception as e:
            print(f"❌ Error cargando modelo: {str(e)}")
            raise
    
    def get_model(self):
        """
        Obtener modelo (lo carga si no está cargado)
        
        Returns:
            Modelo TensorFlow
        """
        if self._model is None:
            return self.load_model()
        return self._model
    
    def reload_model(self, model_path: str = None):
        """
        Recargar modelo (forzar recarga)
        
        Args:
            model_path: Ruta del modelo
            
        Returns:
            Modelo recargado
        """
        self._model = None
        return self.load_model(model_path)
    
    def is_loaded(self) -> bool:
        """
        Verificar si el modelo está cargado
        
        Returns:
            bool: True si está cargado
        """
        return self._model is not None
    
    def get_model_info(self) -> dict:
        """
        Obtener información del modelo
        
        Returns:
            dict: Información del modelo
        """
        if self._model is None:
            return {'loaded': False}
        
        return {
            'loaded': True,
            'input_shape': str(self._model.input_shape),
            'output_shape': str(self._model.output_shape),
            'total_params': self._model.count_params(),
            'layers': len(self._model.layers)
        }


# Instancia global
model_loader = ModelLoader()


def get_model():
    """
    Función helper para obtener el modelo
    
    Returns:
        Modelo TensorFlow
    """
    return model_loader.get_model()


def preload_model():
    """
    Precargar modelo al iniciar la aplicación
    """
    try:
        model_loader.load_model()
        print("✅ Modelo precargado exitosamente")
    except Exception as e:
        print(f"⚠️  No se pudo precargar el modelo: {str(e)}")
        print("   El modelo se cargará al hacer la primera predicción")
