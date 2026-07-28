"""Tests for ingestion service."""
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.services.ingest import EventIngestionService


@pytest.fixture
def ingest_service():
    """Create ingestion service."""
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / "data"
    return EventIngestionService(data_dir=str(data_dir))


def test_load_crm_events(ingest_service):
    """Test loading CRM events."""
    events = ingest_service.load_crm_events()
    assert len(events) > 0
    assert "crm_id" in events[0]
    assert "subject" in events[0]


def test_load_calendar_events(ingest_service):
    """Test loading calendar events."""
    events = ingest_service.load_calendar_events()
    assert len(events) > 0
    assert "event_id" in events[0]
    assert "title" in events[0]


def test_normalize_crm_event(ingest_service):
    """Test CRM event normalization."""
    events = ingest_service.load_crm_events()
    normalized = ingest_service.normalize_crm_event(events[0])

    assert normalized is not None
    assert "title" in normalized
    assert "scheduled_at" in normalized
    assert normalized["source"] == "crm"


def test_normalize_calendar_event(ingest_service):
    """Test calendar event normalization."""
    events = ingest_service.load_calendar_events()
    normalized = ingest_service.normalize_calendar_event(events[0])

    assert normalized is not None
    assert "title" in normalized
    assert "scheduled_at" in normalized
    assert normalized["source"] == "calendar"


def test_ingest_all(ingest_service):
    """Test full ingestion."""
    crm_events, calendar_events = ingest_service.ingest_all()

    assert len(crm_events) > 0
    assert len(calendar_events) > 0
    assert all("scheduled_at" in e for e in crm_events)
    assert all("scheduled_at" in e for e in calendar_events)
