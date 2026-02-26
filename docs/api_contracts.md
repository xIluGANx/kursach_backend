# API Контракты (Swagger Specification)

## Общая информация

**Протокол:** HTTP/HTTPS  
**Формат данных:** JSON  
**Аутентификация:** JWT Bearer Token

---

## Auth Service (Port 8001)

### Базовый URL: `/api/v1/auth`

### 1. Регистрация пользователя

**Endpoint:** `POST /api/v1/auth/register`

**Описание:** Создаёт нового пользователя и возвращает токены доступа

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "full_name": "Иван Петров",
  "phone": "+7 (999) 123-45-67",
  "role": "client"
}
```

**Responses:**
- `201 Created` - Успешная регистрация
```json
{
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "email": "user@example.com",
    "full_name": "Иван Петров",
    "role": "client",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z"
  },
  "tokens": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "expires_in": 1800
  }
}
```
- `400 Bad Request` - Пользователь уже существует
- `422 Unprocessable Entity` - Ошибка валидации

---

### 2. Авторизация

**Endpoint:** `POST /api/v1/auth/login`

**Описание:** Проверяет учётные данные и возвращает токены

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Responses:**
- `200 OK` - Успешная авторизация (см. выше)
- `401 Unauthorized` - Неверный email или пароль

---

### 3. Обновление токена

**Endpoint:** `POST /api/v1/auth/refresh`

**Описание:** Обновляет access токен с использованием refresh токена

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Responses:**
- `200 OK` - Токен обновлён
- `401 Unauthorized` - Неверный refresh токен

---

### 4. Выход из системы

**Endpoint:** `POST /api/v1/auth/logout`

**Описание:** Отзывает refresh токен пользователя

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Responses:**
- `200 OK` - Успешный выход
```json
{
  "message": "Успешный выход из системы"
}
```

---

### 5. Получение текущего пользователя

**Endpoint:** `GET /api/v1/auth/me`

**Описание:** Возвращает данные авторизованного пользователя

**Headers:** `Authorization: Bearer <token>`

**Responses:**
- `200 OK`
```json
{
  "id": "507f1f77bcf86cd799439011",
  "email": "user@example.com",
  "full_name": "Иван Петров",
  "role": "client",
  "phone": "+7 (999) 123-45-67",
  "avatar_url": null,
  "bio": null,
  "is_active": true,
  "is_verified": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

---

### 6. Обновление профиля

**Endpoint:** `PUT /api/v1/auth/me`

**Описание:** Обновляет данные профиля текущего пользователя

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "full_name": "Иван Петров (обновлено)",
  "phone": "+7 (999) 123-45-67",
  "bio": "Профессиональный фотограф",
  "avatar_url": "https://..."
}
```

**Responses:**
- `200 OK` - Профиль обновлён

---

## Portfolio Service (Port 8002)

### Базовый URL: `/api/v1/portfolio`

### 1. Загрузка фотографии

**Endpoint:** `POST /api/v1/portfolio/photos/upload`

**Описание:** Загружает новую фотографию в портфолио

**Headers:** `Authorization: Bearer <token>`

**Content-Type:** `multipart/form-data`

**Form Data:**
| Поле | Тип | Описание |
|------|-----|----------|
| file | File | Файл фотографии |
| title | String | Название |
| description | String | Описание (опционально) |
| category | Enum | Категория |
| tags | String | Теги через запятую |
| is_public | Boolean | Публичность |

**Responses:**
- `201 Created` - Фотография загружена
- `400 Bad Request` - Недопустимый тип файла
- `403 Forbidden` - Только фотографы могут загружать

---

### 2. Получение списка фотографий

**Endpoint:** `GET /api/v1/portfolio/photos`

**Описание:** Возвращает список фотографий с фильтрацией

**Query Parameters:**
| Параметр | Тип | Описание |
|----------|-----|----------|
| photographer_id | String | ID фотографа |
| category | Enum | Категория |
| is_public | Boolean | Только публичные (default: true) |
| skip | Integer | Пропуск (default: 0) |
| limit | Integer | Лимит (default: 20) |

**Responses:**
- `200 OK`
```json
{
  "photos": [...],
  "total": 100,
  "skip": 0,
  "limit": 20
}
```

---

### 3. Получение фотографии

**Endpoint:** `GET /api/v1/portfolio/photos/{photo_id}`

**Описание:** Возвращает информацию о фотографии

**Responses:**
- `200 OK` - Информация о фотографии
- `404 Not Found` - Фотография не найдена

---

### 4. Обновление фотографии

**Endpoint:** `PUT /api/v1/portfolio/photos/{photo_id}`

**Описание:** Обновляет информацию о фотографии

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "title": "Новое название",
  "description": "Обновлённое описание",
  "category": "wedding",
  "tags": ["свадьба", "любовь"],
  "is_public": true
}
```

**Responses:**
- `200 OK` - Фотография обновлена
- `403 Forbidden` - Недостаточно прав

---

### 5. Удаление фотографии

**Endpoint:** `DELETE /api/v1/portfolio/photos/{photo_id}`

**Описание:** Удаляет фотографию

**Headers:** `Authorization: Bearer <token>`

**Responses:**
- `200 OK` - Фотография удалена
```json
{
  "message": "Фотография успешно удалена"
}
```

---

### 6. Создание альбома

**Endpoint:** `POST /api/v1/portfolio/albums`

