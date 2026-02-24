# Environment Variables Setup Guide

This file explains how to configure the `.env` file for the Cloud Storage Manager.

## Prerequisites

Before running the application, you need to:
1. Create AWS account and IAM user (see [AWS_SETUP.md](AWS_SETUP.md))
2. Create S3 buckets with versioning enabled
3. Create `.env` file in the `backend/` directory

## Configuration Variables

### Flask Configuration

```
SECRET_KEY=your-secret-key-change-in-production
```
- Used for Flask session management
- Change to a random string in production
- Generate: `python -c "import secrets; print(secrets.token_urlsafe(32))"`

### JWT Configuration

```
JWT_SECRET=jwt-secret-key-change-in-production
```
- Used to sign JWT tokens
- Must be different from SECRET_KEY
- Change in production

### AWS Configuration

```
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
```
- Get these from IAM user credentials (see AWS_SETUP.md)
- **Never commit these to version control**
- Rotate keys every 90 days

```
AWS_REGION=us-east-1
AWS_S3_BUCKET=cloud-storage-bucket-prod
AWS_S3_PRIMARY_REGION=us-east-1
AWS_S3_BACKUP_REGION=us-west-2
```

- `AWS_REGION`: Default region for AWS operations
- `AWS_S3_BUCKET`: Your primary S3 bucket name (globally unique)
- `AWS_S3_PRIMARY_REGION`: Region for primary bucket (us-east-1 recommended)
- `AWS_S3_BACKUP_REGION`: Region for backup bucket (us-west-2 recommended for high availability)

### Database Configuration

```
DATABASE_URL=sqlite:///cloud_storage.db
```

- `sqlite:///cloud_storage.db` for development (SQLite)
- `postgresql://user:password@localhost/dbname` for production (PostgreSQL)
- Database will auto-initialize on first run

### Flask Environment

```
FLASK_ENV=development
```

Options:
- `development` - Debug mode ON, auto-reload enabled
- `production` - Debug mode OFF, no auto-reload
- `testing` - Use in-memory database

## Step-by-Step Setup

### 1. Create .env File

```bash
cd backend
touch .env  # On Linux/Mac
# OR
notepad .env  # On Windows
```

### 2. Copy Configuration Template

```
SECRET_KEY=dev-secret-key-12345
JWT_SECRET=jwt-secret-key-67890
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=us-east-1
AWS_S3_BUCKET=cloud-storage-bucket-prod
AWS_S3_PRIMARY_REGION=us-east-1
AWS_S3_BACKUP_REGION=us-west-2
DATABASE_URL=sqlite:///cloud_storage.db
FLASK_ENV=development
```

### 3. Add Your AWS Credentials

1. Go to [AWS IAM Console](https://console.aws.amazon.com/iam/)
2. Select **Users** → Your user
3. Click **Security credentials** tab
4. Click **Create access key**
5. Copy the Access Key ID and Secret Access Key
6. Replace in `.env` file

### 4. Add Your S3 Bucket Names

1. Go to [S3 Console](https://s3.console.aws.amazon.com/)
2. Note your bucket names
3. Replace in `.env`

## Security Best Practices

### DO:
- ✅ Use strong random secrets
- ✅ Rotate AWS credentials every 90 days
- ✅ Use different keys for dev/prod
- ✅ Add `.env` to `.gitignore`
- ✅ Use environment variables in production
- ✅ Enable MFA on AWS account
- ✅ Use IAM roles instead of long-term keys

### DON'T:
- ❌ Commit `.env` file to Git
- ❌ Use same key for dev and production
- ❌ Share credentials via email/chat
- ❌ Use easy-to-guess secrets
- ❌ Hardcode credentials in code
- ❌ Leave secrets in logs
- ❌ Use root AWS account credentials

## Production Deployment

### AWS Secrets Manager (Recommended)

```python
import boto3

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return response['SecretString']
```

### Environment Variables (Docker/Kubernetes)

```yaml
env:
  - name: AWS_ACCESS_KEY_ID
    valueFrom:
      secretKeyRef:
        name: aws-credentials
        key: access_key
  - name: AWS_SECRET_ACCESS_KEY
    valueFrom:
      secretKeyRef:
        name: aws-credentials
        key: secret_key
```

### Heroku Deployment

```bash
heroku config:set AWS_ACCESS_KEY_ID=your_key
heroku config:set AWS_SECRET_ACCESS_KEY=your_secret
```

## Troubleshooting

### "Invalid AWS credentials"
- Verify credentials in `.env` are correct
- Check IAM user has S3FullAccess policy
- Ensure no leading/trailing spaces in values

### "No such file or directory: .env"
- Create `.env` file in `backend/` directory
- Not `.env.local` or other names

### Database error
- Check DATABASE_URL is correct
- Ensure SQLite file path is writable
- For PostgreSQL, verify database exists

### Port already in use
- Change port in `app.py`: `app.run(port=5001)`
- Or kill process using port 5000

## Example Configuration Files

### Development (.env.example)

```
FLASK_ENV=development
SECRET_KEY=dev-key-abc123
JWT_SECRET=dev-jwt-key-xyz789
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=wJal...
AWS_REGION=us-east-1
AWS_S3_BUCKET=my-dev-bucket
AWS_S3_PRIMARY_REGION=us-east-1
AWS_S3_BACKUP_REGION=us-west-2
DATABASE_URL=sqlite:///cloud_storage.db
```

### Production (.env.prod.example)

```
FLASK_ENV=production
SECRET_KEY=<RANDOM_PRODUCTION_KEY>
JWT_SECRET=<RANDOM_JWT_KEY>
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=wJal...
AWS_REGION=us-east-1
AWS_S3_BUCKET=my-prod-bucket
AWS_S3_PRIMARY_REGION=us-east-1
AWS_S3_BACKUP_REGION=us-west-2
DATABASE_URL=postgresql://user:pass@host:5432/dbname
```

## Quick Reference

| Variable | Default | Example | Required |
|----------|---------|---------|----------|
| SECRET_KEY | None | abc123xyz | ✅ |
| JWT_SECRET | None | jwt789 | ✅ |
| AWS_ACCESS_KEY_ID | None | AKIA... | ✅ |
| AWS_SECRET_ACCESS_KEY | None | wJal... | ✅ |
| AWS_S3_BUCKET | None | my-bucket | ✅ |
| AWS_S3_PRIMARY_REGION | us-east-1 | us-west-2 | ❌ |
| AWS_S3_BACKUP_REGION | us-west-2 | eu-west-1 | ❌ |
| DATABASE_URL | sqlite:/// | postgresql://... | ❌ |
| FLASK_ENV | development | production | ❌ |

---

For more information, see [AWS_SETUP.md](AWS_SETUP.md) and [README.md](../README.md)
