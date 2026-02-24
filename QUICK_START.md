# Quick Start Guide

Get the Cloud Storage Manager running in 10 minutes!

## 🚀 Super Quick Start (For Testing)

### Prerequisites
- Python 3.8+
- Git/Access to project files

### 1️⃣ Setup Backend (3 minutes)

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac  
source venv/bin/activate

pip install -r requirements.txt
```

### 2️⃣ Configure AWS (Read [AWS_SETUP.md](AWS_SETUP.md))

```bash
# Create .env file in backend/
# Add these with your AWS credentials:
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
AWS_S3_BUCKET=your-bucket-name
```

### 3️⃣ Start Backend (1 minute)

```bash
# From backend/ directory with venv activated
python app.py
```

✅ Backend running on http://localhost:5000

### 4️⃣ Open Frontend (2 minutes)

**New terminal:**
```bash
cd frontend
python -m http.server 8000
```

✅ Frontend running on http://localhost:8000

## 📝 First Use

1. **Register** - Create account on login page
2. **Upload** - Select and upload a file
3. **Manage** - View, download, or delete files
4. **Version** - Upload new versions to track changes

## 🔑 Test Credentials

Use these to test (register new account first):
- **Username**: testuser
- **Password**: testpass123

## ⚙️ Configuration

| Component | Default | URL |
|-----------|---------|-----|
| Backend API | Flask | http://localhost:5000 |
| Frontend | HTTP Server | http://localhost:8000 |
| Database | SQLite | cloud_storage.db |

## 📚 Full Documentation

- **AWS Setup**: [AWS_SETUP.md](AWS_SETUP.md)
- **Environment Variables**: [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md)
- **Deployment**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- **Testing**: [TESTING_GUIDE.md](TESTING_GUIDE.md)
- **Complete README**: [README.md](../README.md)

## 🆘 Troubleshooting

### Port already in use?
```bash
# Change port in backend
# Edit app.py last line: app.run(port=5001)
```

### AWS credentials error?
1. Verify `.env` file exists in `backend/`
2. Check AWS access key is correct
3. Verify bucket name matches

### Can't access frontend?
```bash
# Make sure you're in correct directory
cd frontend
python -m http.server 8000
# Then visit http://localhost:8000
```

## 💡 What's Included

✅ **User Authentication** - Secure login with JWT  
✅ **File Upload/Download** - Easy file management  
✅ **Versioning** - V1, V2, V3... automatic tracking  
✅ **Backup & Replication** - Automatic data protection  
✅ **Web Interface** - Modern, responsive UI  
✅ **Testing Suite** - Unit tests included  
✅ **Documentation** - Complete setup guides  

## 🎓 Learning Path

1. **Start** → Run locally
2. **Learn** → Read backend code (app.py)
3. **Explore** → Check frontend (script.js)
4. **Deploy** → Follow DEPLOYMENT_GUIDE.md
5. **Monitor** → Setup CloudWatch

## 📞 Support

Having issues? Check:
1. README.md - General overview
2. AWS_SETUP.md - AWS configuration
3. ENVIRONMENT_SETUP.md - Variables
4. DEPLOYMENT_GUIDE.md - Deployment issues

---

Ready? Start with **Step 1️⃣** above! 🚀
