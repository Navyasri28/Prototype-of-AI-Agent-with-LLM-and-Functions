"""
Date/Time Tool – returns current date, time, and timezone information.
"""

from datetime import datetime, timezone, timedelta

TOOL_DEF = {
    "name": "get_datetime",
    "description": (
        "Get the current date, time, day of the week, and timezone "
        "information. Optionally specify a timezone offset in hours."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "timezone_offset": {
                "type": "number",
                "description": (
                    "UTC timezone offset in hours, e.g. 5.5 for IST, "
                    "-5 for EST.  Defaults to 0 (UTC)."
                )
            }
        },
        "required": [],
    },
}


def execute(timezone_offset: float = 0) -> str:
    """Return formatted current date/time."""
    try:
        tz = timezone(timedelta(hours=float(timezone_offset)))
        now = datetime.now(tz)

        return (
            f"📅 Date: {now.strftime('%A, %B %d, %Y')}\n"
            f"🕒 Time: {now.strftime('%I:%M:%S %p')}\n"
            f"🌍 Timezone: UTC{'+' if timezone_offset >= 0 else ''}{timezone_offset}\n"
            f"📆 Day of year: {now.timetuple().tm_yday}\n"
            f"📊 Week number: {now.isocalendar()[1]}"
        )
    except Exception as exc:
        return f"DateTime error: {exc}"
