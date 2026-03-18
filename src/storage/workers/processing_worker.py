# workers/processing_worker.py
from workers.base_worker import BaseWorker
from logs.logger import log_event
from metrics.trace_otel_metrics import tracer

# Business pipeline steps
from src.processing.cleaner import clean_text
from src.processing.deduper import dedupe_document
from src.processing.detector_language import detect_language
from json_containers.json_validator import validate_extraction_json, validate_translated_json
from src.processing.translator import translate_to_english
from src.processing.translator_formatter import format_translated_json
from connectors.minio.create_bucket import translate_to_english_rag_llm_minio

# Data-quality metrics
from metrics.data_quality_metrics import (
    record_valid,
    record_invalid,
    record_language_success,
    record_language_failure,
    record_duplicate,
    record_unique,
    record_document_length
)

# ====== PROCESSING PIPELINE ======
class ProcessWorker(BaseWorker):
    input_queue = "legal_raw_documents"
    output_queue = "legal_processed_documents"
    worker_name = "ProcessWorker"
    
    def process_message(self, msg: dict):
        """
        Business logic pipeline:
        1. Validate raw JSON
        2. Detect Language
        3. Clean text
        4. Translate to English
        5. Deduplicate
        6. Format to final JSON
        7. Validate translated JSON
        8. Save to MinIO
        """
        doc_id = msg.get("id")

        with tracer.start_as_current_span("process_pipeline") as span:
            span.set_attribute("doc.id", doc_id)

            try:
                # 1. JSON Validation (raw)
                with tracer.start_as_current_span("json_validation_raw"):
                    is_valid, errors = validate_extraction_json(msg)
                    if not is_valid:
                        record_invalid()
                        span.set_attribute("validation.raw", "failed")
                        log_event("warning","Invalid raw JSON structure", id=doc_id, errors=errors)
                        raise ValueError(f"Raw JSON validation failed: {errors}")
                    record_valid()
                    span.set_attribute("validation.raw", "ok")

                # 2. Language Detection
                with tracer.start_as_current_span("detect_language"):
                    lang = detect_language(msg["raw_content"])
                    span.set_attribute("lang.detected", lang)

                    if lang:
                        record_language_success()
                    else:
                        record_language_failure()

                # 3. Clean Text
                with tracer.start_as_current_span("clean_text"):
                    cleaned = clean_text(msg["raw_content"])
                    record_document_length(len(cleaned.split()))
                    span.set_attribute("text.cleaned_chars", len(cleaned))

                # 4. Translation
                with tracer.start_as_current_span("translate_to_english"):
                    translated = translate_to_english(cleaned)
                    span.set_attribute("translate.length", len(translated))

                # 5. Deduplication
                with tracer.start_as_current_span("dedupe_document"):
                    is_duplicate, unique_text = dedupe_document(translated)

                    if is_duplicate:
                        record_duplicate()
                        span.set_attribute("duplicate", True)
                        log_event("info","Duplicate document detected", id=doc_id)
                    else:
                        record_unique()
                        span.set_attribute("duplicate", False)

                # 6. Formatter
                with tracer.start_as_current_span("format_translated_json"):
                    formatted = format_translated_json(
                        doc_id=doc_id,
                        source_lang=lang,
                        pivot_text_en=unique_text,
                        date_collected=msg["date_collected"],
                        translator="deepl"
                    )

                # 7. JSON Validation (translated)
                with tracer.start_as_current_span("json_validation_translated"):
                    final_ok, final_errors = validate_translated_json(formatted)
                    if not final_ok:
                        record_invalid()
                        log_event("error","Final JSON validation failed", id=doc_id, errors=final_errors)
                        raise ValueError(f"Final JSON validation failed: {final_errors}")
                    record_valid()

                # 8. Save to MinIO
                with tracer.start_as_current_span("save_minio"):
                    translate_to_english_rag_llm_minio(formatted, doc_id)
                    log_event("info","Translated JSON saved to MinIO", id=doc_id)

                # DONE — return processed document
                return formatted

            except Exception as e:
                span.record_exception(e)
                log_event("error","Process pipeline failed", id=doc_id, error=str(e))
                raise e