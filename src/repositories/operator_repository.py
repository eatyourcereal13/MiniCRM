from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func

from src.models.operator import Operator
from src.models.contact import Contact, ContactStatus
from src.repositories.base import BaseRepository


class OperatorRepository(BaseRepository[Operator]):
    def __init__(self, db: Session):
        super().__init__(Operator, db)
    
    def get_with_sources(self, id: int) -> Optional[Operator]:
        return (
            self.db.query(Operator)
            .options(joinedload(Operator.operator_sources))
            .filter(Operator.id == id)
            .first()
        )
    
    def get_active_operators(self) -> List[Operator]:
        return (
            self.db.query(Operator)
            .filter(Operator.is_active == True)
            .all()
        )
    
    def get_current_active_leads_count(self, operator_id: int) -> int:
        return (
            self.db.query(func.count(Contact.id))
            .filter(
                Contact.operator_id == operator_id,
                Contact.status.in_([ContactStatus.NEW, ContactStatus.IN_PROGRESS])
            )
            .scalar() or 0
        )
    
    def get_available_operators_for_source(
        self, 
        source_id: int, 
        min_weight: int = 1
    ) -> List[Operator]:
        """Получить доступных операторов для источника с учетом их нагрузки"""
        from models.operatorsource import OperatorSource
        
        subquery = (
            self.db.query(
                Contact.operator_id,
                func.count(Contact.id).label('active_count')
            )
            .filter(Contact.status.in_([ContactStatus.NEW, ContactStatus.IN_PROGRESS]))
            .group_by(Contact.operator_id)
            .subquery()
        )
        
        return (
            self.db.query(Operator)
            .join(OperatorSource, Operator.id == OperatorSource.operator_id)
            .outerjoin(subquery, Operator.id == subquery.c.operator_id)
            .filter(
                Operator.is_active == True,
                OperatorSource.source_id == source_id,
                OperatorSource.is_active == True,
                OperatorSource.weight >= min_weight,
                func.coalesce(subquery.c.active_count, 0) < Operator.max_active_leads
            )
            .all()
        )