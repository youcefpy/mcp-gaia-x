# Gaia-X Compliance Validator MCP

A small Model Context Protocol server that parses JSON-LD self-descriptions and checks them against the bundled SHACL shapes. The bundled criteria and shapes are starter examples; review them against the official versions you intend to use before relying on the results.

## Run locally

Requires Python 3.13 or newer.

```powershell
uv sync
uv run mcp-gaia-x
```

The server listens on `http://127.0.0.1:8000` using streamable HTTP. `validate_self_description` returns SHACL findings; it does not determine legal compliance or verify external evidence.

## Project layout

- `src/mcp_gaia_x/`: MCP server, tools, resources, models, and service code
- `data/gaiax/`: versioned compliance criteria and SHACL shapes
- `examples/`: sample JSON-LD input documents
- `docs/`: architecture and validation-method notes

## Container

```powershell
docker build -t mcp-gaia-x .
docker run --rm -p 8000:8000 mcp-gaia-x
```
