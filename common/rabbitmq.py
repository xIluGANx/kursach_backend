"""
Модуль для работы с RabbitMQ
Асинхронное взаимодействие между микросервисами
"""
import aio_pika
import json
from typing import Optional, Callable, Any
from loguru import logger
from common.config import settings


class RabbitMQClient:
    """Клиент для работы с RabbitMQ"""
    
    def __init__(self):
        self.connection: Optional[aio_pika.Connection] = None
        self.channel: Optional[aio_pika.Channel] = None
        self._connected = False
    
    async def connect(self):
        """Подключение к RabbitMQ"""
        try:
            self.connection = await aio_pika.connect_robust(settings.RABBITMQ_URI)
            self.channel = await self.connection.channel()
            self._connected = True
            logger.info("Успешное подключение к RabbitMQ")
        except Exception as e:
            logger.error(f"Ошибка подключения к RabbitMQ: {e}")
            raise
    
    async def disconnect(self):
        """Отключение от RabbitMQ"""
        if self.connection:
            await self.connection.close()
            self._connected = False
            logger.info("Отключение от RabbitMQ")
    
    @property
    def is_connected(self) -> bool:
        """Проверка подключения"""
        return self._connected and self.connection is not None
    
    async def declare_queue(self, queue_name: str, durable: bool = True) -> aio_pika.Queue:
        """Объявление очереди"""
        if not self.is_connected:
            await self.connect()
        
        queue = await self.channel.declare_queue(queue_name, durable=durable)
        logger.info(f"Очередь {queue_name} объявлена")
        return queue
    
    async def declare_exchange(
        self, 
        exchange_name: str, 
        exchange_type: aio_pika.ExchangeType = aio_pika.ExchangeType.TOPIC,
        durable: bool = True
    ) -> aio_pika.Exchange:
        """Объявление обменника"""
        if not self.is_connected:
            await self.connect()
        
        exchange = await self.channel.declare_exchange(
            exchange_name, 
            exchange_type, 
            durable=durable
        )
        logger.info(f"Обменник {exchange_name} объявлен")
        return exchange
    
    async def publish_message(
        self,
        exchange_name: str,
        routing_key: str,
        message: dict,
        durable: bool = True
    ):
        """Публикация сообщения в обменник"""
        if not self.is_connected:
            await self.connect()
        
        exchange = await self.channel.declare_exchange(
            exchange_name,
            aio_pika.ExchangeType.TOPIC,
            durable=durable
        )
        
        message_body = json.dumps(message).encode()
        await exchange.publish(
            aio_pika.Message(body=message_body, delivery_mode=aio_pika.DeliveryMode.PERSISTENT),
            routing_key=routing_key
        )
        logger.info(f"Сообщение опубликовано в {exchange_name} с ключом {routing_key}")
    
    async def consume_message(
        self,
        queue_name: str,
        callback: Callable[[aio_pika.IncomingMessage], Any],
        durable: bool = True
    ):
        """Потребление сообщений из очереди"""
        if not self.is_connected:
            await self.connect()
        
        queue = await self.channel.declare_queue(queue_name, durable=durable)
        
        await queue.consume(callback)
        logger.info(f"Начато потребление сообщений из {queue_name}")
    
    async def bind_queue_to_exchange(
        self,
        queue: aio_pika.Queue,
        exchange: aio_pika.Exchange,
        routing_key: str
    ):
        """Привязка очереди к обменнику"""
        await queue.bind(exchange, routing_key)
        logger.info(f"Очередь привязана к {exchange.name} с ключом {routing_key}")


# Глобальный экземпляр клиента
rabbitmq_client = RabbitMQClient()


async def get_rabbitmq_client() -> RabbitMQClient:
    """Получение клиента RabbitMQ"""
    return rabbitmq_client
