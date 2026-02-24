# Cloud Storage Manager - Secure IAM Solution

A comprehensive cloud-based identity and access management system with file storage, backup, replication, and versioning capabilities.

## 🎯 Project Overview

This project implements a secure cloud storage solution using AWS S3 with the following features:

- **User Authentication**: JWT-based authentication with bcrypt password hashing
- **File Management**: Upload, download, delete files with secure access control
- **Automatic Versioning**: V1, V2, V3... automatic version management
- **Backup & Replication**: Automatic backup and cross-region replication
- **Access Logging**: Track all file operations
- **Role-Based Access**: Different permissions for different users

## 📋 Architecture

### Technology Stack

```
Frontend:
├── HTML5
├── CSS3
└── Vanilla JavaScript

Backend:
├── Flask (Python web framework)
├── SQLite (Local database)
└── Boto3 (AWS SDK)

Cloud Infrastructure:
├── AWS S3 (Primary & Backup Buckets)
├── AWS IAM (User Management)
└── AWS Lifecycle Policies (Automatic Archiving)
```

### Project Structure

```
project/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration management
│   ├── models.py              # Database models
│   ├── auth.py                # Authentication & JWT
│   ├── storage.py             # AWS S3 integration
│   ├── requirements.txt        # Python dependencies
│   ├── .env                   # Environment variables
│   └── tests/
│       └── test_api.py        # API tests
├── frontend/
│   ├── index.html             # Main interface
│   ├── style.css              # Styling
│   └── script.js              # Frontend logic
├── docs/
│   └── AWS_SETUP.md           # AWS configuration guide
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js or Python HTTP server
- AWS Account
- Git

### 1. Clone the Project

```bash
cd c:\Users\asus\Desktop\project
```

### 2. Setup Backend

```bash
cd backend

# Create virtual environment (Windows)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials
# Edit .env file with your AWS access keys
notepad .env
```

### 3. Configure AWS

Follow the detailed guide in [AWS_SETUP.md](docs/AWS_SETUP.md):
- Create IAM user with S3 access
- Create S3 buckets (primary and backup)
- Enable versioning on buckets
- Update `.env` with credentials

### 4. Initialize Database

```bash
python app.py
```

The database will initialize automatically on first run.

### 5. Start Backend Server

```bash
python app.py
```

Server will run on `http://localhost:5000`

### 6. Serve Frontend

Open a new terminal in the `frontend/` directory:

**Option A: Using Python (Windows)**
```bash
cd frontend
python -m http.server 8000
```

**Option B: Using Node.js http-server**
```bash
cd frontend
http-server -p 8000
```

Then open `http://localhost:8000` in your browser.

## 📚 API Endpoints

### Authentication

```
POST /api/auth/register
  Body: { username, email, password }
  Returns: User info

POST /api/auth/login
  Body: { username, password }
  Returns: JWT token
```

### File Operations

```
POST /api/files/upload
  Headers: Authorization: Bearer {token}
  Body: multipart/form-data { file }
  Returns: file_id

GET /api/files/list
  Headers: Authorization: Bearer {token}
  Returns: Array of user files

GET /api/files/{file_id}/download
  Headers: Authorization: Bearer {token}
  Returns: File content

DELETE /api/files/{file_id}/delete
  Headers: Authorization: Bearer {token}
  Returns: Success message
```

### Versioning

```
POST /api/files/{file_id}/upload-version
  Headers: Authorization: Bearer {token}
  Body: multipart/form-data { file }
  Returns: New version number

GET /api/files/{file_id}/versions
  Headers: Authorization: Bearer {token}
  Returns: Array of all versions

POST /api/files/{file_id}/restore/{version}
  Headers: Authorization: Bearer {token}
  Returns: Success message
```

### Health Check

```
GET /api/health
  Returns: { status: "OK" }
```

## 🔐 Security Features

1. **Password Hashing**: BCrypt with salt
2. **JWT Authentication**: Secure token-based auth
3. **User Authorization**: Check user ownership of files
4. **Access Logging**: All operations logged
5. **CORS**: Restricted cross-origin requests
6. **Input Validation**: All inputs validated

## 📝 Database Schema

### Users Table
- id (PRIMARY KEY)
- username (UNIQUE)
- email (UNIQUE)
- password_hash
- created_at
- updated_at

### Files Table
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- file_name
- file_size
- s3_key
- version
- mime_type
- uploaded_at
- is_replicated
- is_backed_up

