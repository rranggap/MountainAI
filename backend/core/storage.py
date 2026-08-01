import os
import uuid
import boto3
from urllib.parse import urlparse
from botocore.client import Config
from backend.core.lifecycle.settings import settings

def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.MINIO_ENDPOINT,
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        config=Config(signature_version="s3v4"),
    )

def ensure_bucket_exists():
    client = get_s3_client()
    bucket = settings.MINIO_BUCKET_NAME
    try:
        client.head_bucket(Bucket=bucket)
    except Exception:
        try:
            client.create_bucket(Bucket=bucket)
        except Exception as e:
            # We fail silently or log in case bucket exists but credentials are read-only
            pass

def parse_s3_uri(s3_uri: str) -> tuple[str, str]:
    if not s3_uri.startswith("s3://"):
        raise ValueError(f"Invalid S3 URI: {s3_uri}")
    parsed = urlparse(s3_uri)
    bucket = parsed.netloc
    key = parsed.path.lstrip('/')
    return bucket, key

def upload_file_to_s3(local_path: str, extension: str = ".mp4") -> str:
    """
    Uploads a local file to S3 and returns the s3:// URI.
    Uses a random UUID as key.
    """
    ensure_bucket_exists()
    client = get_s3_client()
    bucket = settings.MINIO_BUCKET_NAME
    
    # Generate UUID key
    key = f"{uuid.uuid4()}{extension}"
    
    client.upload_file(local_path, bucket, key)
    return f"s3://{bucket}/{key}"

def download_file_from_s3(s3_uri: str, local_path: str):
    """
    Downloads a file from S3 URI to local_path.
    """
    client = get_s3_client()
    bucket, key = parse_s3_uri(s3_uri)
    
    # Ensure directory of local_path exists
    dir_name = os.path.dirname(local_path)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
        
    client.download_file(bucket, key, local_path)