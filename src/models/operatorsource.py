from sqlalchemy.orm import relationship
from sqlalchemy import Index

# == это все нужно для промежуточной таблицы
from sqlalchemy import Table, Column, Integer, ForeignKey, Boolean
from src.core.database import Base

class OperatorSource(Base):
    __tablename__ = "operatorsource"
    
    id = Column(Integer, primary_key=True, index=True)
    operator_id = Column(Integer, ForeignKey("operator.id", ondelete="CASCADE"), nullable=False)
    source_id = Column(Integer, ForeignKey("source.id", ondelete="CASCADE"), nullable=False)
    weight = Column(Integer, default=1, nullable=False)
    is_active = Column(Boolean, default=True)
    
    # == ОТНОШЕНИЯ ==
    operator = relationship("Operator", back_populates="operator_sources")
    source = relationship("Source", back_populates="operator_sources")
    
    __table_args__ = (
        Index('idx_operatorsource_unique', 'operator_id', 'source_id', unique=True),
    )