"""Timezone helpers so every timestamp is generated in Indian Standard Time.

Render containers run in UTC and a Windows laptop is typically in IST, so
calling datetime.now() directly gives different results per environment.
All complaint timestamps must go through these helpers instead.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

# Stored format for the complaints.registered_on column
STORED_DATETIME_FORMAT = "%d-%m-%Y %I:%M %p"
# Display-only date format used in complaint headers and PDFs
DISPLAY_DATE_FORMAT = "%d-%m-%Y"


def now_ist() -> datetime:
    """Current timezone-aware datetime in Asia/Kolkata."""
    return datetime.now(IST)


def registered_on_now() -> str:
    """Timestamp string for a new complaint, e.g. '28-11-2026 04:32 PM'."""
    return now_ist().strftime(STORED_DATETIME_FORMAT)


def today_ist_str() -> str:
    """Today's date in IST as 'DD-MM-YYYY' (for the statistics counters)."""
    return now_ist().strftime(DISPLAY_DATE_FORMAT)


def month_ist_str() -> str:
    """Current month in IST as 'MM-YYYY' (for the statistics counters)."""
    return now_ist().strftime("%m-%Y")


def display_date_now() -> str:
    """Current date in IST as 'DD-MM-YYYY' for template headers."""
    return now_ist().strftime(DISPLAY_DATE_FORMAT)


def parse_stored_datetime(value: str) -> datetime:
    """Parse a stored registered_on value, tolerating NULL/legacy values."""
    if not value:
        return now_ist()
    try:
        return datetime.strptime(value, STORED_DATETIME_FORMAT).replace(tzinfo=IST)
    except (ValueError, TypeError):
        # Legacy or malformed value: fall back to now rather than crash a page
        return now_ist()


def display_date_from_stored(value: str) -> str:
    """Convert a stored timestamp to its 'DD-MM-YYYY' date part."""
    return parse_stored_datetime(value).strftime(DISPLAY_DATE_FORMAT)
