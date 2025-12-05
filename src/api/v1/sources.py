from typing import List
from fastapi import APIRouter, Depends, HTTPException, status

from src.schemas.source import (
    SourceCreate, 
    SourceInDB, 
    SourceUpdate,
    SourceWithOperators,
    SourceOperatorBase
)
from src.services.source_service import SourceService
from src.api.dependencies import get_source_service

router = APIRouter()


@router.post("/", response_model=SourceInDB, status_code=status.HTTP_201_CREATED)
def create_source(
    source_in: SourceCreate,
    source_service: SourceService = Depends(get_source_service)
):
    """Создать новый источник"""
    return source_service.create_source(source_in)


@router.get("/", response_model=List[SourceInDB])
def get_sources(
    skip: int = 0,
    limit: int = 100,
    source_service: SourceService = Depends(get_source_service)
):
    """Получить список источников"""
    return source_service.get_sources(skip=skip, limit=limit)


@router.get("/{source_id}", response_model=SourceWithOperators)
def get_source(
    source_id: int,
    source_service: SourceService = Depends(get_source_service)
):
    """Получить источник с операторами"""
    source = source_service.get_source_with_operators(source_id)
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Источник не найден"
        )
    return source


@router.put("/{source_id}", response_model=SourceInDB)
def update_source(
    source_id: int,
    source_in: SourceUpdate,
    source_service: SourceService = Depends(get_source_service)
):
    """Обновить данные источника"""
    source = source_service.update_source(source_id, source_in)
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Источник не найден"
        )
    return source


@router.put("/{source_id}/operators", response_model=SourceWithOperators)
def update_source_operators(
    source_id: int,
    operators: List[SourceOperatorBase],
    source_service: SourceService = Depends(get_source_service)
):
    """Обновить операторов для источника"""
    source = source_service.update_source_operators(source_id, operators)
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Источник не найден"
        )
    return source