from pydantic import BaseModel, Field
from datetime import datetime
from typing import Any


class MeetingBase(BaseModel):
    title: str
    scheduled_at: datetime
    location: str | None = None
    organizer: str | None = None
    attendees: list[str] = Field(default_factory=list)
    description: str | None = None
    duration_minutes: int | None = None
    internal_meeting: str | None = None


class MeetingCreate(MeetingBase):
    id: str | None = None
    sources: list[str]
    crm_data: dict[str, Any] | None = None
    calendar_data: dict[str, Any] | None = None
    conflicts: list[str] = Field(default_factory=list)


class MeetingUpdate(BaseModel):
    title: str | None = None
    location: str | None = None
    conflicts: list[str] | None = None


class MeetingResponse(MeetingBase):
    id: str
    sources: list[str]
    crm_data: dict[str, Any] | None
    calendar_data: dict[str, Any] | None
    conflicts: list[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MeetingListResponse(BaseModel):
    items: list[MeetingResponse]
    next_cursor: str | None = None
    has_more: bool
    total_items: int
