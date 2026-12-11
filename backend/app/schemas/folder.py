from datetime import datetime
from pydantic import BaseModel, ConfigDict


class FolderCreate(BaseModel):
    name: str
    owner_id: int
    parent_id: int | None = None


class FolderUpdate(BaseModel):
    name: str | None = None
    parent_id: int | None = None


class FolderResponse(BaseModel):
    id: int
    name: str
    owner_id: int
    parent_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)