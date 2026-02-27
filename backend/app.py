from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import tempfile
from dotenv import load_dotenv
from config import Config, DevelopmentConfig
from models import init_db, User, File, get_db
from auth import hash_password, verify_password, generate_token, token_required
from storage import S3Storage
import json
from io import BytesIO

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

# Configure CORS properly for development
cors_config = {
    "origins": ["http://localhost:8000", "http://localhost:3000", "http://127.0.0.1:8000"],
    "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    "allow_headers": ["Content-Type", "Authorization"]
}
CORS(app, resources={r"/api/*": cors_config})

# Initialize database within app context
with app.app_context():
    init_db()

# Initialize S3 storage
storage = S3Storage()

# ==================== AUTHENTICATION ENDPOINTS ====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'message': 'Missing required fields'}), 400
        
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        # Validate email format
        if '@' not in email or '.' not in email:
            return jsonify({'message': 'Invalid email format'}), 400
        
        # Validate password strength
        if len(password) < 6:
            return jsonify({'message': 'Password must be at least 6 characters'}), 400
        
        # Hash password
        password_hash = hash_password(password)
        
        # Create user
        user = User.create(username, email, password_hash)
        
        if not user:
            return jsonify({'message': 'User already exists'}), 409
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user
        }), 201
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user and return JWT token"""
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'message': 'Missing username or password'}), 400
        
        username = data.get('username')
        password = data.get('password')
        
        # Get user
        user = User.get_by_username(username)
        
        if not user:
            return jsonify({'message': 'Invalid credentials'}), 401
        
        # Verify password
        if not verify_password(password, user['password_hash']):
            return jsonify({'message': 'Invalid credentials'}), 401
        
        # Generate token
        token = generate_token(user['id'], user['username'])
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user['email']
            }
        }), 200
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ==================== FILE MANAGEMENT ENDPOINTS ====================

@app.route('/api/files/upload', methods=['POST'])
@token_required
def upload_file(user):
    """Upload a file to cloud storage"""
    try:
        user_id = user['id']
        
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'message': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'message': 'No file selected'}), 400
        
        # Save file temporarily using tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            temp_path = tmp_file.name
            file.save(temp_path)
        
        # Upload to S3
        file_id = storage.upload_file(temp_path, user_id, file.filename)
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        if not file_id:
            return jsonify({'message': 'Failed to upload file'}), 500
        
        return jsonify({
            'message': 'File uploaded successfully',
            'file_id': file_id,
            'filename': file.filename
        }), 201
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/files/list', methods=['GET'])
@token_required
def list_files(user):
    """List all files for the user"""
    try:
        user_id = user['id']
        
        files = File.get_user_files(user_id)
        
        files_list = []
        for file in files:
            files_list.append({
                'id': file['id'],
                'filename': file['file_name'],
                'size': file['file_size'],
                'version': file['version'],
                'uploaded_at': file['uploaded_at'],
                'is_replicated': file['is_replicated'],
                'is_backed_up': file['is_backed_up'],
                'mime_type': file['mime_type']
            })
        
        return jsonify({
            'message': 'Files retrieved successfully',
            'files': files_list,
            'total': len(files_list)
        }), 200
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/files/<int:file_id>/download', methods=['GET'])
@token_required
def download_file(user, file_id):
    """Download a file from cloud storage"""
    try:
        user_id = user['id']
        
        file_record = File.get_by_id(file_id)
        if not file_record or file_record['user_id'] != user_id:
            return jsonify({'message': 'File not found'}), 404
        
        # Download from S3
        file_content = storage.download_file(file_id, user_id)
        
        if not file_content:
            return jsonify({'message': 'Failed to download file'}), 500
        
        # Return file
        return send_file(
            BytesIO(file_content),
            download_name=file_record['file_name'],
            as_attachment=True,
            mimetype=file_record['mime_type']
        ), 200
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/files/<int:file_id>/delete', methods=['DELETE'])
@token_required
def delete_file(user, file_id):
    """Delete a file from cloud storage"""
    try:
        user_id = user['id']
        
        file_record = File.get_by_id(file_id)
        if not file_record or file_record['user_id'] != user_id:
            return jsonify({'message': 'File not found'}), 404
        
        # Delete from S3
        if storage.delete_file(file_id, user_id):
            return jsonify({
                'message': 'File deleted successfully',
                'file_id': file_id
            }), 200
        else:
            return jsonify({'message': 'Failed to delete file'}), 500
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ==================== VERSIONING ENDPOINTS ====================

@app.route('/api/files/<int:file_id>/upload-version', methods=['POST'])
@token_required
def upload_new_version(user, file_id):
    """Upload a new version of an existing file"""
    try:
        user_id = user['id']
        
        file_record = File.get_by_id(file_id)
        if not file_record or file_record['user_id'] != user_id:
            return jsonify({'message': 'File not found'}), 404
        
        if 'file' not in request.files:
            return jsonify({'message': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'message': 'No file selected'}), 400
        
        # Save file temporarily using tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            temp_path = tmp_file.name
            file.save(temp_path)
        
        # Upload new version to S3
        if storage.upload_new_version(file_id, temp_path, user_id):
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            updated_file = File.get_by_id(file_id)
            
            return jsonify({
                'message': 'New version uploaded successfully',
                'file_id': file_id,
                'new_version': updated_file['version']
            }), 201
        else:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return jsonify({'message': 'Failed to upload new version'}), 500
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/files/<int:file_id>/versions', methods=['GET'])
@token_required
def get_versions(user, file_id):
    """Get all versions of a file"""
    try:
        user_id = user['id']
        
        file_record = File.get_by_id(file_id)
        if not file_record or file_record['user_id'] != user_id:
            return jsonify({'message': 'File not found'}), 404
        
        versions = storage.list_file_versions(file_id, user_id)
        
        return jsonify({
            'message': 'Versions retrieved successfully',
            'file_id': file_id,
            'filename': file_record['file_name'],
            'current_version': file_record['version'],
            'versions': versions
        }), 200
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/files/<int:file_id>/restore/<int:version>', methods=['POST'])
@token_required
def restore_version(user, file_id, version):
    """Restore a specific version of a file"""
    try:
        user_id = user['id']
        
        file_record = File.get_by_id(file_id)
        if not file_record or file_record['user_id'] != user_id:
            return jsonify({'message': 'File not found'}), 404
        
        if version > file_record['version'] or version < 1:
            return jsonify({'message': 'Invalid version number'}), 400
        
        if storage.restore_version(file_id, user_id, version):
            updated_file = File.get_by_id(file_id)
            
            return jsonify({
                'message': 'Version restored successfully',
                'file_id': file_id,
                'restored_from_version': version,
                'current_version': updated_file['version']
            }), 200
        else:
            return jsonify({'message': 'Failed to restore version'}), 500
    
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ==================== HEALTH CHECK ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'OK', 'message': 'Server is running'}), 200

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'message': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'message': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
