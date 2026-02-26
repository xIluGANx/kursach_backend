"""
Общие схемы и типы для всех сервисов
"""
from pydantic import BaseModel
from bson import ObjectId


class PyObjectId(str):
    """Pydantic type для MongoDB ObjectId"""
    
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.no_info_after_validator_function(
            cls.validate,
            core_schema.any_schema()
        )
    
    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return str(v)
        return str(v)


class BaseResponse(BaseModel):
    """Базовый класс для ответов с поддержкой ObjectId"""
    
    class Config:
        arbitrary_types_allowed = True
        populate_by_name = True
        from_attributes = True
