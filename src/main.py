from fastapi import FastAPI
from contextlib import asynccontextmanager

import sys
from pathlib import Path

from src.core.config import settings
from src.core.database import engine, Base
from src.api.v1 import operators, sources, contacts, leads

project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

@asynccontextmanager
async def lifespan(app: FastAPI):
    # == Создание таблиц при старте ==
    Base.metadata.create_all(bind=engine)
    yield
    #  == Очистка при завершении ===
    engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

# Подключение роутеров
app.include_router(operators.router, prefix=f"{settings.API_V1_STR}/operators", tags=["operators"])
app.include_router(sources.router, prefix=f"{settings.API_V1_STR}/sources", tags=["sources"])
app.include_router(contacts.router, prefix=f"{settings.API_V1_STR}/contacts", tags=["contacts"])
app.include_router(leads.router, prefix=f"{settings.API_V1_STR}/leads", tags=["leads"])


@app.get("/")
async def root():
    return {
        "message": "Lead Distribution CRM API",
        "version": settings.VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}