import sqlite3
import os
from datetime import datetime

DATABASE = 'cloud_storage.db'

def get_database_path():
    """Get database path, respecting Flask app config"""
    try:
        from flask import current_app
        if current_app and hasattr(current_app, 'config') and 'DATABASE' in current_app.config:
            return current_app.config['DATABASE']
    except:
        pass
    return DATABASE

def init_db():
    """Initialize database with required tables"""
    db_path = get_database_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Files table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            file_name TEXT NOT NULL,
            file_size INTEGER,
            s3_key TEXT UNIQUE NOT NULL,
            version INTEGER DEFAULT 1,
            mime_type TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_replicated BOOLEAN DEFAULT 0,
            is_backed_up BOOLEAN DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # File versions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS file_versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id INTEGER NOT NULL,
            version INTEGER NOT NULL,
            s3_key TEXT NOT NULL,
            file_size INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (file_id) REFERENCES files(id)
        )
    ''')
    
    # Backup records table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS backups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id INTEGER NOT NULL,
            backup_location TEXT NOT NULL,
            backup_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            backup_status TEXT DEFAULT 'completed',
            FOREIGN KEY (file_id) REFERENCES files(id)
        )
    ''')
    
    # Access logs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS access_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            file_id INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (file_id) REFERENCES files(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db():
    """Get database connection"""
    db_path = get_database_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

class User:
    @staticmethod
    def create(username, email, password_hash):
        """Create new user"""
        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return {'id': user_id, 'username': username, 'email': email}
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    @staticmethod
    def get_by_username(username):
        """Get user by username"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return user

class File:
    @staticmethod
    def create(user_id, file_name, file_size, s3_key, mime_type):
        """Create file record"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO files (user_id, file_name, file_size, s3_key, mime_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, file_name, file_size, s3_key, mime_type))
        conn.commit()
        file_id = cursor.lastrowid
        conn.close()
        return file_id
    
    @staticmethod
    def get_user_files(user_id):
        """Get all files for a user"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM files WHERE user_id = ? ORDER BY updated_at DESC
        ''', (user_id,))
        files = cursor.fetchall()
        conn.close()
        return files
    
    @staticmethod
    def get_by_id(file_id):
        """Get file by ID"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM files WHERE id = ?', (file_id,))
        file = cursor.fetchone()
        conn.close()
        return file
    
    @staticmethod
    def update_version(file_id, version):
        """Update file version"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE files SET version = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (version, file_id))
        conn.commit()
        conn.close()
    
    @staticmethod
    def delete(file_id):
        """Delete file record"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM files WHERE id = ?', (file_id,))
        conn.commit()
        conn.close()

class BackupRecord:
    @staticmethod
    def create(file_id, backup_location):
        """Create backup record"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO backups (file_id, backup_location)
            VALUES (?, ?)
        ''', (file_id, backup_location))
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_by_file_id(file_id):
        """Get backup records for a file"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM backups WHERE file_id = ? ORDER BY backup_timestamp DESC
        ''', (file_id,))
        backups = cursor.fetchall()
        conn.close()
        return backups
