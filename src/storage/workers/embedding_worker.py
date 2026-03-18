# workers/embedding_worker.py
from workers.base_worker import BaseWorker
from src.embedding.embedding_engine import EmbeddingEngine
from src.core.load_config import load_config
from logs.logger import log_event
from metrics.data_quality_metrics import increment_embeddings
from metrics.trace_otel_metrics import tracer
from metrics.data_quality_metrics import increment_errors
from utils.config import settings

class EmbeddingWorker(BaseWorker):
    input_queue = "chunked_messages"
    output_queue = "embedded_messages"
    worker_name = "EmbeddingWorker"

    def __init__(self, config_path=settings.embedding, model_client=None):
        super().__init__(worker_name=self.worker_name)
        self.config = load_config(config_path)
        self.engine = EmbeddingEngine(self.config, model_client=model_client)

    #  Main Pipeline
    def process_message(self, msg: dict):

        with tracer.start_as_current_span("embedding_pipeline"):

            message_id = msg.get("id", "unknown")
            chunks = msg.get("chunks", [])

            # Validation
            if not chunks:
                log_event(
                    "warning",
                    "Embedding skipped: no chunks provided",
                    worker=self.worker_name,
                    message_id=message_id
                )
                return None

            embeddings = []

            #  Embedding Loop
            with tracer.start_as_current_span("embed_chunks"):

                try:
                    for chunk in chunks:
                        content = chunk.get("content", "").strip()

                        if not content:
                            log_event(
                                "warning",
                                "Chunk skipped: empty content",
                                worker=self.worker_name,
                                message_id=message_id
                            )
                            continue

                        vector = self.engine.embed(content)
                        embeddings.append(vector)

                except Exception as e:
                    increment_errors(self.worker_name, "embedding_error")

                    log_event(
                        "error",
                        "Embedding failed",
                        worker=self.worker_name,
                        message_id=message_id,
                        error=str(e)
                    )
                    return None

            # Enrich message
            msg["embeddings"] = embeddings
            msg["num_embeddings"] = len(embeddings)

            # Metrics
            increment_embeddings(self.worker_name, len(embeddings))

            # Logging
            log_event(
                "info",
                "Embedding completed",
                worker=self.worker_name,
                message_id=message_id,
                num_embeddings=len(embeddings)
            )

            return msg