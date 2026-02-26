"""
Booking Service - сервис управления бронированиями съёмок
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from loguru import logger

from common.config import settings
from common.rabbitmq import rabbitmq_client
from booking_service.models.booking import Booking, AvailabilitySlot, Review
from booking_service.routers.booking import booking_router


# MongoDB клиент
mongo_client: AsyncIOMotorClient = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    
    # Startup
    logger.info("Запуск Booking Service...")
    
    # Подключение к MongoDB
    global mongo_client
    mongo_client = AsyncIOMotorClient(settings.MONGODB_URI)
    
    # Инициализация Beanie
    await init_beanie(
        database=mongo_client.get_default_database(),
        document_models=[Booking, AvailabilitySlot, Review]
    )
    logger.info("Подключение к MongoDB успешно")
    
    # Подключение к RabbitMQ
    await rabbitmq_client.connect()
    
    # Объявление обменника для событий бронирований
    await rabbitmq_client.declare_exchange("booking_events", durable=True)
    logger.info("Booking Service запущен")
    
    yield
    
    # Shutdown
    logger.info("Остановка Booking Service...")
    
    if mongo_client:
        mongo_client.close()
    
    await rabbitmq_client.disconnect()
    
    logger.info("Booking Service остановлен")


# Создание приложения
app = FastAPI(
    title="Booking Service",
    description="Сервис управления бронированиями для системы фотографа",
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
app.include_router(booking_router)


@app.get("/", tags=["Health Check"])
async def root():
    """Проверка работоспособности сервиса"""
    return {
        "service": "Booking Service",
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
        "service": "Booking Service",
        "status": "healthy",
        "mongodb": mongodb_status,
        "rabbitmq": rabbitmq_status
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8003,
        reload=settings.DEBUG
    )
