# Инструкция по запуску проекта на Windows

## Требования

Перед запуском убедитесь, что установлены следующие компоненты:

### Обязательные
- **Docker Desktop для Windows** - [скачать](https://www.docker.com/products/docker-desktop/)
  - Включите WSL 2 backend при установке
  - Требуется Windows 10/11 Pro или Enterprise (для Hyper-V)
  
### Опционально (для разработки)
- **Python 3.11+** - [скачать](https://www.python.org/downloads/)
- **Node.js 18+** - [скачать](https://nodejs.org/)
- **Git для Windows** - [скачать](https://git-scm.com/download/win)

---

## Быстрый старт

### Шаг 1: Подготовка .env файлов

Файлы уже созданы, но при необходимости измените настройки:

```bash
# Корневой .env для бэкенда
.\.env

# Frontend .env
.\frontend\.env
```

### Шаг 2: Запуск бэкенда

**Вариант А: Использование скрипта (рекомендуется)**

```powershell
.\start.bat
```

Скрипт автоматически:
- Проверит наличие Docker
- Запустит все сервисы через Docker Compose
- Подождёт 30 секунд пока сервисы запустятся
- Проверит доступность сервисов
- Подготовит .env для фронтенда

**Вариант Б: Ручной запуск через Docker Compose**

```powershell
docker-compose up -d
```

### Шаг 3: Проверка работы сервисов

После запуска проверьте доступность сервисов в браузере:

| Сервис | URL | Статус |
|--------|-----|--------|
| Frontend | http://localhost:5173 | ⏳ Запускается отдельно |
| Auth Service (Swagger) | http://localhost:8001/docs | ✅ |
| Portfolio Service (Swagger) | http://localhost:8002/docs | ✅ |
| Booking Service (Swagger) | http://localhost:8003/docs | ✅ |
| RabbitMQ Management | http://localhost:15672 | ✅ |

**Тестовые данные для RabbitMQ:**
- Логин: `guest`
- Пароль: `guest`

### Шаг 4: Запуск фронтенда

```powershell
cd frontend
npm install
npm run dev
```

После запуска фронтенд будет доступен по адресу: http://localhost:5173

---

## Тестовые учётные данные

После первого запуска создайте пользователей через Swagger API:

### Auth Service: http://localhost:8001/docs

**Регистрация фотографа:**
```json
POST /api/v1/auth/register
{
  "email": "photographer@example.com",
  "password": "password123",
  "full_name": "Test Photographer",
  "role": "photographer"
}
```

**Регистрация клиента:**
```json
POST /api/v1/auth/register
{
  "email": "client@example.com",
  "password": "password123",
  "full_name": "Test Client",
  "role": "client"
}
```

---

## Управление сервисами

### Просмотр логов

```powershell
# Все сервисы
docker-compose logs -f

# Конкретный сервис
docker-compose logs -f auth-service
docker-compose logs -f portfolio-service
docker-compose logs -f booking-service
```

### Остановка сервисов

```powershell
# Остановка без удаления данных
docker-compose stop

# Остановка с удалением контейнеров
docker-compose down

# Полная очистка (включая данные БД)
docker-compose down -v
```

### Перезапуск сервисов

```powershell
docker-compose restart
```

---

## Возможные проблемы и решения

### 1. Docker не запускается

**Ошибка:** `Docker Desktop requires virtualization`

**Решение:**
1. Включите виртуализацию в BIOS/UEFI
2. Включите Hyper-V:
   ```powershell
   Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All
   ```
3. Перезагрузите компьютер

### 2. Порт уже занят

**Ошибка:** `Bind for 0.0.0.0:27017 failed: port is already allocated`

**Решение:**
1. Найдите процесс, занимающий порт:
   ```powershell
   netstat -ano | findstr :27017
   ```
2. Завершите процесс или измените порт в `docker-compose.yml`

### 3. Ошибка доступа к файлам

**Ошибка:** `Permission denied` при монтировании volumes

**Решение:**
1. Откройте Docker Desktop → Settings → Resources → File Sharing
2. Добавьте диск, на котором находится проект
3. Примените изменения и перезапустите Docker

### 4. Фронтенд не подключается к API

**Решение:**
1. Проверьте, что бэкенд запущен: http://localhost:8001/docs
2. Проверьте файл `frontend/.env`:
   ```
   VITE_API_URL=http://localhost:8001
   VITE_PORTFOLIO_API_URL=http://localhost:8002
   VITE_BOOKING_API_URL=http://localhost:8003
   ```
3. Очистите кэш браузера (Ctrl+Shift+Del)

### 5. MongoDB не подключается

**Ошибка:** `Connection refused` или `Authentication failed`

**Решение:**
1. Проверьте логи MongoDB:
   ```powershell
   docker-compose logs mongo-auth
   ```
2. Удалите том с данными и пересоздайте:
   ```powershell
   docker-compose down -v
   docker-compose up -d
   ```

### 6. Ошибка импорта в Python

**Ошибка:** `ModuleNotFoundError: No module named 'common'`

**Решение:**
1. Проверьте, что Dockerfile копирует папку `common`:
   ```dockerfile
   COPY common/ ./common/
   ```
2. Пересоберите образ:
   ```powershell
   docker-compose build --no-cache
   docker-compose up -d
   ```

---

## Разработка без Docker (локальный запуск)

### Бэкенд

```powershell
# Установка зависимостей
pip install -r requirements.txt

# Создание .env файла
copy .env.example .env

# Запуск сервисов (отдельные терминалы)
# Терминал 1 - Auth Service
cd auth_service
uvicorn main:app --reload --port 8001

# Терминал 2 - Portfolio Service
cd portfolio_service
uvicorn main:app --reload --port 8002

# Терминал 3 - Booking Service
cd booking_service
uvicorn main:app --reload --port 8003
```

**Примечание:** Для локального запуска требуются запущенные MongoDB и RabbitMQ.

### Фронтенд

```powershell
cd frontend
npm install
npm run dev
```

---

## Архитектура проекта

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

---

## Дополнительная информация

- **Документация API:** Swagger UI доступен для каждого сервиса
- **Версия Python:** 3.11
- **Версия Node.js:** 18+
- **Версия Docker Compose:** 2.0+

## Контакты

По вопросам обращайтесь к автору проекта.
