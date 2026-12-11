from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Folder, User
from app.schemas.folder import FolderCreate, FolderUpdate, FolderResponse


router = APIRouter(prefix="/folders", tags=["Folders"])


@router.post("/", response_model=FolderResponse, status_code=201)
def create_folder(data: FolderCreate, db: Session = Depends(get_db)):
    owner = db.get(User, data.owner_id)

    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")

    if data.parent_id is not None:
        parent = db.get(Folder, data.parent_id)

        if not parent or parent.owner_id != data.owner_id:
            raise HTTPException(
                status_code=404,
                detail="Parent folder not found for this owner"
            )

    folder = Folder(**data.model_dump())

    db.add(folder)
    db.commit()
    db.refresh(folder)

    return folder


@router.get("/", response_model=list[FolderResponse])
def get_folders(
    owner_id: int,
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(Folder).where(Folder.owner_id == owner_id)
    ).all()


@router.get("/{folder_id}", response_model=FolderResponse)
def get_folder(folder_id: int, db: Session = Depends(get_db)):
    folder = db.get(Folder, folder_id)

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    return folder


@router.patch("/{folder_id}", response_model=FolderResponse)
def update_folder(
    folder_id: int,
    data: FolderUpdate,
    db: Session = Depends(get_db)
):
    folder = db.get(Folder, folder_id)

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    updates = data.model_dump(exclude_unset=True)

    if "parent_id" in updates and updates["parent_id"] is not None:
        parent = db.get(Folder, updates["parent_id"])

        if not parent or parent.owner_id != folder.owner_id:
            raise HTTPException(
                status_code=404,
                detail="Parent folder not found for this owner"
            )

        if parent.id == folder.id:
            raise HTTPException(
                status_code=400,
                detail="A folder cannot be its own parent"
            )

    for field, value in updates.items():
        setattr(folder, field, value)

    db.commit()
    db.refresh(folder)

    return folder


@router.delete("/{folder_id}", status_code=204)
def delete_folder(folder_id: int, db: Session = Depends(get_db)):
    folder = db.get(Folder, folder_id)

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    db.execute(delete(Folder).where(Folder.id == folder_id))
    db.commit()