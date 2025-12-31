# src/processing/language_detector.py
from langdetect import detect_langs, DetectorFactory
from logs.logger import log_event

# ====== DETECT LANGUAGE ======
DetectorFactory.seed = 0
SUPPORTED_LANGUAGES = {"en", "fr", "es", "de", "pt"}

def detect_language(text: str, message_id: str = None) -> dict:
    if not text:
        return {"lang": "unknown", "confidence": 0.0, "supported": False}

    try:
        langs = detect_langs(text)  # ex: [fr:0.99, en:0.01]
        best = max(langs, key=lambda l: l.prob)
        lang_code = best.lang
        confidence = best.prob

        supported = lang_code in SUPPORTED_LANGUAGES

        if not supported:
            log_event(
                "warning",
                "Unsupported language detected",
                message_id=message_id,
                lang=lang_code,
                confidence=confidence
            )

        return {"lang": lang_code, "confidence": confidence, "supported": supported}

    except Exception as e:
        log_event(
            "error",
            "Language detection failed",
            message_id=message_id,
            error=str(e)
        )
        return {"lang": "unknown", "confidence": 0.0, "supported": False}