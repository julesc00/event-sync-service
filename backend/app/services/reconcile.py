"""Reconciliation service for matching and merging CRM and calendar events."""
from datetime import datetime, timedelta
from typing import Any
import uuid
from difflib import SequenceMatcher


class ReconciliationService:
    """Reconciles and deduplicates events from multiple sources."""

    def __init__(self, time_window_minutes: int = 30, title_similarity_threshold: float = 0.6):
        """
        Initialize reconciliation service.

        Args:
            time_window_minutes: Time window for matching events (default 30 minutes)
            title_similarity_threshold: Title similarity threshold for matching (0-1)
        """
        self.time_window_minutes = time_window_minutes
        self.title_similarity_threshold = title_similarity_threshold

    def _similarity(self, a: str, b: str) -> float:
        """Calculate string similarity ratio."""
        a_lower = a.lower().strip() if a else ""
        b_lower = b.lower().strip() if b else ""
        return SequenceMatcher(None, a_lower, b_lower).ratio()

    def _time_match(self, dt1: datetime, dt2: datetime) -> bool:
        """Check if two datetimes are within the time window."""
        if not dt1 or not dt2:
            return False
        diff = abs((dt1 - dt2).total_seconds() // 60)
        return diff <= self.time_window_minutes

    def _find_matches(
        self, crm_events: list[dict[str, Any]], calendar_events: list[dict[str, Any]]
    ) -> list[tuple[dict[str, Any], dict[str, Any]]]:
        """Find matching pairs between CRM and calendar events."""
        matched_pairs = []
        used_calendar_ids: set[str] = set()

        for crm_event in crm_events:
            best_match = None
            best_score = 0

            for cal_event in calendar_events:
                if cal_event["id"] in used_calendar_ids:
                    continue

                time_match = self._time_match(crm_event["scheduled_at"], cal_event["scheduled_at"])
                title_similarity = self._similarity(crm_event["title"], cal_event["title"])

                if time_match and title_similarity > self.title_similarity_threshold:
                    score = title_similarity
                    if score > best_score:
                        best_score = score
                        best_match = cal_event

            if best_match:
                matched_pairs.append((crm_event, best_match))
                used_calendar_ids.add(best_match["id"])

        return matched_pairs

    def _detect_conflicts(
        self, crm_event: dict[str, Any], calendar_event: dict[str, Any]
    ) -> list[str]:
        """Detect conflicts between matched CRM and calendar events."""
        conflicts = []

        if crm_event.get("location") != calendar_event.get("location"):
            if crm_event.get("location") and calendar_event.get("location"):
                conflicts.append(
                    f"Location mismatch: CRM '{crm_event['location']}' vs Calendar '{calendar_event['location']}'"
                )

        if crm_event.get("title") != calendar_event.get("title"):
            if self._similarity(crm_event["title"], calendar_event["title"]) < 0.9:
                conflicts.append(
                    f"Title mismatch: CRM '{crm_event['title']}' vs Calendar '{calendar_event['title']}'"
                )

        crm_date = crm_event.get("scheduled_at")
        cal_date = calendar_event.get("scheduled_at")
        if crm_date and cal_date and not self._time_match(crm_date, cal_date):
            conflicts.append(
                f"Time mismatch: CRM '{crm_date}' vs Calendar '{cal_date}'"
            )

        return conflicts

    def _merge_events(
        self, crm_event: dict[str, Any], calendar_event: dict[str, Any]
    ) -> dict[str, Any]:
        """Merge matched CRM and calendar events."""
        conflicts = self._detect_conflicts(crm_event, calendar_event)

        merged = {
            "id": f"MEET-{uuid.uuid4().hex[:8].upper()}",
            "title": calendar_event["title"] or crm_event["title"],
            "scheduled_at": calendar_event["scheduled_at"] or crm_event["scheduled_at"],
            "location": calendar_event["location"] or crm_event["location"],
            "organizer": crm_event.get("organizer") or calendar_event.get("organizer"),
            "attendees": list(set(
                (crm_event.get("attendees") or []) + (calendar_event.get("attendees") or [])
            )),
            "description": crm_event.get("description") or calendar_event.get("description"),
            "duration_minutes": calendar_event.get("duration_minutes"),
            "internal_meeting": crm_event.get("internal_meeting") or calendar_event.get("internal_meeting"),
            "sources": ["crm", "calendar"],
            "crm_data": crm_event["raw"],
            "calendar_data": calendar_event["raw"],
            "conflicts": conflicts,
        }
        return merged

    def reconcile(
        self, crm_events: list[dict[str, Any]], calendar_events: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Reconcile events from both sources."""
        matched_pairs = self._find_matches(crm_events, calendar_events)
        matched_calendar_ids = {cal["id"] for _, cal in matched_pairs}

        reconciled = []

        for crm_event, calendar_event in matched_pairs:
            merged = self._merge_events(crm_event, calendar_event)
            reconciled.append(merged)

        for crm_event in crm_events:
            merged = {
                "id": f"MEET-{uuid.uuid4().hex[:8].upper()}",
                "title": crm_event["title"],
                "scheduled_at": crm_event["scheduled_at"],
                "location": crm_event["location"],
                "organizer": crm_event.get("organizer"),
                "attendees": crm_event.get("attendees", []),
                "description": crm_event.get("description"),
                "duration_minutes": crm_event.get("duration_minutes"),
                "internal_meeting": crm_event.get("internal_meeting"),
                "sources": ["crm"],
                "crm_data": crm_event["raw"],
                "calendar_data": None,
                "conflicts": [],
            }
            reconciled.append(merged)

        for calendar_event in calendar_events:
            if calendar_event["id"] not in matched_calendar_ids:
                merged = {
                    "id": f"MEET-{uuid.uuid4().hex[:8].upper()}",
                    "title": calendar_event["title"],
                    "scheduled_at": calendar_event["scheduled_at"],
                    "location": calendar_event["location"],
                    "organizer": calendar_event.get("organizer"),
                    "attendees": calendar_event.get("attendees", []),
                    "description": calendar_event.get("description"),
                    "duration_minutes": calendar_event.get("duration_minutes"),
                    "internal_meeting": calendar_event.get("internal_meeting"),
                    "sources": ["calendar"],
                    "crm_data": None,
                    "calendar_data": calendar_event["raw"],
                    "conflicts": [],
                }
                reconciled.append(merged)

        reconciled.sort(key=lambda x: x["scheduled_at"])
        return reconciled
