import unittest
import json
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import app
from models import init_db, get_db
from auth import hash_password

class CloudStorageTestCase(unittest.TestCase):
    """Test cases for Cloud Storage API"""
    
    def setUp(self):
        """Set up test client and database"""
        app.config['TESTING'] = True
        app.config['DATABASE'] = 'test.db'
        self.app = app
        self.client = app.test_client()
        
        # Create test database
        init_db()
        self.test_user = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpassword123'
        }
        self.token = None
    
    def tearDown(self):
        """Clean up after tests"""
        # Remove test database
        if os.path.exists('test.db'):
            os.remove('test.db')
    
    # ==================== AUTHENTICATION TESTS ====================
    
    def test_user_registration(self):
        """Test user registration"""
        response = self.client.post('/api/auth/register', 
            json=self.test_user,
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('user', data)
    
    def test_duplicate_user_registration(self):
        """Test duplicate user registration"""
        # First registration
        self.client.post('/api/auth/register', 
            json=self.test_user,
            content_type='application/json'
        )
        
        # Attempt duplicate registration
        response = self.client.post('/api/auth/register', 
            json=self.test_user,
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 409)
    
    def test_user_login(self):
        """Test user login"""
        # Register user first
        self.client.post('/api/auth/register', 
            json=self.test_user,
            content_type='application/json'
        )
        
        # Login
        response = self.client.post('/api/auth/login',
            json={'username': self.test_user['username'], 'password': self.test_user['password']},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('token', data)
        self.token = data['token']
    
    def test_invalid_login(self):
        """Test login with invalid credentials"""
        response = self.client.post('/api/auth/login',
            json={'username': 'invalid', 'password': 'invalid'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
    
    # ==================== HEALTH CHECK TESTS ====================
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'OK')
    
    # ==================== FILE OPERATIONS TESTS ====================
    
    def test_file_list_without_auth(self):
        """Test listing files without authentication"""
        response = self.client.get('/api/files/list')
        self.assertEqual(response.status_code, 401)
    
    def test_file_list_with_auth(self):
        """Test listing files with authentication"""
        # Register and login
        self.client.post('/api/auth/register', 
            json=self.test_user,
            content_type='application/json'
        )
        
        login_response = self.client.post('/api/auth/login',
            json={'username': self.test_user['username'], 'password': self.test_user['password']},
            content_type='application/json'
        )
        token = json.loads(login_response.data)['token']
        
        # List files
        response = self.client.get('/api/files/list',
            headers={'Authorization': f'Bearer {token}'}
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('files', data)

if __name__ == '__main__':
    unittest.main()
