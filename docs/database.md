# Схема базы данных MongoDB

## Общая информация

**СУБД:** MongoDB 7.0 (документно-ориентированная NoSQL база данных)

**Обоснование выбора:**
- Гибкая схема данных для хранения разнородных документов
- Масштабируемость и высокая производительность
- Встроенная поддержка индексации
- Отличная интеграция с Python через Motor/Beanie
- Поддержка транзакций (при необходимости)

---

## Auth Service Database (auth_db)

### Коллекция: users

```
┌─────────────────────────────────────────────────────────────┐
│                           users                              │
├─────────────────────┬───────────────┬───────────────────────┤
│ Поле                │ Тип           │ Описание              │
├─────────────────────┼───────────────┼───────────────────────┤
│ _id                 │ ObjectId      │ Первичный ключ        │
│ email               │ String        │ Уникальный email      │
│ hashed_password     │ String        │ Хеш пароля (bcrypt)   │
│ full_name           │ String        │ Полное имя            │
│ role                │ Enum          │ client/photographer   │
│ phone               │ String|null   │ Телефон               │
│ avatar_url          │ String|null   │ URL аватара           │
│ bio                 │ String|null   │ Биография             │
│ is_active           │ Boolean       │ Активен ли пользователь│
│ is_verified         │ Boolean       │ Подтверждён ли email  │
│ created_at          │ DateTime      │ Дата создания         │
│ updated_at          │ DateTime      │ Дата обновления         │
└─────────────────────┴───────────────┴───────────────────────┘

Индексы:
- email (unique, index)
```

### Коллекция: refresh_tokens

```
┌─────────────────────────────────────────────────────────────┐
│                       refresh_tokens                         │
├─────────────────────┬───────────────┬───────────────────────┤
│ Поле                │ Тип           │ Описание              │
├─────────────────────┼───────────────┼───────────────────────┤
│ _id                 │ ObjectId      │ Первичный ключ        │
│ user_id             │ String        │ ID пользователя (FK)  │
│ token               │ String        │ Уникальный токен      │
│ expires_at          │ DateTime      │ Срок действия         │
│ created_at          │ DateTime      │ Дата создания         │
│ is_revoked          │ Boolean       │ Отозван ли токен      │
└─────────────────────┴───────────────┴───────────────────────┘

Индексы:
- user_id (index)
- token (unique, index)
```

---

## Portfolio Service Database (portfolio_db)

### Коллекция: photos

```
┌─────────────────────────────────────────────────────────────┐
│                          photos                              │
├─────────────────────┬───────────────┬───────────────────────┤
│ Поле                │ Тип           │ Описание              │
├─────────────────────┼───────────────┼───────────────────────┤
│ _id                 │ ObjectId      │ Первичный ключ        │
│ title               │ String        │ Название              │
│ description         │ String|null   │ Описание              │
│ file_path           │ String        │ Путь к файлу          │
│ file_size           │ Int           │ Размер (байты)        │
│ mime_type           │ String        │ MIME-тип              │
│ width               │ Int|null      │ Ширина (px)           │
│ height              │ Int|null      │ Высота (px)           │
│ category            │ Enum          │ Категория             │
│ status              │ Enum          │ Статус обработки      │
│ tags                │ Array[String] │ Теги                  │
│ photographer_id     │ String        │ ID фотографа (FK)     │
│ is_public           │ Boolean       │ Публичный доступ      │
│ views_count         │ Int           │ Счётчик просмотров    │
│ download_url        │ String|null   │ URL для скачивания    │
│ thumbnail_url       │ String|null   │ URL миниатюры         │
│ created_at          │ DateTime      │ Дата создания         │
│ updated_at          │ DateTime      │ Дата обновления         │
└─────────────────────┴───────────────┴───────────────────────┘

Индексы:
- photographer_id (index)
- category (index)
- status (index)
- is_public (index)
```

### Коллекция: albums

