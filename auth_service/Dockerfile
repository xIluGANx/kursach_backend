FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода сервиса
COPY common/ ./common/
COPY auth_service/ ./auth_service/

# Создание директории для загрузок (на случай необходимости)
RUN mkdir -p /app/uploads

# Запуск сервиса
CMD ["uvicorn", "auth_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
