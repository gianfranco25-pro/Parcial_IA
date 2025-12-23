#!/usr/bin/env python3
"""
Insert seed analyses data into the database
Used to populate the analyses table for testing the Dashboard
"""

import sys
import os
from datetime import datetime, timedelta

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from database.db import db
from models.analysis import Analysis
from models.user import User

# Create Flask app
app = create_app('development')

def seed_analyses():
    """Insert 10 sample analyses into the database"""
    
    with app.app_context():
        # Check if data already exists
        existing = Analysis.query.count()
        if existing > 0:
            print(f"⚠️  Database already has {existing} analyses. Skipping seed.")
            return
        
        # Get admin user (user_id = 1)
        admin = User.query.filter_by(id=1).first()
        if not admin:
            print("❌ Admin user not found. Please seed users first.")
            return
        
        # Get maria_admin (user_id = 2)
        maria = User.query.filter_by(id=2).first()
        if not maria:
            print("❌ Maria admin user not found.")
            return
        
        # Sample analyses data
        analyses_data = [
            # Admin's analyses (user_id = 1)
            {
                'user_id': 1,
                'image_path': 'uploads/2024/12/polera_001.jpg',
                'image_filename': 'polera_001.jpg',
                'predicted_class': 'polera_unisex',
                'confidence': 0.95,
                'all_predictions': '{"polera_unisex": 0.95, "buzo_mujer_jogger": 0.03, "buzo_varon": 0.01, "buzo_mujer_palazzo": 0.01}',
                'processing_time': 1.23,
                'notes': 'Alta confianza, imagen clara',
                'created_at': datetime.now() - timedelta(days=5)
            },
            {
                'user_id': 1,
                'image_path': 'uploads/2024/12/buzo_jogger_001.jpg',
                'image_filename': 'buzo_jogger_001.jpg',
                'predicted_class': 'buzo_mujer_jogger',
                'confidence': 0.92,
                'all_predictions': '{"buzo_mujer_jogger": 0.92, "buzo_mujer_palazzo": 0.05, "polera_unisex": 0.02, "buzo_varon": 0.01}',
                'processing_time': 1.15,
                'notes': None,
                'created_at': datetime.now() - timedelta(days=4)
            },
            {
                'user_id': 1,
                'image_path': 'uploads/2024/12/buzo_varon_001.jpg',
                'image_filename': 'buzo_varon_001.jpg',
                'predicted_class': 'buzo_varon',
                'confidence': 0.89,
                'all_predictions': '{"buzo_varon": 0.89, "buzo_mujer_jogger": 0.08, "polera_unisex": 0.02, "buzo_mujer_palazzo": 0.01}',
                'processing_time': 1.45,
                'notes': 'Imagen con algo de sombra',
                'created_at': datetime.now() - timedelta(days=3)
            },
            {
                'user_id': 1,
                'image_path': 'uploads/2024/12/buzo_palazzo_001.jpg',
                'image_filename': 'buzo_palazzo_001.jpg',
                'predicted_class': 'buzo_mujer_palazzo',
                'confidence': 0.94,
                'all_predictions': '{"buzo_mujer_palazzo": 0.94, "buzo_mujer_jogger": 0.04, "buzo_varon": 0.01, "polera_unisex": 0.01}',
                'processing_time': 1.33,
                'notes': None,
                'created_at': datetime.now() - timedelta(days=3)
            },
            {
                'user_id': 1,
                'image_path': 'uploads/2024/12/polera_002.jpg',
                'image_filename': 'polera_002.jpg',
                'predicted_class': 'polera_unisex',
                'confidence': 0.97,
                'all_predictions': '{"polera_unisex": 0.97, "buzo_varon": 0.02, "buzo_mujer_jogger": 0.01, "buzo_mujer_palazzo": 0.00}',
                'processing_time': 1.18,
                'notes': 'Excelente calidad de imagen',
                'created_at': datetime.now() - timedelta(days=2)
            },
            # Maria's analyses (user_id = 2)
            {
                'user_id': 2,
                'image_path': 'uploads/2024/12/buzo_jogger_002.jpg',
                'image_filename': 'buzo_jogger_002.jpg',
                'predicted_class': 'buzo_mujer_jogger',
                'confidence': 0.88,
                'all_predictions': '{"buzo_mujer_jogger": 0.88, "buzo_mujer_palazzo": 0.07, "buzo_varon": 0.03, "polera_unisex": 0.02}',
                'processing_time': 1.52,
                'notes': 'Buena predicción',
                'created_at': datetime.now() - timedelta(days=2)
            },
            {
                'user_id': 2,
                'image_path': 'uploads/2024/12/polera_003.jpg',
                'image_filename': 'polera_003.jpg',
                'predicted_class': 'polera_unisex',
                'confidence': 0.91,
                'all_predictions': '{"polera_unisex": 0.91, "buzo_varon": 0.05, "buzo_mujer_jogger": 0.03, "buzo_mujer_palazzo": 0.01}',
                'processing_time': 1.29,
                'notes': None,
                'created_at': datetime.now() - timedelta(days=1)
            },
            {
                'user_id': 1,
                'image_path': 'uploads/2024/12/buzo_varon_002.jpg',
                'image_filename': 'buzo_varon_002.jpg',
                'predicted_class': 'buzo_varon',
                'confidence': 0.93,
                'all_predictions': '{"buzo_varon": 0.93, "polera_unisex": 0.04, "buzo_mujer_jogger": 0.02, "buzo_mujer_palazzo": 0.01}',
                'processing_time': 1.38,
                'notes': 'Análisis rápido',
                'created_at': datetime.now() - timedelta(days=1)
            },
            {
                'user_id': 2,
                'image_path': 'uploads/2024/12/buzo_palazzo_002.jpg',
                'image_filename': 'buzo_palazzo_002.jpg',
                'predicted_class': 'buzo_mujer_palazzo',
                'confidence': 0.90,
                'all_predictions': '{"buzo_mujer_palazzo": 0.90, "buzo_mujer_jogger": 0.06, "buzo_varon": 0.03, "polera_unisex": 0.01}',
                'processing_time': 1.41,
                'notes': None,
                'created_at': datetime.now()
            },
            {
                'user_id': 1,
                'image_path': 'uploads/2024/12/polera_004.jpg',
                'image_filename': 'polera_004.jpg',
                'predicted_class': 'polera_unisex',
                'confidence': 0.96,
                'all_predictions': '{"polera_unisex": 0.96, "buzo_varon": 0.03, "buzo_mujer_jogger": 0.01, "buzo_mujer_palazzo": 0.00}',
                'processing_time': 1.21,
                'notes': 'Última prueba de hoy',
                'created_at': datetime.now()
            }
        ]
        
        # Insert analyses
        try:
            for data in analyses_data:
                analysis = Analysis(**data)
                db.session.add(analysis)
            
            db.session.commit()
            print(f"✅ Successfully inserted {len(analyses_data)} analyses")
            
            # Verify
            count = Analysis.query.count()
            print(f"✅ Database now has {count} total analyses")
            
            # Show summary
            avg_confidence = db.session.query(db.func.avg(Analysis.confidence)).scalar()
            print(f"✅ Average confidence: {avg_confidence:.2%}")
            
        except Exception as e:
            print(f"❌ Error inserting analyses: {e}")
            db.session.rollback()

if __name__ == '__main__':
    seed_analyses()
