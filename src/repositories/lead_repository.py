from typing import Optional
from sqlalchemy.orm import Session, joinedload

from src.models.lead import Lead
from src.repositories.base import BaseRepository


class LeadRepository(BaseRepository[Lead]):
    def __init__(self, db: Session):
        super().__init__(Lead, db)
    
    def get_by_external_id(self, external_id: str) -> Optional[Lead]:
        return (
            self.db.query(Lead)
            .filter(Lead.external_id == external_id)
            .first()
        )
    
    def get_with_contacts(self, id: int) -> Optional[Lead]:
        return (
            self.db.query(Lead)
            .options(joinedload(Lead.contacts))
            .filter(Lead.id == id)
            .first()
        )
    
    def get_or_create_by_external_id(self, external_id: str) -> Lead:
        lead = self.get_by_external_id(external_id)
        if not lead:
            lead = self.create({"external_id": external_id})
        return lead