import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    aws_region: str = os.getenv("AWS_REGION", "eu-central-1")
    s3_bucket: str = os.getenv("S3_BUCKET", "")
    dynamodb_endpoint_url: str | None = os.getenv("DYNAMODB_ENDPOINT_URL") or None
    aws_profile: str | None = os.getenv("AWS_PROFILE") or None

settings = Settings()
