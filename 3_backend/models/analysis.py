"""
Analysis Model
==============
Modelo para almacenar resultados de análisis IA
"""

from datetime import datetime
from database.db import db


class Analysis(db.Model):
    """Resultados del análisis IA de prendas"""
    
    __tablename__ = 'analyses'
    
    # Campos
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Información de la imagen
    image_path = db.Column(db.String(255), nullable=False)
    image_filename = db.Column(db.String(255), nullable=False)
    
    # Resultados de la predicción
    predicted_class = db.Column(
        db.Enum('polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo', 
                name='clothing_classes'),
        nullable=False,
        index=True
    )
    # Nueva columna: clase final confirmada (puede ser null)
    final_class = db.Column(
        db.Enum('polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo', name='clothing_classes'),
        nullable=True
    )
    confidence = db.Column(db.Float, nullable=False)
    all_predictions = db.Column(db.JSON)  # Todas las probabilidades
    
    # Metadata
    processing_time = db.Column(db.Float)  # Tiempo de procesamiento en segundos
    notes = db.Column(db.Text)
    
    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def __repr__(self):
        return f'<Analysis {self.id}: {self.predicted_class} ({self.confidence:.2%})>'
    
    def to_dict(self):
        """Convertir análisis a diccionario"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else None,
            'image_path': self.image_path,
            'image_filename': self.image_filename,
            'predicted_class': self.predicted_class,
            'final_class': self.final_class,
            'confidence': round(self.confidence, 4),
            'all_predictions': self.all_predictions,
            'processing_time': round(self.processing_time, 3) if self.processing_time else None,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }
    
    def get_display_name(self):
        """Obtener nombre de visualización de la clase"""
        display_names = {
            'polera_unisex': 'Polera Unisex',
            'buzo_mujer_jogger': 'Buzo Mujer Jogger',
            'buzo_varon': 'Buzo Varón',
            'buzo_mujer_palazzo': 'Buzo Mujer Palazzo'
        }
        return display_names.get(self.predicted_class, self.predicted_class)
    
    def is_high_confidence(self, threshold=0.9):
        """
        Verificar si la predicción tiene alta confianza
        
        Args:
            threshold: Umbral de confianza
            
        Returns:
            bool
        """
        return self.confidence >= threshold
    
    @staticmethod
    def get_by_user(user_id, limit=None):
        """
        Obtener análisis de un usuario
        
        Args:
            user_id: ID del usuario
            limit: Límite de resultados
            
        Returns:
            Lista de análisis
        """
        query = Analysis.query.filter_by(user_id=user_id).order_by(Analysis.created_at.desc())
        if limit:
            query = query.limit(limit)
        return query.all()
    
    @staticmethod
    def get_by_class(predicted_class, limit=None):
        """
        Obtener análisis por clase predicha
        
        Args:
            predicted_class: Clase a filtrar
            limit: Límite de resultados
            
        Returns:
            Lista de análisis
        """
        query = Analysis.query.filter_by(predicted_class=predicted_class).order_by(Analysis.created_at.desc())
        if limit:
            query = query.limit(limit)
        return query.all()
    
    @staticmethod
    def get_recent(limit=10):
        """
        Obtener análisis recientes
        
        Args:
            limit: Número de análisis
            
        Returns:
            Lista de análisis
        """
        return Analysis.query.order_by(Analysis.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_statistics():
        """Obtener estadísticas de análisis"""
        from sqlalchemy import func
        
        stats = db.session.query(
            Analysis.predicted_class,
            func.count(Analysis.id).label('count'),
            func.avg(Analysis.confidence).label('avg_confidence'),
            func.min(Analysis.confidence).label('min_confidence'),
            func.max(Analysis.confidence).label('max_confidence')
        ).group_by(Analysis.predicted_class).all()
        
        return [
            {
                'predicted_class': s.predicted_class,
                'count': s.count,
                'avg_confidence': round(s.avg_confidence, 4),
                'min_confidence': round(s.min_confidence, 4),
                'max_confidence': round(s.max_confidence, 4)
            }
            for s in stats
        ]
