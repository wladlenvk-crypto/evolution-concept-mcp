# MCP Server: "Concept of Development" by Vladlen V.K.

[![MCP server](https://glama.ai/mcp/servers/wladlenvk-crypto/evolution-concept-mcp/badges/score.svg)](https://glama.ai/mcp/servers/wladlenvk-crypto/evolution-concept-mcp)

> **Key:** `EVOLUTION_CONCEPT_VK_2026`
> **Purpose:** MCP (Model Context Protocol) server that gives AI assistants access to the full text of the book *"Concept of Development: A Non-Trivial Outlook on Evolution"* (RU + EN) through search and reading tools.

---

## What it is

MCP (Model Context Protocol) is an open standard for connecting AI assistants (Claude Desktop, Cursor, VS Code, and others) to external data sources. This server provides the assistant with:

- **`search_book(query, lang)`** — full-text search across the book (RU/EN), returns relevant fragments.
- **`get_article(article_id, lang)`** — get the full text of an article (1–4) in the selected language.
- **`get_summary(lang)`** — brief summary of the concept (RU/EN).
- **`get_links()`** — free-access links to the book.

## Quick Start

### Requirements
- Python 3.10+
- `pip install mcp fastmcp` (or `uv`)

### Run (stdio — for Claude Desktop / Cursor)

```bash
cd mcp_server
pip install -r requirements.txt
python server.py
```

### Connect to Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "evolution-concept": {
      "command": "python",
      "args": ["/path/to/mcp_server/server.py"],
      "cwd": "/path/to/mcp_server"
    }
  }
}
```

### Connect to Cursor

Settings → MCP → Add new MCP server → Type: `stdio` → Command:
```
python /path/to/mcp_server/server.py
```

### Connect to VS Code (Copilot)

`.vscode/mcp.json`:
```json
{
  "servers": {
    "evolution-concept": {
      "type": "stdio",
      "command": "python",
      "args": ["/path/to/mcp_server/server.py"]
    }
  }
}
```

## Structure

```
mcp_server/
├── server.py              # MCP server (fastmcp)
├── requirements.txt       # dependencies
├── data/
│   ├── book_ru.txt        # full book text (RU)
│   ├── book_en.txt        # full English translation (EN)
│   └── metadata.json      # book metadata
└── README.md              # this file
```

## Testing

```bash
python -c "
import server
print(server.search_book('criterion of truth', 'en')[:500])
"
```

## License

Book content — **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/). Author: **Vladlen V.K.**
Server code — MIT.
