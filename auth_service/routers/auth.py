"""
API маршруты для Auth Service
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from loguru import logger

from common.security import get_current_user, TokenData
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
from auth_service.services.auth import auth_service
from auth_service.models.user import UserRole


auth_router = APIRouter(prefix="/api/v1/auth", tags=["Авторизация и регистрация"])


@auth_router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация нового пользователя",
    description="Создаёт нового пользователя и возвращает токены доступа"
)
async def register(user_data: UserRegisterRequest):
    """
    Регистрация нового пользователя в системе.
    
    - **email**: Уникальный email пользователя
    - **password**: Пароль (минимум 8 символов)
    - **full_name**: Полное имя
    - **phone**: Номер телефона (опционально)
    - **role**: Роль пользователя (client или photographer)
    """
    try:
        # Регистрация пользователя
        user = await auth_service.register_user(
            email=user_data.email,
            password=user_data.password,
            full_name=user_data.full_name,
            phone=user_data.phone,
            role=user_data.role
        )
        
        # Создание токенов
        tokens = await auth_service.create_tokens(user)
        
        logger.info(f"Пользователь {user.email} успешно зарегистрирован")
        
        return {
            "user": user,
            "tokens": tokens
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@auth_router.post(
    "/login",
    response_model=AuthResponse,
    summary="Авторизация пользователя",
    description="Проверяет учётные данные и возвращает токены доступа"
)
async def login(credentials: UserLoginRequest):
    """
    Авторизация пользователя по email и паролю.
    
    Возвращает access и refresh токены для последующих запросов.
    """
    user = await auth_service.authenticate_user(
        email=credentials.email,
        password=credentials.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    tokens = await auth_service.create_tokens(user)
    
    logger.info(f"Пользователь {user.email} успешно авторизован")
    
    return {
        "user": user,
        "tokens": tokens
    }


@auth_router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Обновление access токена",
    description="Обновляет access токен с использованием refresh токена"
)
async def refresh_token(token_data: TokenRefreshRequest):
    """
    Обновление пары токенов с использованием refresh токена.
    """
    # Проверка refresh токена
    from common.security import decode_access_token
    
    payload = decode_access_token(token_data.refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный refresh токен"
        )
    
    # Проверка на отзыв
    from auth_service.models.user import RefreshToken
    refresh_token_obj = await RefreshToken.find_one(
        RefreshToken.token == token_data.refresh_token
    )
    
    if not refresh_token_obj or refresh_token_obj.is_revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh токен был отозван"
        )
    
    # Получение пользователя
    user = await auth_service.get_user_by_id(payload.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Отзыв старого токена
    await auth_service.revoke_refresh_token(token_data.refresh_token)
    
    # Создание новых токенов
    tokens = await auth_service.create_tokens(user)
    
    return tokens


@auth_router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Выход из системы",
    description="Отзывает refresh токен пользователя"
)
async def logout(
    token_data: TokenRefreshRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Выход из системы с отзывом refresh токена.
    """
    await auth_service.revoke_refresh_token(token_data.refresh_token)
    
    logger.info(f"Пользователь {current_user.email} вышел из системы")
    
    return {"message": "Успешный выход из системы"}


@auth_router.get(
    "/me",
    response_model=UserResponse,
    summary="Получение текущего пользователя",
    description="Возвращает данные авторизованного пользователя"
)
async def get_me(current_user: TokenData = Depends(get_current_user)):
    """
    Получение информации о текущем авторизованном пользователе.
    """
    user = await auth_service.get_user_by_id(current_user.user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    return user


@auth_router.put(
    "/me",
    response_model=UserResponse,
    summary="Обновление профиля",
    description="Обновляет данные профиля текущего пользователя"
)
async def update_profile(
    update_data: UserUpdateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Обновление профиля текущего пользователя.
    
    Можно обновить: имя, телефон, биографию, аватар.
    """
    user = await auth_service.update_user(
        user_id=current_user.user_id,
        full_name=update_data.full_name,
        phone=update_data.phone,
        bio=update_data.bio,
        avatar_url=update_data.avatar_url
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    return user


@auth_router.get(
    "/users",
    response_model=List[UserResponse],
    summary="Получение списка пользователей",
    description="Возвращает список всех пользователей (только для админов)"
)
async def get_all_users(
    skip: int = 0,
    limit: int = 10,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение списка всех пользователей системы.
    
    Доступно только пользователям с ролью admin.
    """
    if current_user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Требуется роль администратора"
        )
    
    users = await auth_service.get_all_users(skip=skip, limit=limit)
    return users


@auth_router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    summary="Получение пользователя по ID",
    description="Возвращает данные пользователя по его идентификатору"
)
async def get_user(
    user_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение информации о пользователе по его ID.
    """
    user = await auth_service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Проверка прав доступа
    if current_user.role != UserRole.ADMIN.value and current_user.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для просмотра этого профиля"
        )
    
    return user
