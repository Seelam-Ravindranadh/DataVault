import boto3
from botocore.exceptions import ClientError
from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class S3Connector:
    def __init__(self) -> None:
        self.client = boto3.client("s3", region_name=settings.AWS_REGION)
        self.bucket = settings.S3_BUCKET_NAME

    def upload_file(self, local_path: str, s3_key: str) -> str:
        try:
            self.client.upload_file(local_path, self.bucket, s3_key)
            uri = f"s3://{self.bucket}/{s3_key}"
            logger.info(f"Uploaded file to {uri}")
            return uri
        except ClientError as exc:
            logger.error(f"S3 upload failed for {s3_key}: {exc}")
            raise
