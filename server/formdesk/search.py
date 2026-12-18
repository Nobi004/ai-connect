"""Keyword search over extracted text."""

import re


def search_forms(texts: dict, query: str, limit: int = 5):
    """Search {form_id: text} for the query terms.

    Returns up to `limit` results, each {form_id, score, snippet},
    best score first.
    """
    terms = [t for t in re.split(r"\s+", query.lower()) if t]
    if not terms:
        return []

    scores = {}
    for form_id, text in texts.items():
        low = text.lower()
        score = sum(low.count(t) for t in terms)
        if score:
            scores[form_id] = score

    results = []
    for form_id, _score in sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[:limit]:
        text = texts[form_id]
        low = text.lower()
        idx = low.find(terms[0])
        start = max(0, idx - 60)
        end = min(len(text), idx + 120)
        results.append({"form_id": form_id, "snippet": text[start:end]})
    return results
