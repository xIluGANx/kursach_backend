"""
Схемы (DTO) для Portfolio Service
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict
from common.schemas import PyObjectId
from portfolio_service.models.photo import PhotoCategory, PhotoStatus


# === Request Schemas ===

class PhotoUploadRequest(BaseModel):
    """Запрос на загрузку фотографии"""
    
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    category: PhotoCategory = PhotoCategory.OTHER
    tags: List[str] = []
    is_public: bool = True


class PhotoUpdateRequest(BaseModel):
    """Запрос на обновление информации о фотографии"""
    
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    category: Optional[PhotoCategory] = None
    tags: Optional[List[str]] = None
    is_public: Optional[bool] = None


class AlbumCreateRequest(BaseModel):
    """Запрос на создание альбома"""
    
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    category: PhotoCategory = PhotoCategory.OTHER
    is_public: bool = True


class AlbumUpdateRequest(BaseModel):
    """Запрос на обновление альбома"""
    
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    category: Optional[PhotoCategory] = None
    is_public: Optional[bool] = None
    cover_photo_id: Optional[str] = None


class AddPhotoToAlbumRequest(BaseModel):
    """Запрос на добавление фотографии в альбом"""
    
    photo_id: str


class GrantAlbumAccessRequest(BaseModel):
    """Запрос на предоставление доступа к альбому"""
    
    client_id: str
    expires_in_days: int = Field(default=7, ge=1, le=365)


# === Response Schemas ===

class PhotoResponse(BaseModel):
    """Ответ с информацией о фотографии"""
    
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, from_attributes=True)
    
    id: PyObjectId
    title: str
    description: Optional[str] = None
    file_path: str
    file_size: int
    mime_type: str
    width: Optional[int] = None
    height: Optional[int] = None
    category: PhotoCategory
    status: PhotoStatus
    tags: List[str]
    photographer_id: PyObjectId
    is_public: bool
    views_count: int
    download_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class PhotoUploadResponse(BaseModel):
    """Ответ после загрузки фотографии"""
    
    photo: PhotoResponse
    message: str = "Фотография успешно загружена"


class AlbumResponse(BaseModel):
    """Ответ с информацией об альбоме"""
    
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, from_attributes=True)
    
    id: PyObjectId
    title: str
    description: Optional[str] = None
    cover_photo_id: Optional[str] = None
    photographer_id: PyObjectId
    is_public: bool
    photos: List[str]
    photos_count: int = 0
    category: PhotoCategory
    created_at: datetime
    updated_at: datetime


class AlbumWithPhotosResponse(AlbumResponse):
    """Ответ с альбомом и фотографиями"""
    
    photos_list: List[PhotoResponse] = []


class AlbumAccessResponse(BaseModel):
    """Ответ с доступом к альбому"""
    
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, from_attributes=True)
    
    album_id: PyObjectId
    client_id: str
    access_token: str
    access_url: str
    expires_at: datetime


class MessageResponse(BaseModel):
    """Ответ с сообщением"""
    
    message: str
    detail: Optional[str] = None


class PhotosListResponse(BaseModel):
    """Ответ со списком фотографий"""
    
    photos: List[PhotoResponse]
    total: int
    skip: int
    limit: int


class AlbumsListResponse(BaseModel):
    """Ответ со списком альбомов"""
    
    albums: List[AlbumResponse]
    total: int
