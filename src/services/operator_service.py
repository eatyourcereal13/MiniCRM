from typing import List, Optional
from sqlalchemy.orm import Session

from src.models.operator import Operator
from src.models.operatorsource import OperatorSource
from src.repositories.operator_repository import OperatorRepository
from src.repositories.contact_repository import ContactRepository
from src.schemas.operator import (
    OperatorCreate, 
    OperatorUpdate, 
    OperatorWithStats,
    OperatorWithSources,
    OperatorSourceBase
)


class OperatorService:
    """Сервис для работы с операторами"""
    
    def __init__(self, db: Session):
        self.db = db
        self.operator_repo = OperatorRepository(db)
        self.contact_repo = ContactRepository(db)
    
    def create_operator(self, operator_in: OperatorCreate) -> Operator:
        """Создать нового оператора"""
        operator_data = operator_in.model_dump()
        return self.operator_repo.create(operator_data)
    
    def get_operator(self, operator_id: int) -> Optional[Operator]:
        """Получить оператора по ID"""
        return self.operator_repo.get(operator_id)
    
    def get_operator_with_sources(self, operator_id: int) -> Optional[OperatorWithSources]:
        """Получить оператора с его источниками"""
        operator = self.operator_repo.get_with_sources(operator_id)
        if not operator:
            return None
        
        
        operator_dict = {
            'id': operator.id,
            'name': operator.name,
            'is_active': operator.is_active,
            'max_active_leads': operator.max_active_leads,
            'created_at': operator.created_at,
            'operator_sources': []
        }
        
        for source in operator.operator_sources:
            operator_dict['operator_sources'].append({
                'source_id': source.source_id,
                'weight': source.weight,
                'is_active': source.is_active
            })
        
        return OperatorWithSources(**operator_dict)
    
    def get_operators(self, skip: int = 0, limit: int = 100) -> List[Operator]:
        """Получить список операторов"""
        return self.operator_repo.get_multi(skip=skip, limit=limit)
    
    def get_operators_with_stats(self, skip: int = 0, limit: int = 100) -> List[OperatorWithStats]:
        """Получить операторов со статистикой нагрузки"""
        operators = self.operator_repo.get_multi(skip=skip, limit=limit)
        result = []
        
        for operator in operators:
            current_active = self.operator_repo.get_current_active_leads_count(operator.id)
            
            
            total_assigned = self.contact_repo.get_operator_assignment_count(operator.id, None)
            
            operator_stats = OperatorWithStats(
                id=operator.id,
                name=operator.name,
                is_active=operator.is_active,
                max_active_leads=operator.max_active_leads,
                created_at=operator.created_at,
                current_active_leads=current_active,
                total_assigned_leads=total_assigned or 0
            )
            result.append(operator_stats)
        
        return result
    
    def update_operator(self, operator_id: int, operator_in: OperatorUpdate) -> Optional[Operator]:
        """Обновить данные оператора"""
        operator = self.operator_repo.get(operator_id)
        if not operator:
            return None
        
        update_data = operator_in.model_dump(exclude_unset=True)
        return self.operator_repo.update(operator, update_data)
    
    def delete_operator(self, operator_id: int) -> bool:
        """Удалить оператора"""
        return self.operator_repo.delete(operator_id)
    
    def update_operator_sources(self, operator_id: int, sources: List[OperatorSourceBase]) -> Optional[Operator]:
        """Обновить источники для оператора"""
        operator = self.operator_repo.get(operator_id)
        if not operator:
            return None
        
        # Удалить старые связи
        self.db.query(OperatorSource).filter(
            OperatorSource.operator_id == operator_id
        ).delete()
        
        # Создать новые связи
        for source_data in sources:
            operator_source = OperatorSource(
                operator_id=operator_id,
                source_id=source_data.source_id,
                weight=source_data.weight,
                is_active=source_data.is_active
            )
            self.db.add(operator_source)
        
        self.db.commit()
        self.db.refresh(operator)
        return operator
    
    def activate_operator(self, operator_id: int) -> Optional[Operator]:
        """Активировать оператора"""
        operator = self.operator_repo.get(operator_id)
        if not operator:
            return None
        
        operator.is_active = True
        self.db.commit()
        self.db.refresh(operator)
        return operator
    
    def deactivate_operator(self, operator_id: int) -> Optional[Operator]:
        """Деактивировать оператора"""
        operator = self.operator_repo.get(operator_id)
        if not operator:
            return None
        
        operator.is_active = False
        self.db.commit()
        self.db.refresh(operator)
        return operator
    
    def update_max_active_leads(self, operator_id: int, max_leads: int) -> Optional[Operator]:
        """Обновить максимальное количество активных обращений"""
        if max_leads < 0:
            raise ValueError("Максимальное количество обращений не может быть отрицательным")
        
        operator = self.operator_repo.get(operator_id)
        if not operator:
            return None
        
        operator.max_active_leads = max_leads
        self.db.commit()
        self.db.refresh(operator)
        return operator