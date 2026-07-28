"""Data ingestion service for CRM and calendar events."""
import json
from pathlib import Path
from datetime import datetime
from typing import Any
from dateutil import parser as date_parser
import pytz


class EventIngestionService:
    """Ingests events from CRM and calendar JSON files."""

    def __init__(self, data_dir: str | None = None):
        if data_dir is None:
            # Resolve to backend data directory
            backend_dir = Path(__file__).parent.parent.parent
            data_dir = backend_dir / "data"
        self.data_dir = Path(data_dir)

    def load_crm_events(self) -> list[dict[str, Any]]:
        """Load CRM events from JSON file."""
        path = self.data_dir / "crm_events.json"
        if not path.exists():
            raise FileNotFoundError(f"CRM events file not found: {path}")

        with open(path) as f:
            events = json.load(f)
        return events

    def load_calendar_events(self) -> list[dict[str, Any]]:
        """Load calendar events from JSON file."""
        path = self.data_dir / "calendar_events.json"
        if not path.exists():
            raise FileNotFoundError(f"Calendar events file not found: {path}")

        with open(path) as f:
            events = json.load(f)
        return events

    def normalize_crm_event(self, event: dict[str, Any]) -> dict[str, Any] | None:
        """Normalize a CRM event to canonical format."""
        if not event.get("meeting_date"):
            return None

        time_str = event.get("meeting_time", "00:00")
        datetime_str = f"{event['meeting_date']}T{time_str}:00"

        try:
            scheduled_at = date_parser.parse(datetime_str)
            if scheduled_at.tzinfo is None:
                scheduled_at = scheduled_at.replace(tzinfo=pytz.UTC)
            else:
                scheduled_at = scheduled_at.astimezone(pytz.UTC)
        except (ValueError, TypeError):
            return None

        return {
            "id": event.get("crm_id"),
            "title": event.get("subject", "Untitled"),
            "scheduled_at": scheduled_at,
            "location": event.get("location"),
            "organizer": event.get("relationship_owner"),
            "description": event.get("notes"),
            "internal_meeting": "Yes" if event.get("client_name") is None else "No",
            "duration_minutes": None,
            "attendees": [event.get("relationship_owner")] if event.get("relationship_owner") else [],
            "source": "crm",
            "raw": event,
        }

    def normalize_calendar_event(self, event: dict[str, Any]) -> dict[str, Any] | None:
        """Normalize a calendar event to canonical format."""
        if not event.get("start_time"):
            return None

        try:
            scheduled_at = date_parser.parse(event["start_time"])
            if scheduled_at.tzinfo is None:
                scheduled_at = scheduled_at.replace(tzinfo=pytz.UTC)
            else:
                scheduled_at = scheduled_at.astimezone(pytz.UTC)
        except (ValueError, TypeError):
            return None

        end_time = None
        duration_minutes = None
        if event.get("end_time"):
            try:
                end_time = date_parser.parse(event["end_time"])
                duration_minutes = int((end_time - scheduled_at).total_seconds() // 60)
            except (ValueError, TypeError):
                pass

        is_recurring = event.get("is_recurring", False)
        internal_meeting = "Yes" if is_recurring or "team" in event.get("title", "").lower() else "No"

        return {
            "id": event.get("event_id"),
            "title": event.get("title", "Untitled"),
            "scheduled_at": scheduled_at,
            "location": event.get("location"),
            "organizer": event.get("organizer"),
            "description": event.get("description"),
            "internal_meeting": internal_meeting,
            "duration_minutes": duration_minutes,
            "attendees": event.get("attendees", []),
            "source": "calendar",
            "raw": event,
        }

    def ingest_all(self) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Ingest and normalize all events from both sources."""
        crm_events = self.load_crm_events()
        calendar_events = self.load_calendar_events()

        normalized_crm = []
        for event in crm_events:
            normalized = self.normalize_crm_event(event)
            if normalized:
                normalized_crm.append(normalized)

        normalized_calendar = []
        for event in calendar_events:
            normalized = self.normalize_calendar_event(event)
            if normalized:
                normalized_calendar.append(normalized)

        return normalized_crm, normalized_calendar
