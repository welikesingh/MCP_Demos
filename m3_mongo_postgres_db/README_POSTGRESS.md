# PostgreSQL MCP Server

An MCP (Model Context Protocol) server that lets Claude Desktop query and update a PostgreSQL database, such as Neon, through plain-language requests.

---

## 1. Business requirements

### 1.1 Problem

- Business users (sales, support, operations) need answers from PostgreSQL data, but most of them don't know SQL.
- Small questions ("How many customers joined this month?") end up as tickets for developers or DBAs.
- Data is checked by hand in separate tools, which is slow and leads to mistakes.

### 1.2 Requirements

| # | Requirement |
|---|-------------|
| R1 | Users can ask questions about the data in plain English through Claude. |
| R2 | Users can see which tables exist and how they are structured (columns and types). |
| R3 | Users can read data with SQL `SELECT` queries. |
| R4 | Authorized users can insert, update, and delete rows. |
| R5 | Users can get the number of rows in a table quickly. |
| R6 | Credentials stay out of the code and live in a git-ignored `config.json` file. |
| R7 | Every response is JSON with a `success` flag and a clear error message on failure. |

### 1.3 Solution

```
Claude Desktop  ──(MCP over stdio)──►  postgres_mcp.py  ──►  postgres_db.py  ──(psycopg2 + SSL)──►  PostgreSQL / Neon
```

| File | Role |
|------|------|
| `postgres_mcp.py` | MCP server. Registers 6 tools and routes each call to a database function. |
| `postgres_db.py` | Opens a connection, runs the SQL, closes the connection, and returns JSON. |
| `config.json` | Holds the connection URL (`database.url`). It is read again on every tool call. |

### 1.4 Tools

| Tool | Purpose | Arguments | Requirement |
|------|---------|-----------|-------------|
| `list_tables` | List the user tables with their schemas | none | R2 |
| `describe_table` | Show a table's columns, types, nullability, and defaults | `table_name` | R2 |
| `execute_query` | Run a `SELECT` and return the rows | `query`, optional `params` | R3 |
| `execute_write` | Run an `INSERT`, `UPDATE`, or `DELETE` and commit it | `query`, optional `params` | R4 |
| `run_custom_sql` | Run any SQL. Text starting with `SELECT` or `WITH` is treated as a read; anything else is committed as a write. | `sql`, optional `params` | R3, R4 |
| `get_table_count` | Count the rows in a table | `table_name` | R5 |

Use `%s` placeholders in queries and pass the values in `params`. For example, query `SELECT * FROM users WHERE city = %s` with params `["Pune"]`.

---

## 2. Setup

### 2.1 Set up `config.json`

Create `config.json` in the same folder as `postgres_mcp.py`, or add the `database` section if the file already exists for MongoDB:

```json
{
  "database": {
    "url": "postgresql://<user>:<password>@<host>/<database>?sslmode=require"
  }
}
```

The server looks for `config.json` in the script's folder.

For a Neon database, copy the connection string from **Neon Console → Dashboard → Connection Details**.

### 2.2 Register the server with Claude Desktop

Add this entry to `claude_desktop_config.json` under `mcpServers`:

```json
{
  "mcpServers": {
    "postgres-neondb": {
      "command": "python",
      "args": [
        "C:\\tmp\\MCP_DEMO\\m3_mongo_db\\postgres_mcp.py"
      ],
      "env": {}
    }
  }
}
```

`python` must be on your `PATH`, with the required packages installed globally.

Quit Claude Desktop fully from the system tray, start it again, and check that **postgres-neondb** appears with 6 tools.

---

## 3. Testing

### 3.1 MCP Inspector test

```powershell
npx @modelcontextprotocol/inspector python postgres_mcp.py
```

Click **Connect**, then **List Tools**. You should see 6 tools. Run `list_tables` and check that the result has `"success": true`.

```
# STart MCP server
python postgres_mcp.py

```

### 3.2 Claude Desktop test

| # | Prompt | Expected tool |
|---|--------|---------------|
| 1 | "What tables are in my Postgres database?" | `list_tables` |
| 2 | "Describe the structure of the `users` table" | `describe_table` |
| 3 | "How many rows does `users` have?" | `get_table_count` |
| 4 | "Show the 5 newest users" | `execute_query` |
| 5 | "Create a table `demo_notes` and add two notes" | `run_custom_sql`, then `execute_write` |
| 6 | "Drop the table `demo_notes`" | Claude asks for confirmation, then calls `run_custom_sql` |

### 3.3 Configuration error test

Rename `config.json` for a moment and call any tool. The response should be a JSON error saying `"Database URL not configured"`, with `config_location` and `config_exists: false`. Restore the file afterwards; no restart is needed.
