import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    
    # AWS Configuration
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    AWS_S3_BUCKET = os.getenv('AWS_S3_BUCKET', 'cloud-storage-bucket')
    AWS_S3_PRIMARY_REGION = os.getenv('AWS_S3_PRIMARY_REGION', 'us-east-1')
    AWS_S3_BACKUP_REGION = os.getenv('AWS_S3_BACKUP_REGION', 'us-west-2')
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///cloud_storage.db')
    
    # JWT Configuration
    JWT_SECRET = os.getenv('JWT_SECRET', 'jwt-secret-key-change-in-production')
    JWT_EXPIRATION = 3600  # 1 hour
    
    # Flask Configuration
    JSON_SORT_KEYS = False

class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False

class TestingConfig(Config):
    """Testing environment configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'
