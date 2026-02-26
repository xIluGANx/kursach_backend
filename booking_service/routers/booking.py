"""
API маршруты для Booking Service
"""
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from loguru import logger

from common.security import get_current_user, TokenData
from booking_service.schemas.booking import (
    BookingCreateRequest,
    BookingUpdateRequest,
    BookingStatusUpdateRequest,
    AvailabilitySlotCreateRequest,
    ReviewCreateRequest,
    BookingResponse,
    BookingWithAlbumResponse,
    AvailabilitySlotResponse,
    ReviewResponse,
    MessageResponse,
    BookingsListResponse,
    ReviewsListResponse,
    PhotographerStatsResponse
)
from booking_service.services.booking import booking_service
from booking_service.models.booking import BookingStatus, BookingType, Booking, Review


booking_router = APIRouter(prefix="/api/v1/bookings", tags=["Бронирование съёмок"])


# === Booking Endpoints ===

@booking_router.post(
    "/",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание бронирования",
    description="Создаёт новое бронирование съёмки"
)
async def create_booking(
    booking_data: BookingCreateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Создание нового бронирования съёмки.
    
    Доступно всем авторизованным пользователям (клиентам).
    """
    try:
        # Получение данных клиента из auth service (опционально)
        # Здесь используем данные из токена
        
        booking = await booking_service.create_booking(
            client_id=current_user.user_id,
            client_name=current_user.email,  # В реальном проекте - из auth service
            client_email=current_user.email,
            client_phone=None,
            photographer_id=booking_data.photographer_id,
            booking_type=booking_data.booking_type,
            title=booking_data.title,
            description=booking_data.description,
            location=booking_data.location,
            session_date=booking_data.session_date,
            duration_hours=booking_data.duration_hours,
            price=booking_data.price,
            client_comment=booking_data.client_comment
        )
        
        return booking
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@booking_router.get(
    "/",
    response_model=BookingsListResponse,
    summary="Получение списка бронирований",
    description="Возвращает список бронирований с фильтрацией"
)
async def get_bookings(
    client_id: Optional[str] = Query(None, description="ID клиента"),
    photographer_id: Optional[str] = Query(None, description="ID фотографа"),
    status: Optional[BookingStatus] = Query(None, description="Статус"),
    skip: int = Query(0, ge=0, description="Пропуск"),
    limit: int = Query(20, ge=1, le=100, description="Лимит"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение списка бронирований с фильтрацией.
    
    Клиенты видят свои бронирования, фотографы - свои заказы.
    """
    # Если не указан фильтр, показываем только свои бронирования
    if not client_id and not photographer_id:
        if current_user.role == "client":
            client_id = current_user.user_id
        elif current_user.role == "photographer":
            photographer_id = current_user.user_id
    
    bookings, total = await booking_service.get_bookings(
        client_id=client_id,
        photographer_id=photographer_id,
        status=status,
        skip=skip,
        limit=limit
    )
    
    return {
        "bookings": bookings,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@booking_router.get(
    "/{booking_id}",
    response_model=BookingResponse,
    summary="Получение бронирования",
    description="Возвращает информацию о бронировании по ID"
)
async def get_booking(
    booking_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение информации о конкретном бронировании.
    """
    booking = await booking_service.get_booking(booking_id)
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Бронирование не найдено"
        )
    
    # Проверка прав доступа
    if booking.client_id != current_user.user_id and \
       booking.photographer_id != current_user.user_id and \
       current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к этому бронированию"
        )
    
    return booking


@booking_router.put(
    "/{booking_id}",
    response_model=BookingResponse,
    summary="Обновление бронирования",
    description="Обновляет информацию о бронировании"
)
async def update_booking(
    booking_id: str,
    booking_data: BookingUpdateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Обновление информации о бронировании.
    
    Доступно клиенту или фотографу, работающему с этим бронированием.
    """
    booking = await booking_service.get_booking(booking_id)
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Бронирование не найдено"
        )
    
    # Проверка прав
    if booking.client_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для редактирования"
        )
    
    try:
        updated_booking = await booking_service.update_booking(
            booking_id=booking_id,
            title=booking_data.title,
            description=booking_data.description,
            location=booking_data.location,
            session_date=booking_data.session_date,
            duration_hours=booking_data.duration_hours,
            price=booking_data.price,
            client_comment=booking_data.client_comment
        )
        
        return updated_booking
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@booking_router.patch(
    "/{booking_id}/status",
    response_model=BookingResponse,
    summary="Обновление статуса бронирования",
    description="Обновляет статус бронирования (для фотографа)"
)
async def update_booking_status(
    booking_id: str,
    status_data: BookingStatusUpdateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Обновление статуса бронирования.
    
    Доступно только фотографу или администратору.
    """
    booking = await booking_service.get_booking(booking_id)
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Бронирование не найдено"
        )
    
    # Проверка прав (только фотограф или админ)
    if booking.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Только фотограф может изменять статус"
        )
    
    try:
        updated_booking = await booking_service.update_booking_status(
            booking_id=booking_id,
            status=status_data.status,
            photographer_comment=status_data.photographer_comment
        )
        
        return updated_booking
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@booking_router.post(
    "/{booking_id}/cancel",
    response_model=MessageResponse,
    summary="Отмена бронирования",
    description="Отменяет бронирование"
)
async def cancel_booking(
    booking_id: str,
    reason: Optional[str] = Query(None, description="Причина отмены"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Отмена бронирования.
    
    Доступно клиенту или фотографу.
    """
    booking = await booking_service.get_booking(booking_id)
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Бронирование не найдено"
        )
    
    # Проверка прав
    if booking.client_id != current_user.user_id and \
       booking.photographer_id != current_user.user_id and \
       current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для отмены"
        )
    
    try:
        success = await booking_service.cancel_booking(
            booking_id=booking_id,
            reason=reason
        )
        
        if success:
            return {"message": "Бронирование успешно отменено"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Ошибка при отмене бронирования"
            )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@booking_router.post(
    "/{booking_id}/album",
    response_model=MessageResponse,
    summary="Привязка альбома к бронированию",
    description="Привязывает альбом с готовыми фотографиями"
)
async def set_booking_album(
    booking_id: str,
    album_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Привязка альбома с готовыми фотографиями к бронированию.
    
    Доступно только фотографу.
    """
    booking = await booking_service.get_booking(booking_id)
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Бронирование не найдено"
        )
    
    # Проверка прав
    if booking.photographer_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Только фотограф может привязать альбом"
        )
    
    success = await booking_service.set_booking_album(
        booking_id=booking_id,
        album_id=album_id
    )
    
    if success:
        return {"message": "Альбом успешно привязан к бронированию"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при привязке альбома"
        )


# === Availability Slots Endpoints ===

@booking_router.post(
    "/availability",
    response_model=AvailabilitySlotResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание слота доступности",
    description="Создаёт слот доступности для фотографа"
)
async def create_availability_slot(
    slot_data: AvailabilitySlotCreateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Создание слота доступности.
    
    Доступно только фотографам.
    """
    if current_user.role not in ["photographer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Только фотографы могут создавать слоты доступности"
        )
    
    slot = await booking_service.create_availability_slot(
        photographer_id=current_user.user_id,
        date=slot_data.date,
        start_time=slot_data.start_time,
        end_time=slot_data.end_time
    )
    
    return slot


@booking_router.get(
    "/availability",
    response_model=List[AvailabilitySlotResponse],
    summary="Получение слотов доступности",
    description="Возвращает слоты доступности фотографа"
)
async def get_availability_slots(
    photographer_id: str = Query(..., description="ID фотографа"),
    start_date: Optional[datetime] = Query(None, description="Начальная дата"),
    end_date: Optional[datetime] = Query(None, description="Конечная дата"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение слотов доступности фотографа.
    """
    slots = await booking_service.get_availability_slots(
        photographer_id=photographer_id,
        start_date=start_date,
        end_date=end_date
    )
    
    return slots


@booking_router.delete(
    "/availability/{slot_id}",
    response_model=MessageResponse,
    summary="Удаление слота доступности",
    description="Удаляет слот доступности"
)
async def delete_availability_slot(
    slot_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Удаление слота доступности.
    
    Доступно только фотографу, которому принадлежит слот.
    """
    try:
        success = await booking_service.delete_availability_slot(slot_id)
        
        if success:
            return {"message": "Слот доступности успешно удалён"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Слот не найден"
            )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# === Reviews Endpoints ===

@booking_router.post(
    "/{booking_id}/review",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание отзыва",
    description="Создаёт отзыв о съёмке"
)
async def create_review(
    booking_id: str,
    review_data: ReviewCreateRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Создание отзыва о завершённой съёмке.
    
    Доступно только клиенту, который сделал бронирование.
    """
    try:
        booking = await booking_service.get_booking(booking_id)
        
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Бронирование не найдено"
            )
        
        review = await booking_service.create_review(
            booking_id=booking_id,
            client_id=current_user.user_id,
            photographer_id=booking.photographer_id,
            rating=review_data.rating,
            comment=review_data.comment,
            is_public=review_data.is_public
        )
        
        return review
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@booking_router.get(
    "/reviews",
    response_model=ReviewsListResponse,
    summary="Получение списка отзывов",
    description="Возвращает список отзывов с фильтрацией"
)
async def get_reviews(
    photographer_id: Optional[str] = Query(None, description="ID фотографа"),
    client_id: Optional[str] = Query(None, description="ID клиента"),
    skip: int = Query(0, ge=0, description="Пропуск"),
    limit: int = Query(20, ge=1, le=100, description="Лимит"),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение списка отзывов.
    """
    reviews, total, average_rating = await booking_service.get_reviews(
        photographer_id=photographer_id,
        client_id=client_id,
        skip=skip,
        limit=limit
    )
    
    return {
        "reviews": reviews,
        "total": total,
        "average_rating": round(average_rating, 2)
    }


@booking_router.get(
    "/photographers/{photographer_id}/stats",
    response_model=PhotographerStatsResponse,
    summary="Статистика фотографа",
    description="Возвращает статистику работы фотографа"
)
async def get_photographer_stats(
    photographer_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Получение статистики работы фотографа.
    """
    stats = await booking_service.get_photographer_stats(photographer_id)
    
    return stats
