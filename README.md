# Gaia-X Compliance Validator MCP

A small Model Context Protocol server that parses JSON-LD self-descriptions and checks them against the bundled SHACL shapes. The bundled criteria and shapes are starter examples; review them against the official versions you intend to use before relying on the results.

## Run locally

Requires Python 3.13 or newer.

```powershell
uv sync
uv run mcp-gaia-x
```

The server listens on `http://127.0.0.1:8000` using streamable HTTP. `validate_self_description` returns SHACL findings; it does not determine legal compliance or verify external evidence.

## Use the MCP tools, resources, and prompt

Connect an MCP client to the server (`http://127.0.0.1:8000/mcp` locally), then use the client's **Tools**, **Resources**, and **Prompts** features. Tool arguments are JSON objects. Resource URIs can be read directly by the client; URIs with `{...}` contain a value to substitute.

### Tools

| Tool | What it does | Example arguments |
| --- | --- | --- |
| `validate_self_description` | Check an in-memory JSON-LD document against the active SHACL shapes and return findings. | `{"document": {"@context": {}, "@id": "https://example.com"}}` |
| `explain_validation_results` | Summarize findings from a prior validation result. | `{"result": {"conforms": false, "findings": []}}` |
| `analyze_service` | Compare supplied assessments with the cloud criteria and return a report with an `analysis_id`. Evidence is recorded, not independently verified. | `{"service_data": {"name": "Example service", "criteria": {"criterion-id": {"status": "not_assessed", "evidence": "evidence reference"}}}}` |
| `evaluate_criterion` | Return the supplied assessment for one cloud criterion ID. | `{"criterion_id": "criterion-id", "service_data": {"criteria": {"criterion-id": "compliant"}}}` |
| `get_compliance_report` | Retrieve an analysis report created earlier in this server process. | `{"analysis_id": "id-returned-by-analyze_service"}` |
| `validate_gaiax_vc` | Check a Gaia-X Verifiable Credential supplied as a JSON string. | `{"vc_json": "{\"type\":[\"VerifiableCredential\"]}"}` |
| `fetch_gaiax_vc` | Fetch a credential from an operator-allowlisted HTTPS host and check its structure. | `{"url": "https://credentials.example.org/credential.json"}` |
| `vp_create` | Bundle credentials into an unsigned Verifiable Presentation. Pass `credentials` inline or use `path` for a JSON file in the configured VP files directory. Set `output_path` to write the result there. | `{"holder": "did:web:example.com", "credentials": [{"type": ["VerifiableCredential"]}]}` |
| `vp_validate` | Check a presentation's structure, supplied as `vp` or loaded from `vp_path` in the configured VP files directory. | `{"vp": {"@context": ["https://www.w3.org/2018/credentials/v1"], "type": ["VerifiablePresentation"], "verifiableCredential": []}}` |
| `vp_inspect` | Return a summary of a presentation supplied as `vp` or loaded from `vp_path` in the configured VP files directory. | `{"vp": {"@context": ["https://www.w3.org/2018/credentials/v1"], "type": ["VerifiablePresentation"], "verifiableCredential": []}}` |

Replace the example criterion ID and evidence with values appropriate to your data. For validation calls, provide a complete document that meets the tool's input schema; the short examples above show the argument shape rather than guaranteed-valid credentials. SHACL results and the analysis report organize supplied data; they are not legal or certification decisions.

**VC and VP validation note:** These tools check credential and presentation structure but skip JWS signature verification. DID resolvability checks can contact an external DID resolver. Direct Pydantic model validation checks the compact JWS token's signature when given a public key in its validation context. That check does not prove that the token payload covers the credential's claims or that the key corresponds to `verificationMethod`; do not treat it as full VC proof verification.

### Network and file access controls

JSON-LD validation accepts inline `@context` objects only. Remote context URLs and `@import` are rejected so parsing cannot fetch arbitrary context documents.

VP file tools are confined to `./vp_files` under the server's working directory by default. Set `MCP_VP_FILES_DIR` to choose another operator-controlled directory. Pass relative paths such as `credentials.json`; paths outside that directory are rejected.

VC fetching is disabled until the operator configures exact allowed hostnames. For example, in PowerShell:

```powershell
$env:MCP_VC_FETCH_ALLOWED_HOSTS = "credentials.example.org,registry.example.org"
```

Only HTTPS on port 443 is accepted, and redirect destinations are checked against the same allowlist. Do not allowlist hosts you do not trust.

### Resources

Read resources by URI in your MCP client:

| URI | Contents |
| --- | --- |
| `gaiax://criteria/cloud-services` | All cloud-service criteria. |
| `gaiax://criteria/cloud-services/{criterion_id}` | One cloud-service criterion. |
| `gaiax://criteria/data-exchange-services` | All data-exchange criteria. |
| `gaiax://criteria/data-exchange-services/{criterion_id}` | One data-exchange criterion. |
| `gaiax://criteria/digital-services` | All digital-service criteria. |
| `gaiax://criteria/digital-services/{criterion_id}` | One digital-service criterion. |
| `gaiax://criteria/participants` | All participant criteria. |
| `gaiax://criteria/participants/{criterion_id}` | One participant criterion. |
| `gaiax://criteria/assessment-method` | Available assessment methods. |
| `gaiax://criteria/assessment-method/{assessment}` | One assessment method by section title. |
| `gaiax://compliance/criteria` | Versioned compliance criteria document as JSON. |
| `gaiax://shapes/active` | Active SHACL shapes in Turtle format. |
| `gaiax://metadata` | Server name and active criteria/shapes versions. |

For example, replace `{criterion_id}` in `gaiax://criteria/cloud-services/{criterion_id}` with the ID from the cloud criteria list.

### Prompt

Select the `lambda_handler` prompt in the MCP client's **Prompts** list to review a validation report. Supply the report as prompt input. The prompt asks for an explanation based only on the report, keeps SHACL findings separate from legal or certification conclusions, and suggests evidence to check next.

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

Connected the Gaia-X MCP server in Mistral Work:

![Mistral Work showing the connected mcp-gaia-x connector](<Screenshot 2026-09-25 141813.png>)

Connected the Gaia-X MCP server in Claude:

![Claude Work showing the connected mcp-gaia-x connector](image.png)

Connected the Gaia-X MCP server in Mistral Work:

![Mistral Work showing the connected mcp-gaia-x connector](image-1.png)
