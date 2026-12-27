"""Tests for formdesk.extraction (fake OCR; no tesseract binary needed)."""

import time
import anyio
import pytest

from formdesk import extraction
from formdesk.catalog import FormNotFoundError


class FakeCtx:
    def __init__(self):
        self.progress = []

    async def report_progress(self, progress, total, message):
        self.progress.append((progress, total, message))


def fake_ocr(path):
    """Slow-ish OCR that returns extractable text (runs in a thread)."""
    time.sleep(0.2)
    return "Policy Number: CL-100\nDate: 01/01/2026\nAmount: $100.00\n"


@pytest.mark.anyio
async def test_reports_progress_and_returns_fields(env):
    ctx = FakeCtx()
    result = await extraction.extract_fields("form-a", ctx=ctx, ocr_fn=fake_ocr)

    # Progress reported once per page, strictly increasing.
    values = [p for p, _t, _m in ctx.progress]
    assert len(values) == 2  # form-a has 2 pages
    assert all(values[i] < values[i + 1] for i in range(len(values) - 1))
    assert ctx.progress[-1][1] == 3  # total = pages + 1

    assert result["form_id"] == "form-a"
    assert result["pages"] == 2
    assert result["fields"]["policy_number"] == {"value": "CL-100", "confidence": 0.90}
    assert result["fields"]["amount"]["value"] == "100.00"


@pytest.mark.anyio
async def test_cached_on_second_call(env):
    ctx = FakeCtx()
    await extraction.extract_fields("form-a", ctx=ctx, ocr_fn=fake_ocr)
    first = len(ctx.progress)
    await extraction.extract_fields("form-a", ctx=ctx, ocr_fn=fake_ocr)
    # Cached: no new progress, no second OCR run.
    assert len(ctx.progress) == first


@pytest.mark.anyio
async def test_cancelled_stops_and_keeps_no_half_result(env):
    ctx = FakeCtx()

    async def cancel_soon():
        await anyio.sleep(0.05)
        tg.cancel_scope.cancel()

    async with anyio.create_task_group() as tg:
        tg.start_soon(cancel_soon)
        with pytest.raises(anyio.get_cancelled_exc_class()):
            await extraction.extract_fields("form-a", ctx=ctx, ocr_fn=fake_ocr)

    # Nothing cached after cancellation.
    assert "form-a" not in extraction._cache


@pytest.mark.anyio
async def test_bad_form_id_raises(env):
    ctx = FakeCtx()
    with pytest.raises(FormNotFoundError):
        await extraction.extract_fields("nope", ctx=ctx, ocr_fn=fake_ocr)


@pytest.mark.anyio
async def test_cached_call_strips_text(env):
    ctx = FakeCtx()
    first = await extraction.extract_fields("form-a", ctx=ctx, ocr_fn=fake_ocr)
    second = await extraction.extract_fields("form-a", ctx=ctx, ocr_fn=fake_ocr)
    # Same shape both times: no raw OCR text leaked.
    assert "text" not in first
    assert "text" not in second
    assert first["fields"] == second["fields"]
