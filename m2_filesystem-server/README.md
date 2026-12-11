## Filesystem MCP Server

A simple local MCP server that allows you to list directories and read files from your system.

## Setup

1.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage
### Running Locally (Stdio)
You can run the server directly (it listens on Stdio):
```bash
python server.py
```

### Inspecting
If you have the MCP Inspector installed:
```bash
npx @modelcontextprotocol/inspector python server.py
```

### Adding to Claude Desktop
Add the following to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "python3",
      "args": [
        "/Users/singh/Desktop/MCP/filesystem-server/server.py"
      ]
    }
  }
}
```
Example: 
```
"filesystem": {
      "command": "C:\\tmp\\MCP\\MCP-main\\venv\\Scripts\\python.exe",
      "args": [
        "C:\\tmp\\MCP\\MCP-main\\filesystem-server\\server.py"
      ]
    }

```

## How to Run:
```
cd C:\tmp\MCP_DEMO\m2_filesystem-server

>>In one Terminal Run Server:
python server.py

>>In Another Terminal
python test_server.py # connects and lists the tools
python test_server.py "C:\PC\Resumes\IBM"   # a folder: lists what's in it
python test_server.py "C:\PC\Resumes\IBM\Balwant Singh Resume ERP 2026 - TECH.pdf"  # a file: prints its contents
```

*Note: Make sure to use the absolute path to `server.py`.*

## Testing with the test client
Run from this folder:
```powershell
python test_server.py                                   # handshake + list tools
python test_server.py "C:\PC\Resumes\IBM"            # folder -> list_directory
python test_server.py "C:\PC\Resumes\IBM\links.txt"  # file   -> read_file
```

## Test Prompts for Claude
After adding the server to Claude Desktop and restarting it, try these prompts in chat.

**Basic tool checks**
- `What tools do you have from the filesystem server?`
- `List the files in C:\PC\Resumes\IBM`
- `Read C:\PC\Resumes\IBM\links.txt and show me its contents`

**Combining tools**
- `List C:\tmp\MCP_DEMO\m2_filesystem-server, then read server.py and explain what each tool does`
- `Find all the .md files in C:\tmp\MCP_DEMO\m2_filesystem-server and summarize each one`
- `Read requirements.txt in C:\tmp\MCP_DEMO\m2_filesystem-server and tell me which packages it needs`
- `Look at the folders inside C:\tmp\MCP_DEMO and describe what each demo module seems to contain`

**Practical tasks**
- `Read links.txt in C:\PC\Resumes\IBM and group the links by website`
- `Compare server.py and test_server.py in C:\tmp\MCP_DEMO\m2_filesystem-server and explain how they talk to each other`

**Error handling (expected to fail gracefully)**
- `List the folder C:\does\not\exist` → *Path does not exist*
- `Read the file C:\PC\Resumes\IBM\Balwant Singh Resume ERP 2026 - TECH.pdf` → *Path must be absolute*
- `Read C:\PC\Resumes\IBM` → *is not a file*
- `Read "C:\PC\Resumes\IBM\Balwant Singh Resume ERP 2026 - TECH.pdf"` → *Error reading file* (only text files are supported)

> Tip: Claude Desktop asks for permission the first time it calls each tool. Click **Allow** to continue.
