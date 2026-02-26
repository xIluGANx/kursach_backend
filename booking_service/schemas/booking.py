"""
Схемы (DTO) для Booking Service
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from common.schemas import PyObjectId
from booking_service.models.booking import BookingStatus, BookingType


# === Request Schemas ===

class BookingCreateRequest(BaseModel):
    """Запрос на создание бронирования"""
    
    photographer_id: str
    booking_type: BookingType
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    location: Optional[str] = Field(None, max_length=300)
    session_date: datetime
    duration_hours: int = Field(default=2, ge=1, le=12)
    price: float = Field(ge=0)
    client_comment: Optional[str] = Field(None, max_length=500)
    
    class Config:
        json_schema_extra = {
            "example": {
                "photographer_id": "507f1f77bcf86cd799439011",
                "booking_type": "portrait",
                "title": "Портретная съёмка в студии",
                "description": "Индивидуальная портретная съёмка для LinkedIn",
                "location": "Москва, ул. Тверская 1",
                "session_date": "2024-03-15T14:00:00",
                "duration_hours": 2,
                "price": 5000,
                "client_comment": "Хочу светлые тона"
            }
        }


class BookingUpdateRequest(BaseModel):
    """Запрос на обновление бронирования"""
    
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    location: Optional[str] = Field(None, max_length=300)
    session_date: Optional[datetime] = None
    duration_hours: Optional[int] = Field(None, ge=1, le=12)
    price: Optional[float] = Field(None, ge=0)
    client_comment: Optional[str] = Field(None, max_length=500)


class BookingStatusUpdateRequest(BaseModel):
    """Запрос на обновление статуса бронирования"""
    
    status: BookingStatus
    photographer_comment: Optional[str] = Field(None, max_length=500)


class AvailabilitySlotCreateRequest(BaseModel):
    """Запрос на создание слота доступности"""
    
    date: datetime
    start_time: str = Field(..., pattern=r"^([01]\d|2[0-3]):([0-5]\d)$")
    end_time: str = Field(..., pattern=r"^([01]\d|2[0-3]):([0-5]\d)$")
    
    class Config:
        json_schema_extra = {
            "example": {
                "date": "2024-03-15",
                "start_time": "14:00",
                "end_time": "18:00"
            }
        }


class ReviewCreateRequest(BaseModel):
    """Запрос на создание отзыва"""
    
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)
    is_public: bool = True


# === Response Schemas ===

class BookingResponse(BaseModel):
    """Ответ с информацией о бронировании"""
    
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, from_attributes=True)
    
    id: PyObjectId
    client_id: str
    client_name: str
    client_email: EmailStr
    client_phone: Optional[str] = None
    photographer_id: PyObjectId
    booking_type: BookingType
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    session_date: datetime
    duration_hours: int
    status: BookingStatus
    price: float
    currency: str
    is_paid: bool
    album_id: Optional[str] = None
    client_comment: Optional[str] = None
    photographer_comment: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    confirmed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class BookingWithAlbumResponse(BookingResponse):
    """Ответ с бронированием и альбомом"""
    
    album_url: Optional[str] = None


class AvailabilitySlotResponse(BaseModel):
    """Ответ с информацией о слоте доступности"""
    
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, from_attributes=True)
    
    id: PyObjectId
    photographer_id: PyObjectId
    date: datetime
    start_time: str
    end_time: str
    is_booked: bool
    booking_id: Optional[str] = None
    created_at: datetime


class ReviewResponse(BaseModel):
    """Ответ с информацией об отзыве"""
    
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, from_attributes=True)
    
    id: PyObjectId
    booking_id: PyObjectId
    client_id: str
    photographer_id: PyObjectId
    rating: int
    comment: Optional[str] = None
    is_public: bool
    created_at: datetime
    client_name: Optional[str] = None


class MessageResponse(BaseModel):
    """Ответ с сообщением"""
    
    message: str
    detail: Optional[str] = None


class BookingsListResponse(BaseModel):
    """Ответ со списком бронирований"""
    
    bookings: List[BookingResponse]
    total: int
    skip: int
    limit: int


class ReviewsListResponse(BaseModel):
    """Ответ со списком отзывов"""
    
    reviews: List[ReviewResponse]
    total: int
    average_rating: float


class PhotographerStatsResponse(BaseModel):
    """Ответ со статистикой фотографа"""
    
    total_bookings: int
    completed_bookings: int
    average_rating: float
    total_reviews: int
