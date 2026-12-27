"""Tests for formdesk.rules."""

from formdesk import rules


def test_extracts_policy_date_amount():
    text = (
        "Policy Number: CL-100\n"
        "Date: 01/01/2026\n"
        "Amount: $100.00\n"
    )
    found = rules.extract_fields(text)
    assert found["policy_number"] == {"value": "CL-100", "confidence": 0.90}
    assert found["date_of_loss"] == {"value": "01/01/2026", "confidence": 0.85}
    assert found["amount"] == {"value": "100.00", "confidence": 0.90}


def test_tolerant_of_stray_punctuation():
    # Tesseract misreads labels such as "Date. of loss".
    text = "Date. of loss: 07/05/2026  Policy Number: CL-55109  Amount: $4,012.75"
    found = rules.extract_fields(text)
    assert found["date_of_loss"]["value"] == "07/05/2026"
    assert found["policy_number"]["value"] == "CL-55109"
    assert found["amount"]["value"] == "4,012.75"


def test_returns_empty_when_nothing_matches():
    assert rules.extract_fields("hello world, nothing here") == {}


def test_policy_fallback_when_labels_and_values_are_columns():
    # Column-layout OCR: all labels first, all values after. The label rule
    # must not grab "Date", and the fallback must find CL-55109 with lower
    # confidence.
    text = (
        "Policy Number:\n"
        "Date:\n"
        "Amount:\n"
        "CL-55109\n"
        "07/05/2026\n"
        "$4,012.75\n"
    )
    found = rules.extract_fields(text)
    assert found["policy_number"] == {"value": "CL-55109", "confidence": 0.60}
