# 🚀 Project Startup Guide

Complete guide to run the Cloud Storage Manager application.

---

## Quick Option Comparison

| Method | OS | Setup Time | Best For |
|--------|-------|-----------|----------|
| **PowerShell Script** | Windows | ~2 min | Easy one-click start |
| **Batch Script** | Windows | ~2 min | Simple automatic setup |
| **Bash Script** | Linux/Mac | ~2 min | Unix environments |
| **Manual** | All | ~5 min | Debugging & development |

---

## ✅ Option 1: Windows PowerShell (Recommended for Windows)

**Easiest method for Windows users!**

### Setup (First Time Only)
1. Right-click `run.ps1` → "Run with PowerShell"
2. If prompted about execution policy, type: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
3. Script will:
   - Create virtual environment
   - Install dependencies
   - Start backend and frontend
   - Open browser automatically

### Run Again
```powershell
.\run.ps1
```

### ✨ Features
- ✓ Automatic setup
- ✓ One-click startup
- ✓ Browser auto-launch
- ✓ Health checks
- ✓ Process monitoring

---

## ✅ Option 2: Windows Batch File (Alternative)

**Simple alternative if PowerShell has issues**

### Run
```cmd
run.bat
```

### ✨ Features
- ✓ No scripting required
- ✓ Opens backend & frontend in separate windows
- ✓ Automatic browser launch

---

## ✅ Option 3: Linux/MacOS Bash

**For Unix-like systems**

### First Time Setup
```bash
chmod +x run.sh
./run.sh
```

### Run Again
```bash
./run.sh
```

### ✨ Features
- ✓ Automatic setup
- ✓ Background process management
- ✓ Log file generation
- ✓ Graceful shutdown with Ctrl+C

### Check Logs
```bash
tail -f /tmp/cloud_storage_backend.log
tail -f /tmp/cloud_storage_frontend.log
```

---

## ✅ Option 4: Manual Setup (for Development)

**For debugging and custom configurations**

### Backend
```bash
cd backend

# Create virtual environment (first time)
python -m venv .venv

# Activate
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run
python app.py
```

Backend will start on **http://localhost:5000**

### Frontend (New Terminal)
```bash
cd frontend
python -m http.server 8000
```

Frontend will start on **http://localhost:8000**

---

## 🔧 Configuration

### Before First Run
Create/update `backend/.env`:

```env
# Required
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_S3_BUCKET=your-bucket-name
AWS_REGION=ap-south-1

# Optional (defaults provided)
FLASK_ENV=development
SECRET_KEY=your-secret-key
JWT_SECRET=your-jwt-secret
```

### Change Ports

**For scripts & manual:**
Edit the script or use environment variables:
- Backend: Change `5000` to desired port
- Frontend: Change `8000` to desired port

**For Docker:**
Edit `docker-compose.yml`:
```yaml
ports:
  - "9000:5000"  # Host port : Container port
  - "9001:8000"
```

---

## 📋 Troubleshooting

### Ports Already in Use

**Find what's using the port:**
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :5000
kill -9 <PID>
```

**Use different ports:**
- Edit the script to use different ports
- Or stop other applications using those ports

### Virtual Environment Issues

**Reset virtual environment:**
```bash
# Windows
rmdir /s .venv
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
```

### Dependencies Not Installing

```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

### Backend Not Starting

Check `.env` file:
- Ensure AWS credentials are correct
- Verify all required variables are set

Check logs for detailed error messages

### Frontend Not Loading

Ensure backend is running first:
```bash
curl http://localhost:5000/api/health
```

---

## 🧪 Running Tests

After starting the application:

**Run all tests:**
```bash
cd backend
python -m pytest tests/ -v
```

**Run specific test:**
```bash
pytest tests/test_api.py::CloudStorageTestCase::test_health_check -v
```

---

## 📊 Application Architecture

```
Cloud Storage Manager
├── Frontend (Port 8000)
│   ├── index.html
│   ├── script.js
│   └── style.css
│
└── Backend (Port 5000)
    ├── REST API
    ├── SQLite Database
    └── AWS S3 Integration
```

---

## 📞 Common URLs

| Component | URL |
|-----------|-----|
| Frontend | http://localhost:8000 |
| Backend API | http://localhost:5000 |
| Health Check | http://localhost:5000/api/health |
| Register | POST http://localhost:5000/api/auth/register |
| Login | POST http://localhost:5000/api/auth/login |

---

## ✅ Verify Everything Works

1. **Backend Health:**
   ```bash
   curl http://localhost:5000/api/health
   ```
   Should return: `{"status": "OK", "message": "Server is running"}`

2. **Frontend Loading:**
   Open http://localhost:8000 in browser

3. **Tests Passing:**
   ```bash
   cd backend
   python -m pytest tests/ -v
   ```
   Should show: `11 passed`

---

## 🛑 Stopping the Application

| Method | Stop Command |
|--------|--------------|
| PowerShell Script | Close backend/frontend windows |
| Batch Script | Close windows or press Ctrl+C |
| Bash Script | Press Ctrl+C in terminal |
| Manual | Press Ctrl+C in each terminal |

---

## 💡 Next Steps

After starting:
1. Open http://localhost:8000
2. Register a new account
3. Login with credentials
4. Upload test files
5. Test backup & replication features

---

**Questions? Check the docs/ folder or README.md for more information.**
