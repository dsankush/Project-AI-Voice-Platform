"""
Storage service for handling file uploads/downloads (recordings, etc.)
Supports AWS S3, local storage, etc.
"""
import boto3
from botocore.exceptions import ClientError
from utils.config import settings
from typing import Optional, BinaryIO
import os
import logging

logger = logging.getLogger(__name__)


class StorageService:
    """
    Storage service for managing files
    """
    
    def __init__(self):
        """Initialize storage service"""
        self.use_s3 = all([
            settings.AWS_ACCESS_KEY_ID,
            settings.AWS_SECRET_ACCESS_KEY,
            settings.S3_BUCKET_NAME
        ])
        
        if self.use_s3:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.S3_REGION
            )
            self.bucket_name = settings.S3_BUCKET_NAME
            logger.info("Storage service initialized with S3")
        else:
            # Use local storage
            self.local_storage_path = "/tmp/recordings"
            os.makedirs(self.local_storage_path, exist_ok=True)
            logger.info("Storage service initialized with local storage")
    
    def upload_file(
        self,
        file_content: bytes,
        file_name: str,
        folder: str = "recordings"
    ) -> str:
        """
        Upload file to storage
        
        Returns: File URL
        """
        file_key = f"{folder}/{file_name}"
        
        if self.use_s3:
            try:
                self.s3_client.put_object(
                    Bucket=self.bucket_name,
                    Key=file_key,
                    Body=file_content
                )
                
                # Generate URL
                url = f"https://{self.bucket_name}.s3.{settings.S3_REGION}.amazonaws.com/{file_key}"
                return url
            
            except ClientError as e:
                logger.error(f"Error uploading to S3: {e}")
                raise
        else:
            # Local storage
            file_path = os.path.join(self.local_storage_path, file_name)
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            return f"/storage/{file_name}"
    
    def download_file(self, file_url: str) -> bytes:
        """
        Download file from storage
        
        Returns: File content as bytes
        """
        if self.use_s3:
            # Extract key from URL
            file_key = file_url.split('.amazonaws.com/')[-1]
            
            try:
                response = self.s3_client.get_object(
                    Bucket=self.bucket_name,
                    Key=file_key
                )
                return response['Body'].read()
            
            except ClientError as e:
                logger.error(f"Error downloading from S3: {e}")
                raise
        else:
            # Local storage
            file_name = file_url.split('/')[-1]
            file_path = os.path.join(self.local_storage_path, file_name)
            
            with open(file_path, 'rb') as f:
                return f.read()
    
    def delete_file(self, file_url: str) -> bool:
        """
        Delete file from storage
        
        Returns: True if successful
        """
        if self.use_s3:
            file_key = file_url.split('.amazonaws.com/')[-1]
            
            try:
                self.s3_client.delete_object(
                    Bucket=self.bucket_name,
                    Key=file_key
                )
                return True
            
            except ClientError as e:
                logger.error(f"Error deleting from S3: {e}")
                return False
        else:
            # Local storage
            file_name = file_url.split('/')[-1]
            file_path = os.path.join(self.local_storage_path, file_name)
            
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                return True
            except Exception as e:
                logger.error(f"Error deleting local file: {e}")
                return False
    
    def get_presigned_url(
        self,
        file_url: str,
        expiration: int = 3600
    ) -> str:
        """
        Generate presigned URL for temporary access
        
        Args:
            file_url: File URL
            expiration: URL expiration time in seconds (default: 1 hour)
        
        Returns: Presigned URL
        """
        if self.use_s3:
            file_key = file_url.split('.amazonaws.com/')[-1]
            
            try:
                presigned_url = self.s3_client.generate_presigned_url(
                    'get_object',
                    Params={
                        'Bucket': self.bucket_name,
                        'Key': file_key
                    },
                    ExpiresIn=expiration
                )
                return presigned_url
            
            except ClientError as e:
                logger.error(f"Error generating presigned URL: {e}")
                raise
        else:
            # For local storage, just return the URL
            return file_url


# Create global instance
storage_service = StorageService()