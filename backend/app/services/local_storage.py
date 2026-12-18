
from pathlib import Path
from uuid import uuid4
from app.services.storage_errors import UploadTooLargeError
from fastapi import UploadFile

from app.config import settings


BACKEND_DIR = Path(__file__).resolve().parents[2]

STORAGE_ROOT = (BACKEND_DIR / settings.storage_dir).resolve()




def _get_storage_backend():
    backend = settings.storage_backend.lower()

    if backend == "local":
        return None

    if backend == "s3":
        from app.services import s3_storage
        return s3_storage

    raise ValueError(
        f"Unsupported storage backend: {settings.storage_backend}"
    )


def get_storage_path(storage_key: str) -> Path:
    """
    Resolve a storage key to a local path.
    Prevent paths from escaping the storage directory.
    """
    root = STORAGE_ROOT.resolve()
    file_path = (root / storage_key).resolve()

    if not file_path.is_relative_to(root):
        raise ValueError("Invalid storage key")

    return file_path


async def save_upload(
    upload: UploadFile,
    owner_id: int
) -> tuple[str, int]:
    """
    Save an uploaded file using the configured storage backend.
    """
    backend = _get_storage_backend()

    if backend is not None:
        return await backend.save_upload(upload, owner_id)

    max_size_bytes = settings.max_upload_size_mb * 1024 * 1024

    storage_key = f"{owner_id}/{uuid4().hex}"
    destination = get_storage_path(storage_key)

    destination.parent.mkdir(parents=True, exist_ok=True)

    total_size = 0

    try:
        with destination.open("wb") as destination_file:
            while True:
                chunk = await upload.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > max_size_bytes:
                    raise UploadTooLargeError(
                        f"Maximum upload size is "
                        f"{settings.max_upload_size_mb} MB"
                    )

                destination_file.write(chunk)

    except Exception:
        if destination.exists():
            destination.unlink()
        raise

    return storage_key, total_size


def get_file_path(storage_key: str) -> Path:
    """
    Retrieve a file using the configured storage backend.
    """
    backend = _get_storage_backend()

    if backend is not None:
        return backend.download_from_s3(storage_key)

    file_path = get_storage_path(storage_key)

    if not file_path.is_file():
        raise FileNotFoundError("Stored file not found")

    return file_path


def delete_stored_file(storage_key: str) -> None:
    """
    Delete a file using the configured storage backend.
    """
    backend = _get_storage_backend()

    if backend is not None:
        backend.delete_from_s3(storage_key)
        return

    file_path = get_storage_path(storage_key)

    if file_path.exists():
        file_path.unlink()
