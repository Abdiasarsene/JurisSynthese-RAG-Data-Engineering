# src/processing/translator.py
import requests
from logs.logger import log_event
from utils.config import settings

# ====== TRANSLATE INPUT TEXT INTO ENGLISH USING DEEPL API ======
def translate_to_english(text: str, message_id: str = None) -> str:
    if not text:
        return ""

    try:
        response = requests.post(
            settings.deepl_api_uri,
            data={
                "auth_key": settings.deepl_api_key,
                "text": text,
                "target_lang": "EN"
            }
        )
        response.raise_for_status()
        result = response.json()

        translated_text = result["translations"][0]["text"]
        return translated_text

    except Exception as e:
        log_event(
            "error",
            "Translation failed",
            message_id=message_id,
            error=str(e)
        )
        return "error"