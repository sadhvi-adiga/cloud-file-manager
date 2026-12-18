
import boto3

from app.config import settings


def create_bucket():
    client = boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        region_name=settings.s3_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
    )

    bucket_name = settings.s3_bucket_name

    if not bucket_name:
        raise ValueError("S3_BUCKET_NAME is not configured")

    existing_buckets = client.list_buckets()["Buckets"]

    if any(bucket["Name"] == bucket_name for bucket in existing_buckets):
        print(f"Bucket already exists: {bucket_name}")
        return

    client.create_bucket(
    Bucket=bucket_name,
    CreateBucketConfiguration={
        "LocationConstraint": settings.s3_region
    }
    )

    print(f"Created bucket: {bucket_name}")


if __name__ == "__main__":
    create_bucket()
