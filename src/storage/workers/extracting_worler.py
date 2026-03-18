# workers/extracting_worker.py  
from workers.base_worker import BaseWorker
from json_containers.json_validator import validate_extraction_json
from metrics.data_quality_metrics import record_valid, record_invalid
from logs.logger import log_event
from metrics.trace_otel_metrics import tracer
from src.extracting.pdf_extractor import PdfExtractor
from src.extracting.url_extractor import UrlExtractor

# ====== CHILD WORKER - EXTRACTING WORKER ======
class ExtractingWorker(BaseWorker):
    input_queue = None   # extraction = pas d’input MQ
    output_queue = "legal_raw_documents"
    worker_name = "ExtractingWorker"

    def process_message(self, _msg: dict = None):
        """
        Extraction pipeline:
        1. Extract raw data (PDFs, URLs…)
        2. Convert to strict JSON schema
        3. Validate JSON schema
        4. Publish to legal_raw_documents
        """
        with tracer.start_as_current_span("extract_pipeline"):
            try:
                pdf_extractor = PdfExtractor()
                url_extractor = UrlExtractor()

                pdf_docs = pdf_extractor.run()
                url_docs = url_extractor.run()

                all_docs = pdf_docs + url_docs

                for doc in all_docs:
                    with tracer.start_as_current_span("validate_and_publish"):
                        valid, errors = validate_extraction_json(doc)
                        if not valid:
                            record_invalid()
                            log_event(
                                "warning",
                                "Invalid extracted JSON",
                                errors=errors)
                            continue

                        record_valid()
                        self.publish(self.output_queue, doc)

                log_event(
                    "info"
                    "Extraction completed", 
                    count=len(all_docs))
                return {"extracted": len(all_docs)}

            except Exception as e:
                log_event(
                    "error",
                    "Extraction failed", 
                    error=str(e))
                raise