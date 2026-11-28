"""Connect to one MCP server and print the tools it offers.

Usage:
    uv run client.py demo_server.py
"""

import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client


def server_params(server_script_path: str) -> StdioServerParameters:
    """Describe the program the client will start."""
    if not server_script_path.endswith(".py"):
        raise ValueError("Server script must be a .py file")

    # This project's Python. It has the MCP package. The system Python does not.
    return StdioServerParameters(command=sys.executable, args=[server_script_path])


async def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: uv run client.py <path_to_server_script>", file=sys.stderr)
        raise SystemExit(1)

    async with Client(stdio_client(server_params(sys.argv[1]))) as client:
        tool_list = await client.list_tools()
        print("Connected. Tools:")
        for tool in tool_list.tools:
            print(f"- {tool.name}: {tool.description}")


if __name__ == "__main__":
    asyncio.run(main())
