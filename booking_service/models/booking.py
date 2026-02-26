"""
Модели данных для Booking Service
"""
from datetime import datetime
from typing import Optional, List
from beanie import Document
from pydantic import Field
from enum import Enum


class BookingStatus(str, Enum):
    """Статусы бронирования"""
    PENDING = "pending"  # Ожидает подтверждения
    CONFIRMED = "confirmed"  # Подтверждено
    IN_PROGRESS = "in_progress"  # В работе
    COMPLETED = "completed"  # Завершено
    CANCELLED = "cancelled"  # Отменено
    REJECTED = "rejected"  # Отклонено


class BookingType(str, Enum):
    """Типы съёмок"""
    PORTRAIT = "portrait"  # Портретная
    WEDDING = "wedding"  # Свадебная
    EVENT = "event"  # Мероприятие
    LOVE_STORY = "love_story"  # Love story
    FAMILY = "family"  # Семейная
    COMMERCIAL = "commercial"  # Коммерческая
    OTHER = "other"  # Другое


class Booking(Document):
    """Модель бронирования съёмки"""
    
    client_id: str
    client_name: str
    client_email: str
    client_phone: Optional[str] = None
    
    photographer_id: str
    
    # Детали съёмки
    booking_type: BookingType
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    
    # Дата и время
    session_date: datetime
    duration_hours: int = Field(ge=1, le=12, default=2)
    
    # Статус
    status: BookingStatus = BookingStatus.PENDING
    
    # Цена
    price: float = Field(ge=0)
    currency: str = "RUB"
    is_paid: bool = False
    
    # Галерея
    album_id: Optional[str] = None  # ID альбома с фотографиями
    
    # Комментарии
    client_comment: Optional[str] = None
    photographer_comment: Optional[str] = None
    
    # Метаданные
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    confirmed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Settings:
        name = "bookings"
        indexes = [
            "client_id",
            "photographer_id",
            "status",
            "session_date",
        ]


class AvailabilitySlot(Document):
    """Модель слота доступности фотографа"""
    
    photographer_id: str
    date: datetime  # Дата слота
    start_time: str  # Время начала (HH:MM)
    end_time: str  # Время окончания (HH:MM)
    is_booked: bool = False
    booking_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "availability_slots"
        indexes = ["photographer_id", "date"]


class Review(Document):
    """Модель отзыва о съёмке"""
    
    booking_id: str = Field(unique=True, index=True)
    client_id: str
    photographer_id: str
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None
    is_public: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "reviews"
        indexes = ["photographer_id", "client_id"]