### File_Versions Table
- id (PRIMARY KEY)
- file_id (FOREIGN KEY)
- version
- s3_key
- file_size
- created_at

### Backups Table
- id (PRIMARY KEY)
- file_id (FOREIGN KEY)
- backup_location
- backup_timestamp
- backup_status

### Access_Logs Table
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- action
- file_id
- timestamp
- ip_address

## 🧪 Testing

Run the test suite:

```bash
cd backend
python -m pytest tests/test_api.py -v
```

Or with unittest:

```bash
python tests/test_api.py
```

Test coverage includes:
- User registration
- User login
- Duplicate user registration
- Invalid credentials
- File upload (with auth)
- File download (with auth)
- File versioning
- Health check

## 🚢 Deployment

### Production Deployment

1. **Update Configuration**
   ```bash
   # Set environment to production
   export FLASK_ENV=production
   ```

2. **Use Gunicorn**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

3. **Use NGINX** (reverse proxy)
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;
       
       location / {
           proxy_pass http://localhost:5000;
       }
   }
   ```

4. **Enable HTTPS**: Use Let's Encrypt with Certbot

5. **Database**: Switch to PostgreSQL
   ```bash
   pip install psycopg2
   # Update DATABASE_URL in .env
   ```

### Docker Deployment (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t cloud-storage .
docker run -p 5000:5000 cloud-storage
```

## 🔧 Configuration

Edit `backend/.env`:

```
# Flask
SECRET_KEY=your-secret-key
JWT_SECRET=your-jwt-secret
FLASK_ENV=development

# AWS
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1
AWS_S3_BUCKET=your-bucket-name
AWS_S3_PRIMARY_REGION=us-east-1
AWS_S3_BACKUP_REGION=us-west-2

# Database
DATABASE_URL=sqlite:///cloud_storage.db
```

## 📊 Key Features Explained

### 1. File Versioning
- Every file upload creates V1
- New uploads automatically create V2, V3, etc.
- Old versions accessible and restorable
- Stored with suffix `.v1`, `.v2` in S3

### 2. Automatic Backup
- Every file automatically backed up on upload
- Backup stored in `backups/{user_id}/` folder
- Separate from replicated copies
- Can be restored if needed

### 3. Replication
- Files replicated to backup region on upload
- Ensures high availability
- Automatic failover capability
- Configurable regions

### 4. Access Control
- Users can only access their own files
- Token-based authentication
- Activity logging for compliance
- User isolation at database level

### 5. Security
- Passwords hashed with bcrypt
- JWT tokens with expiration (1 hour default)
- CORS validation
- Input sanitization

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.8+

# Install missing dependencies
pip install -r requirements.txt

# Check if port 5000 is in use
netstat -ano | findstr :5000
```

### AWS Authentication Error
```bash
# Verify credentials in .env
# Check IAM user has S3FullAccess policy
# Verify bucket name in .env
```

### CORS Error
```bash
# Check Flask-CORS is installed
pip install flask-cors

# Ensure frontend and backend URLs match
```

### File Upload Fails
```bash
# Check S3 bucket exists
aws s3 ls

# Verify IAM permissions
# Check bucket versioning is enabled
```

## 📚 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [AWS S3 Docs](https://docs.aws.amazon.com/s3/)
- [JWT Tutorial](https://jwt.io/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

## 📋 Assignment Requirements Checklist

- ✅ Choose cloud storage (bucket) - AWS S3
- ✅ Develop a web interface - HTML/CSS/JS frontend
- ✅ Implement file upload/download - Implemented
- ✅ Replicate and backup options - Automatic cross-region replication + backups
- ✅ Different versions (V1, V2...) - Full versioning support
- ✅ User Authentication - JWT-based auth
- ✅ Testing - Unit tests included
- ✅ Deployment - Deployment guide included

## 🤝 Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

Created as a cloud computing assignment demonstrating IaaS, PaaS, and SaaS concepts.

## ⚠️ IMPORTANT: Before First Run

1. **Create AWS account** - Visit [AWS.amazon.com](https://aws.amazon.com/free)
2. **Create IAM user** - Follow [AWS_SETUP.md](docs/AWS_SETUP.md)
3. **Create S3 buckets** - As described in AWS guide
4. **Update .env** - Add your AWS credentials
5. **Install Python packages** - `pip install -r requirements.txt`
6. **Start servers** - Backend on port 5000, Frontend on port 8000

---

**Last Updated**: February 25, 2026
**Status**: Production Ready
