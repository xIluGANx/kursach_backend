"""
Модели данных для Auth Service
"""
from datetime import datetime
from typing import Optional
from beanie import Document
from pydantic import EmailStr, Field
from enum import Enum


class UserRole(str, Enum):
    """Роли пользователей"""
    CLIENT = "client"
    PHOTOGRAPHER = "photographer"
    ADMIN = "admin"


class User(Document):
    """Модель пользователя"""
    
    email: EmailStr = Field(..., unique=True, index=True)
    hashed_password: str
    full_name: str
    role: UserRole = UserRole.CLIENT
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "users"
    
    def __repr__(self):
        return f"<User {self.email}>"


class RefreshToken(Document):
    """Модель refresh-токена"""
    
    user_id: str = Field(index=True)
    token: str = Field(unique=True, index=True)
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_revoked: bool = False
    
    class Settings:
        name = "refresh_tokens"
