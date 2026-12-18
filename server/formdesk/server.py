"""MCP server: the 5 tool definitions, thin wiring to modules.

Logic lives in its own module (catalog, extraction, rules, search, store);
this file only registers tools and delegates.
"""

from mcp.server.mcpserver import Context, MCPServer
from mcp.types import ToolAnnotations

from . import catalog, extraction, search, store
from .config import MCP_PATH

READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
WRITE = ToolAnnotations(readOnlyHint=False, openWorldHint=False)

# A search query is capped so a huge argument cannot scan every page.
MAX_QUERY_LENGTH = 200

server = MCPServer(name="formdesk", version="0.1.0")


@server.tool(
    name="list_forms",
    title="List forms",
    description="Lists sample forms with id, type, and page count.",
    annotations=READ_ONLY,
)
async def list_forms():
    return {"forms": catalog.forms()}


@server.tool(
    name="extract_fields",
    title="Extract fields",
    description=(
        "OCR plus rules on one form: named fields with a confidence each. "
        "Results are cached by form id. A long-running tool that reports "
        "progress so the client does not cancel it at 60 seconds."
    ),
    annotations=READ_ONLY,
)
async def extract_fields(form_id: str, ctx: Context):
    return await extraction.extract_fields(form_id, ctx=ctx)


@server.tool(
    name="search_forms",
    title="Search forms",
    description="Keyword search over extracted text, top 5 snippets.",
    annotations=READ_ONLY,
)
async def search_forms(query: str):
    if len(query) > MAX_QUERY_LENGTH:
        raise ValueError(f"query too long: {len(query)} characters (max {MAX_QUERY_LENGTH})")
    return {"results": search.search_forms(extraction.cached_texts(), query)}


@server.tool(
    name="get_claim_record",
    title="Get claim record",
    description="Saved record for a form, or says none exists. Check before a retry.",
    annotations=READ_ONLY,
)
async def get_claim_record(form_id: str):
    catalog.validate_form_id(form_id)
    return store.get_claim_record(form_id)


@server.tool(
    name="save_claim_record",
    title="Save claim record",
    description=(
        "One record per form; a repeat returns the saved one with "
        "already_saved: true. Requires approval before it runs."
    ),
    annotations=WRITE,
)
async def save_claim_record(form_id: str, fields: dict):
    catalog.validate_form_id(form_id)
    record, _ = store.save_claim_record(form_id, fields)
    return record
