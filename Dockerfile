# evolution-concept-mcp — MCP server for the book
# "Concept of Development: A Non-Trivial View on Evolution" (RU+EN, CC BY 4.0)
# Multi-stage build: slim runtime, no build tools in final image.
FROM python:3.12-slim AS runtime

WORKDIR /app

# Install dependencies first (better layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and book data
COPY server.py .
COPY data/ data/

# Non-root user for security
RUN useradd --create-home --uid 1000 mcpuser \
    && chown -R mcpuser:mcpuser /app
USER mcpuser

# MCP servers communicate over stdio
EXPOSE 8000

ENTRYPOINT ["python", "server.py"]