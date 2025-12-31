# src/processing/translator_formatter.py
import json
from datetime import datetime
from logs.logger import log_event
from utils.config import settings

# ====== FORMAT TRANSLATED TEXT INTO SCHEMA ======
def format_translated_json(doc_id: str,
    source_lang: str,
    pivot_text_en: str,
    date_collected: str,
    translator: str = "deepl",
    schema_path: str = settings.schema_translated,
    message_id: str = None) -> dict:

    try:
        # Load schema for reference (optional validation)
        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)

        translated_json = {
            "doc_id": doc_id,
            "source_lang": source_lang,
            "pivot_text_en": pivot_text_en,
            "date_translated": datetime.utcnow().isoformat(),
            "date_collected": date_collected,
            "translator": translator
        }

        # Optional: validate keys against schema
        missing_keys = [k for k in schema.keys() if k not in translated_json]
        if missing_keys:
            log_event(
                "warning",
                "Translated JSON missing keys",
                message_id=message_id,
                missing=missing_keys
            )

        return translated_json

    except Exception as e:
        log_event(
            "error",
            "Formatting translated JSON failed",
            message_id=message_id,
            error=str(e)
        )
        return {}