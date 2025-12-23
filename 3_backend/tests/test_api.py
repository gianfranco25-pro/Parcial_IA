"""
Test API Endpoints
==================
Tests básicos de los endpoints de la API
"""

import pytest
import json


class TestHealthEndpoints:
    """Tests de endpoints de salud"""
    
    def test_index(self, client):
        """Test endpoint raíz"""
        response = client.get('/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'running'
        assert 'endpoints' in data
    
    def test_health_check(self, client):
        """Test health check"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
    
    def test_config_endpoint(self, client):
        """Test config endpoint"""
        response = client.get('/api/config')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'clothing_classes' in data
        assert len(data['clothing_classes']) == 4


class TestAuthEndpoints:
    """Tests de autenticación"""
    
    def test_register_user(self, client):
        """Test registro de usuario"""
        response = client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test123!@#',
            'role': 'seller'
        })
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'user' in data
        assert data['user']['username'] == 'testuser'
    
    def test_register_duplicate_username(self, client):
        """Test registro con username duplicado"""
        # Primer registro
        client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'test1@example.com',
            'password': 'Test123!@#',
            'role': 'seller'
        })
        
        # Segundo registro con mismo username
        response = client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'test2@example.com',
            'password': 'Test123!@#',
            'role': 'seller'
        })
        
        assert response.status_code == 400
    
    def test_login(self, client):
        """Test login"""
        # Registrar usuario
        client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test123!@#',
            'role': 'seller'
        })
        
        # Login
        response = client.post('/api/auth/login', json={
            'username': 'testuser',
            'password': 'Test123!@#'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'token' in data
        assert 'user' in data
    
    def test_login_invalid_credentials(self, client):
        """Test login con credenciales inválidas"""
        response = client.post('/api/auth/login', json={
            'username': 'nonexistent',
            'password': 'wrong'
        })
        
        assert response.status_code == 401


class TestInventoryEndpoints:
    """Tests de inventario"""
    
    def test_get_inventory_without_auth(self, client):
        """Test obtener inventario sin autenticación"""
        response = client.get('/api/inventory/')
        assert response.status_code == 401
    
    def test_get_inventory_with_auth(self, client):
        """Test obtener inventario con autenticación"""
        # Registrar y login
        client.post('/api/auth/register', json={
            'username': 'seller1',
            'email': 'seller@example.com',
            'password': 'Test123!@#',
            'role': 'seller'
        })
        
        login_response = client.post('/api/auth/login', json={
            'username': 'seller1',
            'password': 'Test123!@#'
        })
        
        token = json.loads(login_response.data)['token']
        
        # Obtener inventario
        response = client.get('/api/inventory/', headers={
            'Authorization': f'Bearer {token}'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'items' in data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
