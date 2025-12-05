from typing import List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func

from src.models.contact import Contact, ContactStatus
from src.repositories.base import BaseRepository


class ContactRepository(BaseRepository[Contact]):
    def __init__(self, db: Session):
        super().__init__(Contact, db)
    
    def get_contact_distribution_stats(self) -> List[Dict]:
        """Статистика распределения контактов по операторам и источникам"""
        return (
            self.db.query(
                Contact.source_id,
                Contact.operator_id,
                func.count(Contact.id).label('contact_count')
            )
            .group_by(Contact.source_id, Contact.operator_id)
            .all()
        )
    
    def get_pending_contacts(self) -> List[Contact]:
        """Получить контакты ожидающие распределения"""
        return (
            self.db.query(Contact)
            .filter(Contact.status == ContactStatus.PENDING)
            .all()
        )
    
    def get_operator_assignment_count(self, operator_id: int, source_id: int) -> int:
        """Получить количество назначений оператора для источника"""
        return (
            self.db.query(func.count(Contact.id))
            .filter(
                Contact.operator_id == operator_id,
                Contact.source_id == source_id
            )
            .scalar() or 0
        )