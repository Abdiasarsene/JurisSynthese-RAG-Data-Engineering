# src/processing/deduper.py
import hashlib
from logs.logger import log_event

# ====== DEDUPE DOCUMENT ======
def dedupe_document(text: str, message_id: str = None) -> str:
    """
    Remove duplicate paragraphs from a text.
    Splits on '. ' and keeps only unique normalized paragraphs.
    """
    if not text:
        return ""

    try:
        paragraphs = text.split(". ")
        seen = set()
        deduped_paragraphs = []

        for p in paragraphs:
            normalized = p.strip().lower()
            if not normalized:
                continue

            # Use stable hash (md5) instead of Python's hash()
            key = hashlib.md5(normalized.encode("utf-8")).hexdigest()

            if key not in seen:
                seen.add(key)
                deduped_paragraphs.append(p.strip())

        return ". ".join(deduped_paragraphs)

    except Exception as e:
        log_event(
            "error",
            "Deduper failed",
            message_id=message_id,
            error=str(e)
        )
        raise