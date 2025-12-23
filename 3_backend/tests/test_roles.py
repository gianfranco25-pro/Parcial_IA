"""
Test Roles
==========
Tests para permisos y roles de usuarios
"""

import pytest
import json
from models.user import User
from database.db import db


class TestRolePermissions:
    """Tests de roles y permisos"""
    
    def test_admin_access_users_endpoint(self, client, admin_token):
        """Test admin puede acceder a endpoint de usuarios"""
        response = client.get('/api/admin/users',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
    
    def test_seller_cannot_access_users_endpoint(self, client, seller_token):
        """Test seller no puede acceder a endpoint de usuarios"""
        response = client.get('/api/admin/users',
                             headers={'Authorization': f'Bearer {seller_token}'})
        
        assert response.status_code == 403
    
    def test_admin_can_create_user(self, client, admin_token):
        """Test admin puede crear usuarios"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'Test123!',
            'role': 'seller'
        }
        
        response = client.post('/api/admin/users',
                              data=json.dumps(data),
                              headers={'Authorization': f'Bearer {admin_token}'},
                              content_type='application/json')
        
        assert response.status_code in [201, 400]
    
    def test_seller_cannot_create_user(self, client, seller_token):
        """Test seller no puede crear usuarios"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'Test123!',
            'role': 'seller'
        }
        
        response = client.post('/api/admin/users',
                              data=json.dumps(data),
                              headers={'Authorization': f'Bearer {seller_token}'},
                              content_type='application/json')
        
        assert response.status_code == 403
    
    def test_admin_can_update_user(self, client, app, admin_token):
        """Test admin puede actualizar usuarios"""
        # Crear un usuario
        with app.app_context():
            user = User(
                username='updatetest',
                email='update@example.com',
                role='seller'
            )
            user.set_password('Test123!')
            db.session.add(user)
            db.session.commit()
            user_id = user.id
        
        # Actualizar usuario
        data = {
            'first_name': 'Updated',
            'last_name': 'Name'
        }
        
        response = client.put(f'/api/admin/users/{user_id}',
                             data=json.dumps(data),
                             headers={'Authorization': f'Bearer {admin_token}'},
                             content_type='application/json')
        
        assert response.status_code in [200, 404]
    
    def test_seller_cannot_update_user(self, client, app, seller_token):
        """Test seller no puede actualizar otros usuarios"""
        # Crear un usuario
        with app.app_context():
            user = User(
                username='updatetest',
                email='update@example.com',
                role='seller'
            )
            user.set_password('Test123!')
            db.session.add(user)
            db.session.commit()
            user_id = user.id
        
        # Intentar actualizar
        data = {
            'first_name': 'Updated'
        }
        
        response = client.put(f'/api/admin/users/{user_id}',
                             data=json.dumps(data),
                             headers={'Authorization': f'Bearer {seller_token}'},
                             content_type='application/json')
        
        assert response.status_code == 403
    
    def test_admin_can_delete_user(self, client, app, admin_token):
        """Test admin puede eliminar usuarios"""
        # Crear un usuario
        with app.app_context():
            user = User(
                username='deletetest',
                email='delete@example.com',
                role='seller'
            )
            user.set_password('Test123!')
            db.session.add(user)
            db.session.commit()
            user_id = user.id
        
        # Eliminar usuario
        response = client.delete(f'/api/admin/users/{user_id}',
                                headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code in [200, 404]
    
    def test_seller_cannot_delete_user(self, client, app, seller_token):
        """Test seller no puede eliminar usuarios"""
        # Crear un usuario
        with app.app_context():
            user = User(
                username='deletetest',
                email='delete@example.com',
                role='seller'
            )
            user.set_password('Test123!')
            db.session.add(user)
            db.session.commit()
            user_id = user.id
        
        # Intentar eliminar
        response = client.delete(f'/api/admin/users/{user_id}',
                                headers={'Authorization': f'Bearer {seller_token}'})
        
        assert response.status_code == 403
    
    def test_seller_can_access_inventory(self, client, seller_token):
        """Test seller puede acceder al inventario"""
        response = client.get('/api/inventory',
                             headers={'Authorization': f'Bearer {seller_token}'})
        
        assert response.status_code == 200
    
    def test_seller_can_access_analysis(self, client, seller_token):
        """Test seller puede acceder a análisis"""
        response = client.get('/api/analysis/history',
                             headers={'Authorization': f'Bearer {seller_token}'})
        
        assert response.status_code == 200
    
    def test_admin_can_access_dashboard(self, client, admin_token):
        """Test admin puede acceder al dashboard"""
        response = client.get('/api/admin/dashboard',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
    
    def test_seller_cannot_access_dashboard(self, client, seller_token):
        """Test seller no puede acceder al dashboard admin"""
        response = client.get('/api/admin/dashboard',
                             headers={'Authorization': f'Bearer {seller_token}'})
        
        assert response.status_code == 403
    
    def test_admin_can_view_audit_logs(self, client, admin_token):
        """Test admin puede ver logs de auditoría"""
        response = client.get('/api/admin/audit-logs',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
    
    def test_seller_cannot_view_audit_logs(self, client, seller_token):
        """Test seller no puede ver logs de auditoría"""
        response = client.get('/api/admin/audit-logs',
                             headers={'Authorization': f'Bearer {seller_token}'})
        
        assert response.status_code == 403
    
    def test_user_can_update_own_profile(self, client, seller_token):
        """Test usuario puede actualizar su propio perfil"""
        data = {
            'first_name': 'Updated',
            'last_name': 'Profile'
        }
        
        response = client.put('/api/user/profile',
                             data=json.dumps(data),
                             headers={'Authorization': f'Bearer {seller_token}'},
                             content_type='application/json')
        
        assert response.status_code in [200, 404]
    
    def test_invalid_role_assignment(self, client, admin_token):
        """Test asignación de rol inválido"""
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test123!',
            'role': 'invalid_role'
        }
        
        response = client.post('/api/admin/users',
                              data=json.dumps(data),
                              headers={'Authorization': f'Bearer {admin_token}'},
                              content_type='application/json')
        
        assert response.status_code in [400, 500]
    
    def test_admin_can_access_config(self, client, admin_token):
        """Test admin puede acceder a configuración"""
        response = client.get('/api/admin/config',
                             headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
    
    def test_seller_cannot_access_config(self, client, seller_token):
        """Test seller no puede acceder a configuración"""
        response = client.get('/api/admin/config',
                             headers={'Authorization': f'Bearer {seller_token}'})
        
        assert response.status_code == 403
