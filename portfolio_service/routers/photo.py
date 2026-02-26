"""
API маршруты для Portfolio Service
"""
import os
import uuid
import aiofiles
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from loguru import logger
from beanie import PydanticObjectId

from common.security import get_current_user, TokenData
from portfolio_service.schemas.photo import (
    PhotoUploadRequest,
    PhotoUpdateRequest,
    AlbumCreateRequest,
    AlbumUpdateRequest,
    AddPhotoToAlbumRequest,
    GrantAlbumAccessRequest,
    PhotoResponse,
    PhotoUploadResponse,
    AlbumResponse,
    AlbumWithPhotosResponse,
    AlbumAccessResponse,
    MessageResponse,
    PhotosListResponse,
    AlbumsListResponse
)
from portfolio_service.services.photo import portfolio_service
from portfolio_service.models.photo import PhotoCategory, Photo, Album
from common.config import settings


photo_router = APIRouter(prefix="/api/v1/portfolio", tags=["Портфолио"])


# === Photo Endpoints ===

@photo_router.post(
    "/photos/upload",
    response_model=PhotoUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Загрузка фотографии",
    description="Загружает новую фотографию в портфолио"
)
async def upload_photo(
    file: UploadFile = File(..., description="Файл фотографии"),
    title: str = Form(..., description="Название фотографии"),
    description: Optional[str] = Form(None, description="Описание"),
    category: PhotoCategory = Form(PhotoCategory.OTHER, description="Категория"),
    tags: str = Form("", description="Теги через запятую"),
    is_public: bool = Form(True, description="Публичность"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Загрузка новой фотографии в портфолио.
    
    Требуется авторизация. Доступно только фотографам.
    """
    if current_user.role not in ["photographer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Только фотографы могут загружать фотографии"
        )
    
    # Проверка файла
    if not file.content_type or file.content_type not in portfolio_service.ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недопустимый тип файла. Разрешены: {portfolio_service.ALLOWED_MIME_TYPES}"
        )
    
    # Создание директории для загрузок
    upload_dir = os.path.join(settings.FILE_STORAGE_PATH, "photos")
    os.makedirs(upload_dir, exist_ok=True)
    
    # Генерация уникального имени файла
    file_extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Сохранение файла
    try:
        async with aiofiles.open(file_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
    except Exception as e:
        logger.error(f"Ошибка сохранения файла: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при сохранении файла"
        )
    
    # Парсинг тегов
    tags_list = [tag.strip() for tag in tags.split(",") if tag.strip()] if tags else []
    
    try:
        photo = await portfolio_service.upload_photo(
            file_path=file_path,
            file_size=len(content),
            mime_type=file.content_type,
            title=title,
            description=description,
            category=category,
            tags=tags_list,
            is_public=is_public,
            photographer_id=current_user.user_id
        )
        
        return {
            "photo": photo,
            "message": "Фотография успешно загружена"
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@photo_router.get(
    "/photos",
    response_model=PhotosListResponse,
    summary="Получение списка фотографий",
    description="Возвращает список фотографий с фильтрацией"
)
async def get_photos(
    photographer_id: Optional[str] = Query(None, description="ID фотографа"),
    category: Optional[PhotoCategory] = Query(None, description="Категория"),
    is_public: bool = Query(True, description="Только публичные"),
    skip: int = Query(0, ge=0, description="Пропуск"),
    limit: int = Query(20, ge=1, le=100, description="Лимит"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение списка фотографий с возможностью фильтрации.
    """
    photos, total = await portfolio_service.get_photos(
        photographer_id=photographer_id,
        category=category,
        is_public=is_public,
        skip=skip,
        limit=limit
    )
    
    return {
        "photos": photos,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@photo_router.get(
    "/photos/{photo_id}",
    response_model=PhotoResponse,
    summary="Получение фотографии",
    description="Возвращает информацию о фотографии по ID"
)
async def get_photo(
    photo_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение информации о конкретной фотографии.
    """
    photo = await portfolio_service.get_photo(photo_id)
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Фотография не найдена"
        )
    
    # Увеличение счётчика просмотров
    await portfolio_service.increment_views(photo_id)
    
    return photo


@photo_router.put(
    "/photos/{photo_id}",
    response_model=PhotoResponse,
    summary="Обновление фотографии",
    description="Обновляет информацию о фотографии"
)
async def update_photo(
    photo_id: str,
    photo_data: PhotoUpdateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Обновление информации о фотографии.
    
    Требуется авторизация. Доступно только владельцу или админу.
    """
    photo = await portfolio_service.get_photo(photo_id)
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Фотография не найдена"
        )
    
    # Проверка прав
    if photo.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для редактирования"
        )
    
    updated_photo = await portfolio_service.update_photo(
        photo_id=photo_id,
        title=photo_data.title,
        description=photo_data.description,
        category=photo_data.category,
        tags=photo_data.tags,
        is_public=photo_data.is_public
    )
    
    return updated_photo


@photo_router.delete(
    "/photos/{photo_id}",
    response_model=MessageResponse,
    summary="Удаление фотографии",
    description="Удаляет фотографию из портфолио"
)
async def delete_photo(
    photo_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Удаление фотографии.
    
    Требуется авторизация. Доступно только владельцу или админу.
    """
    photo = await portfolio_service.get_photo(photo_id)
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Фотография не найдена"
        )
    
    # Проверка прав
    if photo.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для удаления"
        )
    
    success = await portfolio_service.delete_photo(photo_id)
    
    if success:
        return {"message": "Фотография успешно удалена"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при удалении фотографии"
        )


@photo_router.get(
    "/photos/{photo_id}/file",
    summary="Получение файла фотографии",
    description="Возвращает файл фотографии"
)
async def get_photo_file(
    photo_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение файла фотографии.
    """
    photo = await portfolio_service.get_photo(photo_id)
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Фотография не найдена"
        )
    
    # Проверка доступа
    if not photo.is_public and photo.photographer_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к этой фотографии"
        )
    
    if not os.path.exists(photo.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Файл не найден"
        )
    
    return FileResponse(
        photo.file_path,
        media_type=photo.mime_type,
        filename=os.path.basename(photo.file_path)
    )


# === Album Endpoints ===

@photo_router.post(
    "/albums",
    response_model=AlbumResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание альбома",
    description="Создаёт новый альбом в портфолио"
)
async def create_album(
    album_data: AlbumCreateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Создание нового альбома.
    
    Требуется авторизация. Доступно только фотографам.
    """
    if current_user.role not in ["photographer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Только фотографы могут создавать альбомы"
        )
    
    album = await portfolio_service.create_album(
        title=album_data.title,
        description=album_data.description,
        category=album_data.category,
        is_public=album_data.is_public,
        photographer_id=current_user.user_id
    )
    
    return album


@photo_router.get(
    "/albums",
    response_model=AlbumsListResponse,
    summary="Получение списка альбомов",
    description="Возвращает список альбомов с фильтрацией"
)
async def get_albums(
    photographer_id: Optional[str] = Query(None, description="ID фотографа"),
    category: Optional[PhotoCategory] = Query(None, description="Категория"),
    is_public: bool = Query(True, description="Только публичные"),
    skip: int = Query(0, ge=0, description="Пропуск"),
    limit: int = Query(20, ge=1, le=100, description="Лимит"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение списка альбомов с возможностью фильтрации.
    """
    albums, total = await portfolio_service.get_albums(
        photographer_id=photographer_id,
        category=category,
        is_public=is_public,
        skip=skip,
        limit=limit
    )
    
    return {
        "albums": albums,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@photo_router.get(
    "/albums/{album_id}",
    response_model=AlbumWithPhotosResponse,
    summary="Получение альбома",
    description="Возвращает альбом со списком фотографий"
)
async def get_album(
    album_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение альбома со всеми фотографиями.
    """
    album = await portfolio_service.get_album(album_id)
    
    if not album:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альбом не найден"
        )
    
    # Проверка доступа
    if not album.is_public and album.photographer_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к этому альбому"
        )
    
    # Загрузка фотографий
    photos_list = []
    for photo_id in album.photos:
        photo = await portfolio_service.get_photo(photo_id)
        if photo:
            photos_list.append(photo)
    
    result = AlbumWithPhotosResponse(
        id=album.id,
        title=album.title,
        description=album.description,
        cover_photo_id=album.cover_photo_id,
        photographer_id=album.photographer_id,
        is_public=album.is_public,
        photos=album.photos,
        photos_count=len(album.photos),
        category=album.category,
        created_at=album.created_at,
        updated_at=album.updated_at,
        photos_list=photos_list
    )
    
    return result


@photo_router.put(
    "/albums/{album_id}",
    response_model=AlbumResponse,
    summary="Обновление альбома",
    description="Обновляет информацию об альбоме"
)
async def update_album(
    album_id: str,
    album_data: AlbumUpdateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Обновление информации об альбоме.
    
    Требуется авторизация. Доступно только владельцу или админу.
    """
    album = await portfolio_service.get_album(album_id)
    
    if not album:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альбом не найден"
        )
    
    # Проверка прав
    if album.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для редактирования"
        )
    
    updated_album = await portfolio_service.update_album(
        album_id=album_id,
        title=album_data.title,
        description=album_data.description,
        category=album_data.category,
        is_public=album_data.is_public,
        cover_photo_id=album_data.cover_photo_id
    )
    
    return updated_album


@photo_router.delete(
    "/albums/{album_id}",
    response_model=MessageResponse,
    summary="Удаление альбома",
    description="Удаляет альбом из портфолио"
)
async def delete_album(
    album_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Удаление альбома.
    
    Требуется авторизация. Доступно только владельцу или админу.
    """
    album = await portfolio_service.get_album(album_id)
    
    if not album:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альбом не найден"
        )
    
    # Проверка прав
    if album.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для удаления"
        )
    
    success = await portfolio_service.delete_album(album_id)
    
    if success:
        return {"message": "Альбом успешно удалён"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при удалении альбома"
        )


@photo_router.post(
    "/albums/{album_id}/photos",
    response_model=MessageResponse,
    summary="Добавление фотографии в альбом",
    description="Добавляет фотографию в существующий альбом"
)
async def add_photo_to_album(
    album_id: str,
    photo_data: AddPhotoToAlbumRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Добавление фотографии в альбом.
    
    Требуется авторизация. Доступно только владельцу альбома.
    """
    album = await portfolio_service.get_album(album_id)
    
    if not album:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альбом не найден"
        )
    
    # Проверка прав
    if album.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для редактирования альбома"
        )
    
    try:
        success = await portfolio_service.add_photo_to_album(
            album_id=album_id,
            photo_id=photo_data.photo_id
        )
        
        if success:
            return {"message": "Фотография добавлена в альбом"}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Не удалось добавить фотографию"
            )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@photo_router.delete(
    "/albums/{album_id}/photos/{photo_id}",
    response_model=MessageResponse,
    summary="Удаление фотографии из альбома",
    description="Удаляет фотографию из альбома (не удаляя саму фотографию)"
)
async def remove_photo_from_album(
    album_id: str,
    photo_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Удаление фотографии из альбома.
    
    Фотография остаётся в портфолио, удаляется только связь с альбомом.
    """
    album = await portfolio_service.get_album(album_id)
    
    if not album:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альбом не найден"
        )
    
    # Проверка прав
    if album.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для редактирования альбома"
        )
    
    success = await portfolio_service.remove_photo_from_album(
        album_id=album_id,
        photo_id=photo_id
    )
    
    if success:
        return {"message": "Фотография удалена из альбома"}
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось удалить фотографию из альбома"
        )


# === Client Access Endpoints ===

@photo_router.post(
    "/albums/{album_id}/access",
    response_model=AlbumAccessResponse,
    summary="Предоставление доступа к альбому",
    description="Создаёт токен доступа для клиента к приватному альбому"
)
async def grant_album_access(
    album_id: str,
    access_data: GrantAlbumAccessRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Предоставление доступа клиенту к приватному альбому.
    
    Генерирует уникальный токен доступа с ограниченным сроком действия.
    """
    album = await portfolio_service.get_album(album_id)
    
    if not album:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альбом не найден"
        )
    
    # Проверка прав
    if album.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для предоставления доступа"
        )
    
    try:
        access = await portfolio_service.grant_album_access(
            album_id=album_id,
            client_id=access_data.client_id,
            expires_in_days=access_data.expires_in_days
        )
        
        return {
            "album_id": access.album_id,
            "client_id": access.client_id,
            "access_token": access.access_token,
            "access_url": f"/api/v1/portfolio/albums/access/{access.access_token}",
            "expires_at": access.expires_at
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@photo_router.get(
    "/albums/access/{access_token}",
    response_model=AlbumWithPhotosResponse,
    summary="Доступ к альбому по токену",
    description="Получение альбома по токену доступа (для клиентов)"
)
async def get_album_by_access_token(access_token: str):
    """
    Получение альбома по токену доступа.
    
    Не требует авторизации. Используется клиентами для просмотра приватных альбомов.
    """
    album = await portfolio_service.get_album_by_access_token(access_token)
    
    if not album:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альбом не найден или токен доступа недействителен"
        )
    
    # Загрузка фотографий
    photos_list = []
    for photo_id in album.photos:
        photo = await portfolio_service.get_photo(photo_id)
        if photo:
            photos_list.append(photo)
    
    result = AlbumWithPhotosResponse(
        id=album.id,
        title=album.title,
        description=album.description,
        cover_photo_id=album.cover_photo_id,
        photographer_id=album.photographer_id,
        is_public=album.is_public,
        photos=album.photos,
        photos_count=len(album.photos),
        category=album.category,
        created_at=album.created_at,
        updated_at=album.updated_at,
        photos_list=photos_list
    )
    
    return result
