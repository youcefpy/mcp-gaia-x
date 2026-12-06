import json
from pathlib import Path

import pytest
from pydantic import BaseModel

from mcp_gaia_x.tools import vp as vp_tools


class _FakePresentation:
    def __init__(self, data):
        self.data = data
        self.holder = data.get("holder")
        self.verifiable_credential = data.get("verifiableCredential", [])
        self.proof = data.get("proof")

    def model_dump(self, **_kwargs):
        return self.data

    def credential_types(self):
        counts = {}
        for credential in self.verifiable_credential:
            for credential_type in credential.get("type", []):
                counts[credential_type] = counts.get(credential_type, 0) + 1
        return counts

    def issuers(self):
        return {credential["issuer"] for credential in self.verifiable_credential}


def _patch_valid_presentation(monkeypatch):
    class Model:
        received = None

        @classmethod
        def model_validate(cls, data, **_kwargs):
            cls.received = data
            return _FakePresentation(data)

    monkeypatch.setattr(vp_tools, "GaiaXVerifiablePresentation", Model)
    return Model


def test_vp_create_returns_presentation_and_summary(monkeypatch):
    model = _patch_valid_presentation(monkeypatch)
    credential = {"type": ["VerifiableCredential", "Participant"], "issuer": "did:web:issuer.example"}

    result = vp_tools.vp_create("did:web:holder.example", credentials=[credential], id="vp-1")

    assert result["ok"] is True
    assert result["vp"]["id"] == "vp-1"
    assert result["vp"]["verifiableCredential"] == [credential]
    assert result["summary"] == {
        "holder": "did:web:holder.example",
        "credential_count": 1,
        "credential_types": {"VerifiableCredential": 1, "Participant": 1},
        "issuers": ["did:web:issuer.example"],
        "has_vp_proof": False,
    }
    assert model.received["type"] == ["VerifiablePresentation"]


def test_vp_create_reads_and_writes_files_inside_configured_directory(monkeypatch):
    _patch_valid_presentation(monkeypatch)
    credentials = [{"type": ["VerifiableCredential"], "issuer": "did:web:issuer.example"}]
    credentials_path = "credentials.json"
    output_path = "presentation.json"
    root = Path.cwd() / "tests" / "fixtures"
    monkeypatch.setenv("MCP_VP_FILES_DIR", str(root))
    written = {}

    def read_text(path, **_kwargs):
        assert path == root / credentials_path
        return json.dumps(credentials)

    def write_text(path, content, **_kwargs):
        assert path == root / output_path
        written["content"] = content

    monkeypatch.setattr(vp_tools.Path, "read_text", read_text)
    monkeypatch.setattr(vp_tools.Path, "write_text", write_text)
    monkeypatch.setattr(vp_tools.Path, "mkdir", lambda *_args, **_kwargs: None)

    result = vp_tools.vp_create(
        "did:web:holder.example",
        path=credentials_path,
        output_path=output_path,
    )

    assert result["ok"] is True
    assert result["written_to"] == output_path
    assert json.loads(written["content"])["verifiableCredential"] == credentials


def test_vp_validate_reports_valid_presentation_from_file(monkeypatch):
    _patch_valid_presentation(monkeypatch)
    root = Path.cwd() / "tests" / "fixtures"
    monkeypatch.setenv("MCP_VP_FILES_DIR", str(root))
    vp_data = {
        "@context": ["https://www.w3.org/2018/credentials/v1"],
        "type": ["VerifiablePresentation"],
        "holder": "did:web:holder.example",
        "verifiableCredential": [
            {"type": ["VerifiableCredential", "Participant"], "issuer": "did:web:issuer.example"}
        ],
    }
    vp_path = "vp.json"
    monkeypatch.setattr(
        vp_tools.Path,
        "read_text",
        lambda path, **_kwargs: json.dumps(vp_data) if path == root / vp_path else pytest.fail("unexpected path"),
    )

    result = vp_tools.vp_validate(vp_path=vp_path)

    assert result["valid"] is True
    assert result["summary"]["credential_count"] == 1


def test_vp_validate_returns_validation_errors_for_invalid_input():
    result = vp_tools.vp_validate(vp={})

    assert result["valid"] is False
    assert result["errors"]


def test_vp_inspect_returns_summary(monkeypatch):
    _patch_valid_presentation(monkeypatch)
    vp_data = {
        "holder": "did:web:holder.example",
        "verifiableCredential": [
            {"type": ["VerifiableCredential"], "issuer": "did:web:issuer.example"}
        ],
    }

    result = vp_tools.vp_inspect(vp=vp_data)

    assert result == {
        "holder": "did:web:holder.example",
        "credential_count": 1,
        "credential_types": {"VerifiableCredential": 1},
        "issuers": ["did:web:issuer.example"],
        "has_vp_proof": False,
    }


def test_vp_create_returns_model_validation_errors(monkeypatch):
    class Model:
        @classmethod
        def model_validate(cls, _data, **_kwargs):
            class RequiredFieldModel(BaseModel):
                required: str

            RequiredFieldModel.model_validate({})

    monkeypatch.setattr(vp_tools, "GaiaXVerifiablePresentation", Model)

    result = vp_tools.vp_create("did:web:holder.example", credentials=[])

    assert result["ok"] is False
    assert result["errors"]


def test_vp_loader_requires_exactly_one_input():
    with pytest.raises(ValueError, match="provide vp or vp_path"):
        vp_tools._load(None, None, "vp")

    with pytest.raises(ValueError, match="provide only one of vp or vp_path"):
        vp_tools._load({}, "vp.json", "vp")


def test_vp_file_paths_cannot_escape_configured_directory(monkeypatch):
    root = Path.cwd() / "tests" / "fixtures"
    monkeypatch.setenv("MCP_VP_FILES_DIR", str(root))

    with pytest.raises(ValueError, match="inside the configured directory"):
        vp_tools._resolve_vp_file("../outside.json")

    with pytest.raises(ValueError, match="inside the configured directory"):
        vp_tools._resolve_vp_file(str(root.parent / "outside.json"))
