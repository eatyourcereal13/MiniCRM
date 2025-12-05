from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class OperatorSourceBase(BaseModel):
    source_id: int
    weight: int = Field(ge=1, le=100, default=1)
    is_active: bool = True


class OperatorBase(BaseModel):
    name: str
    is_active: bool = True
    max_active_leads: int = Field(ge=1, default=10)


class OperatorCreate(OperatorBase):
    pass


class OperatorUpdate(OperatorBase):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    max_active_leads: Optional[int] = None


class OperatorInDB(OperatorBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class OperatorWithStats(OperatorInDB):
    current_active_leads: int = 0
    total_assigned_leads: int = 0


class OperatorWithSources(OperatorInDB):
    operator_sources: List[OperatorSourceBase] = []