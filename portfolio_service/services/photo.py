"""
Сервис для работы с портфолио (фотографии и альбомы)
"""
import os
import uuid
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
from loguru import logger
from beanie import PydanticObjectId
from PIL import Image
import aiofiles

from portfolio_service.models.photo import Photo, Album, ClientAlbumAccess, PhotoCategory, PhotoStatus
from common.config import settings
from common.rabbitmq import rabbitmq_client


class PortfolioService:
    """Сервис управления портфолио"""
    
    # Разрешённые MIME-типы
    ALLOWED_MIME_TYPES = {
        "image/jpeg",
        "image/png",
        "image/gif",
        "image/webp"
    }
    
    # Максимальный размер файла (10 MB)
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    @staticmethod
    async def upload_photo(
        file_path: str,
        file_size: int,
        mime_type: str,
        title: str,
        description: Optional[str],
        category: PhotoCategory,
        tags: List[str],
        is_public: bool,
        photographer_id: str
    ) -> Photo:
        """Загрузка новой фотографии"""
        
        # Проверка типа файла
        if mime_type not in PortfolioService.ALLOWED_MIME_TYPES:
            raise ValueError(f"Недопустимый тип файла: {mime_type}")
        
        # Проверка размера
        if file_size > PortfolioService.MAX_FILE_SIZE:
            raise ValueError(f"Файл слишком большой (макс. {PortfolioService.MAX_FILE_SIZE} байт)")
        
        # Получение размеров изображения
        width, height = await PortfolioService._get_image_dimensions(file_path)
        
        # Создание записи фотографии
        photo = Photo(
            title=title,
            description=description,
            file_path=file_path,
            file_size=file_size,
            mime_type=mime_type,
            width=width,
            height=height,
            category=category,
            tags=tags,
            is_public=is_public,
            photographer_id=photographer_id,
            status=PhotoStatus.READY
        )
        
        await photo.insert()
        
        # Генерация миниатюры (асинхронно через RabbitMQ)
        await PortfolioService._notify_thumbnail_generation(str(photo.id), file_path)
        
        logger.info(f"Загружена новая фотография: {title} (ID: {photo.id})")
        
        return photo
    
    @staticmethod
    async def _get_image_dimensions(file_path: str) -> Tuple[Optional[int], Optional[int]]:
        """Получение размеров изображения"""
        try:
            with Image.open(file_path) as img:
                return img.width, img.height
        except Exception as e:
            logger.error(f"Ошибка получения размеров изображения: {e}")
            return None, None
    
    @staticmethod
    async def _notify_thumbnail_generation(photo_id: str, file_path: str):
        """Отправка уведомления о генерации миниатюры"""
        try:
            await rabbitmq_client.publish_message(
                exchange_name="portfolio_events",
                routing_key="photo.thumbnail.generate",
                message={
                    "photo_id": photo_id,
                    "file_path": file_path,
                    "event_type": "thumbnail_generation"
                }
            )
        except Exception as e:
            logger.error(f"Ошибка отправки события генерации миниатюры: {e}")
    
    @staticmethod
    async def get_photo(photo_id: str) -> Optional[Photo]:
        """Получение фотографии по ID"""
        return await Photo.get(PydanticObjectId(photo_id))
    
    @staticmethod
    async def get_photos(
        photographer_id: Optional[str] = None,
        category: Optional[PhotoCategory] = None,
        is_public: bool = True,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Photo], int]:
        """Получение списка фотографий с фильтрацией"""
        
        query = {}
        
        if photographer_id:
            query["photographer_id"] = photographer_id
        
        if category:
            query["category"] = category.value if isinstance(category, PhotoCategory) else category
        
        if is_public is not None:
            query["is_public"] = is_public
        
        photos = await Photo.find(query).skip(skip).limit(limit).to_list()
        total = await Photo.find(query).count()
        
        return photos, total
    
    @staticmethod
    async def update_photo(
        photo_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        category: Optional[PhotoCategory] = None,
        tags: Optional[List[str]] = None,
        is_public: Optional[bool] = None
    ) -> Optional[Photo]:
        """Обновление информации о фотографии"""
        
        photo = await Photo.get(PydanticObjectId(photo_id))
        if not photo:
            return None
        
        update_data = {}
        
        if title is not None:
            update_data["title"] = title
        if description is not None:
            update_data["description"] = description
        if category is not None:
            update_data["category"] = category
        if tags is not None:
            update_data["tags"] = tags
        if is_public is not None:
            update_data["is_public"] = is_public
        
        update_data["updated_at"] = datetime.utcnow()
        
        await photo.set(update_data)
        await photo.save()
        
        logger.info(f"Фотография {photo_id} обновлена")
        
        return photo
    
    @staticmethod
    async def delete_photo(photo_id: str) -> bool:
        """Удаление фотографии"""
        
        photo = await Photo.get(PydanticObjectId(photo_id))
        if not photo:
            return False
        
        # Удаление файла
        try:
            if os.path.exists(photo.file_path):
                os.remove(photo.file_path)
        except Exception as e:
            logger.error(f"Ошибка удаления файла фотографии: {e}")
        
        # Удаление из альбомов
        await Album.find(Album.photos == photo_id).update(
            {"$pull": {"photos": photo_id}}
        )
        
        # Удаление записи
        await photo.delete()
        
        logger.info(f"Фотография {photo_id} удалена")
        
        return True
    
    @staticmethod
    async def increment_views(photo_id: str) -> Optional[Photo]:
        """Увеличение счётчика просмотров"""
        
        photo = await Photo.get(PydanticObjectId(photo_id))
        if not photo:
            return None
        
        photo.views_count += 1
        await photo.save()
        
        return photo
    
    # === Album Methods ===
    
    @staticmethod
    async def create_album(
        title: str,
        description: Optional[str],
        category: PhotoCategory,
        is_public: bool,
        photographer_id: str
    ) -> Album:
        """Создание нового альбома"""
        
        album = Album(
            title=title,
            description=description,
            category=category,
            is_public=is_public,
            photographer_id=photographer_id
        )
        
        await album.insert()
        
        logger.info(f"Создан новый альбом: {title} (ID: {album.id})")
        
        return album
    
    @staticmethod
    async def get_album(album_id: str) -> Optional[Album]:
        """Получение альбома по ID"""
        return await Album.get(PydanticObjectId(album_id))
    
    @staticmethod
    async def get_albums(
        photographer_id: Optional[str] = None,
        category: Optional[PhotoCategory] = None,
        is_public: bool = True,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Album], int]:
        """Получение списка альбомов с фильтрацией"""
        
        query = {}
        
        if photographer_id:
            query["photographer_id"] = photographer_id
        
        if category:
            query["category"] = category.value if isinstance(category, PhotoCategory) else category
        
        if is_public is not None:
            query["is_public"] = is_public
        
        albums = await Album.find(query).skip(skip).limit(limit).to_list()
        total = await Album.find(query).count()
        
        return albums, total
    
    @staticmethod
    async def update_album(
        album_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        category: Optional[PhotoCategory] = None,
        is_public: Optional[bool] = None,
        cover_photo_id: Optional[str] = None
    ) -> Optional[Album]:
        """Обновление альбома"""
        
        album = await Album.get(PydanticObjectId(album_id))
        if not album:
            return None
        
        update_data = {}
        
        if title is not None:
            update_data["title"] = title
        if description is not None:
            update_data["description"] = description
        if category is not None:
            update_data["category"] = category
        if is_public is not None:
            update_data["is_public"] = is_public
        if cover_photo_id is not None:
            update_data["cover_photo_id"] = cover_photo_id
        
        update_data["updated_at"] = datetime.utcnow()
        
        await album.set(update_data)
        await album.save()
        
        logger.info(f"Альбом {album_id} обновлён")
        
        return album
    
    @staticmethod
    async def delete_album(album_id: str) -> bool:
        """Удаление альбома"""
        
        album = await Album.get(PydanticObjectId(album_id))
        if not album:
            return False
        
        # Удаление доступа клиентов
        await ClientAlbumAccess.find(
            ClientAlbumAccess.album_id == album_id
        ).delete()
        
        await album.delete()
        
        logger.info(f"Альбом {album_id} удалён")
        
        return True
    
    @staticmethod
    async def add_photo_to_album(album_id: str, photo_id: str) -> bool:
        """Добавление фотографии в альбом"""
        
        album = await Album.get(PydanticObjectId(album_id))
        if not album:
            return False
        
        photo = await Photo.get(PydanticObjectId(photo_id))
        if not photo:
            return False
        
        # Проверка прав фотографа
        if album.photographer_id != photo.photographer_id:
            raise ValueError("Фотография принадлежит другому фотографу")
        
        if photo_id not in album.photos:
            album.photos.append(photo_id)
            
            # Обновление обложки если это первая фотография
            if not album.cover_photo_id:
                album.cover_photo_id = photo_id
            
            album.updated_at = datetime.utcnow()
            await album.save()
        
        logger.info(f"Фотография {photo_id} добавлена в альбом {album_id}")
        
        return True
    
    @staticmethod
    async def remove_photo_from_album(album_id: str, photo_id: str) -> bool:
        """Удаление фотографии из альбома"""
        
        album = await Album.get(PydanticObjectId(album_id))
        if not album:
            return False
        
        if photo_id in album.photos:
            album.photos.remove(photo_id)
            
            # Сброс обложки если удалили её
            if album.cover_photo_id == photo_id:
                album.cover_photo_id = album.photos[0] if album.photos else None
            
            album.updated_at = datetime.utcnow()
            await album.save()
        
        logger.info(f"Фотография {photo_id} удалена из альбома {album_id}")
        
        return True
    
    @staticmethod
    async def grant_album_access(
        album_id: str,
        client_id: str,
        expires_in_days: int = 7
    ) -> ClientAlbumAccess:
        """Предоставление доступа клиента к альбому"""
        
        album = await Album.get(PydanticObjectId(album_id))
        if not album:
            raise ValueError("Альбом не найден")
        
        # Генерация токена доступа
        access_token = str(uuid.uuid4())
        
        access = ClientAlbumAccess(
            album_id=album_id,
            client_id=client_id,
            access_token=access_token,
            expires_at=datetime.utcnow() + timedelta(days=expires_in_days)
        )
        
        await access.insert()
        
        logger.info(f"Предоставлен доступ к альбому {album_id} для клиента {client_id}")
        
        return access
    
    @staticmethod
    async def get_album_by_access_token(access_token: str) -> Optional[Album]:
        """Получение альбома по токену доступа"""
        
        access = await ClientAlbumAccess.find_one(
            ClientAlbumAccess.access_token == access_token,
            ClientAlbumAccess.is_active == True
        )
        
        if not access:
            return None
        
        if access.expires_at < datetime.utcnow():
            access.is_active = False
            await access.save()
            return None
        
        return await Album.get(PydanticObjectId(access.album_id))


portfolio_service = PortfolioService()
