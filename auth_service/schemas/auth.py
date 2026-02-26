"""
Схемы (DTO) для Auth Service
"""
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from bson import ObjectId
from auth_service.models.user import UserRole


# === Custom Pydantic type for ObjectId ===
class PyObjectId(str):
    """Pydantic type for MongoDB ObjectId"""
    
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.no_info_after_validator_function(
            cls.validate,
            core_schema.any_schema()
        )
    
    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return str(v)
        return str(v)


# === Request Schemas ===

class UserRegisterRequest(BaseModel):
    """Запрос на регистрацию пользователя"""
    
    email: EmailStr
    password: str = Field(..., min_length=8, description="Пароль минимум 8 символов")
    full_name: str = Field(..., min_length=2, max_length=100)
    phone: Optional[str] = None
    role: UserRole = UserRole.CLIENT
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "SecurePass123!",
                "full_name": "Иван Петров",
                "phone": "+7 (999) 123-45-67",
                "role": "client"
            }
        }


class UserLoginRequest(BaseModel):
    """Запрос на авторизацию"""
    
    email: EmailStr
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "SecurePass123!"
            }
        }


class UserUpdateRequest(BaseModel):
    """Запрос на обновление профиля"""
    
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=500)
    avatar_url: Optional[str] = None


class TokenRefreshRequest(BaseModel):
    """Запрос на обновление токена"""
    
    refresh_token: str


# === Response Schemas ===

class TokenResponse(BaseModel):
    """Ответ с токенами"""
    
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    """Ответ с данными пользователя"""
    
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, from_attributes=True)
    
    id: PyObjectId
    email: EmailStr
    full_name: str
    role: UserRole
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool
    is_verified: bool
    created_at: datetime


class AuthResponse(BaseModel):
    """Ответ после авторизации"""
    
    user: UserResponse
    tokens: TokenResponse


class MessageResponse(BaseModel):
    """Ответ с сообщением"""
    
    message: str
    detail: Optional[str] = None
