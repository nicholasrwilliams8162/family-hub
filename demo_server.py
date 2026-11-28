"""A practice MCP server with two fake tools.

The client starts this file. Do not print here. On a stdio server,
stdout is the message pipe. A print would mix text into that pipe.
"""

from mcp.server import MCPServer

mcp = MCPServer("demo")


@mcp.tool()
def ping() -> str:
    """Answer with pong. Proves the client can see a tool."""
    return "pong"


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two whole numbers."""
    return a + b


if __name__ == "__main__":
    mcp.run(transport="stdio")
