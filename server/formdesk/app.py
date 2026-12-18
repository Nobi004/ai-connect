"""FastAPI app: /healthz, mounts MCP at /api/mcp, serves web/dist."""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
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


def create_app() -> FastAPI:
    # The public MCP path is the streamable_http_path; mount the transport
    # under the app root so requests to MCP_PATH reach it directly. The
    # /healthz route is registered first and takes precedence over the mount.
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
        return {"status": "ok"}

    app.mount("/", mcp_app)

    # Serve the built web page in production (only if it exists).
    dist = Path(__file__).resolve().parent.parent / "web" / "dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=str(dist), html=True), name="web")

    return app
