from typing import List
from fastapi import APIRouter, Depends, HTTPException, status

from src.schemas.operator import (
    OperatorCreate, 
    OperatorInDB, 
    OperatorUpdate,
    OperatorWithStats,
    OperatorWithSources
)
from src.services.operator_service import OperatorService
from src.api.dependencies import get_operator_service

router = APIRouter()


@router.post("/", response_model=OperatorInDB, status_code=status.HTTP_201_CREATED)
def create_operator(
    operator_in: OperatorCreate,
    operator_service: OperatorService = Depends(get_operator_service)
):
    """Создать нового оператора"""
    return operator_service.create_operator(operator_in)


@router.get("/", response_model=List[OperatorWithStats])
def get_operators(
    skip: int = 0,
    limit: int = 100,
    operator_service: OperatorService = Depends(get_operator_service)
):
    """Получить список операторов со статистикой"""
    return operator_service.get_operators_with_stats(skip=skip, limit=limit)


@router.get("/{operator_id}", response_model=OperatorWithSources)
def get_operator(
    operator_id: int,
    operator_service: OperatorService = Depends(get_operator_service)
):
    """Получить оператора с его источниками"""
    operator = operator_service.get_operator_with_sources(operator_id)
    if not operator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Оператор не найден"
        )
    return operator


@router.put("/{operator_id}", response_model=OperatorInDB)
def update_operator(
    operator_id: int,
    operator_in: OperatorUpdate,
    operator_service: OperatorService = Depends(get_operator_service)
):
    """Обновить данные оператора"""
    operator = operator_service.update_operator(operator_id, operator_in)
    if not operator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Оператор не найден"
        )
    return operator


@router.delete("/{operator_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_operator(
    operator_id: int,
    operator_service: OperatorService = Depends(get_operator_service)
):
    """Удалить оператора"""
    if not operator_service.delete_operator(operator_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Оператор не найден"
        )