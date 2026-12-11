from datetime import datetime
from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    email: str
    full_name: str | None = None


class UserUpdate(BaseModel):
    email: str | None = None
    full_name: str | None = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)