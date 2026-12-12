from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import File, Folder, User
from app.schemas.file import FileCreate, FileUpdate, FileResponse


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
        raise HTTPException(status_code=404, detail="File not found")

    db.execute(delete(File).where(File.id == file_id))
    db.commit()