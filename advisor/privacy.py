"""Remove phone numbers, emails and street addresses before text is sent to the model."""
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
# Indian and international phone numbers: +91 98xxxxxxxx, 098xxxxxxxx, 98xxx xxxxx, 080-2345 6789 ...
PHONE = re.compile(r"(?<!\w)(\+?\d[\d\s\-().]{7,}\d)(?!\w)")
# Address-like fragments: a house/flat number followed by words ending in a street word,
# or explicit "flat/house no ..." patterns.
STREET_WORDS = (
    r"road|rd|street|st|lane|ln|marg|nagar|colony|sector|block|phase|layout|"
    r"enclave|society|apartments?|apts?|towers?|cross|avenue|ave|vihar|bagh|chowk|gali"
)
ADDRESS = re.compile(
    r"(?i)\b(?:flat|house|h\.?\s?no|plot|door|apt|apartment)\.?\s*(?:no\.?|number|#)?\s*[\w/-]*\d[\w/-]*"
    r"(?:[ ,]+[\w.'-]+){0,6}[ ,]+(?:" + STREET_WORDS + r")\b\.?"
    r"|\b\d+[\w/-]*,?\s+(?:[A-Za-z][\w.'-]*\s+){0,4}(?:" + STREET_WORDS + r")\b\.?"
    r"|\b(?:flat|house|h\.?\s?no|plot)\.?\s*(?:no\.?|number|#)?\s*[\w/-]*\d[\w/-]*"
)
PINCODE = re.compile(r"\b\d{6}\b")


def scrub(text: str) -> tuple[str, list[str]]:
    """Return (clean_text, list of what kinds of data were removed)."""
    removed = []
    if EMAIL.search(text):
        text = EMAIL.sub("[email removed]", text)
        removed.append("email")
    if ADDRESS.search(text):
        text = ADDRESS.sub("[address removed]", text)
        removed.append("address")
    def _phone(m):
        digits = re.sub(r"\D", "", m.group(0))
        return "[phone removed]" if len(digits) >= 8 else m.group(0)
    new = PHONE.sub(_phone, text)
    if new != text:
        removed.append("phone number")
        text = new
    if PINCODE.search(text):
        text = PINCODE.sub("[pincode removed]", text)
        removed.append("pincode")
    return text, removed
