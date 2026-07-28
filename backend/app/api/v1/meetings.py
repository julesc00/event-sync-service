"""API routes for meetings."""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.schemas import MeetingResponse, MeetingListResponse
from app.crud import meetings as crud_meetings
from app.utils.pagination import paginate_list, CursorPage
from app.utils.cache import get_cache

router = APIRouter(prefix="/meetings", tags=["meetings"])
cache = get_cache()


@router.get("", response_model=MeetingListResponse)
async def list_meetings(
    cursor: str | None = Query(None, description="Pagination cursor"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    session: AsyncSession = Depends(get_db),
):
    """
    Get paginated list of meetings.

    Supports cursor-based pagination for efficient browsing of large datasets.
    """
    cache_key = f"meetings:list:{cursor}:{limit}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    meetings = await crud_meetings.get_all_meetings(session)
    total = len(meetings)

    meeting_dicts = [
        {
            "id": m.id,
            "title": m.title,
            "scheduled_at": m.scheduled_at,
            "location": m.location,
            "organizer": m.organizer,
            "attendees": m.attendees or [],
            "description": m.description,
            "duration_minutes": m.duration_minutes,
            "internal_meeting": m.internal_meeting,
            "sources": m.sources,
            "crm_data": m.crm_data,
            "calendar_data": m.calendar_data,
            "conflicts": m.conflicts or [],
            "created_at": m.created_at,
            "updated_at": m.updated_at,
        }
        for m in meetings
    ]

    page: CursorPage = paginate_list(meeting_dicts, cursor, limit)

    response = MeetingListResponse(
        items=[MeetingResponse(**item) for item in page.items],
        next_cursor=page.cursor,
        has_more=page.has_more,
        total_items=total,
    )

    cache.set(cache_key, response, ttl=60)
    return response


@router.get("/{meeting_id}", response_model=MeetingResponse)
async def get_meeting(
    meeting_id: str,
    session: AsyncSession = Depends(get_db),
):
    """Get a specific meeting by ID."""
    cache_key = f"meeting:{meeting_id}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    meeting = await crud_meetings.get_meeting(session, meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    response = MeetingResponse(
        id=meeting.id,
        title=meeting.title,
        scheduled_at=meeting.scheduled_at,
        location=meeting.location,
        organizer=meeting.organizer,
        attendees=meeting.attendees or [],
        description=meeting.description,
        duration_minutes=meeting.duration_minutes,
        internal_meeting=meeting.internal_meeting,
        sources=meeting.sources,
        crm_data=meeting.crm_data,
        calendar_data=meeting.calendar_data,
        conflicts=meeting.conflicts or [],
        created_at=meeting.created_at,
        updated_at=meeting.updated_at,
    )

    cache.set(cache_key, response, ttl=300)
    return response


@router.get("/stats/count", tags=["stats"])
async def get_meetings_count(session: AsyncSession = Depends(get_db)):
    """Get total count of meetings."""
    count = await crud_meetings.get_meetings_count(session)
    return {"total": count}
