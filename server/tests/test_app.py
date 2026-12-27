"""Tests for formdesk.app (FastAPI: /healthz, MCP mount)."""

from fastapi.testclient import TestClient
from starlette.routing import Mount

import formdesk.app as appmod


def test_healthz(env, monkeypatch):
    monkeypatch.delenv("RENDER_GIT_COMMIT", raising=False)
    client = TestClient(appmod.create_app())
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "commit": "dev"}


def test_healthz_with_commit(env, monkeypatch):
    monkeypatch.setenv("RENDER_GIT_COMMIT", "abcdef1234567890")
    client = TestClient(appmod.create_app())
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "commit": "abcdef1"}


def test_tensorpass_site_with_key(env, monkeypatch):
    monkeypatch.setenv("VITE_TENSORPASS_SITE_KEY", "tpk_test")
    resp = TestClient(appmod.create_app()).get("/.well-known/tensorpass-site.txt")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/plain")
    assert resp.text == "tensorpass-key=tpk_test"


def test_tensorpass_site_without_key(env, monkeypatch):
    monkeypatch.delenv("VITE_TENSORPASS_SITE_KEY", raising=False)
    resp = TestClient(appmod.create_app()).get("/.well-known/tensorpass-site.txt")
    assert resp.status_code == 404


def test_mcp_mounted(env):
    # The MCP transport is mounted under the app root so the public path is
    # config.MCP_PATH (/api/mcp). The /healthz route is registered first.
    app = appmod.create_app()
    # The MCP transport is mounted under the app root (public path MCP_PATH).
    assert any(isinstance(r, Mount) for r in app.routes)


def test_web_index_served(env, tmp_path, monkeypatch):
    # When web/dist exists, GET / serves its index.html.
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<html>web index</html>")
    (dist / "assets").mkdir()
    (dist / "assets" / "app.js").write_text("console.log(1)")
    monkeypatch.setattr(appmod, "_web_dist", lambda: dist)
    client = TestClient(appmod.create_app())
    resp = client.get("/")
    assert resp.status_code == 200
    assert "web index" in resp.text
