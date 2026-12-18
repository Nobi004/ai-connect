"""Per-IP rate limit middleware (ASGI)."""

import time
from collections import defaultdict

from starlette.responses import JSONResponse


class RateLimitMiddleware:
    def __init__(self, app, limit_per_min: int = 60):
        self.app = app
        self.limit = limit_per_min
        self._hits = defaultdict(list)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        client = scope.get("client")
        ip = client[0] if client else "unknown"
        now = time.time()
        window = self._hits[ip]
        self._hits[ip] = [t for t in window if now - t < 60]
        if len(self._hits[ip]) >= self.limit:
            response = JSONResponse(
                {"error": "Too many requests. Try again later."}, status_code=429
            )
            await response(scope, receive, send)
            return
        self._hits[ip].append(now)
        await self.app(scope, receive, send)
