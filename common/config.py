"""
Общие конфигурации и настройки для всех микросервисов
"""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Настройки приложения"""

    # Application
    APP_NAME: str = "Photographer Backend"
    DEBUG: bool = True

    # MongoDB
    MONGODB_URI: str = "mongodb://localhost:27017/photographer_db"

    # RabbitMQ
    RABBITMQ_URI: str = "amqp://guest:guest@localhost:5672/"

    # JWT
    JWT_SECRET_KEY: str = "your-super-secret-jwt-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # File Storage - кроссплатформенный путь
    FILE_STORAGE_PATH: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")

    # Service URLs
    AUTH_SERVICE_URL: str = "http://localhost:8001"
    PORTFOLIO_SERVICE_URL: str = "http://localhost:8002"
    BOOKING_SERVICE_URL: str = "http://localhost:8003"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Получение кэшированных настроек"""
    return Settings()


settings = get_settings()
