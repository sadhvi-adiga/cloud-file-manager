
from app.config import settings

from app.services import local_storage, s3_storage


def _get_storage_backend():
    backend = settings.storage_backend.lower()

    if backend == "local":
        return local_storage

    if backend == "s3":
        return s3_storage

    raise ValueError(
        f"Unsupported storage backend: {settings.storage_backend}"
    )


async def save_upload(upload, owner_id: int):
    storage = _get_storage_backend()

    return await storage.save_upload(upload, owner_id)


def get_file_path(storage_key: str):
    storage = _get_storage_backend()

    if storage is local_storage:
        return storage.get_file_path(storage_key)

    return storage.download_from_s3(storage_key)


def delete_stored_file(storage_key: str):
    storage = _get_storage_backend()

    if storage is local_storage:
        return storage.delete_stored_file(storage_key)

    return storage.delete_from_s3(storage_key)
