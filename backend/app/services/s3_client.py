
import boto3

from app.config import settings


def get_s3_client():
    client_options = {
        "service_name": "s3",
        "region_name": settings.s3_region,
    }

    if settings.s3_endpoint_url:
        client_options["endpoint_url"] = settings.s3_endpoint_url

    if settings.aws_access_key_id and settings.aws_secret_access_key:
        client_options["aws_access_key_id"] = settings.aws_access_key_id
        client_options["aws_secret_access_key"] = settings.aws_secret_access_key

    return boto3.client(**client_options)
