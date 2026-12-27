"""FastAPI app: /healthz, mounts MCP at /api/mcp, serves the built web page."""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from . import config
from .config import MCP_PATH, RATE_LIMIT_PER_MIN
from .ratelimit import RateLimitMiddleware
from .server import server
from mcp.server.transport_security import TransportSecuritySettings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # The parent app's lifespan must run the MCP session manager.
    async with server.session_manager.run():
        yield


def _web_dist() -> Path | None:
    """Locate the built web page (web/dist), or None if it does not exist.

    Source checkout: two or three levels above this file
    (server/formdesk/app.py -> <repo>/web/dist).
    Docker layout: one level above (formdesk/app.py at the root).
    """
    here = Path(__file__).resolve()
    for parent in (here.parent.parent, here.parent.parent.parent):
        candidate = parent / "web" / "dist"
        if candidate.is_dir():
            return candidate
    return None


def create_app() -> FastAPI:
    # The public MCP path is the streamable_http_path; mount the transport
    # under the app root so requests to MCP_PATH reach it directly. The
    # /healthz and web routes are registered first and take precedence.
    mcp_app = server.streamable_http_app(
        streamable_http_path=config.MCP_PATH,
        stateless_http=True,
        json_response=False,
        transport_security=TransportSecuritySettings(
            allowed_hosts=list(config.ALLOWED_HOSTS),
            enable_dns_rebinding_protection=bool(config.ALLOWED_HOSTS),
        ),
    )
    mcp_app = RateLimitMiddleware(mcp_app, limit_per_min=RATE_LIMIT_PER_MIN)

    app = FastAPI(lifespan=lifespan)

    @app.get("/healthz")
    async def healthz():
        # Render sets RENDER_GIT_COMMIT at deploy time; "dev" locally.
        commit = os.environ.get("RENDER_GIT_COMMIT", "dev")[:7]
        return {"status": "ok", "commit": commit}

    # TensorPass Explore reads this to check that the site key belongs to this domain.
    @app.get("/.well-known/tensorpass-site.txt")
    async def tensorpass_site():
        key = os.environ.get("VITE_TENSORPASS_SITE_KEY", "")
        if not key:
            return PlainTextResponse("Not found", status_code=404)
        return PlainTextResponse(f"tensorpass-key={key}")

    # Serve the built web page (only if it exists). The index route and
    # the /assets mount come before the catch-all MCP mount so they win.
    dist = _web_dist()
    if dist is not None:
        index = dist / "index.html"

        @app.get("/", include_in_schema=False)
        async def web_index():
            return FileResponse(index)

        assets = dist / "assets"
        if assets.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets)))

    app.mount("/", mcp_app)

    return app
