"""
Test Configuration
==================
Tests básicos para el backend
"""

import pytest
import sys
import os
import json

# Agregar el directorio backend al path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + '/..'))

from app import create_app
from database.db import db
from models.user import User


@pytest.fixture
def app():
    """Crear aplicación de prueba"""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Cliente de prueba"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """CLI runner"""
    return app.test_cli_runner()


@pytest.fixture
def admin_user(app):
    """Crear usuario admin de prueba"""
    with app.app_context():
        admin = User(
            username='admin_test',
            email='admin@test.com',
            role='admin',
            first_name='Admin',
            last_name='Test'
        )
        admin.set_password('Admin123!')
        db.session.add(admin)
        db.session.commit()
        return admin


@pytest.fixture
def seller_user(app):
    """Crear usuario seller de prueba"""
    with app.app_context():
        seller = User(
            username='seller_test',
            email='seller@test.com',
            role='seller',
            first_name='Seller',
            last_name='Test'
        )
        seller.set_password('Seller123!')
        db.session.add(seller)
        db.session.commit()
        return seller


@pytest.fixture
def admin_token(client, admin_user):
    """Obtener token de admin"""
    data = {
        'username': 'admin_test',
        'password': 'Admin123!'
    }
    response = client.post('/api/auth/login',
                          data=json.dumps(data),
                          content_type='application/json')
    return json.loads(response.data)['token']


@pytest.fixture
def seller_token(client, seller_user):
    """Obtener token de seller"""
    data = {
        'username': 'seller_test',
        'password': 'Seller123!'
    }
    response = client.post('/api/auth/login',
                          data=json.dumps(data),
                          content_type='application/json')
    return json.loads(response.data)['token']
