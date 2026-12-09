"""Receipt OCR — optional, mock for now.

IMPORTANT: OCR output is stored as a hint only. It never verifies a payment.
"""
def read_receipt(image_path_or_url: str) -> dict:
    # Real implementation (tesseract / cloud OCR) arrives with channels in Part 4.
    return {"text": "", "confidence": 0.0, "provider": "mock",
            "note": "OCR is a hint only; verification requires gateway or human"}
