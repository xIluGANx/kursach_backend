"""
Schemas package for Auth Service
"""
from auth_service.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    UserUpdateRequest,
    TokenRefreshRequest,
    TokenResponse,
    UserResponse,
    AuthResponse,
    MessageResponse
)

__all__ = [
    "UserRegisterRequest",
    "UserLoginRequest",
    "UserUpdateRequest",
    "TokenRefreshRequest",
    "TokenResponse",
    "UserResponse",
    "AuthResponse",
    "MessageResponse"
]
