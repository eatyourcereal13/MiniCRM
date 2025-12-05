from typing import List
from fastapi import APIRouter, Depends, HTTPException, status

from src.schemas.contact import ContactCreate, ContactResponse, ContactInDB
from src.services.contact_service import ContactService
from src.api.dependencies import get_contact_service

router = APIRouter()


@router.post("/", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
def create_contact(
    contact_in: ContactCreate,
    contact_service: ContactService = Depends(get_contact_service)
):
    """Создать новое обращение (контакт)"""
    try:
        return contact_service.create_contact(contact_in)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[ContactInDB])
def get_contacts(
    skip: int = 0,
    limit: int = 100,
    contact_service: ContactService = Depends(get_contact_service)
):
    """Получить список контактов"""
    return contact_service.get_contacts(skip=skip, limit=limit)


@router.post("/reassign-pending", status_code=status.HTTP_200_OK)
def reassign_pending_contacts(
    contact_service: ContactService = Depends(get_contact_service)
):
    """Перераспределить контакты в статусе PENDING"""
    reassigned_count = contact_service.reassign_pending_contacts()
    return {"reassigned_count": reassigned_count}