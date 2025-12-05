from sqlalchemy import Column, String, Boolean, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.schema import CheckConstraint

from src.models.base import BaseModel


class Operator(BaseModel):
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    max_active_leads = Column(Integer, default=10, nullable=False)
    
    # == ОТНОШЕНИЯ ==
    operator_sources = relationship("OperatorSource", back_populates="operator", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="operator")
    
    __table_args__ = (
        CheckConstraint('max_active_leads >= 0', name='check_max_active_leads_positive'),
    )