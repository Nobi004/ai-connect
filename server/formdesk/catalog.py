"""Form catalog: loads forms/index.json and validates form ids."""

import json
import threading
from pathlib import Path

from . import config

_index = None
_lock = threading.Lock()


class FormNotFoundError(Exception):
    """Raised when a form id is not in the catalog."""


def _load():
    global _index
    if _index is None:
        with _lock:
            if _index is None:
                with open(config.INDEX_PATH, "r", encoding="utf-8") as f:
                    _index = json.load(f)
    return _index


def forms():
    """List of form metadata dicts from the index."""
    return _load().get("forms", [])


def form_ids():
    """Valid form ids."""
    return [f["id"] for f in forms()]


def form_meta(form_id):
    """Metadata dict for a form, or raise FormNotFoundError."""
    for f in forms():
        if f["id"] == form_id:
            return f
    raise FormNotFoundError(f"No such form: {form_id}")


def validate_form_id(form_id):
    """Return form_id if it exists in the catalog, else raise."""
    form_meta(form_id)
    return form_id


def page_paths(form_id):
    """Sorted list of page image paths for a form."""
    form_meta(form_id)  # raises if unknown
    form_dir = config.FORMS_DIR / form_id
    pages = sorted(form_dir.glob("page_*.png"))
    if not pages:
        raise FormNotFoundError(f"No pages for form: {form_id}")
    return [str(p) for p in pages]
