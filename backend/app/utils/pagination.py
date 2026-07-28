"""Cursor-based pagination utilities."""
import base64
from typing import TypeVar, Generic, Any
from datetime import datetime

T = TypeVar("T")


class CursorPage(Generic[T]):
    """Cursor-based pagination result."""

    def __init__(self, items: list[T], cursor: str | None = None, has_more: bool = False):
        self.items = items
        self.cursor = cursor
        self.has_more = has_more


def encode_cursor(value: str) -> str:
    """Encode a cursor value to base64."""
    return base64.b64encode(value.encode()).decode()


def decode_cursor(cursor: str) -> str:
    """Decode a cursor value from base64."""
    try:
        return base64.b64decode(cursor.encode()).decode()
    except Exception:
        return ""


def cursor_from_id(item_id: str, timestamp: datetime) -> str:
    """Create a cursor from an item ID and timestamp."""
    cursor_str = f"{timestamp.isoformat()}|{item_id}"
    return encode_cursor(cursor_str)


def parse_cursor(cursor: str | None) -> tuple[datetime | None, str | None]:
    """Parse a cursor to extract timestamp and ID."""
    if not cursor:
        return None, None

    try:
        decoded = decode_cursor(cursor)
        if "|" not in decoded:
            return None, None

        timestamp_str, item_id = decoded.rsplit("|", 1)
        timestamp = datetime.fromisoformat(timestamp_str)
        return timestamp, item_id
    except (ValueError, IndexError):
        return None, None


def paginate_list(
    items: list[dict[str, Any]],
    cursor: str | None = None,
    limit: int = 20,
) -> CursorPage[dict[str, Any]]:
    """
    Paginate a list using keyset (cursor) pagination.

    Args:
        items: List of items to paginate (must be sorted by created_at, id)
        cursor: Optional cursor from previous response
        limit: Number of items per page (max 100)

    Returns:
        CursorPage with items, next cursor, and has_more flag
    """
    limit = min(limit, 100)

    start_idx = 0
    if cursor:
        timestamp, item_id = parse_cursor(cursor)
        for idx, item in enumerate(items):
            if item["created_at"] == timestamp and item["id"] == item_id:
                start_idx = idx + 1
                break

    end_idx = start_idx + limit
    page_items = items[start_idx:end_idx]
    has_more = end_idx < len(items)

    next_cursor = None
    if page_items and has_more:
        last_item = page_items[-1]
        next_cursor = cursor_from_id(last_item["id"], last_item["created_at"])

    return CursorPage(
        items=page_items,
        cursor=next_cursor,
        has_more=has_more,
    )
