from uuid import UUID

from pydantic import BaseModel

from app.schemas.types import UTCDatetime


class ThemeBase(BaseModel):
    name: str
    keywords: list[str] = []


class ThemeCreate(ThemeBase):
    pass


class ThemeUpdate(BaseModel):
    name: str | None = None
    keywords: list[str] | None = None
    is_active: bool | None = None


class ThemeResponse(ThemeBase):
    id: UUID
    is_active: bool
    created_at: UTCDatetime

    class Config:
        from_attributes = True
