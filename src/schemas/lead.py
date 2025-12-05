from pydantic import BaseModel
from typing import List
from datetime import datetime
from src.schemas.contact import ContactInDB


class LeadBase(BaseModel):
    external_id: str


class LeadInDB(LeadBase):
    id: int
    created_at: datetime
    contacts: List[ContactInDB] = []
    
    class Config:
        from_attributes = True