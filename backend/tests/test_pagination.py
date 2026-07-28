"""Tests for pagination utilities."""
import pytest
import sys
from pathlib import Path
from datetime import datetime

import pytz

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.utils.pagination import (
    encode_cursor,
    decode_cursor,
    cursor_from_id,
    parse_cursor,
    paginate_list,
)


def test_encode_decode_cursor():
    """Test cursor encoding and decoding."""
    original = "test_value"
    encoded = encode_cursor(original)
    decoded = decode_cursor(encoded)
    assert decoded == original


def test_cursor_from_id():
    """Test cursor creation from ID and timestamp."""
    timestamp = datetime(2025, 3, 10, 14, 0, 0, tzinfo=pytz.UTC)
    item_id = "MEET-123"
    cursor = cursor_from_id(item_id, timestamp)

    parsed_ts, parsed_id = parse_cursor(cursor)
    assert parsed_id == item_id
    assert parsed_ts == timestamp


def test_paginate_list_first_page():
    """Test paginating to first page."""
    now = datetime.now(pytz.UTC)
    items = [
        {"id": f"item-{i}", "created_at": now, "value": i} for i in range(10)
    ]

    page = paginate_list(items, cursor=None, limit=3)

    assert len(page.items) == 3
    assert page.has_more is True
    assert page.cursor is not None


def test_paginate_list_with_cursor():
    """Test paginating with cursor."""
    now = datetime.now(pytz.UTC)
    items = [
        {"id": f"item-{i}", "created_at": now, "value": i} for i in range(10)
    ]

    first_page = paginate_list(items, cursor=None, limit=3)
    assert len(first_page.items) == 3

    second_page = paginate_list(items, cursor=first_page.cursor, limit=3)
    assert len(second_page.items) == 3
    assert second_page.items[0]["value"] == 3


def test_paginate_list_last_page():
    """Test paginating to last page."""
    now = datetime.now(pytz.UTC)
    items = [
        {"id": f"item-{i}", "created_at": now, "value": i} for i in range(10)
    ]

    page = paginate_list(items, cursor=None, limit=20)

    assert len(page.items) == 10
    assert page.has_more is False
    assert page.cursor is None


def test_paginate_list_limit_enforcement():
    """Test that pagination enforces max limit."""
    now = datetime.now(pytz.UTC)
    items = [
        {"id": f"item-{i}", "created_at": now, "value": i} for i in range(1000)
    ]

    page = paginate_list(items, cursor=None, limit=500)

    assert len(page.items) <= 100
