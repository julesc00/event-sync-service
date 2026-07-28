"""FastAPI application entry point."""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import get_settings
from app.db.session import engine, AsyncSessionLocal
from app.models.meeting import Base
from app.api.v1 import meetings
from app.services.ingest import EventIngestionService
from app.services.reconcile import ReconciliationService
from app.crud import meetings as crud_meetings
from app.models.schemas import MeetingCreate

settings = get_settings()


async def init_db():
    """Initialize database and load initial data."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        count = await crud_meetings.get_meetings_count(session)

        if count == 0:
            ingest_service = EventIngestionService()
            reconcile_service = ReconciliationService()

            crm_events, calendar_events = ingest_service.ingest_all()
            reconciled_meetings = reconcile_service.reconcile(crm_events, calendar_events)

            for meeting_data in reconciled_meetings:
                meeting = MeetingCreate(
                    id=meeting_data["id"],
                    title=meeting_data["title"],
                    scheduled_at=meeting_data["scheduled_at"],
                    location=meeting_data["location"],
                    organizer=meeting_data["organizer"],
                    attendees=meeting_data["attendees"],
                    description=meeting_data["description"],
                    duration_minutes=meeting_data.get("duration_minutes"),
                    internal_meeting=meeting_data.get("internal_meeting"),
                    sources=meeting_data["sources"],
                    crm_data=meeting_data.get("crm_data"),
                    calendar_data=meeting_data.get("calendar_data"),
                    conflicts=meeting_data.get("conflicts", []),
                )
                await crud_meetings.create_meeting(session, meeting)

            await session.commit()
            print(f"Loaded {len(reconciled_meetings)} reconciled meetings")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    print("Starting up...")
    await init_db()
    yield
    print("Shutting down...")


app = FastAPI(
    title=settings.project_name,
    description="Event Sync Service API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(meetings.router, prefix=settings.api_v1_str)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}
