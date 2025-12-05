from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "MiniCRM"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # == База данных ==
    DATABASE_URL: str = "sqlite:///./leads.db"
    
    class Config:
        env_file = ".env"


settings = Settings()