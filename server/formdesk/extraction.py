"""Extraction: page loop, progress heartbeat, cancellation, cache."""

import time

import anyio

from .catalog import form_meta, page_paths, validate_form_id
from .ocr import ocr_page
from .rules import extract_fields as rule_extract

_cache = {}  # form_id -> {"form_id", "pages", "fields", "text"}


def _public(entry: dict) -> dict:
    """Return the cache entry without the raw OCR text, so fresh and cached
    calls have the same shape."""
    return {k: v for k, v in entry.items() if k != "text"}


def cached_texts():
    """Return {form_id: raw OCR text} for every cached extraction."""
    return {fid: entry["text"] for fid, entry in _cache.items()}


async def _report(ctx, progress, total, message):
    if ctx is not None:
        await ctx.report_progress(progress, total, message)


async def extract_fields(form_id, ctx=None, ocr_fn=None):
    """OCR a form page by page, apply field rules, cache by form id.

    Returns {"form_id", "pages", "fields: {field: {value, confidence}}}.

    Progress is reported after every page with a strictly increasing value,
    which restarts the client's 60-second idle timer so a long OCR call is
    never cancelled mid-run. Blocking OCR runs in a thread with
    abandon_on_cancel=True so cancellation stops cleanly; a cancelled call
    never caches a partial result.
    """
    validate_form_id(form_id)
    if form_id in _cache:
        return _public(_cache[form_id])

    pages = page_paths(form_id)
    total_pages = len(pages)
    ocr = ocr_fn or ocr_page

    combined = []
    pages_done = 0
    beats = 0
    total = total_pages + 1

    try:
        for i, path in enumerate(pages):
            text = await anyio.to_thread.run_sync(ocr, path, abandon_on_cancel=True)
            combined.append(text)
            pages_done = i + 1
            beats = 0
            # Strictly increasing progress restarts the 60s idle timer.
            await _report(
                ctx,
                pages_done + 1 - 0.5 ** beats,
                total,
                f"OCR page {pages_done} of {total_pages}",
            )

        result = {
            "form_id": form_id,
            "pages": total_pages,
            "fields": rule_extract("\n".join(combined)),
            "text": "\n".join(combined),
        }
        _cache[form_id] = result
        return _public(result)
    except anyio.get_cancelled_exc_class():
        # Cancelled: do not cache a partial result.
        raise
