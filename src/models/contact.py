from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum, Index
from sqlalchemy.orm import relationship
import enum

from src.models.base import BaseModel


class ContactStatus(enum.Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    PENDING = "pending"
    CLOSED = "closed"


class Contact(BaseModel):
    lead_id = Column(Integer, ForeignKey("lead.id", ondelete="CASCADE"), nullable=False)
    source_id = Column(Integer, ForeignKey("source.id", ondelete="CASCADE"), nullable=False)
    operator_id = Column(Integer, ForeignKey("operator.id", ondelete="SET NULL"), nullable=True)
    
    status = Column(Enum(ContactStatus), default=ContactStatus.NEW, nullable=False)
    assigned_at = Column(DateTime, nullable=True)
    
    # == ОТНОШЕНИЯ ==
    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")
    
    __table_args__ = (
        Index('idx_contact_lead_id', 'lead_id'),
        Index('idx_contact_status', 'status'),
        Index('idx_contact_assigned_at', 'assigned_at'),
    )