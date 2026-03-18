# src/workers/vector_store_worker.py
from workers.base_worker import BaseWorker
from connectors.milvus.milvus_connection import MilvusConnection
from src.vector_store.vector_store_engine import VectorStoreEngine
from logs.logger import log_event
from metrics.data_quality_metrics import increment_errors, increment_vectorstore_inserts
from metrics.trace_otel_metrics import tracer
from utils.config import settings

# ====== CHIL WORKER - VECTOR STORE ======
class VectorStoreWorker(BaseWorker):
    input_queue = "embedded_messages"
    output_queue = None
    worker_name = "VectorStoreWorker"

    def __init__(self, config_path=settings.vector_db):
        super().__init__(worker_name=self.worker_name)
        self.milvus_conn = MilvusConnection(config_path)
        self.engine = VectorStoreEngine(self.milvus_conn)

    # Main Pipeline
    def process_message(self, msg: dict):

        with tracer.start_as_current_span("vectorstore_pipeline"):

            message_id = msg.get("id", "unknown")
            embeddings = msg.get("embeddings", [])
            chunks = msg.get("chunks", [])

            # Validation
            if not embeddings or not chunks:
                log_event(
                    "warning",
                    "VectorStore skipped: no embeddings or chunks",
                    worker=self.worker_name,
                    message_id=message_id
                )
                return None

            vectors_to_insert = []

            # Build payload
            with tracer.start_as_current_span("prepare_vectors"):
                try:
                    for i, chunk in enumerate(chunks):
                        vectors_to_insert.append({
                            "vector": embeddings[i],
                            "chunk_id": chunk.get("chunk_id"),
                            "message_id": message_id,
                            "content": chunk.get("content"),
                            "order": chunk.get("order"),
                            "lang": msg.get("lang", "unknown")
                        })
                except Exception as e:
                    increment_errors(self.worker_name, "vectorstore_payload_error")
                    log_event(
                        "error",
                        "Error preparing vectors for Milvus",
                        worker=self.worker_name,
                        message_id=message_id,
                        error=str(e)
                    )
                    return None

            #  Insert into vector db
            with tracer.start_as_current_span("milvus_insert"):

                try:
                    inserted_count = self.engine.insert_batch(
                        vectors_to_insert,
                        worker_name=self.worker_name
                    )
                except Exception as e:
                    increment_errors(self.worker_name, "milvus_insert_error")
                    log_event(
                        "error",
                        "Milvus insertion failed",
                        worker=self.worker_name,
                        message_id=message_id,
                        error=str(e)
                    )
                    return None

            # Metrics
            increment_vectorstore_inserts(self.worker_name, inserted_count)

            # Logging
            log_event(
                "info",
                "Milvus insertion completed",
                worker=self.worker_name,
                message_id=message_id,
                inserted_count=inserted_count
            )

            return None