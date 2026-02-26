# Система управления контентом и заказами для фотографа

## Описание проекта

Курсовая работа по Backend-разработке. Микросервисная архитектура для управления портфолио фотографа, бронирования съёмок и работы с клиентами.

## 🎯 Возможности

- ✅ Регистрация и авторизация пользователей (JWT)
- ✅ Портфолио с фотографиями и альбомами
- ✅ Онлайн-бронирование съёмок
- ✅ Личный кабинет фотографа
- ✅ Приватные альбомы для клиентов
- ✅ Система отзывов и рейтингов
- ✅ Асинхронное взаимодействие микросервисов

## Стек технологий

### Backend
- **Язык**: Python 3.11
- **Фреймворк**: FastAPI
- **БД**: MongoDB 7.0
- **Брокер сообщений**: RabbitMQ
- **ODM**: Beanie
- **Авторизация**: JWT

### Frontend
- **Фреймворк**: React 18
- **UI**: Material-UI (MUI)
- **Роутинг**: React Router v6
- **HTTP**: Axios
- **Сборка**: Vite

## Архитектура

```
┌─────────────────────────────────────────────────────────────────┐
│                         API Gateway                              │
│                    (FastAPI + Swagger)                           │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐   ┌─────────────────┐   ┌─────────────────┐
│ Auth Service  │   │ Portfolio Service│   │ Booking Service │
│  (порт 8001)  │   │  (порт 8002)    │   │  (порт 8003)    │
└───────┬───────┘   └────────┬────────┘   └────────┬────────┘
        │                    │                      │
        ▼                    ▼                      ▼
   ┌─────────┐          ┌─────────┐           ┌─────────┐
   │ MongoDB │          │ MongoDB │           │ MongoDB │
   │  (auth) │          │(portfolio)│         │(booking)│
   └─────────┘          └─────────┘           └─────────┘
                              │
                    ┌─────────▼─────────┐
                    │   RabbitMQ        │
                    │  (асинхронное     │
                    │   взаимодействие) │
                    └───────────────────┘
```

## Микросервисы

### 1. Auth Service (порт 8001)
- Регистрация и авторизация пользователей
- Управление JWT-токенами
- Управление профилями пользователей

### 2. Portfolio Service (порт 8002)
- Загрузка и хранение фотографий
- Управление альбомами и категориями
- Публичные и приватные галереи

### 3. Booking Service (порт 8003)
- Бронирование съёмок
- Управление заказами
- Календарь доступности

## Запуск проекта

### Требования
- Docker и Docker Compose
- Node.js 18+ (для фронтенда)
- Python 3.11+ (для бэкенда)

### Запуск на Windows

**Подробная инструкция по запуску на Windows:** см. [WINDOWS_SETUP.md](WINDOWS_SETUP.md)

**Быстрый старт:**

```bash
# 1. Запуск бэкенда через Docker Compose (или используйте .\start.bat)
docker-compose up -d

# 2. Установка зависимостей фронтенда
cd frontend
npm install

# 3. Копирование .env файла (уже создан)
# copy .env.example .env

# 4. Запуск фронтенда
npm run dev
```

### Запуск на Linux/macOS

```bash
# 1. Запуск бэкенда
docker-compose up -d

# 2. Установка зависимостей фронтенда
cd frontend
npm install

# 3. Копирование .env файла
cp ../.env.example ../.env

# 4. Запуск фронтенда
npm run dev
```

### Проверка работы

После запуска сервисы доступны по адресам:

| Сервис | URL |
|--------|-----|
| **Frontend** | http://localhost:5173 |
| Auth Service (Swagger) | http://localhost:8001/docs |
| Portfolio Service (Swagger) | http://localhost:8002/docs |
| Booking Service (Swagger) | http://localhost:8003/docs |
| RabbitMQ Management | http://localhost:15672 |

### Тестовые учётные данные

**Фотограф:**
- Email: `photographer@example.com`
- Пароль: `password123`

**Клиент:**
- Email: `client@example.com`
- Пароль: `password123`

## Документация API

После запуска сервисов документация Swagger доступна по адресам:

- Auth Service: http://localhost:8001/docs
- Portfolio Service: http://localhost:8002/docs
- Booking Service: http://localhost:8003/docs

## Структура проекта

```
kursach/
├── auth_service/           # Сервис авторизации
│   ├── main.py
│   ├── models/
│   ├── schemas/
│   ├── routers/
│   └── services/
├── portfolio_service/      # Сервис портфолио
│   ├── main.py
│   ├── models/
│   ├── schemas/
│   ├── routers/
│   └── services/
├── booking_service/        # Сервис бронирования
│   ├── main.py
│   ├── models/
│   ├── schemas/
│   ├── routers/
│   └── services/
├── common/                 # Общие модули
│   ├── config.py
│   ├── security.py
│   └── rabbitmq.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Авторы

Студент группы XXXXXX
Факультет ИКНП, СПбПУ
