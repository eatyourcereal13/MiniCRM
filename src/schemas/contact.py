from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class ContactStatus(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    PENDING = "pending"
    CLOSED = "closed"


class ContactBase(BaseModel):
    external_id: str = Field(..., description="Уникальный идентификатор лида (телефон, email и т.д.)")
    source_id: int
    message: Optional[str] = None


class ContactCreate(ContactBase):
    pass


class ContactInDB(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int]
    status: ContactStatus
    created_at: datetime
    assigned_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ContactResponse(BaseModel):
    contact_id: int
    lead_id: int
    operator_id: Optional[int]
    status: ContactStatus
    message: str