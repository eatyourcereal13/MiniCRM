from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship

from src.models.base import BaseModel


class Source(BaseModel):
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    
    # == ОТНОШЕНИЯ ==
    operator_sources = relationship("OperatorSource", back_populates="source", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="source")