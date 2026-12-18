"""Tests for formdesk.ratelimit."""

import asyncio

from formdesk.ratelimit import RateLimitMiddleware


async def _hit(mw, ip="1.2.3.4"):
    scope = {"type": "http", "client": (ip, 1234)}
    received = []

    async def receive():
        return {}

    async def send(msg):
        received.append(msg)

    await mw(scope, receive, send)
    return received


def test_allows_under_limit():
    async def noop(*a):
        return None

    mw = RateLimitMiddleware(noop, limit_per_min=2)
    received = asyncio.run(_hit(mw))
    # Under the limit: the no-op wrapped app runs and sends nothing.
    assert received == []


def test_blocks_over_limit():
    async def noop(*a):
        return None

    mw = RateLimitMiddleware(noop, limit_per_min=1)
    asyncio.run(_hit(mw))  # first hit is allowed
    received = asyncio.run(_hit(mw))  # second hit is blocked
    starts = [m for m in received if m.get("type") == "http.response.start"]
    assert starts and starts[0]["status"] == 429
