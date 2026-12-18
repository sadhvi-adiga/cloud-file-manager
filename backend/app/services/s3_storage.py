from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool

from app.config import settings
from app.services.s3_client import get_s3_client
from app.services.storage_errors import UploadTooLargeError


def _upload_to_s3(upload_file, storage_key, content_type):
    client = get_s3_client()

    client.upload_fileobj(
        upload_file,
        settings.s3_bucket_name,
        storage_key,
        ExtraArgs={
            "ContentType": content_type or "application/octet-stream"
        },
    )


async def save_upload(upload: UploadFile, owner_id: int) -> tuple[str, int]:
    max_size_bytes = settings.max_upload_size_mb * 1024 * 1024

    # Calculate the actual uploaded file size.
    upload.file.seek(0, 2)
    total_size = upload.file.tell()

    # Check the maximum upload size.
    if total_size > max_size_bytes:
        raise UploadTooLargeError(
            f"File size exceeds the maximum allowed limit of "
            f"{settings.max_upload_size_mb} MB"
        )

    # Reset the file pointer before uploading to S3.
    upload.file.seek(0)

    storage_key = f"{owner_id}/{uuid4().hex}"

    await run_in_threadpool(
        _upload_to_s3,
        upload.file,
        storage_key,
        upload.content_type,
    )

    return storage_key, total_size


def download_from_s3(storage_key: str) -> Path:
    client = get_s3_client()

    temporary_file = NamedTemporaryFile(delete=False)
    temporary_path = Path(temporary_file.name)
    temporary_file.close()

    try:
        client.download_file(
            settings.s3_bucket_name,
            storage_key,
            str(temporary_path),
        )
        return temporary_path
    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise


def delete_from_s3(storage_key: str) -> None:
    client = get_s3_client()

    client.delete_object(
        Bucket=settings.s3_bucket_name,
        Key=storage_key,
    )