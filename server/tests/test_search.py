"""Tests for formdesk.search."""

from formdesk import search


def test_search_returns_top_snippets():
    texts = {
        "form-a": "Policy Number: CL-100 Amount: $100.00",
        "form-b": "Total Amount: $250.50 Date: 02/02/2026",
        "form-c": "Nothing relevant here at all.",
    }
    results = search.search_forms(texts, "Amount")
    assert len(results) == 2
    assert results[0]["form_id"] in ("form-a", "form-b")
    assert results[1]["form_id"] in ("form-a", "form-b")
    assert results[0]["form_id"] != results[1]["form_id"]
    for r in results:
        assert "snippet" in r


def test_empty_query_returns_none():
    assert search.search_forms({"form-a": "text"}, "") == []


def test_no_match_returns_none():
    assert search.search_forms({"form-a": "hello world"}, "zzz") == []
