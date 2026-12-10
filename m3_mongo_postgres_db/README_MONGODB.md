# MongoDB MCP Server

An MCP (Model Context Protocol) server that lets Claude Desktop, or any other MCP client, read and change data in a MongoDB or MongoDB Atlas database through plain-language requests.

---

## 1. Business problem

Teams keep operational data in MongoDB, but getting at it usually takes:

- **Technical skills.** Users need MongoDB query syntax, the shell, or a GUI such as Compass.
- **Context switching.** Analysts and support staff move between an AI assistant, a database tool, and spreadsheets to answer simple questions like "How many orders are pending?"
- **Waiting on developers.** Small lookups, fixes, and reports go through a developer or DBA.
- **Custom code for each integration.** Connecting an AI assistant to a database normally means writing one-off glue code.

---

## 2. Solution

This project exposes MongoDB through the **Model Context Protocol**, the open standard AI assistants use to call external tools. Once it's registered with Claude Desktop, a user can type:

> "List the collections in the `sales` database and show me the 5 most recent orders over $500."

Claude picks the right tool (`list_collections`, then `find_documents` with a filter, sort, and limit), runs it through this server, and answers in plain language.

### 2.1 Architecture

```
┌────────────────┐   stdio (MCP)   ┌──────────────────┐   pymongo   ┌──────────────────┐
│ Claude Desktop │ ◄─────────────► │  mongodb_mcp.py  │ ──────────► │ MongoDB / Atlas  │
│  (MCP client)  │                 │  (MCP server)    │             │                  │
└────────────────┘                 └────────┬─────────┘             └──────────────────┘
                                            │ imports
                                   ┌────────▼─────────┐
                                   │  mongodb_db.py   │  CRUD functions
                                   └──────────────────┘
```

| File | Role |
|------|------|
| `mongodb_mcp.py` | MCP server. Registers 11 tools, loads `config.json`, routes each tool call to the matching database function, and returns the result as JSON text. |
| `mongodb_db.py` | Plain functions that use `pymongo`. Each call opens a connection, pings the server, runs the operation, closes the connection, and returns `{"success": true, ...}` or `{"success": false, "error": "..."}`. |

### 2.2 Tools

| Tool | Purpose | Required arguments | Optional arguments |
|------|---------|--------------------|--------------------|
| `list_databases` | List every database | none | none |
| `list_collections` | List the collections in a database | `database_name` | none |
| `find_documents` | Query documents | `database_name`, `collection_name` | `query`, `limit` (default 100), `skip` (default 0), `sort` |
| `insert_document` | Insert one document | `database_name`, `collection_name`, `document` | none |
| `insert_many_documents` | Insert several documents | `database_name`, `collection_name`, `documents` | none |
| `update_document` | Update one document | `database_name`, `collection_name`, `filter_query`, `update_data` | `upsert` |
| `update_many_documents` | Update every matching document | `database_name`, `collection_name`, `filter_query`, `update_data` | `upsert` |
| `delete_document` | Delete one document | `database_name`, `collection_name`, `filter_query` | none |
| `delete_many_documents` | Delete every matching document | `database_name`, `collection_name`, `filter_query` | none |
| `count_documents` | Count the matching documents | `database_name`, `collection_name` | `query` |
| `aggregate` | Run an aggregation pipeline | `database_name`, `collection_name`, `pipeline` | none |

Queries, documents, sorts, and pipelines are passed as **JSON strings**, for example `'{"status": "pending"}'`.

How the inputs are handled:

- If `update_data` has no `$` operator, it is wrapped in `$set` for you.
- In update and delete filters, an `_id` given as a string is converted to an `ObjectId`.
- `config.json` is read again on every tool call, so a changed URI takes effect without restarting the server.

---

## 3. Steps to execute

### Step 1: Check the folder layout

All files sit in one folder, and the connection strings come from `config.json`.

```
m3_mongo_db/
├── config.json         <- connection strings (git-ignored)
├── .gitignore
├── mongodb_db.py
├── mongodb_mcp.py
├── postgres_db.py
├── postgres_mcp.py
├── test_mongo_db.py
├── README_MONGODB.md
└── README_POSTGRESS.md
```

### Step 2: Create `config.json`

Put it in the same folder as the scripts:

```json
{
  "mongodb": {
    "uri": "mongodb+srv://<user>:<password>@<cluster>.mongodb.net/?appName=<AppName>"
  },
  "database": {
    "url": "postgresql://<user>:<password>@<host>/<database>?sslmode=require"
  }
}
```

The MongoDB server uses `mongodb.uri` and the PostgreSQL server uses `database.url`. For a local MongoDB server, use `"uri": "mongodb://localhost:27017"`.

The servers look for `config.json` in these places, in order:

1. The script's own folder
2. The folder one level above
3. The current working directory
4. `~/mcplatestv1/config.json`

### Step 3: Register the server with Claude Desktop

Add this entry to `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "mongodb-mcp": {
      "command": "python",
      "args": [
        "C:\\tmp\\MCP_DEMO\\m3_mongo_db\\mongodb_mcp.py"
      ],
      "env": {}
    }
  }
}
```

### Step 4: Restart Claude Desktop

Quit Claude Desktop from the system tray, not just the window, and start it again. Check that **mongodb-mcp** and its 11 tools appear under the tools/plug icon.

### Step 5: Use it

Example prompts:

- "List all my MongoDB databases."
- "Show the collections in `sample_mflix`."
- "Find 5 movies from 1999 in `sample_mflix.movies`, sorted by title."
- "Insert a customer named Asha, age 29, into `demo.customers`."
- "Count the orders where status is pending in `shop.orders`."
- "Group `shop.orders` by status and give me the total amount for each."

---

## 4. Testing

Test from the bottom up: the MCP protocol first, then the configuration, then Claude Desktop.

### 4.1 MCP protocol test with MCP Inspector

MCP Inspector is a browser UI for calling the server's tools directly, without Claude:

```powershell
npx @modelcontextprotocol/inspector python C:\tmp\MCP_DEMO\m3_mongo_db\mongodb_mcp.py
```

In the Inspector:

1. Click **Connect**, then **List Tools**. All 11 tools should be listed.
2. Run `list_databases` with no arguments. Expect `"success": true`.
3. Run `insert_document` with `database_name=mcp_test_db`, `collection_name=people`, and `document={"name":"Test"}`.
4. Run `find_documents` on the same collection and check that the document comes back.
5. Clean up with `delete_many_documents` and `filter_query={}`.

### 4.2 Configuration error test

Rename `config.json` for a moment and call any tool. The response should be a JSON error saying `"MongoDB URI not configured"`, with `config_location` and `config_exists: false`. Restore the file afterwards; no restart is needed.

### 4.3 End-to-end test in Claude Desktop

| # | Prompt | Expected result |
|---|--------|-----------------|
| 1 | "List my MongoDB databases" | Claude calls `list_databases` and lists your databases |
| 2 | "Create 3 sample products in `mcp_test_db.products`" | `insert_many_documents`, which returns 3 IDs |
| 3 | "Show products under 100, cheapest first" | `find_documents` with a filter and sort |
| 4 | "Raise the price of all products by 10" | `update_many_documents` with `$inc` |
| 5 | "What is the average price?" | `aggregate` with `$group` / `$avg` |
| 6 | "Delete everything in `mcp_test_db.products`" | Claude asks for confirmation, then calls `delete_many_documents` |
