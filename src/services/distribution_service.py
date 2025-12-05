from typing import Optional
from sqlalchemy.orm import Session

from src.repositories.operator_repository import OperatorRepository
from src.repositories.contact_repository import ContactRepository
from src.models.operatorsource import OperatorSource


class DistributionService:
    """Сервис распределения контактов между операторами"""
    
    def __init__(self, db: Session):
        self.db = db
        self.operator_repo = OperatorRepository(db)
        self.contact_repo = ContactRepository(db)
    
    def assign_operator(self, source_id: int) -> Optional[int]:
        """
        Выбрать оператора для источника с учетом весов и нагрузки
        
        Алгоритм:
        1. Получить всех доступных операторов для источника
        2. Рассчитать эффективные веса (weight / (assigned_count + 1))
        3. Выбрать оператора с максимальным эффективным весом
        """
        
        # == Получить доступных операторов ==
        available_operators = self.operator_repo.get_available_operators_for_source(source_id)
        
        if not available_operators:
            return None
        
        # == Рассчитать эффективные веса ==
        operator_weights = []
        for operator in available_operators:
            # == Получить вес оператора для этого источника ==
            operator_source = (
                self.db.query(OperatorSource)
                .filter(
                    OperatorSource.operator_id == operator.id,
                    OperatorSource.source_id == source_id
                )
                .first()
            )
            
            if operator_source and operator_source.is_active:
                assigned_count = self.contact_repo.get_operator_assignment_count(
                    operator.id, source_id
                )
                
                #  == Эффективный вес = базовый вес / (количество назначений + 1) == !!!
                effective_weight = operator_source.weight / (assigned_count + 1)
                
                operator_weights.append({
                    'operator_id': operator.id,
                    'weight': operator_source.weight,
                    'effective_weight': effective_weight,
                    'assigned_count': assigned_count
                })
        
        if not operator_weights:
            return None
        
        # == Выбрать оператора с максимальным эффективным весом ==
        selected_operator = max(operator_weights, key=lambda x: x['effective_weight'])
        
        return selected_operator['operator_id']
    
    def get_operator_with_weighted_round_robin(
        self, 
        source_id: int
    ) -> Optional[int]:
        """
        АЛЬТЕРНАТИВА
        
        Сохраняем счетчик назначений и выбираем оператора, 
        который дальше всего от своего целевого соотношения
        """
        
        available_operators = self.operator_repo.get_available_operators_for_source(source_id)
        
        if not available_operators:
            return None
        
        operator_data = []
        total_weight = 0
        
        for operator in available_operators:
            operator_source = (
                self.db.query(OperatorSource)
                .filter(
                    OperatorSource.operator_id == operator.id,
                    OperatorSource.source_id == source_id
                )
                .first()
            )
            
            if operator_source and operator_source.is_active:
                assigned_count = self.contact_repo.get_operator_assignment_count(
                    operator.id, source_id
                )
                
                operator_data.append({
                    'operator_id': operator.id,
                    'weight': operator_source.weight,
                    'assigned_count': assigned_count
                })
                total_weight += operator_source.weight
        
        if not operator_data:
            return None
        
        for data in operator_data:
            target_ratio = data['weight'] / total_weight
            current_ratio = data['assigned_count'] / sum(d['assigned_count'] + 1 for d in operator_data)
            data['deviation'] = target_ratio - current_ratio
        
        selected_operator = max(operator_data, key=lambda x: x['deviation'])
        
        return selected_operator['operator_id']