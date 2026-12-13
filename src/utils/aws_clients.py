import boto3
from src.utils.config import settings

def session():
    kwargs = {"region_name": settings.aws_region}
    if settings.aws_profile:
        kwargs["profile_name"] = settings.aws_profile
    return boto3.Session(**kwargs)

def dynamodb_resource():
    kwargs = {}
    if settings.dynamodb_endpoint_url:
        kwargs["endpoint_url"] = settings.dynamodb_endpoint_url
    return session().resource("dynamodb", **kwargs)

def dynamodb_client():
    kwargs = {}
    if settings.dynamodb_endpoint_url:
        kwargs["endpoint_url"] = settings.dynamodb_endpoint_url
    return session().client("dynamodb", **kwargs)

def s3_client():
    return session().client("s3")
