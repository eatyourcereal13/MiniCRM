from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.repositories.operator_repository import OperatorRepository
from src.repositories.lead_repository import LeadRepository
from src.repositories.source_repository import SourceRepository
from src.repositories.contact_repository import ContactRepository
from src.services.distribution_service import DistributionService
from src.services.contact_service import ContactService
from src.services.operator_service import OperatorService
from src.services.source_service import SourceService
from src.services.lead_service import LeadService


def get_operator_repository(db: Session = Depends(get_db)) -> OperatorRepository:
    return OperatorRepository(db)


def get_lead_repository(db: Session = Depends(get_db)) -> LeadRepository:
    return LeadRepository(db)


def get_source_repository(db: Session = Depends(get_db)) -> SourceRepository:
    return SourceRepository(db)


def get_contact_repository(db: Session = Depends(get_db)) -> ContactRepository:
    return ContactRepository(db)


def get_distribution_service(db: Session = Depends(get_db)) -> DistributionService:
    return DistributionService(db)


def get_contact_service(db: Session = Depends(get_db)) -> ContactService:
    return ContactService(db)


def get_operator_service(db: Session = Depends(get_db)) -> OperatorService:
    return OperatorService(db)


def get_source_service(db: Session = Depends(get_db)) -> SourceService:
    return SourceService(db)

def get_lead_service(db: Session = Depends(get_db)) -> LeadService:
    return LeadService(db)