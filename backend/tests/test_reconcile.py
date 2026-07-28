"""Tests for reconciliation service."""
import pytest
import sys
from pathlib import Path
from datetime import datetime

import pytz

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.services.ingest import EventIngestionService
from app.services.reconcile import ReconciliationService


@pytest.fixture
def reconcile_service():
    """Create reconciliation service."""
    return ReconciliationService(time_window_minutes=30, title_similarity_threshold=0.6)


@pytest.fixture
def ingested_events():
    """Get ingested events."""
    base_dir = Path(__file__).parent.parent
    ingest_service = EventIngestionService(data_dir=str(base_dir / "data"))
    return ingest_service.ingest_all()


def test_reconcile(reconcile_service, ingested_events):
    """Test reconciliation."""
    crm_events, calendar_events = ingested_events
    reconciled = reconcile_service.reconcile(crm_events, calendar_events)

    assert len(reconciled) > 0
    assert all("id" in m for m in reconciled)
    assert all("sources" in m for m in reconciled)
    assert all("scheduled_at" in m for m in reconciled)


def test_matched_events_have_both_sources(reconcile_service, ingested_events):
    """Test that matched events have both CRM and calendar sources."""
    crm_events, calendar_events = ingested_events
    reconciled = reconcile_service.reconcile(crm_events, calendar_events)

    both_sources = [m for m in reconciled if len(m["sources"]) == 2]
    assert len(both_sources) > 0

    for meeting in both_sources:
        assert meeting["crm_data"] is not None
        assert meeting["calendar_data"] is not None


def test_single_source_events(reconcile_service, ingested_events):
    """Test that unmatched events are included with single source."""
    crm_events, calendar_events = ingested_events
    reconciled = reconcile_service.reconcile(crm_events, calendar_events)

    crm_only = [m for m in reconciled if m["sources"] == ["crm"]]
    cal_only = [m for m in reconciled if m["sources"] == ["calendar"]]

    assert len(crm_only) > 0 or len(cal_only) > 0


def test_conflicts_detected(reconcile_service, ingested_events):
    """Test that conflicts are detected in matched events."""
    crm_events, calendar_events = ingested_events
    reconciled = reconcile_service.reconcile(crm_events, calendar_events)

    with_conflicts = [m for m in reconciled if len(m["conflicts"]) > 0]
    assert len(with_conflicts) > 0


def test_sorted_by_date(reconcile_service, ingested_events):
    """Test that reconciled events are sorted by scheduled date."""
    crm_events, calendar_events = ingested_events
    reconciled = reconcile_service.reconcile(crm_events, calendar_events)

    dates = [m["scheduled_at"] for m in reconciled]
    assert dates == sorted(dates)
