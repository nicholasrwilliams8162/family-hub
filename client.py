"""Connect to one MCP server, list its tools, or call one tool.

Usage:
    uv run client.py demo_server.py
    uv run client.py demo_server.py add a=2 b=3
    uv run --env-file .env client.py groupme_server.py list_groups
    uv run --env-file .env client.py gamechanger_server.py list_events
    uv run --env-file .env client.py sportsengine_server.py list_organizations
    uv run --env-file .env client.py band_server.py list_bands
"""

import asyncio
import os
import sys
from typing import Any

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent


def server_params(server_script_path: str) -> StdioServerParameters:
    """Describe the program the client will start."""
    if not server_script_path.endswith(".py"):
        raise ValueError("Server script must be a .py file")

    # The server process gets a small environment, not this whole shell.
    # Hand over a secret only when it is set. Never print these values.
    env: dict[str, str] = {}
    for name in (
        "GROUPME_TOKEN",
        "GAMECHANGER_CALENDAR_URL",
        "SPORTSENGINE_ACCESS_TOKEN",
        "BAND_ACCESS_TOKEN",
    ):
        value = os.environ.get(name, "").strip()
        if value:
            env[name] = value

    # sys.executable is this project's Python. It has the MCP package.
    return StdioServerParameters(
        command=sys.executable,
        args=[server_script_path],
        env=env or None,
    )


class UsageError(Exception):
    """The command line arguments do not match the tool."""


def raw_arguments(pairs: list[str]) -> dict[str, str]:
    """Turn name=value arguments into a dictionary of strings."""
    arguments: dict[str, str] = {}
    for pair in pairs:
        if "=" not in pair:
            raise UsageError(f"Expected name=value, got {pair}")
        name, value = pair.split("=", 1)
        if not name:
            raise UsageError(f"Expected name=value, got {pair}")
        arguments[name] = value
    return arguments


def coerce(value: str, schema: dict[str, Any]) -> Any:
    """Turn a text argument into the type the tool asked for."""
    kind = schema.get("type")
    if kind == "integer":
        try:
            return int(value)
        except ValueError:
            raise UsageError(f"Expected a whole number, got {value}")
    if kind == "number":
        try:
            return float(value)
        except ValueError:
            raise UsageError(f"Expected a number, got {value}")
    if kind == "boolean":
        lowered = value.lower()
        if lowered in ("true", "1", "yes"):
            return True
        if lowered in ("false", "0", "no"):
            return False
        raise UsageError(f"Expected true or false, got {value}")
    return value


async def show_tools(client: Client) -> None:
    tool_list = await client.list_tools()
    print("Connected. Tools:")
    for tool in tool_list.tools:
        print(f"- {tool.name}: {tool.description}")


async def call_named_tool(client: Client, tool_name: str, pairs: list[str]) -> bool:
    """Call one tool. Return False when the call fails."""
    tool_list = await client.list_tools()
    tool = next((item for item in tool_list.tools if item.name == tool_name), None)
    if tool is None:
        names = ", ".join(item.name for item in tool_list.tools) or "(none)"
        print(f"Unknown tool {tool_name}. Tools: {names}", file=sys.stderr)
        return False

    properties = {}
    if isinstance(tool.input_schema, dict):
        properties = tool.input_schema.get("properties", {})
    try:
        arguments = {
            name: coerce(value, properties.get(name, {}))
            for name, value in raw_arguments(pairs).items()
        }
    except UsageError as exc:
        print(exc, file=sys.stderr)
        return False

    result = await client.call_tool(tool_name, arguments)
    text = "\n".join(
        block.text for block in result.content if isinstance(block, TextContent)
    )
    if result.is_error:
        print(text or "Tool call failed.", file=sys.stderr)
        return False
    print(text)
    return True


async def main() -> None:
    if len(sys.argv) < 2:
        print(
            "Usage: uv run client.py <server.py> [tool_name] [name=value ...]",
            file=sys.stderr,
        )
        raise SystemExit(1)

    ok = True
    async with Client(stdio_client(server_params(sys.argv[1]))) as client:
        if len(sys.argv) == 2:
            await show_tools(client)
        else:
            ok = await call_named_tool(client, sys.argv[2], sys.argv[3:])
    # Exit after the connection closes. Exiting inside it dumps a traceback.
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
