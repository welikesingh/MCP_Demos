# MCP client: asks the server what tools exist, then calls them by name.
# An AI application (like Claude) does exactly this behind the scenes.
import asyncio
from fastmcp import Client

MCP_URL = "http://127.0.0.1:8001/mcp"


async def main():
    async with Client(MCP_URL) as client:
        # 1. Discovery: the server tells the client which tools exist,
        #    with descriptions and input schema an AI model can read
        for tool in await client.list_tools():
            print(f"tool: {tool.name:<9} description: {tool.description}  inputs: {list(tool.input_schema['properties'])}")

        # 2. Call a tool
        result = await client.call_tool("multiply", {"a": 6, "b": 7})
        print("call_tool multiply ->", result.data)

        result = await client.call_tool("add", {"a": 6, "b": 7})
        print("call_tool add      ->", result.data)


if __name__ == "__main__":
    asyncio.run(main())
