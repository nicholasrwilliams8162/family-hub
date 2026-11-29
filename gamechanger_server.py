"""GameChanger MCP server.

GameChanger has no public API. This server reads the calendar link from the
phone app: team, gear, Schedule Sync, Copy Calendar Link.

The link is GAMECHANGER_CALENDAR_URL. It is a secret. Do not print it.
Do not print anything else either. On a stdio server, stdout is the message pipe.
"""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from tokens import MissingTokenError, require_token

mcp = MCPServer("gamechanger", log_level="WARNING")


def _calendar_url() -> str:
    try:
        url = require_token("GAMECHANGER_CALENDAR_URL")
    except MissingTokenError as exc:
        raise ToolError(str(exc)) from exc
    if url.startswith("webcal://"):
        url = "https://" + url[len("webcal://") :]
    if not url.startswith("https://"):
        raise ToolError("The calendar link must start with https:// or webcal://.")
    return url


def _unfold(text: str) -> list[str]:
    """Join calendar lines that were wrapped onto the next line."""
    lines: list[str] = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if raw.startswith((" ", "\t")) and lines:
            lines[-1] += raw[1:]
        else:
            lines.append(raw)
    return lines


def _parse_when(value: str, tz_name: str | None) -> datetime | None:
    """Read one DTSTART or DTEND value. A date with no time is midnight."""
    value = value.strip()
    if not value:
        return None
    try:
        if value.endswith("Z"):
            stamp = datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            return stamp.astimezone()
        if "T" in value:
            stamp = datetime.strptime(value, "%Y%m%dT%H%M%S")
        else:
            stamp = datetime.strptime(value, "%Y%m%d")
    except ValueError:
        return None
    if tz_name:
        try:
            return stamp.replace(tzinfo=ZoneInfo(tz_name)).astimezone()
        except ZoneInfoNotFoundError:
            pass
    return stamp.replace(tzinfo=datetime.now().astimezone().tzinfo)


def _events(calendar_text: str) -> list[tuple[datetime, str, str]]:
    """Pull summary, start, and place from each event in a calendar feed."""
    events: list[tuple[datetime, str, str]] = []
    current: dict[str, str] | None = None
    for line in _unfold(calendar_text):
        if line == "BEGIN:VEVENT":
            current = {}
            continue
        if line == "END:VEVENT":
            if current and current.get("DTSTART"):
                start = _parse_when(current["DTSTART"], current.get("TZID"))
                if start is not None:
                    events.append(
                        (
                            start,
                            current.get("SUMMARY") or "(no title)",
                            current.get("LOCATION") or "",
                        )
                    )
            current = None
            continue
        if current is None or ":" not in line:
            continue
        left, value = line.split(":", 1)
        name = left.split(";", 1)[0]
        if name == "DTSTART":
            current["DTSTART"] = value
            for part in left.split(";")[1:]:
                if part.startswith("TZID="):
                    current["TZID"] = part[5:]
        elif name in ("SUMMARY", "LOCATION"):
            current[name] = value.replace("\\n", "\n").replace("\\,", ",")
    events.sort(key=lambda item: item[0])
    return events


async def _fetch_calendar(url: str) -> str:
    try:
        async with httpx2.AsyncClient(timeout=30.0) as client:
            response = await client.get(url)
    except httpx2.HTTPError:
        raise ToolError("Could not read the GameChanger calendar.")
    if response.status_code != 200:
        raise ToolError(f"The calendar link returned status {response.status_code}.")
    text = response.text
    if "BEGIN:VCALENDAR" not in text:
        raise ToolError(
            "That URL did not return a calendar. In the GameChanger app, use "
            "Copy Calendar Link from Schedule Sync."
        )
    return text


@mcp.tool(description="List upcoming events from the GameChanger calendar link.")
async def list_events(days: int = 60) -> str:
    """List upcoming games and practices from the saved calendar link.

    Args:
        days: How many days ahead to include. Maximum 365.
    """
    if days < 1 or days > 365:
        raise ToolError("days must be from 1 to 365.")
    calendar_text = await _fetch_calendar(_calendar_url())
    now = datetime.now().astimezone()
    start_of_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    cutoff = start_of_today + timedelta(days=days)
    lines = []
    for start, summary, location in _events(calendar_text):
        if start < start_of_today or start >= cutoff:
            continue
        when = start.strftime("%Y-%m-%d %H:%M")
        if location:
            lines.append(f"{when}  {summary}  @ {location}")
        else:
            lines.append(f"{when}  {summary}")
    return "\n".join(lines) if lines else "No upcoming events."


if __name__ == "__main__":
    mcp.run(transport="stdio")
