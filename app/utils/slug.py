import re
import unicodedata


def slugify(text: str, max_length: int = 220) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii")
    lower = ascii_only.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", lower)
    slug = re.sub(r"-+", "-", slug).strip("-")
    if not slug:
        slug = "item"
    return slug[:max_length]
