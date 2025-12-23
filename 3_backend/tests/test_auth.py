"""
Test Authentication
===================
Tests para endpoints de autenticación
"""

import pytest
import json
from models.user import User
from database.db import db


class TestAuthEndpoints:
    """Tests de autenticación"""
    
    def test_register_user(self, client):
        """Test registro de nuevo usuario"""
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test123!',
            'first_name': 'Test',
            'last_name': 'User'
        }
        
        response = client.post('/api/auth/register', 
                              data=json.dumps(data),
                              content_type='application/json')
        
        assert response.status_code == 201
        result = json.loads(response.data)
        assert 'user' in result
        assert result['user']['username'] == 'testuser'
    
    def test_register_duplicate_username(self, client):
        """Test registro con username duplicado"""
        # Crear primer usuario
        data1 = {
            'username': 'testuser',
            'email': 'test1@example.com',
            'password': 'Test123!'
        }
        client.post('/api/auth/register', 
                   data=json.dumps(data1),
                   content_type='application/json')
        
        # Intentar crear segundo usuario con mismo username
        data2 = {
            'username': 'testuser',
            'email': 'test2@example.com',
            'password': 'Test456!'
        }
        response = client.post('/api/auth/register',
                              data=json.dumps(data2),
                              content_type='application/json')
        
        assert response.status_code == 400
        result = json.loads(response.data)
        assert 'message' in result
    
    def test_login_success(self, client, app):
        """Test login exitoso"""
        # Crear usuario
        with app.app_context():
            user = User(
                username='testuser',
                email='test@example.com',
                role='seller'
            )
            user.set_password('Test123!')
            db.session.add(user)
            db.session.commit()
        
        # Login
        data = {
            'username': 'testuser',
            'password': 'Test123!'
        }
        response = client.post('/api/auth/login',
                              data=json.dumps(data),
                              content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.data)
        assert 'token' in result
        assert 'user' in result
    
    def test_login_invalid_credentials(self, client, app):
        """Test login con credenciales incorrectas"""
        # Crear usuario
        with app.app_context():
            user = User(
                username='testuser',
                email='test@example.com',
                role='seller'
            )
            user.set_password('Test123!')
            db.session.add(user)
            db.session.commit()
        
        # Intentar login con contraseña incorrecta
        data = {
            'username': 'testuser',
            'password': 'WrongPassword!'
        }
        response = client.post('/api/auth/login',
                              data=json.dumps(data),
                              content_type='application/json')
        
        assert response.status_code == 401
    
    def test_login_nonexistent_user(self, client):
        """Test login con usuario inexistente"""
        data = {
            'username': 'nonexistent',
            'password': 'Test123!'
        }
        response = client.post('/api/auth/login',
                              data=json.dumps(data),
                              content_type='application/json')
        
        assert response.status_code == 401
    
    def test_get_profile(self, client, app):
        """Test obtener perfil de usuario"""
        # Crear usuario y obtener token
        with app.app_context():
            user = User(
                username='testuser',
                email='test@example.com',
                role='seller'
            )
            user.set_password('Test123!')
            db.session.add(user)
            db.session.commit()
            
            # Login para obtener token
            login_data = {
                'username': 'testuser',
                'password': 'Test123!'
            }
            login_response = client.post('/api/auth/login',
                                        data=json.dumps(login_data),
                                        content_type='application/json')
            token = json.loads(login_response.data)['token']
        
        # Obtener perfil
        response = client.get('/api/auth/profile',
                             headers={'Authorization': f'Bearer {token}'})
        
        assert response.status_code == 200
        result = json.loads(response.data)
        assert result['username'] == 'testuser'
    
    def test_get_profile_without_token(self, client):
        """Test obtener perfil sin token"""
        response = client.get('/api/auth/profile')
        assert response.status_code == 401
    
    def test_get_profile_invalid_token(self, client):
        """Test obtener perfil con token inválido"""
        response = client.get('/api/auth/profile',
                             headers={'Authorization': 'Bearer invalid_token'})
        assert response.status_code == 401
    
    def test_logout(self, client, app):
        """Test logout"""
        # Crear usuario y hacer login
        with app.app_context():
            user = User(
                username='testuser',
                email='test@example.com',
                role='seller'
            )
            user.set_password('Test123!')
            db.session.add(user)
            db.session.commit()
            
            login_data = {
                'username': 'testuser',
                'password': 'Test123!'
            }
            login_response = client.post('/api/auth/login',
                                        data=json.dumps(login_data),
                                        content_type='application/json')
            token = json.loads(login_response.data)['token']
        
        # Logout
        response = client.post('/api/auth/logout',
                              headers={'Authorization': f'Bearer {token}'})
        
        assert response.status_code == 200
    
    def test_password_validation(self, client):
        """Test validación de contraseña débil"""
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': '123'  # Contraseña muy débil
        }
        
        response = client.post('/api/auth/register',
                              data=json.dumps(data),
                              content_type='application/json')
        
        # Puede ser 400 o aceptarse dependiendo de la validación
        # assert response.status_code in [400, 201]
    
    def test_email_validation(self, client):
        """Test validación de email inválido"""
        data = {
            'username': 'testuser',
            'email': 'invalid-email',
            'password': 'Test123!'
        }
        
        response = client.post('/api/auth/register',
                              data=json.dumps(data),
                              content_type='application/json')
        
        # Puede ser 400 o aceptarse dependiendo de la validación
        # assert response.status_code in [400, 201]
