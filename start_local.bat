@echo off
REM Скрипт для локального запуска бэкенда без Docker (для разработки)
REM Требуются установленные Python 3.11+, MongoDB и RabbitMQ

echo ========================================
echo Photographer Portfolio System
echo Локальный запуск (без Docker)
echo ========================================
echo.

REM Проверка Python
echo [1/4] Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Python не найден. Установите Python 3.11+
    pause
    exit /b 1
)
echo Python найден!
echo.

REM Установка зависимостей
echo [2/4] Установка зависимостей...
pip install -r requirements.txt
if errorlevel 1 (
    echo ОШИБКА: Не удалось установить зависимости
    pause
    exit /b 1
)
echo Зависимости установлены!
echo.

REM Проверка .env
echo [3/4] Проверка конфигурации...
if not exist ".env" (
    echo Копирование .env из .env.example...
    copy .env.example .env
)
echo Конфигурация готова!
echo.

echo [4/4] Запуск сервисов...
echo.
echo ========================================
echo ВАЖНО: Для работы требуются запущенные:
echo   - MongoDB (порт 27017)
echo   - RabbitMQ (порт 5672)
echo ========================================
echo.
echo Сервисы будут запущены в отдельных процессах:
echo   - Auth Service: http://localhost:8001
echo   - Portfolio Service: http://localhost:8002
echo   - Booking Service: http://localhost:8003
echo.
echo Для остановки нажмите Ctrl+C в каждом окне
echo ========================================
echo.

REM Запуск Auth Service
start "Auth Service" cmd /k "cd auth_service && uvicorn main:app --reload --port 8001"

REM Запуск Portfolio Service
start "Portfolio Service" cmd /k "cd portfolio_service && uvicorn main:app --reload --port 8002"

REM Запуск Booking Service
start "Booking Service" cmd /k "cd booking_service && uvicorn main:app --reload --port 8003"

echo Все сервисы запущены!
echo.
echo Swagger UI:
echo   - Auth Service: http://localhost:8001/docs
echo   - Portfolio Service: http://localhost:8002/docs
echo   - Booking Service: http://localhost:8003/docs
echo.

pause
