# Gaia-X Compliance Validator MCP

A small Model Context Protocol server that parses JSON-LD self-descriptions and checks them against the bundled SHACL shapes. The bundled criteria and shapes are starter examples; review them against the official versions you intend to use before relying on the results.

## Run locally

Requires Python 3.13 or newer.

```powershell
uv sync
uv run mcp-gaia-x
```

The server listens on `http://127.0.0.1:8000` using streamable HTTP. `validate_self_description` returns SHACL findings; it does not determine legal compliance or verify external evidence.

## Connect from an MCP client through a tunnel

Start the MCP server in one terminal:

```powershell
uv run mcp-gaia-x
```

In a second terminal, start a Cloudflare Quick Tunnel:

```powershell
cloudflared tunnel --url http://localhost:8000
```

`cloudflared` prints a temporary public URL such as `https://example-name.trycloudflare.com`. In your MCP client's connector settings, choose **Streamable HTTP** and enter that URL with `/mcp` appended:

```text
https://example-name.trycloudflare.com/mcp
```

Keep both processes running while the client is connected. The tunnel URL changes when you start a new Quick Tunnel. Quick Tunnels are intended for development and testing; anyone who has the URL can reach the server, so do not use this setup for sensitive data. Quick Tunnels also do not support Server-Sent Events, so clients that require SSE may not connect. For a stable deployment, use a named Cloudflare Tunnel and configure appropriate access controls. See [Cloudflare Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) for details and current limitations.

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
