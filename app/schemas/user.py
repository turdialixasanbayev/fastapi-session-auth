from datetime import datetime
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class UserCreate(BaseModel):
    username: str = Field(..., max_length=128)
    password: str = Field(..., max_length=256)


class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

    @field_serializer("created_at")
    def serialize_created_at(self, value: datetime) -> datetime:
        if value.tzinfo is None:
            value = value.replace(tzinfo=ZoneInfo("UTC"))

        return value.astimezone(ZoneInfo("Asia/Tashkent"))

    model_config = ConfigDict(
        from_attributes=True
    )
