from typing import List, Optional, Dict
from sqlalchemy.orm import Session

from src.models.lead import Lead
from src.repositories.lead_repository import LeadRepository
from src.repositories.contact_repository import ContactRepository
from src.schemas.lead import LeadInDB


class LeadService:
    """Сервис для работы с лидами"""
    
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.contact_repo = ContactRepository(db)
    
    def get_lead(self, lead_id: int) -> Optional[Lead]:
        """Получить лида по ID"""
        return self.lead_repo.get(lead_id)
    
    def get_lead_with_contacts(self, lead_id: int) -> Optional[LeadInDB]:
        """Получить лида с его обращениями"""
        lead = self.lead_repo.get_with_contacts(lead_id)
        if not lead:
            return None
        
        lead_dict = {
            'id': lead.id,
            'external_id': lead.external_id,
            'created_at': lead.created_at,
            'contacts': []
        }
        
        for contact in lead.contacts:
            contact_dict = {
                'id': contact.id,
                'lead_id': contact.lead_id,
                'source_id': contact.source_id,
                'operator_id': contact.operator_id,
                'status': contact.status,
                'created_at': contact.created_at,
                'assigned_at': contact.assigned_at
            }
            lead_dict['contacts'].append(contact_dict)
        
        return LeadInDB(**lead_dict)
    
    def get_leads(self, skip: int = 0, limit: int = 100) -> List[Lead]:
        """Получить список лидов"""
        return self.lead_repo.get_multi(skip=skip, limit=limit)
    
    def get_leads_with_contacts(self, skip: int = 0, limit: int = 100) -> List[LeadInDB]:
        """Получить лидов с их обращениями"""
        leads = self.lead_repo.get_multi(skip=skip, limit=limit)
        result = []
        
        for lead in leads:
            lead_with_contacts = self.get_lead_with_contacts(lead.id)
            if lead_with_contacts:
                result.append(lead_with_contacts)
        
        return result
    
    def get_lead_by_external_id(self, external_id: str) -> Optional[LeadInDB]:
        """Получить лида по внешнему идентификатору"""
        lead = self.lead_repo.get_by_external_id(external_id)
        if not lead:
            return None
        
        return self.get_lead_with_contacts(lead.id)
    
    def search_leads(self, search_term: str) -> List[LeadInDB]:
        """Поиск лидов по внешнему идентификатору"""
        leads = self.lead_repo.get_multi()
        result = []
        
        for lead in leads:
            if search_term.lower() in lead.external_id.lower():
                lead_with_contacts = self.get_lead_with_contacts(lead.id)
                if lead_with_contacts:
                    result.append(lead_with_contacts)
        
        return result
    
    def get_lead_stats(self, lead_id: int) -> Dict:
        """Получить статистику по лиду"""
        lead = self.get_lead_with_contacts(lead_id)
        if not lead:
            return {}
        
        status_stats = {}
        for contact in lead.contacts:
            status = contact.status.value
            status_stats[status] = status_stats.get(status, 0) + 1
        
        source_stats = {}
        for contact in lead.contacts:
            source_id = contact.source_id
            source_stats[source_id] = source_stats.get(source_id, 0) + 1
        
        return {
            'lead_id': lead.id,
            'external_id': lead.external_id,
            'total_contacts': len(lead.contacts),
            'status_stats': status_stats,
            'source_stats': source_stats,
            'first_contact_date': min([c.created_at for c in lead.contacts]) if lead.contacts else None,
            'last_contact_date': max([c.created_at for c in lead.contacts]) if lead.contacts else None
        }
    
    def get_lead_distribution(self) -> List[Dict]:
        """Получить распределение лидов по операторам"""
        contacts = self.contact_repo.get_multi()
        
        distribution = {}
        for contact in contacts:
            if contact.operator_id:
                operator_id = contact.operator_id
                if operator_id not in distribution:
                    distribution[operator_id] = {
                        'operator_id': operator_id,
                        'total_leads': set(),
                        'unique_leads': 0,
                        'total_contacts': 0
                    }
                
                distribution[operator_id]['total_leads'].add(contact.lead_id)
                distribution[operator_id]['total_contacts'] += 1
        
        
        result = []
        for operator_id, data in distribution.items():
            data['unique_leads'] = len(data['total_leads'])
            data.pop('total_leads')  
            result.append(data)
        
        return result
    
    def delete_lead(self, lead_id: int) -> bool:
        """Удалить лида"""
        return self.lead_repo.delete(lead_id)
    
    def merge_leads(self, main_lead_id: int, duplicate_lead_id: int) -> Optional[LeadInDB]:
        """Объединить двух лидов (перенести все контакты)"""
        main_lead = self.lead_repo.get(main_lead_id)
        duplicate_lead = self.lead_repo.get(duplicate_lead_id)
        
        if not main_lead or not duplicate_lead:
            return None
        
        
        for contact in duplicate_lead.contacts:
            contact.lead_id = main_lead_id
        
        
        self.db.delete(duplicate_lead)
        self.db.commit()
        
        return self.get_lead_with_contacts(main_lead_id)