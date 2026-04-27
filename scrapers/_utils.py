import re

_CURRENCY_RE = re.compile(r"(?i)rs\.?|inr|₹|,|\s")


def parse_price(text):
    """Extract integer rupee amount from price strings like 'Rs. 216', '₹498.00', '₹1,299'."""
    if not text:
        return ""
    cleaned = _CURRENCY_RE.sub("", text)
    m = re.match(r"^(\d+)", cleaned)
    return m.group(1) if m else ""
