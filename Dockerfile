FROM python:3.13-slim

WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
COPY data ./data
RUN pip install --no-cache-dir .

EXPOSE 8000
CMD ["mcp-gaia-x"]
