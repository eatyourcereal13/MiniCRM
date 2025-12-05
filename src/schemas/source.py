from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class SourceOperatorBase(BaseModel):
    operator_id: int
    weight: int = Field(ge=1, le=100, default=1)
    is_active: bool = True


class SourceBase(BaseModel):
    name: str
    description: Optional[str] = None


class SourceCreate(SourceBase):
    pass


class SourceUpdate(SourceBase):
    name: Optional[str] = None
    description: Optional[str] = None


class SourceInDB(SourceBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class SourceWithOperators(SourceInDB):
    operators: List[SourceOperatorBase] = []