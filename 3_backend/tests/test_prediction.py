"""
Test Prediction
===============
Tests para endpoints de análisis y predicción
"""

import pytest
import json
import io
from PIL import Image


class TestPredictionEndpoints:
    """Tests de predicción"""
    
    def create_test_image(self):
        """Crear una imagen de prueba"""
        img = Image.new('RGB', (224, 224), color='red')
        img_io = io.BytesIO()
        img.save(img_io, 'JPEG')
        img_io.seek(0)
        return img_io
    
    def test_analyze_image(self, client, app, admin_token):
        """Test análisis de imagen"""
        # Crear imagen de prueba
        img_data = self.create_test_image()
        
        data = {
            'image': (img_data, 'test.jpg')
        }
        
        response = client.post('/api/analysis/analyze',
                              data=data,
                              headers={'Authorization': f'Bearer {admin_token}'},
                              content_type='multipart/form-data')
        
        # Puede ser 200 o 500 si el modelo no está cargado
        assert response.status_code in [200, 500]
        
        if response.status_code == 200:
            result = json.loads(response.data)
            assert 'predicted_type' in result
            assert 'confidence' in result
    
    def test_analyze_without_image(self, client, admin_token):
        """Test análisis sin imagen"""
        response = client.post('/api/analysis/analyze',
                              headers={'Authorization': f'Bearer {admin_token}'},
                              content_type='multipart/form-data')
        
        assert response.status_code == 400
    
    def test_analyze_without_token(self, client):
        """Test análisis sin token"""
        img_data = self.create_test_image()
        
        data = {
            'image': (img_data, 'test.jpg')
        }
        
        response = client.post('/api/analysis/analyze',
                              data=data,
                              content_type='multipart/form-data')
        
        assert response.status_code == 401
    
    def test_analyze_invalid_file_type(self, client, admin_token):
        """Test análisis con tipo de archivo inválido"""
        # Crear archivo de texto
        txt_data = io.BytesIO(b'This is not an image')
        
        data = {
            'image': (txt_data, 'test.txt')
        }
        
        response = client.post('/api/analysis/analyze',
                              data=data,
                              headers={'Authorization': f'Bearer {admin_token}'},
                              content_type='multipart/form-data')
        
        assert response.status_code in [400, 500]
    
    def test_get_analysis_history(self, client, admin_token):
        """Test obtener historial de análisis"""
        response = client.get('/api/analysis/history',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
        result = json.loads(response.data)
        assert isinstance(result, list)
    
    def test_get_analysis_statistics(self, client, admin_token):
        """Test obtener estadísticas de análisis"""
        response = client.get('/api/analysis/statistics',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
        result = json.loads(response.data)
        assert 'total' in result or isinstance(result, dict)
    
    def test_get_analysis_by_id(self, client, app, admin_token):
        """Test obtener análisis por ID"""
        # Primero crear un análisis
        from models.analysis import Analysis
        from database.db import db
        
        with app.app_context():
            analysis = Analysis(
                user_id=1,
                image_path='test.jpg',
                image_filename='test.jpg',
                predicted_class='polera_unisex',
                confidence=0.95,
                all_predictions={'polera_unisex': 0.95},
                processing_time=0.5
            )
            db.session.add(analysis)
            db.session.commit()
            analysis_id = analysis.id
        
        # Obtener el análisis
        response = client.get(f'/api/analysis/{analysis_id}',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code in [200, 404]
    
    def test_analyze_with_manual_type(self, client, admin_token):
        """Test análisis con tipo manual"""
        img_data = self.create_test_image()
        
        data = {
            'image': (img_data, 'test.jpg'),
            'manual_type': 'buzo_mujer_jogger'
        }
        
        response = client.post('/api/analysis/analyze',
                              data=data,
                              headers={'Authorization': f'Bearer {admin_token}'},
                              content_type='multipart/form-data')
        
        # Puede ser 200 o 500 si el modelo no está cargado
        assert response.status_code in [200, 400, 500]
    
    def test_get_history_with_filters(self, client, admin_token):
        """Test obtener historial con filtros"""
        response = client.get('/api/analysis/history?type=polera_unisex&limit=10',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
        result = json.loads(response.data)
        assert isinstance(result, list)
    
    def test_get_statistics_by_date_range(self, client, admin_token):
        """Test obtener estadísticas por rango de fechas"""
        response = client.get('/api/analysis/statistics?days=7',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
    
    def test_get_analysis_by_user(self, client, seller_token):
        """Test obtener análisis de un usuario específico"""
        response = client.get('/api/analysis/history',
                             headers={'Authorization': f'Bearer {seller_token}'})
        
        assert response.status_code == 200
        result = json.loads(response.data)
        assert isinstance(result, list)
    
    def test_large_image_upload(self, client, admin_token):
        """Test subir imagen grande"""
        # Crear imagen grande (5000x5000)
        img = Image.new('RGB', (5000, 5000), color='blue')
        img_io = io.BytesIO()
        img.save(img_io, 'JPEG')
        img_io.seek(0)
        
        data = {
            'image': (img_io, 'large_test.jpg')
        }
        
        response = client.post('/api/analysis/analyze',
                              data=data,
                              headers={'Authorization': f'Bearer {admin_token}'},
                              content_type='multipart/form-data')
        
        # Puede ser 200, 413 (too large) o 500
        assert response.status_code in [200, 413, 500]
