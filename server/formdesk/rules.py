"""Regex field rules and confidence scores.

Each regex tolerates stray punctuation within its own label (e.g. "Date. of
loss", "Policy - Number") because Tesseract misreads labels. Punctuation that
belongs to a value (date slashes, amount decimals, policy hyphens) is left
untouched.
"""

import re

# field: (pattern, confidence)
FIELD_RULES = {
    "policy_number": (
        r"policy\s*[.:-]*\s*(?:number|no|#)?\s*[.:-]*\s*([A-Z0-9][A-Z0-9-]*)",
        0.90,
    ),
    "date_of_loss": (
        r"date\s*[.:-]*\s*(?:of\s*loss)?\s*[.:-]*\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        0.85,
    ),
    "amount": (
        r"(?:amount|total|claim\s*amount)\s*[.:-]*\s*\$?\s*([\d,]+\.\d{2})",
        0.90,
    ),
}


def extract_fields(text: str) -> dict:
    """Return {field: {value, confidence}} for rules that match the text."""
    found = {}
    for field, (pattern, confidence) in FIELD_RULES.items():
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            found[field] = {"value": m.group(1).strip(), "confidence": confidence}
    return found
