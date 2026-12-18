"""Tests for formdesk.app (FastAPI: /healthz, MCP mount)."""

from fastapi.testclient import TestClient
from starlette.routing import Mount

import formdesk.app as appmod


def test_healthz(env):
    client = TestClient(appmod.create_app())
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_mcp_mounted(env):
    # The MCP transport is mounted under the app root so the public path is
    # config.MCP_PATH (/api/mcp). The /healthz route is registered first.
    app = appmod.create_app()
    # The MCP transport is mounted under the app root (public path MCP_PATH).
    assert any(isinstance(r, Mount) for r in app.routes)
