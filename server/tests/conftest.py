"""Shared fixtures for the FormDesk server tests."""

import json
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

# Make server/ importable when pytest runs from server/.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from formdesk import config as config_module  # noqa: E402


@pytest.fixture
def env(tmp_path, monkeypatch):
    """A temp forms dir + index.json + temp DB, wired into config."""
    forms_dir = tmp_path / "forms"
    forms_dir.mkdir()
    db_path = tmp_path / "formdesk.db"

    index = {"forms": []}
    for fid, kind, pages, text in [
        ("form-a", "claim", 2, "Policy Number: CL-100\nDate: 01/01/2026\nAmount: $100.00\n"),
        ("form-b", "invoice", 2, "Total Amount: $250.50\nDate: 02/02/2026\n"),
    ]:
        d = forms_dir / fid
        d.mkdir()
        for p in range(1, pages + 1):
            img = Image.new("RGB", (400, 300), "white")
            ImageDraw.Draw(img).text((10, 10), text, fill="black")
            img.save(d / f"page_{p}.png")
        index["forms"].append({"id": fid, "type": kind, "pages": pages})

    with open(forms_dir / "index.json", "w", encoding="utf-8") as f:
        json.dump(index, f)

    monkeypatch.setattr(config_module, "FORMS_DIR", forms_dir)
    monkeypatch.setattr(config_module, "INDEX_PATH", forms_dir / "index.json")
    monkeypatch.setattr(config_module, "DB_PATH", db_path)

    import formdesk.extraction as extraction
    import formdesk.store as store

    extraction._cache = {}
    store._conn = None
    return {"forms_dir": forms_dir, "db_path": db_path}
