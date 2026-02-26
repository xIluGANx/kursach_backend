"""
Schemas package for Booking Service
"""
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

__all__ = [
    "BookingCreateRequest",
    "BookingUpdateRequest",
    "BookingStatusUpdateRequest",
    "AvailabilitySlotCreateRequest",
    "ReviewCreateRequest",
    "BookingResponse",
    "BookingWithAlbumResponse",
    "AvailabilitySlotResponse",
    "ReviewResponse",
    "MessageResponse",
    "BookingsListResponse",
    "ReviewsListResponse",
    "PhotographerStatsResponse"
]
