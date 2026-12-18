"""OCR wrapper: one page at a time via Tesseract."""

from PIL import Image
import pytesseract


def ocr_page(image_path: str) -> str:
    """OCR a single page image and return its text."""
    with Image.open(image_path) as img:
        return pytesseract.image_to_string(img)
