# Deployment Guide for Cloud Storage Manager

## Table of Contents
1. [Local Development](#local-development)
2. [AWS EC2 Deployment](#aws-ec2-deployment)
3. [Heroku Deployment](#heroku-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Production Checklist](#production-checklist)

## Local Development

### Prerequisites
- Python 3.8+
- Git
- AWS Account

### Step 1: Setup Backend

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file with AWS credentials
notepad .env

# Initialize database
python
>>> from models import init_db
>>> init_db()
>>> exit()

# Start Flask server
python app.py
```

Backend will run on `http://localhost:5000`

### Step 2: Setup Frontend

```bash
# In new terminal, navigate to frontend
cd frontend

# Start HTTP server
# Option 1: Python
python -m http.server 8000

# Option 2: Node.js
npm install -g http-server
http-server -p 8000
```

Frontend will run on `http://localhost:8000`

## AWS EC2 Deployment

### Prerequisites
- AWS EC2 instance (Ubuntu 20.04 LTS recommended)
- Security group with ports 22, 80, 443 open
- SSH key pair

### Step 1: Connect to EC2 Instance

```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-instance-public-ip
```

### Step 2: Update System

```bash
sudo apt update
sudo apt upgrade -y
```

### Step 3: Install Dependencies

```bash
# Python
sudo apt install python3 python3-pip python3-venv -y

# Git
sudo apt install git -y

# Nginx (reverse proxy)
sudo apt install nginx -y

# Supervisor (process manager)
sudo apt install supervisor -y
```

### Step 4: Clone Project

```bash
cd /var/www
sudo git clone https://github.com/yourusername/cloud-storage-manager.git
cd cloud-storage-manager
```

### Step 5: Setup Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Create .env file
# Edit with your AWS credentials
nano .env
```

### Step 6: Configure Supervisor

```bash
sudo nano /etc/supervisor/conf.d/cloud-storage.conf
```

Add:
```ini
[program:cloud-storage]
command=/var/www/cloud-storage-manager/backend/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app
directory=/var/www/cloud-storage-manager/backend
user=ubuntu
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/gunicorn.log
```

Start supervisor:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start cloud-storage
```

### Step 7: Configure Nginx

```bash
sudo nano /etc/nginx/sites-available/cloud-storage
```

Add:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        root /var/www/cloud-storage-manager/frontend;
        try_files $uri $uri/ /index.html;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/cloud-storage /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 8: Enable HTTPS with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

## Heroku Deployment

### Prerequisites
- Heroku CLI installed
- Heroku account

### Step 1: Create Heroku App

```bash
heroku login
heroku create your-app-name
```

### Step 2: Add Procfile

Create `Procfile` in project root:
```
web: cd backend && gunicorn app:app
```

### Step 3: Set Environment Variables

```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret
heroku config:set JWT_SECRET=your-jwt
heroku config:set AWS_ACCESS_KEY_ID=your-key
heroku config:set AWS_SECRET_ACCESS_KEY=your-secret
heroku config:set AWS_S3_BUCKET=your-bucket
```

### Step 4: Add Database

```bash
heroku addons:create heroku-postgresql:hobby-dev
```

### Step 5: Deploy

```bash
git push heroku main
heroku logs --tail
```

## Docker Deployment

### Step 1: Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy backend files
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

# Expose port
EXPOSE 5000

# Run application
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### Step 2: Create docker-compose.yml

```yaml
version: '3'

services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
      - AWS_S3_BUCKET=${AWS_S3_BUCKET}
    volumes:
      - ./backend/cloud_storage.db:/app/cloud_storage.db

  frontend:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./frontend:/usr/share/nginx/html
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - backend
```

### Step 3: Build and Run

```bash
docker-compose build
docker-compose up -d
```

## Production Checklist

### Security
- [ ] Change `SECRET_KEY` and `JWT_SECRET`
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS properly
- [ ] Set strong database password
- [ ] Enable AWS MFA
- [ ] Rotate AWS credentials regularly
- [ ] Use security headers (HSTS, CSP)
- [ ] Enable rate limiting
- [ ] Setup WAF (Web Application Firewall)

### Performance
- [ ] Enable caching (Redis)
- [ ] Setup CDN for static files
- [ ] Optimize database queries
- [ ] Enable gzip compression
- [ ] Configure load balancer
- [ ] Monitor response times

### Monitoring & Logging
- [ ] Setup CloudWatch for logs
- [ ] Configure error alerting
- [ ] Enable application metrics
- [ ] Setup uptime monitoring
- [ ] Configure log rotation
- [ ] Enable AWS CloudTrail

### Database
- [ ] Migrate to PostgreSQL
- [ ] Enable automated backups
- [ ] Setup read replicas
- [ ] Configure connection pooling
- [ ] Monitor database performance

### Compliance
- [ ] Enable access logging
- [ ] Setup audit trails
- [ ] Enable encryption at rest
- [ ] Enable encryption in transit
- [ ] GDPR compliance
- [ ] Data retention policy

## Monitoring

### CloudWatch Setup

```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb
```

### Application Monitoring

```python
# In app.py
import logging
from pythonjsonlogger import jsonlogger

logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger = logging.getLogger()
logger.addHandler(logHandler)
logger.setLevel(logging.INFO)
```

## Troubleshooting

### Application won't start
```bash
# Check logs
heroku logs --tail
# or
journalctl -u cloud-storage -f
```

### Database connection error
```bash
# Verify database URL
heroku config:get DATABASE_URL
# or
printenv | grep DATABASE
```

### S3 permissions error
```bash
# Verify IAM user has S3FullAccess
# Check credentials in environment
printenv | grep AWS
```

## Performance Tips

1. **Cache frequently accessed data** - Use Redis
2. **Optimize S3 uploads** - Use multipart upload for large files
3. **Monitor CloudWatch** - Set alarms for high CPU/memory
4. **Use RDS read replicas** - For database scalability
5. **Enable S3 Transfer Acceleration** - For faster uploads
6. **Setup CloudFront** - CDN for static content

## Backup Strategy

```bash
# Automated S3 backup
aws s3 sync s3://your-bucket s3://backup-bucket --delete

# Database backup
pg_dump dbname > backup.sql
aws s3 cp backup.sql s3://your-bucket/backups/
```

---

For more information:
- [AWS Documentation](https://docs.aws.amazon.com)
- [Heroku Documentation](https://devcenter.heroku.com)
- [Docker Documentation](https://docs.docker.com)