```
┌─────────────────────────────────────────────────────────────┐
│                          albums                              │
├─────────────────────┬───────────────┬───────────────────────┤
│ Поле                │ Тип           │ Описание              │
├─────────────────────┼───────────────┼───────────────────────┤
│ _id                 │ ObjectId      │ Первичный ключ        │
│ title               │ String        │ Название альбома      │
│ description         │ String|null   │ Описание              │
│ cover_photo_id      │ String|null   │ ID обложки (FK)       │
│ photographer_id     │ String        │ ID фотографа (FK)     │
│ is_public           │ Boolean       │ Публичный доступ      │
│ photos              │ Array[String] │ Массив ID фотографий  │
│ category            │ Enum          │ Категория             │
│ created_at          │ DateTime      │ Дата создания         │
│ updated_at          │ DateTime      │ Дата обновления         │
└─────────────────────┴───────────────┴───────────────────────┘

Индексы:
- photographer_id (index)
- is_public (index)
```

### Коллекция: client_album_access

```
┌─────────────────────────────────────────────────────────────┐
│                     client_album_access                      │
├─────────────────────┬───────────────┬───────────────────────┤
│ Поле                │ Тип           │ Описание              │
├─────────────────────┼───────────────┼───────────────────────┤
│ _id                 │ ObjectId      │ Первичный ключ        │
│ album_id            │ String        │ ID альбома (FK)       │
│ client_id           │ String        │ ID клиента (FK)       │
│ access_token        │ String        │ Уникальный токен      │
│ expires_at          │ DateTime      │ Срок действия         │
│ granted_at          │ DateTime      │ Дата предоставления   │
│ is_active           │ Boolean       │ Активен ли доступ     │
└─────────────────────┴───────────────┴───────────────────────┘

Индексы:
- client_id (index)
- album_id (index)
- access_token (unique)
```

---

## Booking Service Database (booking_db)

### Коллекция: bookings

```
┌─────────────────────────────────────────────────────────────┐
│                         bookings                             │
├─────────────────────┬───────────────┬───────────────────────┤
│ Поле                │ Тип           │ Описание              │
├─────────────────────┼───────────────┼───────────────────────┤
│ _id                 │ ObjectId      │ Первичный ключ        │
│ client_id           │ String        │ ID клиента (FK)       │
│ client_name         │ String        │ Имя клиента           │
│ client_email        │ String        │ Email клиента         │
│ client_phone        │ String|null   │ Телефон клиента       │
│ photographer_id     │ String        │ ID фотографа (FK)     │
│ booking_type        │ Enum          │ Тип съёмки            │
│ title               │ String        │ Название заказа       │
│ description         │ String|null   │ Описание              │
│ location            │ String|null   │ Место съёмки          │
│ session_date        │ DateTime      │ Дата и время          │
│ duration_hours      │ Int           │ Длительность (часы)   │
│ status              │ Enum          │ Статус заказа         │
│ price               │ Float         │ Стоимость             │
│ currency            │ String        │ Валюта (RUB)          │
│ is_paid             │ Boolean       │ Оплачено ли           │
│ album_id            │ String|null   │ ID альбома (FK)       │
│ client_comment      │ String|null   │ Комментарий клиента   │
│ photographer_comment│ String|null   │ Комментарий фотографа │
│ created_at          │ DateTime      │ Дата создания         │
│ updated_at          │ DateTime      │ Дата обновления         │
│ confirmed_at        │ DateTime|null │ Дата подтверждения    │
│ completed_at        │ DateTime|null │ Дата завершения       │
└─────────────────────┴───────────────┴───────────────────────┘

Индексы:
- client_id (index)
- photographer_id (index)
- status (index)
- session_date (index)
```

### Коллекция: availability_slots

```
┌─────────────────────────────────────────────────────────────┐
│                      availability_slots                      │
├─────────────────────┬───────────────┬───────────────────────┤
│ Поле                │ Тип           │ Описание              │
├─────────────────────┼───────────────┼───────────────────────┤
│ _id                 │ ObjectId      │ Первичный ключ        │
│ photographer_id     │ String        │ ID фотографа (FK)     │
│ date                │ DateTime      │ Дата слота            │
│ start_time          │ String        │ Время начала (HH:MM)  │
│ end_time            │ String        │ Время окончания       │
│ is_booked           │ Boolean       │ Забронирован ли       │
│ booking_id          │ String|null   │ ID бронирования (FK)  │
│ created_at          │ DateTime      │ Дата создания         │
└─────────────────────┴───────────────┴───────────────────────┘

Индексы:
- photographer_id (index)
- date (index)
```

### Коллекция: reviews

