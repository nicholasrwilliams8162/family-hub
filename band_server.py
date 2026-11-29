"""BAND MCP server.

Tools: list_bands, get_recent_posts. Read only.
The token is BAND_ACCESS_TOKEN. BAND requires it on the request.
Do not print the token, the request address, or anything else.
On a stdio server, stdout is the message pipe.
"""

import html
import re
from datetime import datetime
from typing import Any

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from tokens import MissingTokenError, require_token

API_BASE = "https://openapi.band.us"
mcp = MCPServer("band", log_level="WARNING")

_REFER = re.compile(r"<band:refer\b[^>]*>(.*?)</band:refer>", re.IGNORECASE)
_HASHTAG = re.compile(r"<band:hashtag\b[^>]*>(.*?)</band:hashtag>", re.IGNORECASE)
_TAG = re.compile(r"<[^>]+>")


def _token() -> str:
    try:
        return require_token("BAND_ACCESS_TOKEN")
    except MissingTokenError as exc:
        raise ToolError(str(exc)) from exc


def _band_key(band_key: str) -> str:
    band_key = band_key.strip()
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
    if not band_key or any(char not in allowed for char in band_key):
        raise ToolError("band_key must be the id from list_bands.")
    return band_key


def _plain(value: Any) -> str:
    """Turn BAND markup into readable text."""
    if not isinstance(value, str) or not value.strip():
        return ""
    text = html.unescape(value)
    text = _REFER.sub(r"\1", text)
    text = _HASHTAG.sub(r"\1", text)
    text = _TAG.sub("", text)
    return " ".join(text.split())


def _when(created_at: Any) -> str:
    if not isinstance(created_at, (int, float)):
        return "unknown time"
    seconds = created_at / 1000 if created_at > 10_000_000_000 else created_at
    return datetime.fromtimestamp(seconds).strftime("%Y-%m-%d %H:%M")


async def _get(path: str, params: dict[str, Any]) -> dict[str, Any]:
    """GET one BAND path. Do not include the address in an error. It holds the token."""
    query = {"access_token": _token(), **params}
    try:
        async with httpx2.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{API_BASE}{path}", params=query)
    except httpx2.HTTPError:
        raise ToolError("Could not reach BAND.")

    if response.status_code in (401, 403):
        raise ToolError("BAND rejected the token.")
    if response.status_code != 200:
        raise ToolError(f"BAND returned status {response.status_code}.")

    try:
        payload = response.json()
    except ValueError:
        raise ToolError("BAND returned a response that was not JSON.")
    if not isinstance(payload, dict):
        raise ToolError("BAND returned an unexpected response.")
    if payload.get("result_code") != 1:
        raise ToolError("BAND rejected the request.")
    data = payload.get("result_data")
    if not isinstance(data, dict):
        raise ToolError("BAND returned an unexpected response.")
    return data


@mcp.tool(description="List BAND groups this account has joined.")
async def list_bands() -> str:
    """List BAND groups this account has joined."""
    data = await _get("/v2.1/bands", {})
    bands = data.get("bands")
    if not isinstance(bands, list) or not bands:
        return "No bands."
    lines = []
    for band in bands:
        if isinstance(band, dict):
            lines.append(f"{band.get('band_key') or '?'}  {band.get('name') or '(unnamed)'}")
    return "\n".join(lines) if lines else "No bands."


@mcp.tool(description="Get recent posts from one BAND group.")
async def get_recent_posts(band_key: str, limit: int = 20) -> str:
    """Get the newest posts in one BAND group.

    Args:
        band_key: The band id from list_bands.
        limit: How many posts to return. Maximum 20.
    """
    if limit < 1 or limit > 20:
        raise ToolError("limit must be from 1 to 20.")
    data = await _get(
        "/v2/band/posts",
        {"band_key": _band_key(band_key), "locale": "en_US"},
    )
    items = data.get("items")
    if not isinstance(items, list) or not items:
        return "No posts."

    lines = []
    for post in items[:limit]:
        if not isinstance(post, dict):
            continue
        author = post.get("author")
        name = author.get("name") if isinstance(author, dict) else None
        name = name or "Someone"
        text = _plain(post.get("content"))
        if not text:
            photos = post.get("photos")
            text = "[photo]" if isinstance(photos, list) and photos else "[no text]"
        lines.append(f"{_when(post.get('created_at'))}  {name}: {text}")
    return "\n".join(lines) if lines else "No posts."


if __name__ == "__main__":
    mcp.run(transport="stdio")
