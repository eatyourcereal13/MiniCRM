from datetime import datetime
from sqlalchemy.orm import Session

from src.models.contact import ContactStatus
from src.repositories.lead_repository import LeadRepository
from src.repositories.contact_repository import ContactRepository
from src.repositories.source_repository import SourceRepository
from src.services.distribution_service import DistributionService
from src.schemas.contact import ContactCreate, ContactResponse


class ContactService:
    """Сервис для работы с контактами"""
    
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.contact_repo = ContactRepository(db)
        self.source_repo = SourceRepository(db)
        self.distribution_service = DistributionService(db)
    
    def create_contact(self, contact_in: ContactCreate) -> ContactResponse:
        """
        Создать новое обращение и распределить оператора
        
        Шаги:
        1. Найти или создать лида по external_id
        2. Проверить существование источника
        3. Выбрать оператора по алгоритму распределения
        4. Создать контакт
        """
        
        # == Найти или создать лида ==
        lead = self.lead_repo.get_or_create_by_external_id(contact_in.external_id)
        
        # 2. Проверить существование источника
        source = self.source_repo.get(contact_in.source_id)
        if not source:
            raise ValueError(f"Источник с ID {contact_in.source_id} не найден")
        
        # == Выбрать оператора ==
        operator_id = self.distribution_service.assign_operator(contact_in.source_id)
        
        # == Создать контакт ==
        contact_data = {
            'lead_id': lead.id,
            'source_id': contact_in.source_id,
            'operator_id': operator_id,
            'status': ContactStatus.NEW if operator_id else ContactStatus.PENDING
        }
        
        if operator_id:
            contact_data['assigned_at'] = datetime.now()
        
        contact = self.contact_repo.create(contact_data)
        
        return ContactResponse(
            contact_id=contact.id,
            lead_id=lead.id,
            operator_id=operator_id,
            status=contact.status,
            message="Обращение успешно создано" + 
                   (f", назначен оператор {operator_id}" if operator_id else ", оператор не найден")
        )
    
    def reassign_pending_contacts(self) -> int:
        """Перераспределить контакты в статусе PENDING"""
        pending_contacts = self.contact_repo.get_pending_contacts()
        reassigned_count = 0
        
        for contact in pending_contacts:
            operator_id = self.distribution_service.assign_operator(contact.source_id)
            
            if operator_id:
                contact.operator_id = operator_id
                contact.status = ContactStatus.NEW
                contact.assigned_at = datetime.now()
                self.db.commit()
                reassigned_count += 1
        
        return reassigned_count