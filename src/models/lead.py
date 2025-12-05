from sqlalchemy import Column, String, Index
from sqlalchemy.orm import relationship

from src.models.base import BaseModel


class Lead(BaseModel):
    external_id = Column(String(255), nullable=False, unique=True)
    
    # == ОТНОШЕНИЯ ==
    contacts = relationship("Contact", back_populates="lead", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_lead_external_id', 'external_id'),
    )