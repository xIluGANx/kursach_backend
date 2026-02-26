# Диаграммы классов микросервисов

## Auth Service

### Диаграмма классов

```
┌─────────────────────────────────────────────────────────────────────┐
│                            User                                      │
├─────────────────────────────────────────────────────────────────────┤
│ - id: ObjectId                                                      │
│ - email: str                                                        │
│ - hashed_password: str                                              │
│ - full_name: str                                                    │
│ - role: UserRole                                                    │
│ - phone: Optional[str]                                              │
│ - avatar_url: Optional[str]                                         │
│ - bio: Optional[str]                                                │
│ - is_active: bool                                                   │
│ - is_verified: bool                                                 │
│ - created_at: datetime                                              │
│ - updated_at: datetime                                              │
├─────────────────────────────────────────────────────────────────────┤
│ + __repr__(): str                                                   │
└─────────────────────────────────────────────────────────────────────┘
                              ▲
                              │ Document (Beanie)
                              │
┌─────────────────────────────────────────────────────────────────────┐
│                        RefreshToken                                  │
├─────────────────────────────────────────────────────────────────────┤
│ - id: ObjectId                                                      │
│ - user_id: str                                                      │
│ - token: str                                                        │
│ - expires_at: datetime                                              │
│ - created_at: datetime                                              │
│ - is_revoked: bool                                                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                          UserRole                                    │
├─────────────────────────────────────────────────────────────────────┤
│ + CLIENT = "client"                                                 │
│ + PHOTOGRAPHER = "photographer"                                     │
│ + ADMIN = "admin"                                                   │
└─────────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────┐
│                         AuthService                                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│ + register_user(...): User                                          │
│ + authenticate_user(email, password): Optional[User]                │
│ + create_tokens(user): dict                                         │
│ + get_user_by_id(user_id): Optional[User]                           │
│ + get_user_by_email(email): Optional[User]                          │
│ + update_user(...): Optional[User]                                  │
│ + revoke_refresh_token(token): bool                                 │
│ + get_all_users(skip, limit): List[User]                            │
└─────────────────────────────────────────────────────────────────────┘
                              ▲
                              │ использует
                              │
┌─────────────────────────────────────────────────────────────────────┐
│                        Security Utils                                │
├─────────────────────────────────────────────────────────────────────┤
│ + verify_password(plain, hashed): bool                              │
│ + get_password_hash(password): str                                  │
│ + create_access_token(data, expires_delta): str                     │
│ + decode_access_token(token): Optional[TokenData]                   │
│ + get_current_user(credentials): TokenData                          │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Portfolio Service

### Диаграмма классов

```
┌─────────────────────────────────────────────────────────────────────┐
│                            Photo                                     │
├─────────────────────────────────────────────────────────────────────┤
│ - id: ObjectId                                                      │
│ - title: str                                                        │
│ - description: Optional[str]                                        │
│ - file_path: str                                                    │
│ - file_size: int                                                    │
│ - mime_type: str                                                    │
│ - width: Optional[int]                                              │
│ - height: Optional[int]                                             │
│ - category: PhotoCategory                                           │
│ - status: PhotoStatus                                               │
│ - tags: List[str]                                                   │
│ - photographer_id: str                                              │
│ - is_public: bool                                                   │
│ - views_count: int                                                  │
│ - download_url: Optional[str]                                       │
│ - thumbnail_url: Optional[str]                                      │
│ - created_at: datetime                                              │
│ - updated_at: datetime                                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                              ▲
                              │ Document (Beanie)
                              │
┌─────────────────────────────────────────────────────────────────────┐
│                            Album                                     │
├─────────────────────────────────────────────────────────────────────┤
│ - id: ObjectId                                                      │
│ - title: str                                                        │
│ - description: Optional[str]                                        │
│ - cover_photo_id: Optional[str]                                     │
│ - photographer_id: str                                              │
│ - is_public: bool                                                   │
│ - photos: List[str]                                                 │
│ - category: PhotoCategory                                           │
│ - created_at: datetime                                              │
│ - updated_at: datetime                                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                              ▲
                              │ Document (Beanie)
                              │
