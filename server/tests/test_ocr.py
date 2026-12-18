"""Tests for formdesk.ocr (pytesseract is mocked; no tesseract binary needed)."""

from unittest import mock

import pytest

from formdesk import ocr


def test_ocr_page_calls_tesseract_once():
    fake_text = "Policy Number: CL-100\nAmount: $100.00\n"
    with mock.patch.object(ocr.pytesseract, "image_to_string", return_value=fake_text) as m, \
         mock.patch.object(ocr.Image, "open") as o:
        o.return_value.__enter__.return_value = "IMAGE"
        result = ocr.ocr_page("some/page.png")
    assert result == fake_text
    m.assert_called_once_with("IMAGE")
    o.assert_called_once_with("some/page.png")
