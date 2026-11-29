# Architecture

The MCP server in `src/mcp_gaia_x/server.py` registers three resources, two tools, and an audit prompt. The validation tool parses a JSON-LD object into an RDF graph, checks that graph against the versioned Turtle shapes, and converts SHACL result nodes into a compact report.

Resource paths and data versions are centralized in `core/config.py`. Replace the bundled starter files under `data/gaiax/` when adopting authoritative criteria and shapes.
