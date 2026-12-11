from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import File, Folder, User
from app.schemas.file import FileCreate, FileUpdate, FileResponse


router = APIRouter(prefix="/files", tags=["Files"])


@router.post("/", response_model=FileResponse, status_code=201)
def create_file(data: FileCreate, db: Session = Depends(get_db)):
    owner = db.get(User, data.owner_id)

    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")

    if data.folder_id is not None:
        folder = db.get(Folder, data.folder_id)

        if not folder or folder.owner_id != data.owner_id:
            raise HTTPException(
                status_code=404,
                detail="Folder not found for this owner"
            )

    file_record = File(**data.model_dump())

    db.add(file_record)
    db.commit()
    db.refresh(file_record)

    return file_record


@router.get("/", response_model=list[FileResponse])
def get_files(
    owner_id: int,
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(File).where(File.owner_id == owner_id)
    ).all()


@router.get("/{file_id}", response_model=FileResponse)
def get_file(file_id: int, db: Session = Depends(get_db)):
    file_record = db.get(File, file_id)

    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")

    return file_record


@router.patch("/{file_id}", response_model=FileResponse)
def update_file(
    file_id: int,
    data: FileUpdate,
    db: Session = Depends(get_db)
):
    file_record = db.get(File, file_id)

    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")

    updates = data.model_dump(exclude_unset=True)

    if "folder_id" in updates and updates["folder_id"] is not None:
        folder = db.get(Folder, updates["folder_id"])

        if not folder or folder.owner_id != file_record.owner_id:
            raise HTTPException(
                status_code=404,
                detail="Folder not found for this owner"
            )

    for field, value in updates.items():
        setattr(file_record, field, value)

    db.commit()
    db.refresh(file_record)

    return file_record


@router.delete("/{file_id}", status_code=204)
def delete_file(file_id: int, db: Session = Depends(get_db)):
    file_record = db.get(File, file_id)

    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")

    db.execute(delete(File).where(File.id == file_id))
    db.commit()