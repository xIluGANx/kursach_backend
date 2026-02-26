FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода сервиса
COPY common/ ./common/
COPY portfolio_service/ ./portfolio_service/

# Создание директории для загрузок
RUN mkdir -p /app/uploads/photos

# Запуск сервиса
CMD ["uvicorn", "portfolio_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
