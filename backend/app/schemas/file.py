from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class FileCreate(BaseModel):
    name: str
    storage_key: str
    content_type: str | None = None
    size_bytes: int = Field(ge=0)
    owner_id: int
    folder_id: int | None = None


class FileUpdate(BaseModel):
    name: str | None = None
    folder_id: int | None = None


class FileResponse(BaseModel):
    id: int
    name: str
    storage_key: str
    content_type: str | None
    size_bytes: int
    owner_id: int
    folder_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)