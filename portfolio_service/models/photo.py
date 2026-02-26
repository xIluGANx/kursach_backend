"""
Модели данных для Portfolio Service
"""
from datetime import datetime
from typing import Optional, List
from beanie import Document, Link
from pydantic import Field
from enum import Enum


class PhotoCategory(str, Enum):
    """Категории фотографий"""
    PORTRAIT = "portrait"
    WEDDING = "wedding"
    EVENT = "event"
    LANDSCAPE = "landscape"
    FASHION = "fashion"
    COMMERCIAL = "commercial"
    OTHER = "other"


class PhotoStatus(str, Enum):
    """Статус обработки фотографии"""
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    ARCHIVED = "archived"


class Photo(Document):
    """Модель фотографии"""
    
    title: str
    description: Optional[str] = None
    file_path: str
    file_size: int  # в байтах
    mime_type: str
    width: Optional[int] = None
    height: Optional[int] = None
    category: PhotoCategory = PhotoCategory.OTHER
    status: PhotoStatus = PhotoStatus.PENDING
    tags: List[str] = []
    photographer_id: str  # ID фотографа
    is_public: bool = True
    views_count: int = 0
    download_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "photos"
        indexes = [
            "photographer_id",
            "category",
            "status",
            "is_public",
        ]


class Album(Document):
    """Модель альбома"""
    
    title: str
    description: Optional[str] = None
    cover_photo_id: Optional[str] = None
    photographer_id: str
    is_public: bool = True
    photos: List[str] = []  # IDs фотографий
    category: PhotoCategory = PhotoCategory.OTHER
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "albums"
        indexes = [
            "photographer_id",
            "is_public",
        ]


class ClientAlbumAccess(Document):
    """Доступ клиента к приватному альбому"""
    
    album_id: str
    client_id: str
    access_token: str = Field(unique=True)
    expires_at: datetime
    granted_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    
    class Settings:
        name = "client_album_access"
        indexes = ["client_id", "album_id"]
