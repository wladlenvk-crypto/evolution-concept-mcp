# MCP-сервер: «Концепция развития Владлена В.К.»

[![MCP server](https://glama.ai/mcp/servers/wladlenvk-crypto/evolution-concept-mcp/badges/score.svg)](https://glama.ai/mcp/servers/wladlenvk-crypto/evolution-concept-mcp)

> **Ключ:** `EVOLUTION_CONCEPT_VK_2026`
> **Назначение:** MCP-сервер (Model Context Protocol), предоставляющий ИИ-ассистентам доступ к полному тексту книги «Концепция развития. Нетривиальный взгляд на эволюцию» (RU + EN) через инструменты поиска и чтения.

---

## Что это

MCP (Model Context Protocol) — открытый стандарт подключения ИИ-ассистентов (Claude Desktop, Cursor, VS Code, другие) к внешним источникам данных. Этот сервер даёт ассистенту:

- **`search_book(query, lang)`** — полнотекстовый поиск по книге (RU/EN), возвращает фрагменты с релевантностью.
- **`get_article(article_id, lang)`** — получение полного текста статьи (1–4) на выбранном языке.
- **`get_summary(lang)`** — краткое изложение концепции (RU/EN).
- **`get_links()`** — ссылки свободного доступа.

## Быстрый старт

### Требования
- Python 3.10+
- `pip install mcp fastmcp` (или `uv`)

### Запуск (stdio — для Claude Desktop / Cursor)

```bash
cd mcp_server
pip install -r requirements.txt
python server.py
```

### Подключение к Claude Desktop

Добавьте в `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "evolution-concept": {
      "command": "python",
      "args": ["/путь/к/mcp_server/server.py"],
      "cwd": "/путь/к/mcp_server"
    }
  }
}
```

### Подключение к Cursor

Settings → MCP → Add new MCP server → Type: `stdio` → Command:
```
python /путь/к/mcp_server/server.py
```

### Подключение к VS Code (Copilot)

`.vscode/mcp.json`:
```json
{
  "servers": {
    "evolution-concept": {
      "type": "stdio",
      "command": "python",
      "args": ["/путь/к/mcp_server/server.py"]
    }
  }
}
```

## Структура

```
mcp_server/
├── server.py              # MCP-сервер (fastmcp)
├── requirements.txt       # зависимости
├── data/
│   ├── book_ru.txt        # полный текст книги (RU)
│   ├── book_en.txt        # полный английский перевод (EN)
│   └── metadata.json      # метаданные книги
└── README.md              # этот файл
```

## Тестирование

```bash
python -c "
import server
print(server.search_book('критерий истины', 'ru')[:500])
"
```

## Лицензия

Контент книги — **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/). Автор: **Владлен В.К.**
Код сервера — MIT.
