# DropSlop MCP, stdio edition: a standard-library bridge to the hosted server at https://dropslop.ai/mcp.
#   docker build -t dropslop-mcp . && docker run -i --rm dropslop-mcp
FROM python:3.12-alpine
WORKDIR /app
COPY stdio/dropslop_mcp.py .
ENTRYPOINT ["python3", "-u", "dropslop_mcp.py"]
