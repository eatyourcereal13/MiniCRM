from typing import List, Optional, Dict
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func

from src.models.source import Source
from src.models.operatorsource import OperatorSource
from src.models.contact import Contact
from src.repositories.base import BaseRepository


class SourceRepository(BaseRepository[Source]):
    def __init__(self, db: Session):
        super().__init__(Source, db)
    
    def get_with_operators(self, id: int) -> Optional[Source]:
        """Получить источник с операторами и их весами"""
        return (
            self.db.query(Source)
            .options(joinedload(Source.operator_sources))
            .filter(Source.id == id)
            .first()
        )
    
    def get_by_name(self, name: str) -> Optional[Source]:
        """Получить источник по имени"""
        return (
            self.db.query(Source)
            .filter(Source.name == name)
            .first()
        )
    
    def get_sources_with_stats(self) -> List[Dict]:
        """Получить источники со статистикой по обращениям"""
        subquery = (
            self.db.query(
                Contact.source_id,
                func.count(Contact.id).label('total_contacts'),
                func.sum(func.case((Contact.operator_id.is_not(None), 1), else_=0)).label('assigned_contacts')
            )
            .group_by(Contact.source_id)
            .subquery()
        )
        
        return (
            self.db.query(
                Source,
                func.coalesce(subquery.c.total_contacts, 0).label('total_contacts'),
                func.coalesce(subquery.c.assigned_contacts, 0).label('assigned_contacts')
            )
            .outerjoin(subquery, Source.id == subquery.c.source_id)
            .all()
        )
    
    def get_operators_for_source(self, source_id: int) -> List[Dict]:
        """Получить операторов для источника с их весами"""
        return (
            self.db.query(
                OperatorSource.operator_id,
                OperatorSource.weight,
                OperatorSource.is_active
            )
            .filter(OperatorSource.source_id == source_id)
            .all()
        )
    
    def update_source_operators(self, source_id: int, operators_data: List[Dict]) -> Source:
        """Обновить операторов для источника"""
        source = self.get(source_id)
        if not source:
            raise ValueError(f"Источник с ID {source_id} не найден")
        
        # == Удалить старые связи ==
        self.db.query(OperatorSource).filter(
            OperatorSource.source_id == source_id
        ).delete()
        
        # == Создать новые связи ==
        for op_data in operators_data:
            operator_source = OperatorSource(
                operator_id=op_data['operator_id'],
                source_id=source_id,
                weight=op_data['weight'],
                is_active=op_data.get('is_active', True)
            )
            self.db.add(operator_source)
        
        self.db.commit()
        self.db.refresh(source)
        return source
    
    def get_available_sources(self) -> List[Source]:
        """Получить источники, для которых есть активные операторы"""
        return (
            self.db.query(Source)
            .join(OperatorSource, Source.id == OperatorSource.source_id)
            .filter(OperatorSource.is_active == True)
            .distinct()
            .all()
        )