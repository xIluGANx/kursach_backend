# Скрипт быстрого запуска проекта для Windows
# Запуск: .\start.bat

@echo off
echo ========================================
echo Photographer Portfolio System
echo Быстрый запуск проекта
echo ========================================
echo.

:: Проверка Docker
echo [1/5] Проверка Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Docker не найден. Установите Docker Desktop.
    pause
    exit /b 1
)
echo Docker найден!
echo.

:: Запуск бэкенда
echo [2/5] Запуск бэкенда (MongoDB + RabbitMQ + микросервисы)...
docker-compose up -d
if errorlevel 1 (
    echo ОШИБКА: Не удалось запустить Docker Compose
    pause
    exit /b 1
)
echo Бэкенд запускается...
echo.

:: Ожидание запуска сервисов
echo [3/5] Ожидание запуска сервисов (30 секунд)...
timeout /t 30 /nobreak >nul
echo.

:: Проверка доступности сервисов через PowerShell
echo [4/5] Проверка доступности сервисов...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8001/health' -TimeoutSec 5 -UseBasicParsing; if ($response.StatusCode -eq 200) { Write-Host 'Auth Service готов!' } else { Write-Host 'Предупреждение: Auth Service ещё не готов' } } catch { Write-Host 'Предупреждение: Auth Service ещё не готов' }"
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8002/health' -TimeoutSec 5 -UseBasicParsing; if ($response.StatusCode -eq 200) { Write-Host 'Portfolio Service готов!' } else { Write-Host 'Предупреждение: Portfolio Service ещё не готов' } } catch { Write-Host 'Предупреждение: Portfolio Service ещё не готов' }"
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8003/health' -TimeoutSec 5 -UseBasicParsing; if ($response.StatusCode -eq 200) { Write-Host 'Booking Service готов!' } else { Write-Host 'Предупреждение: Booking Service ещё не готов' } } catch { Write-Host 'Предупреждение: Booking Service ещё не готов' }"

echo.
echo [5/5] Подготовка фронтенда...
if not exist "frontend\.env" (
    echo Копирование .env для фронтенда...
    copy frontend\.env.example frontend\.env >nul
)

echo.
echo ========================================
echo Бэкенд запущен!
echo ========================================
echo.
echo Swagger UI:
echo   - Auth Service: http://localhost:8001/docs
echo   - Portfolio Service: http://localhost:8002/docs
echo   - Booking Service: http://localhost:8003/docs
echo.
echo RabbitMQ Management: http://localhost:15672
echo   Логин: guest
echo   Пароль: guest
echo.
echo Для запуска фронтенда выполните:
echo   cd frontend
echo   npm install
echo   npm run dev
echo.
echo Для остановки бэкенда:
echo   docker-compose down
echo ========================================

pause
