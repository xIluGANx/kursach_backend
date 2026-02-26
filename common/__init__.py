"""
Common module - shared utilities and configurations
"""
from common.config import settings, get_settings
from common.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
    get_current_user,
    require_role,
    TokenData
)
from common.rabbitmq import rabbitmq_client, get_rabbitmq_client, RabbitMQClient

__all__ = [
    "settings",
    "get_settings",
    "verify_password",
    "get_password_hash",
    "create_access_token",
    "decode_access_token",
    "get_current_user",
    "require_role",
    "TokenData",
    "rabbitmq_client",
    "get_rabbitmq_client",
    "RabbitMQClient"
]
