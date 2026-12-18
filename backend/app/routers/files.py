from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)
from app.database import get_db
from app.dependencies import get_current_user
from app.models import File, Folder, User
from app.schemas.file import FileCreate, FileUpdate, FileResponse

from pathlib import Path

from fastapi import UploadFile, File as UploadFileField
from fastapi import status
from app.services.storage import (
    save_upload,
    get_file_path,
    delete_stored_file,
)
from app.services.storage_errors import UploadTooLargeError
from fastapi.responses import FileResponse as FastAPIFileResponse



router = APIRouter(prefix="/files", tags=["Files"])


@router.post("/", response_model=FileResponse, status_code=201)
def create_file(
    data: FileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if data.folder_id is not None:
        folder = db.get(Folder, data.folder_id)

        if not folder or folder.owner_id != current_user.id:
            raise HTTPException(
                status_code=404,
                detail="Folder not found"
            )

    file_record = File(
        name=data.name,
        storage_key=data.storage_key,
        content_type=data.content_type,
        size_bytes=data.size_bytes,
        owner_id=current_user.id,
        folder_id=data.folder_id
    )

    db.add(file_record)
    db.commit()
    db.refresh(file_record)

    return file_record


@router.get("/", response_model=list[FileResponse])
def get_files(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(File).where(File.owner_id == current_user.id)
    ).all()



@router.post("/upload", response_model=FileResponse, status_code=201)
async def upload_file(
    uploaded_file: UploadFile = UploadFileField(...),
    folder_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if folder_id is not None:
        folder = db.get(Folder, folder_id)

        if not folder or folder.owner_id != current_user.id:
            raise HTTPException(
                status_code=404,
                detail="Folder not found"
            )

    original_filename = Path(
        uploaded_file.filename or "uploaded_file"
    ).name

    if not original_filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    storage_key = None

    try:
        storage_key, file_size = await save_upload(
            uploaded_file,
            current_user.id
        )

        file_record = File(
            name=original_filename,
            storage_key=storage_key,
            content_type=uploaded_file.content_type,
            size_bytes=file_size,
            owner_id=current_user.id,
            folder_id=folder_id
        )

        db.add(file_record)
        db.commit()
        db.refresh(file_record)

        return file_record

    except UploadTooLargeError as exc:
        raise HTTPException(
            status_code=413,
            detail=str(exc)
        )

    except Exception:
        db.rollback()

        logger.exception("File upload failed")

        if storage_key is not None:
            try:
                delete_stored_file(storage_key)
            except Exception:
                logger.exception(
                    "Failed to clean up uploaded object: %s",
                    storage_key,
                )

        raise HTTPException(
            status_code=500,
            detail="File upload failed",
            )

    finally:
        await uploaded_file.close()


@router.get("/{file_id}/download")
def download_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file_record = db.get(File, file_id)

    if not file_record or file_record.owner_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    try:
        file_path = get_file_path(file_record.storage_key)

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Stored file not found"
        )

    return FastAPIFileResponse(
        path=file_path,
        filename=file_record.name,
        media_type=file_record.content_type or "application/octet-stream"
    )


@router.get("/{file_id}", response_model=FileResponse)
def get_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file_record = db.get(File, file_id)

    if not file_record or file_record.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="File not found")

    return file_record


@router.patch("/{file_id}", response_model=FileResponse)
def update_file(
    file_id: int,
    data: FileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file_record = db.get(File, file_id)

    if not file_record or file_record.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="File not found")

    updates = data.model_dump(exclude_unset=True)

    if "folder_id" in updates and updates["folder_id"] is not None:
        folder = db.get(Folder, updates["folder_id"])

        if not folder or folder.owner_id != current_user.id:
            raise HTTPException(status_code=404, detail="Folder not found")

    for field, value in updates.items():
        setattr(file_record, field, value)

    db.commit()
    db.refresh(file_record)

    return file_record


@router.delete("/{file_id}", status_code=204)
def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file_record = db.get(File, file_id)

    if not file_record or file_record.owner_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    storage_key = file_record.storage_key

    db.delete(file_record)
    db.commit()

    try:
        delete_stored_file(storage_key)

    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Metadata deleted, but physical file cleanup failed"
        )