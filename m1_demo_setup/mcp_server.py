# MCP server: exposes functions as tools, for AI applications (Claude, ChatGPT, ...).
from fastmcp import FastMCP

mcp = FastMCP(name="Calculator MCP")


@mcp.tool()                               # 1. decorator turns a function into a tool
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


if __name__ == "__main__":
    # 2. serve it over HTTP: http://127.0.0.1:8001/mcp
    #mcp.run(transport="http", host="127.0.0.1", port=8001)
    mcp.run(transport="http", host="127.0.0.1", port=8001)