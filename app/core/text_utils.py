"""Text helpers: Persian/Arabic digits and phone normalisation."""
import re

FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def fa_to_en_digits(text: str) -> str:
    return (text or "").translate(FA_DIGITS)


def normalize_phone(raw: str) -> str | None:
    """Normalise a phone number to international form +44XXXXXXXXXX (UK default)."""
    s = fa_to_en_digits(str(raw)).strip().replace("-", "").replace(" ", "").replace("(", "").replace(")", "")
    digits = re.sub(r"\D", "", s)
    if digits.startswith("00"):
        digits = digits[2:]
    if digits.startswith("44"):
        digits = "0" + digits[2:]
    if len(digits) == 10 and digits.startswith("7"):
        digits = "0" + digits
    if re.fullmatch(r"0\d{10}", digits):
        return "+44" + digits[1:]
    return None


def display_phone(phone: str) -> str:
    return phone or ""


def en_to_fa_digits(text: str) -> str:
    return (text or "").translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
