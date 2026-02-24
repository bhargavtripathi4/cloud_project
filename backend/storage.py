import boto3
import os
from botocore.exceptions import ClientError
from config import Config
from models import File, BackupRecord

class S3Storage:
    """AWS S3 Storage Manager with backup and replication"""
    
    def __init__(self):
        self.primary_region = Config.AWS_S3_PRIMARY_REGION
        self.backup_region = Config.AWS_S3_BACKUP_REGION
        self.bucket = Config.AWS_S3_BUCKET
        
        # Initialize S3 clients for primary and backup regions
        self.s3_primary = boto3.client(
            's3',
            region_name=self.primary_region,
            aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY
        )
        
        self.s3_backup = boto3.client(
            's3',
            region_name=self.backup_region,
            aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY
        )
    
    def upload_file(self, file_path, user_id, file_name):
        """
        Upload file to S3 with versioning
        Returns file_id on success, None on failure
        """
        try:
            # Create versioned S3 key
            s3_key = f"users/{user_id}/{file_name}"
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Determine MIME type
            mime_type = 'application/octet-stream'
            if file_name.endswith('.pdf'):
                mime_type = 'application/pdf'
            elif file_name.endswith('.txt'):
                mime_type = 'text/plain'
            elif file_name.endswith('.jpg') or file_name.endswith('.jpeg'):
                mime_type = 'image/jpeg'
            elif file_name.endswith('.png'):
                mime_type = 'image/png'
            
            # Upload to primary region
            with open(file_path, 'rb') as f:
                self.s3_primary.put_object(
                    Bucket=self.bucket,
                    Key=s3_key,
                    Body=f,
                    Metadata={'user_id': str(user_id), 'original_name': file_name}
                )
            
            # Create file record in database
            file_id = File.create(user_id, file_name, file_size, s3_key, mime_type)
            
            # Automatically replicate to backup region
            self.replicate_file(file_id, user_id, file_name)
            
            # Create backup
            self.create_backup(file_id, user_id, file_name)
            
            return file_id
        
        except ClientError as e:
            print(f"Error uploading file: {e}")
            return None
    
    def replicate_file(self, file_id, user_id, file_name):
        """
        Replicate file from primary to backup region
        """
        try:
            s3_key = f"users/{user_id}/{file_name}"
            
            # Copy object from primary to backup region
            copy_source = {'Bucket': self.bucket, 'Key': s3_key}
            self.s3_backup.copy_object(
                CopySource=copy_source,
                Bucket=self.bucket,
                Key=f"{s3_key}",
                Metadata={'replicated': 'true', 'original_region': self.primary_region}
            )
            
            print(f"File {file_id} replicated to {self.backup_region}")
            return True
        
        except ClientError as e:
            print(f"Error replicating file: {e}")
            return False
    
    def create_backup(self, file_id, user_id, file_name):
        """
        Create backup of file in a separate backup location
        """
        try:
            s3_key = f"users/{user_id}/{file_name}"
            backup_key = f"backups/{user_id}/{file_name}-backup"
            
            # Copy object to backup location
            copy_source = {'Bucket': self.bucket, 'Key': s3_key}
            self.s3_primary.copy_object(
                CopySource=copy_source,
                Bucket=self.bucket,
                Key=backup_key,
                Metadata={'backup': 'true'}
            )
            
            # Record backup in database
            BackupRecord.create(file_id, backup_key)
            
            print(f"Backup created for file {file_id}")
            return True
        
        except ClientError as e:
            print(f"Error creating backup: {e}")
            return False
    
    def download_file(self, file_id, user_id):
        """
        Download file from S3
        Returns file content on success, None on failure
        """
        try:
            file_record = File.get_by_id(file_id)
            if not file_record or file_record['user_id'] != user_id:
                return None
            
            s3_key = file_record['s3_key']
            
            # Get object from S3
            response = self.s3_primary.get_object(Bucket=self.bucket, Key=s3_key)
            file_content = response['Body'].read()
            
            return file_content
        
        except ClientError as e:
            print(f"Error downloading file: {e}")
            return None
    
    def delete_file(self, file_id, user_id):
        """
        Delete file and its backups/replications
        """
        try:
            file_record = File.get_by_id(file_id)
            if not file_record or file_record['user_id'] != user_id:
                return False
            
            s3_key = file_record['s3_key']
            backup_key = f"backups/{user_id}/{file_record['file_name']}-backup"
            
            # Delete from primary region
            self.s3_primary.delete_object(Bucket=self.bucket, Key=s3_key)
            
            # Delete from backup region
            self.s3_backup.delete_object(Bucket=self.bucket, Key=s3_key)
            
            # Delete backup
            self.s3_primary.delete_object(Bucket=self.bucket, Key=backup_key)
            
            # Delete from database
            File.delete(file_id)
            
            return True
        
        except ClientError as e:
            print(f"Error deleting file: {e}")
            return False
    
    def upload_new_version(self, file_id, file_path, user_id):
        """
        Upload a new version of an existing file
        """
        try:
            file_record = File.get_by_id(file_id)
            if not file_record or file_record['user_id'] != user_id:
                return False
            
            file_name = file_record['file_name']
            s3_key = f"users/{user_id}/{file_name}"
            
            # Get current version
            current_version = file_record['version']
            new_version = current_version + 1
            
            # Create versioned key for old version
            old_versioned_key = f"{s3_key}.v{current_version}"
            
            # Copy current version to versioned backup
            copy_source = {'Bucket': self.bucket, 'Key': s3_key}
            self.s3_primary.copy_object(
                CopySource=copy_source,
                Bucket=self.bucket,
                Key=old_versioned_key,
                Metadata={'version': str(current_version)}
            )
            
            # Upload new version
            file_size = os.path.getsize(file_path)
            with open(file_path, 'rb') as f:
                self.s3_primary.put_object(
                    Bucket=self.bucket,
                    Key=s3_key,
                    Body=f,
                    Metadata={'user_id': str(user_id), 'original_name': file_name, 'version': str(new_version)}
                )
            
            # Update database
            File.update_version(file_id, new_version)
            
            # Replicate new version
            self.replicate_file(file_id, user_id, file_name)
            
            # Create backup of new version
            self.create_backup(file_id, user_id, file_name)
            
            return True
        
        except ClientError as e:
            print(f"Error uploading new version: {e}")
            return False
    
    def list_file_versions(self, file_id, user_id):
        """
        List all versions of a file
        """
        try:
            file_record = File.get_by_id(file_id)
            if not file_record or file_record['user_id'] != user_id:
                return []
            
            file_name = file_record['file_name']
            s3_key = f"users/{user_id}/{file_name}"
            versions = []
            
            # Get current version
            versions.append({
                'version': file_record['version'],
                'key': s3_key,
                'uploaded_at': file_record['updated_at']
            })
            
            # List versioned files
            for v in range(1, file_record['version']):
                versioned_key = f"{s3_key}.v{v}"
                try:
                    self.s3_primary.head_object(Bucket=self.bucket, Key=versioned_key)
                    versions.append({
                        'version': v,
                        'key': versioned_key,
                        'uploaded_at': None
                    })
                except ClientError:
                    pass
            
            return versions
        
        except Exception as e:
            print(f"Error listing versions: {e}")
            return []
    
    def restore_version(self, file_id, user_id, version):
        """
        Restore a specific version of a file
        """
        try:
            file_record = File.get_by_id(file_id)
            if not file_record or file_record['user_id'] != user_id:
                return False
            
            file_name = file_record['file_name']
            current_version = file_record['version']
            s3_key = f"users/{user_id}/{file_name}"
            
            if version == current_version:
                return True  # Already at this version
            
            # Save current as new version
            old_versioned_key = f"{s3_key}.v{current_version}"
            copy_source = {'Bucket': self.bucket, 'Key': s3_key}
            self.s3_primary.copy_object(
                CopySource=copy_source,
                Bucket=self.bucket,
                Key=old_versioned_key
            )
            
            # Restore requested version
            versioned_key = f"{s3_key}.v{version}"
            copy_source = {'Bucket': self.bucket, 'Key': versioned_key}
            self.s3_primary.copy_object(
                CopySource=copy_source,
                Bucket=self.bucket,
                Key=s3_key
            )
            
            # Update database
            File.update_version(file_id, current_version + 1)
            
            return True
        
        except ClientError as e:
            print(f"Error restoring version: {e}")
            return False