┌─────────────────────────────────────────────────────────────────────┐
│                      ClientAlbumAccess                               │
├─────────────────────────────────────────────────────────────────────┤
│ - id: ObjectId                                                      │
│ - album_id: str                                                     │
│ - client_id: str                                                    │
│ - access_token: str                                                 │
│ - expires_at: datetime                                              │
│ - granted_at: datetime                                              │
│ - is_active: bool                                                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                        PhotoCategory                                 │
├─────────────────────────────────────────────────────────────────────┤
│ + PORTRAIT = "portrait"                                             │
│ + WEDDING = "wedding"                                               │
│ + EVENT = "event"                                                   │
│ + LANDSCAPE = "landscape"                                           │
│ + FASHION = "fashion"                                               │
│ + COMMERCIAL = "commercial"                                         │
│ + OTHER = "other"                                                   │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                         PhotoStatus                                  │
├─────────────────────────────────────────────────────────────────────┤
│ + PENDING = "pending"                                               │
│ + PROCESSING = "processing"                                         │
│ + READY = "ready"                                                   │
│ + ARCHIVED = "archived"                                             │
└─────────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────┐
│                       PortfolioService                               │
├─────────────────────────────────────────────────────────────────────┤
│ - ALLOWED_MIME_TYPES: Set[str]                                      │
│ - MAX_FILE_SIZE: int                                                │
├─────────────────────────────────────────────────────────────────────┤
│ + upload_photo(...): Photo                                          │
│ + get_photo(photo_id): Optional[Photo]                              │
│ + get_photos(...): Tuple[List[Photo], int]                          │
│ + update_photo(...): Optional[Photo]                                │
│ + delete_photo(photo_id): bool                                      │
│ + increment_views(photo_id): Optional[Photo]                        │
│ + create_album(...): Album                                          │
│ + get_album(album_id): Optional[Album]                              │
│ + get_albums(...): Tuple[List[Album], int]                          │
│ + update_album(...): Optional[Album]                                │
│ + delete_album(album_id): bool                                      │
│ + add_photo_to_album(album_id, photo_id): bool                      │
│ + remove_photo_from_album(album_id, photo_id): bool                 │
│ + grant_album_access(...): ClientAlbumAccess                        │
│ + get_album_by_access_token(token): Optional[Album]                 │
│ - _get_image_dimensions(file_path): Tuple[int, int]                 │
│ - _notify_thumbnail_generation(photo_id, file_path)                 │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Booking Service

### Диаграмма классов

