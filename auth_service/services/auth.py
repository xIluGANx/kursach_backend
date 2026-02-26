"""
Сервис для работы с пользователями
"""
from datetime import datetime, timedelta
from typing import Optional, List
from loguru import logger
from beanie import PydanticObjectId

from auth_service.models.user import User, RefreshToken, UserRole
from common.security import get_password_hash, verify_password, create_access_token


class AuthService:
    """Сервис авторизации и регистрации"""
    
    @staticmethod
    async def register_user(
        email: str,
        password: str,
        full_name: str,
        phone: Optional[str] = None,
        role: UserRole = UserRole.CLIENT
    ) -> User:
        """Регистрация нового пользователя"""
        
        # Проверка существования пользователя
        existing_user = await User.find_one(User.email == email)
        if existing_user:
            raise ValueError("Пользователь с таким email уже существует")
        
        # Хеширование пароля
        hashed_password = get_password_hash(password)
        
        # Создание пользователя
        user = User(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            phone=phone,
            role=role
        )
        
        await user.insert()
        logger.info(f"Зарегистрирован новый пользователь: {email}")
        
        return user
    
    @staticmethod
    async def authenticate_user(email: str, password: str) -> Optional[User]:
        """Аутентификация пользователя"""
        
        user = await User.find_one(User.email == email)
        if not user:
            return None
        
        if not user.is_active:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        return user
    
    @staticmethod
    async def create_tokens(user: User) -> dict:
        """Создание access и refresh токенов"""
        
        # Access token
        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email,
                "role": user.role.value
            }
        )
        
        # Refresh token (простая реализация)
        refresh_token = create_access_token(
            data={
                "sub": str(user.id),
                "type": "refresh"
            },
            expires_delta=timedelta(days=7)
        )
        
        # Сохранение refresh токена
        refresh_token_obj = RefreshToken(
            user_id=str(user.id),
            token=refresh_token,
            expires_at=datetime.utcnow() + timedelta(days=7)
        )
        await refresh_token_obj.insert()
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 1800  # 30 минут
        }
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[User]:
        """Получение пользователя по ID"""
        return await User.get(PydanticObjectId(user_id))
    
    @staticmethod
    async def get_user_by_email(email: str) -> Optional[User]:
        """Получение пользователя по email"""
        return await User.find_one(User.email == email)
    
    @staticmethod
    async def update_user(
        user_id: str,
        full_name: Optional[str] = None,
        phone: Optional[str] = None,
        bio: Optional[str] = None,
        avatar_url: Optional[str] = None
    ) -> Optional[User]:
        """Обновление профиля пользователя"""
        
        user = await User.get(PydanticObjectId(user_id))
        if not user:
            return None
        
        update_data = {}
        if full_name is not None:
            update_data["full_name"] = full_name
        if phone is not None:
            update_data["phone"] = phone
        if bio is not None:
            update_data["bio"] = bio
        if avatar_url is not None:
            update_data["avatar_url"] = avatar_url
        
        update_data["updated_at"] = datetime.utcnow()
        
        await user.set(update_data)
        await user.save()
        
        logger.info(f"Профиль пользователя {user.email} обновлён")
        
        return user
    
    @staticmethod
    async def revoke_refresh_token(token: str) -> bool:
        """Отзыв refresh токена"""
        
        refresh_token = await RefreshToken.find_one(RefreshToken.token == token)
        if refresh_token:
            refresh_token.is_revoked = True
            await refresh_token.save()
            return True
        return False
    
    @staticmethod
    async def get_all_users(skip: int = 0, limit: int = 10) -> List[User]:
        """Получение списка пользователей (для админа)"""
        return await User.find_all().skip(skip).limit(limit).to_list()


auth_service = AuthService()
