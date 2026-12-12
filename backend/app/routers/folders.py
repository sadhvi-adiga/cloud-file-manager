from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Folder, User
from app.schemas.folder import (
    FolderCreate,
    FolderUpdate,
    FolderResponse
)


router = APIRouter(prefix="/folders", tags=["Folders"])


@router.post("/", response_model=FolderResponse, status_code=201)
def create_folder(
    data: FolderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if data.parent_id is not None:
        parent = db.get(Folder, data.parent_id)

        if not parent or parent.owner_id != current_user.id:
            raise HTTPException(
                status_code=404,
                detail="Parent folder not found"
            )

    folder = Folder(
        name=data.name,
        owner_id=current_user.id,
        parent_id=data.parent_id
    )

    db.add(folder)
    db.commit()
    db.refresh(folder)

    return folder


@router.get("/", response_model=list[FolderResponse])
def get_folders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(Folder).where(Folder.owner_id == current_user.id)
    ).all()


@router.get("/{folder_id}", response_model=FolderResponse)
def get_folder(
    folder_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    folder = db.get(Folder, folder_id)

    if not folder or folder.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Folder not found")

    return folder


@router.patch("/{folder_id}", response_model=FolderResponse)
def update_folder(
    folder_id: int,
    data: FolderUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    folder = db.get(Folder, folder_id)

    if not folder or folder.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Folder not found")

    updates = data.model_dump(exclude_unset=True)

    if "parent_id" in updates and updates["parent_id"] is not None:
        parent = db.get(Folder, updates["parent_id"])

        if not parent or parent.owner_id != current_user.id:
            raise HTTPException(status_code=404, detail="Parent folder not found")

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
def delete_folder(
    folder_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    folder = db.get(Folder, folder_id)

    if not folder or folder.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Folder not found")

    db.execute(delete(Folder).where(Folder.id == folder_id))
    db.commit()