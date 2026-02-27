import pytest
import sys
import os
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import app
from models import init_db, get_db

@pytest.fixture
def client():
    """Create test client with isolated database"""
    app.config['TESTING'] = True
    app.config['DATABASE'] = 'test_auth.db'
    
    # Remove previous test database if it exists
    if os.path.exists('test_auth.db'):
        try:
            os.remove('test_auth.db')
        except:
            time.sleep(0.1)
            try:
                os.remove('test_auth.db')
            except:
                pass
    
    # Initialize fresh database for this test WITHIN app context
    with app.app_context():
        init_db()
    
    with app.test_client() as client:
        yield client
    
    # Cleanup - close all connections first
    try:
        conn = get_db()
        conn.close()
    except:
        pass
    
    # Remove database file
    if os.path.exists('test_auth.db'):
        time.sleep(0.1)
        try:
            os.remove('test_auth.db')
        except:
            time.sleep(0.2)
            try:
                os.remove('test_auth.db')
            except:
                pass

def test_login(client):
    """Test user login"""
    # Register first
    register_response = client.post('/api/auth/register', 
        json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123'
        },
        content_type='application/json'
    )
    
    assert register_response.status_code == 201
    
    # Login
    response = client.post('/api/auth/login',
        json={'username': 'testuser', 'password': 'password123'},
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'token' in data

def test_registration(client):
    """Test user registration"""
    response = client.post('/api/auth/register', 
        json={
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'password123'
        },
        content_type='application/json'
    )
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert 'user' in data

def test_login_invalid(client):
    """Test login with invalid credentials"""
    response = client.post('/api/auth/login',
        json={'username': 'nonexistent', 'password': 'wrongpass'},
        content_type='application/json'
    )
    
    assert response.status_code == 401

def test_registration_existing_user(client):
    """Test registration of existing user"""
    # Register first user
    client.post('/api/auth/register', 
        json={
            'username': 'duplicate',
            'email': 'duplicate@example.com',
            'password': 'password123'
        },
        content_type='application/json'
    )
    
    # Try to register duplicate
    response = client.post('/api/auth/register', 
        json={
            'username': 'duplicate',
            'email': 'duplicate2@example.com',
            'password': 'password123'
        },
        content_type='application/json'
    )
    
    assert response.status_code == 409

