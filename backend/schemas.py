from datetime import datetime
from typing import Optional

from pydantic import BaseModel


# ---- Site schemas ----

class SiteCreate(BaseModel):
    name: str
    city: str
    technology: str


class SiteOut(BaseModel):
    id: int
    name: str
    city: str
    technology: str

    class Config:
        from_attributes = True


# ---- Alert schemas ----

class AlertCreate(BaseModel):
    title: str
    description: Optional[str] = None
    severity: str
    site_id: int


class AlertOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    severity: str
    status: str
    site_id: int
    assigned_to: Optional[int] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ---- User schemas ----

class UserCreate(BaseModel):
    name: str
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str



# ---- Comment schemas ----

class CommentCreate(BaseModel):
    message: str


class CommentOut(BaseModel):
    id: int
    alert_id: int
    user_id: int
    message: str
    created_at: datetime

    class Config:
        from_attributes = True