```
┌─────────────────────────────────────────────────────────────┐
│                          reviews                             │
├─────────────────────┬───────────────┬───────────────────────┤
│ Поле                │ Тип           │ Описание              │
├─────────────────────┼───────────────┼───────────────────────┤
│ _id                 │ ObjectId      │ Первичный ключ        │
│ booking_id          │ String        │ ID бронирования (FK)  │
│ client_id           │ String        │ ID клиента (FK)       │
│ photographer_id     │ String        │ ID фотографа (FK)     │
│ rating              │ Int           │ Рейтинг (1-5)         │
│ comment             │ String|null   │ Текст отзыва          │
│ is_public           │ Boolean       │ Публичный отзыв       │
│ created_at          │ DateTime      │ Дата создания         │
└─────────────────────┴───────────────┴───────────────────────┘

Индексы:
- booking_id (unique, index)
- photographer_id (index)
- client_id (index)
```

---

## Диаграмма связей между коллекциями

```
┌─────────────────────────────────────────────────────────────────────┐
│                         AUTH DATABASE                                │
│                                                                      │
│  ┌──────────────┐                    ┌──────────────────┐           │
│  │    users     │                    │  refresh_tokens  │           │
│  │              │◄───────────────────│                  │           │
│  │  _id (PK)    │                    │  user_id (FK)    │           │
│  └──────────────┘                    └──────────────────┘           │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                       PORTFOLIO DATABASE                             │
│                                                                      │
│  ┌──────────────┐                    ┌──────────────────┐           │
│  │    photos    │                    │     albums       │           │
│  │              │                    │                  │           │
│  │  _id (PK)    │◄───────────────────│  photos[] (FK)   │           │
│  │photographer_ │                    │                  │           │
│  │   id (FK)    │                    │  cover_photo_id  │           │
│  └──────────────┘                    └──────────────────┘           │
│         ▲                                   │                        │
│         │                                   │                        │
│         │              ┌────────────────────┘                        │
│         │              │                                             │
│         │              ▼                                             │
│         │       ┌──────────────────┐                                │
│         └───────│client_album_access│                               │
│                 │                  │                                │
│                 │  album_id (FK)   │                                │
│                 │  client_id (FK)  │───► (users._id)                │
│                 └──────────────────┘                                │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                        BOOKING DATABASE                              │
│                                                                      │
│  ┌──────────────┐                    ┌──────────────────┐           │
│  │   bookings   │                    │ availability_    │           │
│  │              │                    │     slots        │           │
│  │  _id (PK)    │                    │                  │           │
│  │  client_id   │───► (users._id)    │  photographer_id │───► (users._id)
│  │photographer_ │───► (users._id)    │  booking_id (FK) │───► (bookings._id)
│  │    id (FK)   │                    └──────────────────┘           │
│  │  album_id    │───► (albums._id)                                  │
│  └──────────────┘                                                   │
│         │                                                           │
│         │                                                           │
│         ▼                                                           │
│  ┌──────────────┐                                                   │
│  │   reviews    │                                                   │
│  │              │                                                   │
│  │  booking_id  │───► (bookings._id)                                │
│  │  client_id   │───► (users._id)                                   │
│  │photographer_ │───► (users._id)                                   │
│  │    id (FK)   │                                                   │
│  └──────────────┘                                                   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Связи между документами

| Связь | Тип | Описание |
|-------|-----|----------|
| users ← refresh_tokens | 1:N | Один пользователь может иметь несколько refresh-токенов |
| users ← photos | 1:N | Один фотограф может иметь много фотографий |
| users ← albums | 1:N | Один фотограф может иметь много альбомов |
| albums ← photos | 1:N | Один альбом содержит много фотографий (массив ID) |
| albums ← client_album_access | 1:N | К одному альбому может быть предоставлен доступ многим клиентам |
| users ← client_album_access | 1:N | Один клиент может иметь доступ к многим альбомам |
| users ← bookings (client) | 1:N | Один клиент может сделать много бронирований |
| users ← bookings (photographer) | 1:N | Один фотограф может выполнять много заказов |
| albums ← bookings | 1:1 | Одно бронирование может иметь один альбом с фото |
| bookings ← reviews | 1:1 | Одно бронирование может иметь один отзыв |
| users ← reviews (client) | 1:N | Один клиент может оставить много отзывов |
| users ← reviews (photographer) | 1:N | Один фотограф может получить много отзывов |
| users ← availability_slots | 1:N | Один фотограф может иметь много слотов доступности |
| bookings ← availability_slots | 1:1 | Один слот может быть забронирован одним бронированием |
