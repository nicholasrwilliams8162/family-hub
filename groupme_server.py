"""GroupMe MCP server.

Tools: list_groups, get_recent_messages.
The token is GROUPME_TOKEN. Do not print it.
Do not print anything else either. On a stdio server, stdout is the message pipe.
"""

from datetime import datetime
from typing import Any

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from tokens import MissingTokenError, require_token

API_BASE = "https://api.groupme.com/v3"
mcp = MCPServer("groupme", log_level="WARNING")


def _token() -> str:
    try:
        return require_token("GROUPME_TOKEN")
    except MissingTokenError as exc:
        raise ToolError(str(exc)) from exc


def _bounded(value: int, name: str, upper: int) -> int:
    if value < 1 or value > upper:
        raise ToolError(f"{name} must be from 1 to {upper}.")
    return value


async def _get(path: str, params: dict[str, Any]) -> Any:
    """GET one GroupMe path. The token goes in a header, never in the URL."""
    try:
        async with httpx2.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{API_BASE}{path}",
                headers={"X-Access-Token": _token()},
                params=params,
            )
    except httpx2.HTTPError:
        raise ToolError("Could not reach GroupMe.")

    if response.status_code == 304:
        return None
    if response.status_code == 401:
        raise ToolError("GroupMe rejected the token.")
    if response.status_code == 404:
        raise ToolError("GroupMe could not find that group.")
    if response.status_code != 200:
        raise ToolError(f"GroupMe returned status {response.status_code}.")

    try:
        payload = response.json()
    except ValueError:
        raise ToolError("GroupMe returned a response that was not JSON.")
    if not isinstance(payload, dict) or "response" not in payload:
        raise ToolError("GroupMe returned an unexpected response.")
    return payload["response"]


@mcp.tool(description="List groups on this GroupMe account.")
async def list_groups(page: int = 1, per_page: int = 20) -> str:
    """List groups on this GroupMe account.

    Args:
        page: Which page to fetch. Starts at 1.
        per_page: How many groups to return. Maximum 100.
    """
    page = _bounded(page, "page", 100)
    per_page = _bounded(per_page, "per_page", 100)
    # omit=memberships asks GroupMe to leave out the member list.
    response = await _get(
        "/groups",
        {"page": page, "per_page": per_page, "omit": "memberships"},
    )
    if not isinstance(response, list) or not response:
        return "No groups."

    lines = []
    for group in response:
        if not isinstance(group, dict):
            continue
        name = group.get("name") or "(unnamed group)"
        group_id = group.get("id") or "?"
        lines.append(f"{group_id}  {name}")
    return "\n".join(lines) if lines else "No groups."


@mcp.tool(description="Get the newest messages in one group.")
async def get_recent_messages(group_id: str, limit: int = 20) -> str:
    """Get the newest messages in one group.

    Args:
        group_id: The group id from list_groups.
        limit: How many messages to return. Maximum 100.
    """
    group_id = group_id.strip()
    if not group_id.isdigit():
        raise ToolError("group_id must be the number from list_groups.")
    limit = _bounded(limit, "limit", 100)
    response = await _get(f"/groups/{group_id}/messages", {"limit": limit})
    messages = response.get("messages") if isinstance(response, dict) else None
    if not isinstance(messages, list) or not messages:
        return "No messages."

    lines = []
    for message in messages:
        if not isinstance(message, dict):
            continue
        when = _when(message.get("created_at"))
        name = message.get("name") or "Someone"
        text = message.get("text") or "[no text]"
        lines.append(f"{when}  {name}: {text}")
    return "\n".join(lines) if lines else "No messages."


def _when(created_at: Any) -> str:
    if isinstance(created_at, (int, float)):
        return datetime.fromtimestamp(created_at).strftime("%Y-%m-%d %H:%M")
    return "unknown time"


if __name__ == "__main__":
    mcp.run(transport="stdio")
