"""SportsEngine MCP server.

Uses the official GraphQL API at api.sportsengine.com. Read only.
The token is SPORTSENGINE_ACCESS_TOKEN. Do not print it.
Do not print anything else either. On a stdio server, stdout is the message pipe.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from tokens import MissingTokenError, require_token

API_URL = "https://api.sportsengine.com/graphql"
mcp = MCPServer("sportsengine", log_level="WARNING")


def _token() -> str:
    try:
        return require_token("SPORTSENGINE_ACCESS_TOKEN")
    except MissingTokenError as exc:
        raise ToolError(str(exc)) from exc


def _org_id(organization_id: str) -> str:
    organization_id = organization_id.strip()
    if not organization_id.isdigit():
        raise ToolError("organization_id must be the number from list_organizations.")
    return organization_id


def _team_id(team_id: str) -> str:
    team_id = team_id.strip()
    if not team_id or any(char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-" for char in team_id):
        raise ToolError("team_id must be the id from list_teams.")
    return team_id


async def _graphql(query: str) -> dict[str, Any]:
    """POST one read-only query. The token goes in a header, never in the URL."""
    try:
        async with httpx2.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                API_URL,
                headers={
                    "Authorization": f"Bearer {_token()}",
                    "Content-Type": "application/json",
                },
                json={"query": query},
            )
    except httpx2.HTTPError:
        raise ToolError("Could not reach SportsEngine.")

    if response.status_code == 401:
        raise ToolError("SportsEngine rejected the token.")
    if response.status_code != 200:
        raise ToolError(f"SportsEngine returned status {response.status_code}.")

    try:
        payload = response.json()
    except ValueError:
        raise ToolError("SportsEngine returned a response that was not JSON.")
    if not isinstance(payload, dict):
        raise ToolError("SportsEngine returned an unexpected response.")

    errors = payload.get("errors")
    if isinstance(errors, list) and errors:
        message = ""
        first = errors[0]
        if isinstance(first, dict):
            message = str(first.get("message") or "")
        raise ToolError(message or "SportsEngine rejected the query.")

    data = payload.get("data")
    if not isinstance(data, dict):
        raise ToolError("SportsEngine returned an unexpected response.")
    return data


def _when(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    text = value.replace("Z", "+00:00")
    try:
        stamp = datetime.fromisoformat(text)
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone()


def _place(location: Any) -> str:
    if not isinstance(location, dict):
        return ""
    return str(location.get("address") or location.get("name") or "").strip()


def _event_lines(events: list[Any], days: int) -> str:
    now = datetime.now().astimezone()
    start_of_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    cutoff = start_of_today + timedelta(days=days)
    lines = []
    for event in events:
        if not isinstance(event, dict):
            continue
        start = _when(event.get("start"))
        if start is None or start < start_of_today or start >= cutoff:
            continue
        name = event.get("name") or "(no title)"
        kind = event.get("type") or "event"
        place = _place(event.get("location"))
        line = f"{start.strftime('%Y-%m-%d %H:%M')}  {kind}  {name}"
        if place:
            line += f"  @ {place}"
        lines.append(line)
    lines.sort()
    return "\n".join(lines) if lines else "No upcoming events."


@mcp.tool(description="List SportsEngine organizations this token can see.")
async def list_organizations() -> str:
    """List organizations this token can see."""
    data = await _graphql(
        """
        query {
          organizations(page: 1, perPage: 50) {
            results { id name }
          }
        }
        """
    )
    results = (data.get("organizations") or {}).get("results")
    if not isinstance(results, list) or not results:
        return "No organizations."
    lines = []
    for org in results:
        if isinstance(org, dict):
            lines.append(f"{org.get('id')}  {org.get('name') or '(unnamed)'}")
    return "\n".join(lines) if lines else "No organizations."


@mcp.tool(description="List teams in one SportsEngine organization.")
async def list_teams(organization_id: str) -> str:
    """List teams in one organization.

    Args:
        organization_id: The organization id from list_organizations.
    """
    org_id = _org_id(organization_id)
    data = await _graphql(
        f"""
        query {{
          teams(organizationId: {org_id}, page: 1, perPage: 50) {{
            results {{ id name sport status }}
          }}
        }}
        """
    )
    results = (data.get("teams") or {}).get("results")
    if not isinstance(results, list) or not results:
        return "No teams."
    lines = []
    for team in results:
        if not isinstance(team, dict):
            continue
        sport = team.get("sport") or ""
        suffix = f"  {sport}" if sport else ""
        lines.append(f"{team.get('id')}  {team.get('name') or '(unnamed)'}{suffix}")
    return "\n".join(lines) if lines else "No teams."


@mcp.tool(description="List upcoming events for one SportsEngine organization.")
async def list_events(organization_id: str, days: int = 60) -> str:
    """List upcoming events for one organization.

    Args:
        organization_id: The organization id from list_organizations.
        days: How many days ahead to include. Maximum 365.
    """
    if days < 1 or days > 365:
        raise ToolError("days must be from 1 to 365.")
    org_id = _org_id(organization_id)
    data = await _graphql(
        f"""
        query {{
          events(organizationId: {org_id}, page: 1, perPage: 50) {{
            results {{
              name
              type
              status
              start
              location {{ name address }}
            }}
          }}
        }}
        """
    )
    results = (data.get("events") or {}).get("results")
    if not isinstance(results, list):
        return "No upcoming events."
    return _event_lines(results, days)


@mcp.tool(description="List upcoming events for one SportsEngine team.")
async def list_team_events(team_id: str, days: int = 60) -> str:
    """List upcoming events for one team.

    Args:
        team_id: The team id from list_teams.
        days: How many days ahead to include. Maximum 365.
    """
    if days < 1 or days > 365:
        raise ToolError("days must be from 1 to 365.")
    safe_id = _team_id(team_id)
    data = await _graphql(
        f"""
        query {{
          team(id: "{safe_id}") {{
            name
            events {{
              results {{
                name
                type
                status
                start
                location {{ name address }}
              }}
            }}
          }}
        }}
        """
    )
    team = data.get("team")
    results = (team or {}).get("events", {}).get("results") if isinstance(team, dict) else None
    if not isinstance(results, list):
        return "No upcoming events."
    return _event_lines(results, days)


if __name__ == "__main__":
    mcp.run(transport="stdio")
