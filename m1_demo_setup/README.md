## Why was MCP (Model Context Protocol) introduced?
MCP was introduced to solve a fundamental problem in Generative AI: How can AI applications communicate with different external tools, databases and services in a standardized way without developing custom integrations for every system?

## What was the problem before MCP?
Suppose you are developing three AI applications using:
- OpenAI GPT
- Anthropic Claude
- Google Gemini

Each application needs to communicate with GitHub, PostgreSQL, Slack and the local filesystem.

![N x M integration problem before MCP](./nm_problem.png)

MCP introduces a common communication protocol between AI applications and external systems.

![Integration after MCP](./after_mcp.png)

Instead of every application implementing every integration independently, applications implement an MCP client interface, and external capabilities are exposed through MCP servers.

## MCP explained by comparing it with FastAPI

**One-line analogy:** FastAPI exposes your functions to *programs written by developers*. MCP exposes your functions to *AI applications*.

This folder builds the same small calculator (`add`, `multiply`) twice, so the files line up one-to-one:

| | FastAPI (for developers' code) | MCP (for AI applications) |
|---|---|---|
| Server file | [fastapi_server.py](fastapi_server.py) | [mcp_server.py](mcp_server.py) |
| Client file | [fastapi_client.py](fastapi_client.py) | [mcp_client.py](mcp_client.py) |
| Create the server | `app = FastAPI()` | `mcp = FastMCP()` |
| Expose a function | `@app.get("/multiply")` → an **endpoint** | `@mcp.tool()` → a **tool** |
| Run it | `uvicorn.run(app, port=8000)` | `mcp.run(transport="http", port=8001)` |
| Address | `http://127.0.0.1:8000/multiply` | `http://127.0.0.1:8001/mcp` (one address for all tools) |
| How the client learns what exists | A human reads `/docs`, then hard-codes URLs | The client asks the server: `list_tools()` |
| Call a function | `requests.get(".../multiply", params=...)` | `client.call_tool("multiply", {...})` |
| Who uses the description | A developer reading the docs page | The AI model, to decide *when* to call the tool |

The server code is almost identical. The real difference is on the client side:

- **FastAPI client:** a developer must know every URL and parameter in advance and write code for each one.
- **MCP client:** connects, asks "what tools do you have?", gets back names, descriptions and input schemas, and calls them by name. Any MCP-capable AI app (Claude, ChatGPT, Cursor, ...) can use any MCP server this way, with no custom integration. That is the N x M problem from the pictures above being solved.

## Setup and run

Requires Python 3.12. Run all commands from the `m1_demo_setup` folder.

### 1. Create and activate a virtual environment

Windows (PowerShell):
```powershell
python -m venv venv
venv\Scripts\Activate
```

macOS / Linux / Git Bash:
```bash
python -m venv venv
source venv/bin/activate        # Git Bash on Windows: source venv/Scripts/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Try the FastAPI side

Terminal 1:
```bash
python fastapi_server.py
```
Terminal 2:
```bash
python fastapi_client.py
```
Expected output:
```
GET /multiply -> 42.0
GET /add      -> 13.0
```
You can also open http://127.0.0.1:8000/docs to see the docs page a developer would read.

### 4. Try the MCP side

Terminal 1:
```bash
python mcp_server.py
```
Terminal 2:
```bash
python mcp_client.py
```
Expected output:
```
tool: add       description: Add two numbers.  inputs: ['a', 'b']
tool: multiply  description: Multiply two numbers.  inputs: ['a', 'b']
call_tool multiply -> 42.0
call_tool add      -> 13.0
```
Notice that the client *discovered* the tools before calling them. The FastAPI client could not do that.

### 5. Optional: let a real AI app use the MCP server

So far `mcp_client.py` played the role of the MCP client. Here Claude Code becomes the MCP client instead, and uses your tools on its own.

Register the server in Claude Code:
```bash
claude mcp add --transport http calculator http://127.0.0.1:8001/mcp

or alternatively add below entry in claude_desktop_config.json


"calculator-services": {
      "command": "C:\\tmp\\MCP_DEMO\\m1_demo_setup\\venv\\Scripts\\fastmcp.exe",
      "args": [
        "run",
        "C:\\tmp\\MCP_DEMO\\m1_demo_setup\\mcp_server.py",
        "--transport",
        "stdio"
      ]
    }

```

What each part means:

| Part | Meaning |
|---|---|
| `claude mcp add` | Adds an MCP server to Claude Code's settings |
| `--transport http` | Connect to the server over HTTP (the default is `stdio`, where Claude Code would start the server itself) |
| `calculator` | A name you choose for the server in Claude Code |
| `http://127.0.0.1:8001/mcp` | The address of `mcp_server.py` (`port=8001` in that file; `/mcp` is fastmcp's default path) |

What happens afterwards:
1. Start `python mcp_server.py` and keep it running. The command above only saves the address; it does not start the server.
2. Open Claude Code in this folder. It connects to the server and calls `list_tools()`, just like `mcp_client.py`, so it learns about `add` and `multiply` and their descriptions.
3. Ask *"what is 6 times 7?"*. Claude decides from the description "Multiply two numbers." that the `multiply` tool fits, calls it with `{"a": 6, "b": 7}`, and uses the `42.0` in its answer. The first time, it may ask your permission to use the tool.

Useful related commands:
- `claude mcp list` shows the registered servers and whether they are connected.
- `claude mcp remove calculator` unregisters the server.
- By default the server is registered for this project folder only, just for you (`--scope local`). Use `--scope user` to make it available in all your projects, or `--scope project` to save it in a `.mcp.json` file you can share with others.

This step completes the analogy: with FastAPI, a developer has to write client code for each endpoint. With MCP, an AI app you did not write can discover and use your tools without any custom integration.

## if port is busy
netstat -ano | findstr :8001
taskkill /PID 27484 /F

### 6. Stop
Press `Ctrl+C` in each server terminal, then run `deactivate` to leave the virtual environment.
