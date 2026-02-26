"""
Portfolio Service - сервис управления портфолио фотографа
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from loguru import logger

from common.config import settings
from common.rabbitmq import rabbitmq_client
from portfolio_service.models.photo import Photo, Album, ClientAlbumAccess
from portfolio_service.routers.photo import photo_router


# MongoDB клиент
mongo_client: AsyncIOMotorClient = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    
    # Startup
    logger.info("Запуск Portfolio Service...")
    
    # Подключение к MongoDB
    global mongo_client
    mongo_client = AsyncIOMotorClient(settings.MONGODB_URI)
    
    # Инициализация Beanie
    await init_beanie(
        database=mongo_client.get_default_database(),
        document_models=[Photo, Album, ClientAlbumAccess]
    )
    logger.info("Подключение к MongoDB успешно")
    
    # Подключение к RabbitMQ
    await rabbitmq_client.connect()
    
    # Объявление обменника для событий портфолио
    await rabbitmq_client.declare_exchange("portfolio_events", durable=True)
    logger.info("Portfolio Service запущен")
    
    yield
    
    # Shutdown
    logger.info("Остановка Portfolio Service...")
    
    if mongo_client:
        mongo_client.close()
    
    await rabbitmq_client.disconnect()
    
    logger.info("Portfolio Service остановлен")


# Создание приложения
app = FastAPI(
    title="Portfolio Service",
    description="Сервис управления портфолио для системы фотографа",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Регистрация роутеров
app.include_router(photo_router)


@app.get("/", tags=["Health Check"])
async def root():
    """Проверка работоспособности сервиса"""
    return {
        "service": "Portfolio Service",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health Check"])
async def health_check():
    """Расширенная проверка здоровья"""
    
    mongodb_status = "unknown"
    rabbitmq_status = "unknown"
    
    try:
        # Проверка MongoDB
        await mongo_client.admin.command('ping')
        mongodb_status = "connected"
    except Exception as e:
        mongodb_status = f"error: {str(e)}"
    
    # Проверка RabbitMQ
    rabbitmq_status = "connected" if rabbitmq_client.is_connected else "disconnected"
    
    return {
        "service": "Portfolio Service",
        "status": "healthy",
        "mongodb": mongodb_status,
        "rabbitmq": rabbitmq_status
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,
        reload=settings.DEBUG
    )
