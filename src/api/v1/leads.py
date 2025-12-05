from typing import List
from fastapi import APIRouter, Depends

from src.schemas.lead import LeadInDB
from src.services.lead_service import LeadService
from src.api.dependencies import get_lead_service

router = APIRouter()


@router.get("/", response_model=List[LeadInDB])
def get_leads(
    skip: int = 0,
    limit: int = 100,
    lead_service: LeadService = Depends(get_lead_service)
):
    """Получить список лидов с их обращениями"""
    return lead_service.get_leads_with_contacts(skip=skip, limit=limit)


@router.get("/{lead_id}", response_model=LeadInDB)
def get_lead(
    lead_id: int,
    lead_service: LeadService = Depends(get_lead_service)
):
    """Получить лида по ID"""
    lead = lead_service.get_lead_with_contacts(lead_id)
    return lead