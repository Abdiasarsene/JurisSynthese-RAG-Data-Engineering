# workers/chunking_worker.py
from workers.base_worker import BaseWorker
from src.chunking.chunk_engine import ChunkerEngine
from src.core.load_config import load_config
from logs.logger import log_event
from metrics.data_quality_metrics import increment_chunks
from metrics.trace_otel_metrics import tracer
from utils.config import settings

# ====== CHILD WORKER - CHUNK WORKER ======
class ChunkerWorker(BaseWorker):
    input_queue = "processed_messages"
    output_queue = "chunked_messages"
    worker_name = "ChunkerWorker"

    # Set up
    def __init__(self, config_path=settings.chunking):
        super().__init__(worker_name=self.worker_name)
        self.config = load_config(config_path)
        self.engine = ChunkerEngine(self.config)

    # Main pipeline
    def process_message(self, msg: dict):
        with tracer.start_as_current_span("chunk_pipeline"):

            message_id = msg.get("id", "unknown")

            # Basic validation
            text = msg.get("text", "").strip()
            if not text:
                log_event(
                    "warning",
                    "Chunking skipped: empty text",
                    message_id=message_id,
                    worker=self.worker_name
                )
                return None

            # Chunking
            with tracer.start_as_current_span("chunk_text"):
                try:
                    chunks = self.engine.chunk(text)
                except Exception as e:
                    log_event(
                        "error",
                        "Chunking failed",
                        message_id=message_id,
                        worker=self.worker_name,
                        error=str(e)
                    )
                    raise

            # Attach chunks
            msg["chunks"] = chunks
            msg["num_chunks"] = len(chunks)

            # Metrics
            increment_chunks(self.worker_name, len(chunks))

            # Logging
            log_event(
                "info",
                "Chunking completed",
                worker=self.worker_name,
                message_id=message_id,
                num_chunks=len(chunks)
            )

            return msg