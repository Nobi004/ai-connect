"""Tests for formdesk.server (MCP tool wiring via the in-process Client)."""

import json

import anyio
import pytest
from mcp import Client

from formdesk.server import server


def _unwrap(result):
    """Turn an MCP CallToolResult into the returned Python value."""
    if getattr(result, "structured_content", None) is not None:
        return result.structured_content
    return json.loads(result.content[0].text)


@pytest.mark.anyio
async def test_list_tools_annotations(env):
    async with Client(server) as client:
        tools = (await client.list_tools()).tools
    names = {t.name for t in tools}
    assert names == {"list_forms", "extract_fields", "search_forms", "get_claim_record", "save_claim_record"}
    by_name = {t.name: t for t in tools}
    # Read-only tools: no approval card.
    for n in ("list_forms", "extract_fields", "search_forms", "get_claim_record"):
        assert by_name[n].annotations.read_only_hint is True
    # save_claim_record writes: needs approval.
    assert by_name["save_claim_record"].annotations.read_only_hint is False
    # Bounded input schemas.
    assert "form_id" in by_name["extract_fields"].input_schema["properties"]
    assert set(by_name["save_claim_record"].input_schema["properties"]) == {"form_id", "fields"}


@pytest.mark.anyio
async def test_list_forms(env):
    async with Client(server) as client:
        result = _unwrap(await client.call_tool("list_forms", {}))
    ids = {f["id"] for f in result["forms"]}
    assert ids == {"form-a", "form-b"}


@pytest.mark.anyio
async def test_extract_fields_reports_progress(env, monkeypatch):
    def fake_ocr(path):
        return "Policy Number: CL-100\nDate: 01/01/2026\nAmount: $100.00\n"

    import formdesk.extraction as extraction

    monkeypatch.setattr(extraction, "ocr_page", fake_ocr)

    seen = []

    async def cb(progress, total, message):
        seen.append((progress, total, message))

    async with Client(server) as client:
        result = _unwrap(
            await client.call_tool("extract_fields", {"form_id": "form-a"}, progress_callback=cb)
        )
    # Progress reported while running, strictly increasing.
    values = [p for p, _t, _m in seen]
    assert len(values) == 2
    assert all(values[i] < values[i + 1] for i in range(len(values) - 1))
    assert result["fields"]["policy_number"]["value"] == "CL-100"
    assert result["fields"]["amount"]["value"] == "100.00"


@pytest.mark.anyio
async def test_extract_fields_bad_form_id(env):
    async with Client(server) as client:
        result = await client.call_tool("extract_fields", {"form_id": "nope"})
    assert result.is_error is True


@pytest.mark.anyio
async def test_save_claim_record_run_once(env):
    async with Client(server) as client:
        r1 = _unwrap(await client.call_tool("save_claim_record", {"form_id": "form-a", "fields": {"amount": "100.00"}}))
        r2 = _unwrap(await client.call_tool("save_claim_record", {"form_id": "form-a", "fields": {"amount": "999.00"}}))
    assert r1["already_saved"] is False
    assert r2["already_saved"] is True
    assert r2["fields"] == {"amount": "100.00"}  # original preserved


@pytest.mark.anyio
async def test_search_forms(env):
    # Nothing extracted yet -> empty, no crash.
    async with Client(server) as client:
        result = _unwrap(await client.call_tool("search_forms", {"query": "Amount"}))
    assert result["results"] == []


@pytest.mark.anyio
async def test_search_forms_query_too_long(env):
    async with Client(server) as client:
        result = await client.call_tool("search_forms", {"query": "x" * 300})
    assert result.is_error is True


@pytest.mark.anyio
async def test_get_claim_record_bad_form_id(env):
    async with Client(server) as client:
        result = await client.call_tool("get_claim_record", {"form_id": "nope"})
    assert result.is_error is True


@pytest.mark.anyio
async def test_get_claim_record_missing(env):
    async with Client(server) as client:
        result = _unwrap(await client.call_tool("get_claim_record", {"form_id": "form-a"}))
    assert result == {"form_id": "form-a", "exists": False}
