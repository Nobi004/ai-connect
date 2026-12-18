"""Tests for formdesk.catalog."""

from pathlib import Path

import pytest

from formdesk import catalog


def test_form_ids(env):
    assert set(catalog.form_ids()) == {"form-a", "form-b"}


def test_validate_form_id(env):
    assert catalog.validate_form_id("form-a") == "form-a"


def test_validate_bad_form_id(env):
    with pytest.raises(catalog.FormNotFoundError):
        catalog.validate_form_id("nope")


def test_page_paths(env):
    paths = catalog.page_paths("form-a")
    assert len(paths) == 2
    assert Path(paths[0]).name == "page_1.png"
    assert Path(paths[0]).parent.name == "form-a"
    assert Path(paths[1]).name == "page_2.png"


def test_page_paths_bad_form(env):
    with pytest.raises(catalog.FormNotFoundError):
        catalog.page_paths("nope")