```
┌─────────────────────────────────────────────────────────────────────┐
│                          Booking                                     │
├─────────────────────────────────────────────────────────────────────┤
│ - id: ObjectId                                                      │
│ - client_id: str                                                    │
│ - client_name: str                                                  │
│ - client_email: str                                                 │
│ - client_phone: Optional[str]                                       │
│ - photographer_id: str                                              │
│ - booking_type: BookingType                                         │
│ - title: str                                                        │
│ - description: Optional[str]                                        │
│ - location: Optional[str]                                           │
│ - session_date: datetime                                            │
│ - duration_hours: int                                               │
│ - status: BookingStatus                                             │
│ - price: float                                                      │
│ - currency: str                                                     │
│ - is_paid: bool                                                     │
│ - album_id: Optional[str]                                           │
│ - client_comment: Optional[str]                                     │
│ - photographer_comment: Optional[str]                               │
│ - created_at: datetime                                              │
│ - updated_at: datetime                                              │
│ - confirmed_at: Optional[datetime]                                  │
│ - completed_at: Optional[datetime]                                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                              ▲
                              │ Document (Beanie)
                              │
┌─────────────────────────────────────────────────────────────────────┐
│                      AvailabilitySlot                                │
├─────────────────────────────────────────────────────────────────────┤
│ - id: ObjectId                                                      │
│ - photographer_id: str                                              │
│ - date: datetime                                                    │
│ - start_time: str                                                   │
│ - end_time: str                                                     │
│ - is_booked: bool                                                   │
│ - booking_id: Optional[str]                                         │
│ - created_at: datetime                                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                              ▲
                              │ Document (Beanie)
                              │
┌─────────────────────────────────────────────────────────────────────┐
│                           Review                                     │
├─────────────────────────────────────────────────────────────────────┤
│ - id: ObjectId                                                      │
│ - booking_id: str                                                   │
│ - client_id: str                                                    │
│ - photographer_id: str                                              │
│ - rating: int                                                       │
│ - comment: Optional[str]                                            │
│ - is_public: bool                                                   │
│ - created_at: datetime                                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                         BookingStatus                                │
├─────────────────────────────────────────────────────────────────────┤
│ + PENDING = "pending"                                               │
│ + CONFIRMED = "confirmed"                                           │
│ + IN_PROGRESS = "in_progress"                                       │
│ + COMPLETED = "completed"                                           │
│ + CANCELLED = "cancelled"                                           │
│ + REJECTED = "rejected"                                             │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                          BookingType                                 │
├─────────────────────────────────────────────────────────────────────┤
│ + PORTRAIT = "portrait"                                             │
│ + WEDDING = "wedding"                                               │
│ + EVENT = "event"                                                   │
│ + LOVE_STORY = "love_story"                                         │
│ + FAMILY = "family"                                                 │
│ + COMMERCIAL = "commercial"                                         │
│ + OTHER = "other"                                                   │
└─────────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────┐
│                        BookingService                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│ + create_booking(...): Booking                                      │
│ + check_availability(...): bool                                     │
│ + get_booking(booking_id): Optional[Booking]                        │
│ + get_bookings(...): Tuple[List[Booking], int]                      │
│ + update_booking(...): Optional[Booking]                            │
│ + update_booking_status(...): Optional[Booking]                     │
│ + cancel_booking(...): bool                                         │
│ + set_booking_album(booking_id, album_id): bool                     │
│ + create_availability_slot(...): AvailabilitySlot                   │
│ + get_availability_slots(...): List[AvailabilitySlot]               │
│ + delete_availability_slot(slot_id): bool                           │
│ + create_review(...): Review                                        │
│ + get_reviews(...): Tuple[List[Review], int, float]                 │
│ + get_photographer_stats(photographer_id): dict                     │
│ - _notify_new_booking(booking_id, photographer_id)                  │
│ - _notify_status_change(booking_id, client_id, new_status)          │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Взаимосвязи между классами

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Auth Service Classes                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐         ┌──────────────┐                          │
│  │     User     │◄────────│ RefreshToken │                          │
│  └──────────────┘   1   * └──────────────┘                          │
│         ▲                                                           │
│         │                                                           │
│         │ использует                                                │
│         │                                                           │
│  ┌──────────────┐                                                   │
│  │ AuthService  │                                                   │
│  └──────────────┘                                                   │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                  Portfolio Service Classes                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐         ┌──────────────┐                          │
│  │    Photo     │◄────────│    Album     │                          │
│  └──────────────┘   *   1 └──────────────┘                          │
│         ▲                   │                                        │
│         │                   │ 1                                      │
│         │                   │ *                                      │
│         │            ┌──────────────────┐                            │
│         │            │ClientAlbumAccess │                            │
│         │            └──────────────────┘                            │
│         │                                                           │
│         │ использует                                                │
│         │                                                           │
│  ┌──────────────┐                                                   │
│  │PortfolioServ.│                                                   │
│  └──────────────┘                                                   │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                   Booking Service Classes                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐         ┌──────────────┐                          │
│  │   Booking    │────────►│    Review    │                          │
│  └──────────────┘   1   1 └──────────────┘                          │
│         ▲                                                           │
│         │ 1                                                         │
│         │ *                                                         │
│  ┌──────────────┐                                                   │
│  │Availability  │                                                   │
│  │    Slot      │                                                   │
│  └──────────────┘                                                   │
│         │                                                           │
│         │ использует                                                │
│         │                                                           │
│  ┌──────────────┐                                                   │
│  │BookingService│                                                   │
│  └──────────────┘                                                   │
└─────────────────────────────────────────────────────────────────────┘
```
