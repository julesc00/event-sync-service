"""CRUD operations for meetings."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime
from app.models.meeting import Meeting
from app.models.schemas import MeetingCreate


async def create_meeting(session: AsyncSession, meeting: MeetingCreate) -> Meeting:
    """Create a new meeting."""
    meeting_id = meeting.id or (meeting.title[:10].upper() + "-" + datetime.utcnow().strftime("%Y%m%d%H%M%S"))
    db_meeting = Meeting(
        id=meeting_id,
        title=meeting.title,
        scheduled_at=meeting.scheduled_at,
        location=meeting.location,
        organizer=meeting.organizer,
        attendees=meeting.attendees,
        description=meeting.description,
        duration_minutes=meeting.duration_minutes,
        internal_meeting=meeting.internal_meeting,
        sources=meeting.sources,
        crm_data=meeting.crm_data,
        calendar_data=meeting.calendar_data,
        conflicts=meeting.conflicts,
    )
    session.add(db_meeting)
    await session.flush()
    return db_meeting


async def get_meeting(session: AsyncSession, meeting_id: str) -> Meeting | None:
    """Get a meeting by ID."""
    result = await session.execute(select(Meeting).where(Meeting.id == meeting_id))
    return result.scalar_one_or_none()


async def get_all_meetings(session: AsyncSession) -> list[Meeting]:
    """Get all meetings sorted by scheduled_at."""
    result = await session.execute(
        select(Meeting).order_by(Meeting.scheduled_at, Meeting.id)
    )
    return result.scalars().all()


async def get_meetings_count(session: AsyncSession) -> int:
    """Get total count of meetings."""
    result = await session.execute(select(func.count(Meeting.id)))
    return result.scalar()


async def delete_meeting(session: AsyncSession, meeting_id: str) -> bool:
    """Delete a meeting by ID."""
    result = await session.execute(
        select(Meeting).where(Meeting.id == meeting_id)
    )
    meeting = result.scalar_one_or_none()
    if meeting:
        await session.delete(meeting)
        await session.flush()
        return True
    return False


async def clear_all_meetings(session: AsyncSession) -> int:
    """Clear all meetings (for testing/reset)."""
    result = await session.execute(select(Meeting))
    meetings = result.scalars().all()
    for meeting in meetings:
        await session.delete(meeting)
    await session.flush()
    return len(meetings)
