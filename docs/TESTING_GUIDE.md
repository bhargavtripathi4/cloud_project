# Testing Guide for Cloud Storage Manager

## Unit Testing

### Prerequisites
```bash
cd backend
pip install pytest pytest-cov
```

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test
```bash
pytest tests/test_api.py::CloudStorageTestCase::test_user_registration -v
```

## Manual API Testing

### Using cURL

#### 1. Register User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123"
  }'
```

**Expected Response (201):**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com"
  }
}
```

#### 2. Login User
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }'
```

**Expected Response (200):**
```json
{
  "message": "Login successful",
  "token": "eyJhbGc...",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com"
  }
}
```

#### 3. List Files
```bash
curl -X GET http://localhost:5000/api/files/list \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

#### 4. Upload File
```bash
curl -X POST http://localhost:5000/api/files/upload \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -F "file=@/path/to/file.txt"
```

#### 5. Download File
```bash
curl -X GET http://localhost:5000/api/files/1/download \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -o downloaded_file.txt
```

#### 6. Get File Versions
```bash
curl -X GET http://localhost:5000/api/files/1/versions \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

#### 7. Upload New Version
```bash
curl -X POST http://localhost:5000/api/files/1/upload-version \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -F "file=@/path/to/new_version.txt"
```

#### 8. Delete File
```bash
curl -X DELETE http://localhost:5000/api/files/1/delete \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Using Postman

### Step 1: Import Collection

Create new Postman collection with these requests:

### Request 1: Register
- **Name**: Register User
- **Method**: POST
- **URL**: `http://localhost:5000/api/auth/register`
- **Body** (raw JSON):
```json
{
  "username": "postman_user",
  "email": "postman@test.com",
  "password": "postmanpass123"
}
```

### Request 2: Login
- **Name**: Login
- **Method**: POST
- **URL**: `http://localhost:5000/api/auth/login`
- **Body** (raw JSON):
```json
{
  "username": "postman_user",
  "password": "postmanpass123"
}
```
- **Tests** (save token):
```javascript
if (pm.response.code === 200) {
    var jsonData = pm.response.json();
    pm.environment.set("token", jsonData.token);
}
```

### Request 3: List Files
- **Name**: List Files
- **Method**: GET
- **URL**: `http://localhost:5000/api/files/list`
- **Headers**:
  - `Authorization`: `Bearer {{token}}`

### Request 4: Upload File
- **Name**: Upload File
- **Method**: POST
- **URL**: `http://localhost:5000/api/files/upload`
- **Headers**:
  - `Authorization`: `Bearer {{token}}`
- **Body** (form-data):
  - `file`: Select a test file

## Frontend Testing

### Manual Testing Checklist

#### Authentication
- [ ] Register new user with valid email
- [ ] Try register with duplicate username (should fail)
- [ ] Login with correct credentials
- [ ] Login with wrong password (should fail)
- [ ] Check JWT token is saved
- [ ] Logout clears session

#### File Upload
- [ ] Upload small file (<10MB)
- [ ] Upload large file (100MB - should show error)
- [ ] Upload multiple files
- [ ] Check files appear in list
- [ ] Verify file size displays correctly

#### File Download
- [ ] Click download on file
- [ ] Verify file downloads correctly
- [ ] Check file content integrity

#### File Management
- [ ] Delete file (confirm dialog)
- [ ] Verify file removed from list
- [ ] Check deletion in database

#### Versioning
- [ ] Upload file (V1)
- [ ] Upload new version (V2)
- [ ] Upload V3
- [ ] View versions list
- [ ] Restore to V1
- [ ] Verify current version updated

#### UI/UX
- [ ] All buttons are responsive
- [ ] Error messages display correctly
- [ ] Success messages appear and disappear
- [ ] Loading states show
- [ ] Modal opens and closes properly
- [ ] Responsive on mobile (768px)
- [ ] No console errors

## Performance Testing

### Load Testing with Apache Bench

```bash
# Install ab (Apache Bench)
# Windows: Included with Apache
# Linux: apt install apache2-utils

# Test file upload performance
ab -n 100 -c 10 -p test_file.json -T application/json \
  -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:5000/api/files/list
```

### Database Query Performance

```bash
# Add timing to database operations
import time
start = time.time()
files = File.get_user_files(user_id)
end = time.time()
print(f"Query took {end - start:.3f} seconds")
```

## Security Testing

### CORS Testing
```bash
curl -X OPTIONS http://localhost:5000/api/auth/login \
  -H "Origin: http://unauthorized.com" \
  -H "Access-Control-Request-Method: POST"
```

### SQLi Testing (Should Fail)
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -d '{
    "username": "admin' OR '1'='1",
    "password": "test"
  }'
```

### CSRF Testing
- Check if endpoints require CSRF tokens
- Verify same-site cookie policy

## Logging & Debugging

### Enable Debug Logging

```python
# In app.py
import logging
logging.basicConfig(level=logging.DEBUG)

# See SQL queries
import os
os.environ['FLASK_ENV'] = 'development'
```

### Database Inspection

```python
# Check database state
import sqlite3
conn = sqlite3.connect('cloud_storage.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM users")
print(cursor.fetchall())
```

## Test Coverage

Run coverage report:
```bash
pytest --cov=. --cov-report=html tests/
# Open htmlcov/index.html in browser
```

## Automated Testing Script

Create `test_all.py`:

```python
import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_workflow():
    # 1. Register
    print("Testing registration...")
    resp = requests.post(f"{BASE_URL}/auth/register", json={
        "username": "autotest",
        "email": "auto@test.com",
        "password": "autopass123"
    })
    assert resp.status_code == 201
    
    # 2. Login
    print("Testing login...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "username": "autotest",
        "password": "autopass123"
    })
    assert resp.status_code == 200
    token = resp.json()['token']
    
    # 3. List files
    print("Testing file list...")
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/files/list", headers=headers)
    assert resp.status_code == 200
    
    print("✅ All tests passed!")

if __name__ == "__main__":
    test_workflow()
```

Run:
```bash
python test_all.py
```

## CI/CD Integration

### GitHub Actions

Create `.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    - uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r backend/requirements.txt
    
    - name: Run tests
      run: |
        cd backend
        pytest tests/ -v
```

---

For more info: See [README.md](../README.md)
