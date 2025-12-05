from typing import List, Optional, Dict
from sqlalchemy.orm import Session

from src.models.source import Source
from src.repositories.source_repository import SourceRepository
from src.schemas.source import (
    SourceCreate, 
    SourceUpdate,
    SourceWithOperators,
    SourceOperatorBase
)


class SourceService:
    """Сервис для работы с источниками"""
    
    def __init__(self, db: Session):
        self.db = db
        self.source_repo = SourceRepository(db)
    
    def create_source(self, source_in: SourceCreate) -> Source:
        """Создать новый источник"""
        source_data = source_in.model_dump()
        return self.source_repo.create(source_data)
    
    def get_source(self, source_id: int) -> Optional[Source]:
        """Получить источник по ID"""
        return self.source_repo.get(source_id)
    
    def get_source_with_operators(self, source_id: int) -> Optional[SourceWithOperators]:
        """Получить источник с операторами"""
        source = self.source_repo.get_with_operators(source_id)
        if not source:
            return None
        
        source_dict = {
            'id': source.id,
            'name': source.name,
            'description': source.description,
            'created_at': source.created_at,
            'operators': []
        }
        
        for operator_source in source.operator_sources:
            source_dict['operators'].append({
                'operator_id': operator_source.operator_id,
                'weight': operator_source.weight,
                'is_active': operator_source.is_active
            })
        
        return SourceWithOperators(**source_dict)
    
    def get_sources(self, skip: int = 0, limit: int = 100) -> List[Source]:
        """Получить список источников"""
        return self.source_repo.get_multi(skip=skip, limit=limit)
    
    def get_sources_with_stats(self) -> List[Dict]:
        """Получить источники со статистикой"""
        return self.source_repo.get_sources_with_stats()
    
    def update_source(self, source_id: int, source_in: SourceUpdate) -> Optional[Source]:
        """Обновить данные источника"""
        source = self.source_repo.get(source_id)
        if not source:
            return None
        
        update_data = source_in.model_dump(exclude_unset=True)
        return self.source_repo.update(source, update_data)
    
    def delete_source(self, source_id: int) -> bool:
        """Удалить источник"""
        return self.source_repo.delete(source_id)
    
    def update_source_operators(self, source_id: int, operators: List[SourceOperatorBase]) -> Optional[SourceWithOperators]:
        """Обновить операторов для источника"""
        # == Преобразовать данные операторов ==
        operators_data = []
        for op in operators:
            operators_data.append({
                'operator_id': op.operator_id,
                'weight': op.weight,
                'is_active': op.is_active
            })
        
        # == Обновить через репозиторий ==
        source = self.source_repo.update_source_operators(source_id, operators_data)
        if not source:
            return None
        
        # == Получить обновленный источник с операторами ==
        return self.get_source_with_operators(source_id)
    
    def get_available_sources(self) -> List[Source]:
        """Получить доступные источники (с активными операторами)"""
        return self.source_repo.get_available_sources()
    
    def get_source_by_name(self, name: str) -> Optional[Source]:
        """Получить источник по имени"""
        return self.source_repo.get_by_name(name)
    
    def validate_operator_weights(self, source_id: int, operators: List[SourceOperatorBase]) -> bool:
        """Проверить корректность весов операторов"""
        if not operators:
            return False
        
        
        operator_ids = [op.operator_id for op in operators]
        if len(operator_ids) != len(set(operator_ids)):
            return False
        
        for op in operators:
            if op.weight <= 0:
                return False
        
        return True