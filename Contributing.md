# Contributing

Thanks for helping improve the Gaia-X Compliance Validator MCP server. Contributions can include bug fixes, documentation, tests, and updates to the bundled criteria or SHACL shapes.

## Set up the project

Use Python 3.13 or newer and install dependencies with `uv`:

```powershell
uv sync
```

Start the server locally with:

```powershell
uv run mcp-gaia-x
```

See the [README](README.md) for MCP client setup and tool usage.

## Make a change

- Keep changes focused and explain user-visible behavior in the pull request.
- Add or update tests when changing behavior. Tests live in `tests/` and run with `uv run pytest`.
- Keep tool descriptions, documentation, and examples aligned with the actual tool inputs and results.
- For criteria or SHACL shape updates, identify the source and version. Review [compliance methodology](docs/compliance-methodology.md) and [architecture](docs/architecture.md) before changing validation behavior.
- Do not include private keys, credentials, personal data, or other secrets in code, test fixtures, or example documents.

## Run checks

Run the test suite before opening a pull request:

```powershell
uv run pytest
```

Run mypy from the project environment so it can find the application's dependencies:

```powershell
uv run mypy src/mcp_gaia_x
```

`uvx mypy` runs mypy in an isolated tool environment and cannot see this project's installed libraries, so it reports them as missing imports.

If a change depends on external services, describe any required network access and keep tests deterministic by mocking those services where practical.

## Open a pull request

Include a short summary of the change, why it is needed, and the checks you ran. Mention any known limitations or follow-up work. For changes to validation criteria or shapes, include links or references to the source material and explain how the update was applied.