**Описание:** Создаёт новый альбом

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "title": "Свадебная съёмка",
  "description": "Альбом со свадебными фотографиями",
  "category": "wedding",
  "is_public": true
}
```

**Responses:**
- `201 Created` - Альбом создан

---

### 7. Получение альбома с фотографиями

**Endpoint:** `GET /api/v1/portfolio/albums/{album_id}`

**Описание:** Возвращает альбом со всеми фотографиями

**Responses:**
- `200 OK` - Альбом с фотографиями
- `404 Not Found` - Альбом не найден

---

### 8. Добавление фотографии в альбом

**Endpoint:** `POST /api/v1/portfolio/albums/{album_id}/photos`

**Описание:** Добавляет фотографию в альбом

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "photo_id": "507f1f77bcf86cd799439011"
}
```

**Responses:**
- `200 OK` - Фотография добавлена

---

### 9. Предоставление доступа к альбому

**Endpoint:** `POST /api/v1/portfolio/albums/{album_id}/access`

**Описание:** Создаёт токен доступа для клиента

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "client_id": "507f1f77bcf86cd799439011",
  "expires_in_days": 7
}
```

**Responses:**
- `200 OK`
```json
{
  "album_id": "...",
  "client_id": "...",
  "access_token": "uuid-token",
  "access_url": "/api/v1/portfolio/albums/access/uuid-token",
  "expires_at": "2024-01-08T00:00:00Z"
}
```

---

### 10. Доступ к альбому по токену

**Endpoint:** `GET /api/v1/portfolio/albums/access/{access_token}`

**Описание:** Получение альбома по токену доступа (без авторизации)

**Responses:**
- `200 OK` - Альбом с фотографиями
- `404 Not Found` - Токен недействителен

---

## Booking Service (Port 8003)

### Базовый URL: `/api/v1/bookings`

### 1. Создание бронирования

**Endpoint:** `POST /api/v1/bookings`

**Описание:** Создаёт новое бронирование съёмки

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "photographer_id": "507f1f77bcf86cd799439011",
  "booking_type": "portrait",
  "title": "Портретная съёмка в студии",
  "description": "Индивидуальная съёмка",
  "location": "Москва, ул. Тверская 1",
  "session_date": "2024-03-15T14:00:00",
  "duration_hours": 2,
  "price": 5000,
  "client_comment": "Хочу светлые тона"
}
```

**Responses:**
- `201 Created` - Бронирование создано
- `400 Bad Request` - Время недоступно

---

### 2. Получение списка бронирований

**Endpoint:** `GET /api/v1/bookings`

**Описание:** Возвращает список бронирований с фильтрацией

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
| Параметр | Тип | Описание |
|----------|-----|----------|
| client_id | String | ID клиента |
| photographer_id | String | ID фотографа |
| status | Enum | Статус |
| skip | Integer | Пропуск |
| limit | Integer | Лимит |

**Responses:**
- `200 OK`
```json
{
  "bookings": [...],
  "total": 50,
  "skip": 0,
  "limit": 20
}
```

---

### 3. Обновление статуса бронирования

**Endpoint:** `PATCH /api/v1/bookings/{booking_id}/status`

**Описание:** Обновляет статус бронирования (для фотографа)

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "status": "confirmed",
  "photographer_comment": "Подтверждаю съёмку"
}
```

**Responses:**
- `200 OK` - Статус обновлён
- `403 Forbidden` - Только фотограф может изменять статус

---

### 4. Отмена бронирования

**Endpoint:** `POST /api/v1/bookings/{booking_id}/cancel`

**Описание:** Отменяет бронирование

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
| Параметр | Тип | Описание |
|----------|-----|----------|
| reason | String | Причина отмены |

**Responses:**
- `200 OK` - Бронирование отменено

---

### 5. Создание слота доступности

**Endpoint:** `POST /api/v1/bookings/availability`

**Описание:** Создаёт слот доступности для фотографа

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "date": "2024-03-15",
  "start_time": "14:00",
  "end_time": "18:00"
}
```

**Responses:**
- `201 Created` - Слот создан

---

### 6. Создание отзыва

**Endpoint:** `POST /api/v1/bookings/{booking_id}/review`

**Описание:** Создаёт отзыв о съёмке

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "rating": 5,
  "comment": "Отличная работа! Рекомендую!",
  "is_public": true
}
```

**Responses:**
- `201 Created` - Отзыв создан
- `400 Bad Request` - Отзыв уже оставлен

---

### 7. Получение статистики фотографа

**Endpoint:** `GET /api/v1/bookings/photographers/{photographer_id}/stats`

**Описание:** Возвращает статистику работы фотографа

**Responses:**
- `200 OK`
```json
{
  "total_bookings": 50,
  "completed_bookings": 45,
  "average_rating": 4.8,
  "total_reviews": 30
}
```

---

## Коды ответов HTTP

| Код | Описание |
|-----|----------|
| 200 | OK - Успешный запрос |
| 201 | Created - Ресурс создан |
| 400 | Bad Request - Ошибка валидации |
| 401 | Unauthorized - Требуется авторизация |
| 403 | Forbidden - Недостаточно прав |
| 404 | Not Found - Ресурс не найден |
| 422 | Unprocessable Entity - Ошибка валидации данных |
| 500 | Internal Server Error - Ошибка сервера |

---

## Swagger UI

После запуска сервисов документация доступна:

- **Auth Service:** http://localhost:8001/docs
- **Portfolio Service:** http://localhost:8002/docs
- **Booking Service:** http://localhost:8003/docs

**OpenAPI JSON спецификации:**
- http://localhost:8001/openapi.json
- http://localhost:8002/openapi.json
- http://localhost:8003/openapi.json
