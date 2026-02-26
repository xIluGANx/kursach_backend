"""
Сервис для управления бронированиями
"""
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
from loguru import logger
from beanie import PydanticObjectId

from booking_service.models.booking import Booking, AvailabilitySlot, Review, BookingStatus, BookingType
from common.rabbitmq import rabbitmq_client


class BookingService:
    """Сервис управления бронированиями съёмок"""
    
    @staticmethod
    async def create_booking(
        client_id: str,
        client_name: str,
        client_email: str,
        client_phone: Optional[str],
        photographer_id: str,
        booking_type: BookingType,
        title: str,
        description: Optional[str],
        location: Optional[str],
        session_date: datetime,
        duration_hours: int,
        price: float,
        client_comment: Optional[str] = None
    ) -> Booking:
        """Создание нового бронирования"""
        
        # Проверка доступности слота
        is_available = await BookingService.check_availability(
            photographer_id=photographer_id,
            session_date=session_date,
            duration_hours=duration_hours
        )
        
        if not is_available:
            raise ValueError("Выбранное время недоступно")
        
        booking = Booking(
            client_id=client_id,
            client_name=client_name,
            client_email=client_email,
            client_phone=client_phone,
            photographer_id=photographer_id,
            booking_type=booking_type,
            title=title,
            description=description,
            location=location,
            session_date=session_date,
            duration_hours=duration_hours,
            price=price,
            client_comment=client_comment
        )
        
        await booking.insert()
        
        # Отправка уведомления фотографу (асинхронно)
        await BookingService._notify_new_booking(str(booking.id), photographer_id)
        
        logger.info(f"Создано новое бронирование: {title} (ID: {booking.id})")
        
        return booking
    
    @staticmethod
    async def check_availability(
        photographer_id: str,
        session_date: datetime,
        duration_hours: int
    ) -> bool:
        """Проверка доступности фотографа"""
        
        # Проверка существующих бронирований
        end_date = session_date + timedelta(hours=duration_hours)
        
        conflicting_bookings = await Booking.find(
            Booking.photographer_id == photographer_id,
            Booking.status.not_in([BookingStatus.CANCELLED, BookingStatus.REJECTED]),
            Booking.session_date < end_date,
            (Booking.session_date + Booking.duration_hours * 3600000) > session_date  # ms
        ).count()
        
        return conflicting_bookings == 0
    
    @staticmethod
    async def _notify_new_booking(booking_id: str, photographer_id: str):
        """Отправка уведомления о новом бронировании"""
        try:
            await rabbitmq_client.publish_message(
                exchange_name="booking_events",
                routing_key="booking.created",
                message={
                    "booking_id": booking_id,
                    "photographer_id": photographer_id,
                    "event_type": "new_booking"
                }
            )
        except Exception as e:
            logger.error(f"Ошибка отправки уведомления о бронировании: {e}")
    
    @staticmethod
    async def get_booking(booking_id: str) -> Optional[Booking]:
        """Получение бронирования по ID"""
        return await Booking.get(PydanticObjectId(booking_id))
    
    @staticmethod
    async def get_bookings(
        client_id: Optional[str] = None,
        photographer_id: Optional[str] = None,
        status: Optional[BookingStatus] = None,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Booking], int]:
        """Получение списка бронирований с фильтрацией"""
        
        query = {}
        
        if client_id:
            query["client_id"] = client_id
        
        if photographer_id:
            query["photographer_id"] = photographer_id
        
        if status:
            query["status"] = status.value if isinstance(status, BookingStatus) else status
        
        bookings = await Booking.find(query).sort(-Booking.session_date).skip(skip).limit(limit).to_list()
        total = await Booking.find(query).count()
        
        return bookings, total
    
    @staticmethod
    async def update_booking(
        booking_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        location: Optional[str] = None,
        session_date: Optional[datetime] = None,
        duration_hours: Optional[int] = None,
        price: Optional[float] = None,
        client_comment: Optional[str] = None
    ) -> Optional[Booking]:
        """Обновление бронирования"""
        
        booking = await Booking.get(PydanticObjectId(booking_id))
        if not booking:
            return None
        
        # Нельзя изменять завершённые или отменённые бронирования
        if booking.status in [BookingStatus.COMPLETED, BookingStatus.CANCELLED]:
            raise ValueError("Нельзя изменить завершённое или отменённое бронирование")
        
        update_data = {}
        
        if title is not None:
            update_data["title"] = title
        if description is not None:
            update_data["description"] = description
        if location is not None:
            update_data["location"] = location
        if session_date is not None:
            # Проверка доступности нового времени
            is_available = await BookingService.check_availability(
                photographer_id=booking.photographer_id,
                session_date=session_date,
                duration_hours=duration_hours or booking.duration_hours
            )
            if not is_available:
                raise ValueError("Новое время недоступно")
            update_data["session_date"] = session_date
        if duration_hours is not None:
            update_data["duration_hours"] = duration_hours
        if price is not None:
            update_data["price"] = price
        if client_comment is not None:
            update_data["client_comment"] = client_comment
        
        update_data["updated_at"] = datetime.utcnow()
        
        await booking.set(update_data)
        await booking.save()
        
        logger.info(f"Бронирование {booking_id} обновлено")
        
        return booking
    
    @staticmethod
    async def update_booking_status(
        booking_id: str,
        status: BookingStatus,
        photographer_comment: Optional[str] = None
    ) -> Optional[Booking]:
        """Обновление статуса бронирования"""
        
        booking = await Booking.get(PydanticObjectId(booking_id))
        if not booking:
            return None
        
        update_data = {
            "status": status.value if isinstance(status, BookingStatus) else status,
            "updated_at": datetime.utcnow()
        }
        
        if photographer_comment is not None:
            update_data["photographer_comment"] = photographer_comment
        
        # Установка дат подтверждения/завершения
        if status == BookingStatus.CONFIRMED:
            update_data["confirmed_at"] = datetime.utcnow()
        elif status == BookingStatus.COMPLETED:
            update_data["completed_at"] = datetime.utcnow()
        
        await booking.set(update_data)
        await booking.save()
        
        # Отправка уведомления об изменении статуса
        await BookingService._notify_status_change(str(booking.id), booking.client_id, status.value)
        
        logger.info(f"Статус бронирования {booking_id} изменён на {status.value}")
        
        return booking
    
    @staticmethod
    async def _notify_status_change(booking_id: str, client_id: str, new_status: str):
        """Отправка уведомления об изменении статуса"""
        try:
            await rabbitmq_client.publish_message(
                exchange_name="booking_events",
                routing_key="booking.status_changed",
                message={
                    "booking_id": booking_id,
                    "client_id": client_id,
                    "new_status": new_status,
                    "event_type": "status_change"
                }
            )
        except Exception as e:
            logger.error(f"Ошибка отправки уведомления об изменении статуса: {e}")
    
    @staticmethod
    async def cancel_booking(booking_id: str, reason: Optional[str] = None) -> bool:
        """Отмена бронирования"""
        
        booking = await Booking.get(PydanticObjectId(booking_id))
        if not booking:
            return False
        
        if booking.status in [BookingStatus.COMPLETED, BookingStatus.CANCELLED]:
            raise ValueError("Нельзя отменить завершённое или уже отменённое бронирование")
        
        booking.status = BookingStatus.CANCELLED
        booking.updated_at = datetime.utcnow()
        if reason:
            booking.photographer_comment = f"Отмена: {reason}"
        
        await booking.save()
        
        # Уведомление
        await BookingService._notify_status_change(
            str(booking.id),
            booking.client_id,
            BookingStatus.CANCELLED.value
        )
        
        logger.info(f"Бронирование {booking_id} отменено")
        
        return True
    
    @staticmethod
    async def set_booking_album(booking_id: str, album_id: str) -> bool:
        """Привязка альбома с фотографиями к бронированию"""
        
        booking = await Booking.get(PydanticObjectId(booking_id))
        if not booking:
            return False
        
        booking.album_id = album_id
        booking.updated_at = datetime.utcnow()
        await booking.save()
        
        logger.info(f"К бронированию {booking_id} привязан альбом {album_id}")
        
        return True
    
    # === Availability Slots ===
    
    @staticmethod
    async def create_availability_slot(
        photographer_id: str,
        date: datetime,
        start_time: str,
        end_time: str
    ) -> AvailabilitySlot:
        """Создание слота доступности"""
        
        slot = AvailabilitySlot(
            photographer_id=photographer_id,
            date=date,
            start_time=start_time,
            end_time=end_time
        )
        
        await slot.insert()
        
        logger.info(f"Создан слот доступности для фотографа {photographer_id}")
        
        return slot
    
    @staticmethod
    async def get_availability_slots(
        photographer_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[AvailabilitySlot]:
        """Получение слотов доступности"""
        
        query = {"photographer_id": photographer_id}
        
        if start_date:
            query["date"] = {"$gte": start_date}
        if end_date:
            query.setdefault("date", {})["$lte"] = end_date
        
        return await AvailabilitySlot.find(query).sort("date", "start_time").to_list()
    
    @staticmethod
    async def delete_availability_slot(slot_id: str) -> bool:
        """Удаление слота доступности"""
        
        slot = await AvailabilitySlot.get(PydanticObjectId(slot_id))
        if not slot:
            return False
        
        if slot.is_booked:
            raise ValueError("Нельзя удалить забронированный слот")
        
        await slot.delete()
        logger.info(f"Слот доступности {slot_id} удалён")
        
        return True
    
    # === Reviews ===
    
    @staticmethod
    async def create_review(
        booking_id: str,
        client_id: str,
        photographer_id: str,
        rating: int,
        comment: Optional[str] = None,
        is_public: bool = True
    ) -> Review:
        """Создание отзыва"""
        
        # Проверка существования бронирования
        booking = await Booking.get(PydanticObjectId(booking_id))
        if not booking:
            raise ValueError("Бронирование не найдено")
        
        # Проверка что клиент является автором бронирования
        if booking.client_id != client_id:
            raise ValueError("Только клиент может оставить отзыв")
        
        # Проверка что бронирование завершено
        if booking.status != BookingStatus.COMPLETED:
            raise ValueError("Нельзя оставить отзыв для незавершённого бронирования")
        
        # Проверка существования отзыва
        existing_review = await Review.find_one(Review.booking_id == booking_id)
        if existing_review:
            raise ValueError("Отзыв уже оставлен")
        
        review = Review(
            booking_id=booking_id,
            client_id=client_id,
            photographer_id=photographer_id,
            rating=rating,
            comment=comment,
            is_public=is_public
        )
        
        await review.insert()
        
        logger.info(f"Создан отзыв для бронирования {booking_id}")
        
        return review
    
    @staticmethod
    async def get_reviews(
        photographer_id: Optional[str] = None,
        client_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Review], int, float]:
        """Получение отзывов с расчётом среднего рейтинга"""
        
        query = {}
        
        if photographer_id:
            query["photographer_id"] = photographer_id
        
        if client_id:
            query["client_id"] = client_id
        
        reviews = await Review.find(query).skip(skip).limit(limit).to_list()
        total = await Review.find(query).count()
        
        # Расчёт среднего рейтинга
        avg_rating_query = {}
        if photographer_id:
            avg_rating_query["photographer_id"] = photographer_id
        
        if avg_rating_query:
            avg_result = await Review.find(avg_rating_query).average("rating") or 0
        else:
            avg_result = 0
        
        return reviews, total, avg_result
    
    @staticmethod
    async def get_photographer_stats(photographer_id: str) -> dict:
        """Получение статистики фотографа"""
        
        total_bookings = await Booking.find(
            Booking.photographer_id == photographer_id
        ).count()
        
        completed_bookings = await Booking.find(
            Booking.photographer_id == photographer_id,
            Booking.status == BookingStatus.COMPLETED
        ).count()
        
        _, total_reviews, average_rating = await BookingService.get_reviews(
            photographer_id=photographer_id
        )
        
        return {
            "total_bookings": total_bookings,
            "completed_bookings": completed_bookings,
            "average_rating": round(average_rating, 2),
            "total_reviews": total_reviews
        }


booking_service = BookingService()
