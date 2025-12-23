"""Prediction Service
===================
Servicio para predicciones con el modelo de IA
"""

import os
import numpy as np
from datetime import datetime
from PIL import Image
import tensorflow as tf
from werkzeug.utils import secure_filename

from database.db import db
from models.analysis import Analysis
from models.inventory import Inventory
from config import Config
from models.user import AuditLog
from config import CLOTHING_CLASSES, CLASS_DISPLAY_NAMES
from utils.model_loader import model_loader


class PredictionService:
    """Servicio de predicción de prendas"""
    
    @classmethod
    def get_model(cls):
        """Obtener instancia del modelo desde el singleton"""
        return model_loader.get_model()
    
    @staticmethod
    def preprocess_image(image_path, target_size=(224, 224)):
        """
        Preprocesar imagen para el modelo
        
        Args:
            image_path: Ruta de la imagen
            target_size: Tamaño objetivo (224, 224)
            
        Returns:
            numpy array: Imagen preprocesada
        """
        # Cargar imagen
        img = Image.open(image_path)
        
        # Convertir a RGB si es necesario
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize
        img = img.resize(target_size)
        
        # Convertir a array
        img_array = np.array(img)
        
        # Normalizar (0-1)
        img_array = img_array / 255.0
        
        # Expandir dimensión del batch
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    @staticmethod
    def predict_image(image_path, user_id, save_to_db=True):
        """
        Predecir clase de una imagen
        
        Args:
            image_path: Ruta de la imagen
            user_id: ID del usuario que hace la predicción
            save_to_db: Guardar resultado en BD
            
        Returns:
            dict: Resultado de la predicción
        """
        model = PredictionService.get_model()
        
        if model is None:
            return {
                'success': False,
                'error': 'Modelo no cargado'
            }
        
        try:
            start_time = datetime.now()
            
            # Preprocesar imagen
            img_array = PredictionService.preprocess_image(image_path)
            
            # Predicción
            predictions = model.predict(img_array, verbose=0)[0]
            
            # Obtener clase predicha
            predicted_idx = np.argmax(predictions)
            predicted_class = CLOTHING_CLASSES[predicted_idx]
            confidence = float(predictions[predicted_idx])
            
            # Todas las predicciones
            all_predictions = {
                class_name: float(predictions[i])
                for i, class_name in enumerate(CLOTHING_CLASSES)
            }
            
            # Tiempo de procesamiento
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Guardar en BD
            analysis = None
            if save_to_db:
                analysis = Analysis(
                    user_id=user_id,
                    image_path=os.path.basename(image_path),  # Solo guardar el nombre del archivo
                    image_filename=os.path.basename(image_path),
                    predicted_class=predicted_class,
                    confidence=confidence,
                    all_predictions=all_predictions,
                    processing_time=processing_time
                )
                
                db.session.add(analysis)
                db.session.commit()
                
                # Log de auditoría
                AuditLog.log_action(
                    user_id=user_id,
                    action='analyze',
                    entity_type='analysis',
                    entity_id=analysis.id,
                    details={
                        'predicted_class': predicted_class,
                        'confidence': confidence
                    }
                )
            
            return {
                'success': True,
                'predicted_class': predicted_class,
                'display_name': CLASS_DISPLAY_NAMES.get(predicted_class, predicted_class),
                'confidence': confidence,
                'all_predictions': all_predictions,
                'processing_time': processing_time,
                'analysis_id': analysis.id if analysis else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def analyze_and_update_inventory(image_path, user_id, quantity=1):
        """
        Analizar imagen y actualizar inventario automáticamente
        
        Args:
            image_path: Ruta de la imagen
            user_id: ID del usuario
            quantity: Cantidad a agregar al inventario
            
        Returns:
            dict: Resultado
        """
        # Predecir
        result = PredictionService.predict_image(image_path, user_id, save_to_db=True)
        
        if not result['success']:
            return result
        
        # Actualizar inventario
        predicted_class = result['predicted_class']
        
        inventory_item = Inventory.query.filter_by(class_name=predicted_class).first()
        
        if inventory_item:
            inventory_item.count += quantity
            inventory_item.updated_by = user_id
            db.session.commit()
            
            result['inventory_updated'] = True
            result['new_count'] = inventory_item.count
        else:
            result['inventory_updated'] = False
        
        return result
    
    @staticmethod
    def get_analysis_by_id(analysis_id):
        """
        Obtener análisis por ID
        
        Args:
            analysis_id: ID del análisis
            
        Returns:
            Analysis o None
        """
        return Analysis.query.get(analysis_id)
    
    @staticmethod
    def get_user_analyses(user_id, limit=50):
        """
        Obtener análisis de un usuario
        
        Args:
            user_id: ID del usuario
            limit: Límite de resultados
            
        Returns:
            Lista de análisis
        """
        return Analysis.query.filter_by(user_id=user_id)\
                             .order_by(Analysis.created_at.desc())\
                             .limit(limit)\
                             .all()
    
    @staticmethod
    def get_all_analyses(limit=100):
        """
        Obtener todos los análisis
        
        Args:
            limit: Límite de resultados
            
        Returns:
            Lista de análisis
        """
        return Analysis.query.order_by(Analysis.created_at.desc())\
                             .limit(limit)\
                             .all()
    
    @staticmethod
    def delete_analysis(analysis_id, user_id):
        """
        Eliminar análisis
        
        Args:
            analysis_id: ID del análisis
            user_id: ID del usuario que elimina
            
        Returns:
            tuple: (success, error_message)
        """
        analysis = Analysis.query.get(analysis_id)
        
        if not analysis:
            return False, 'Análisis no encontrado'
        
        try:
            # Eliminar archivo de imagen si existe
            image_full_path = os.path.join(Config.UPLOAD_FOLDER, analysis.image_path)
            if os.path.exists(image_full_path):
                os.remove(image_full_path)
            
            db.session.delete(analysis)
            db.session.commit()
            
            # Log
            AuditLog.log_action(
                user_id=user_id,
                action='delete',
                entity_type='analysis',
                entity_id=analysis_id
            )
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
