# src/vector_store/vector_store_engine.py
from logs.logger import log_event
import time

# ====== CHILD WORKER - VECTOR STORE =====
class VectorStoreEngine:
    def __init__(self, milvus_connection):
        self.collection = milvus_connection.collection
        self.batch_size = milvus_connection.batch_size

    def validate_vectors(self, vectors):
        valid = []
        for v in vectors:
            if all(k in v for    k in ("vector", "chunk_id", "message_id", "content", "order", "lang")):
                valid.append(v)
            else:
                log_event("warning","Vecteur invalide", vector=v)
        return valid

    def insert_batch(self, vectors, worker_name="VectorStoreWorker"):
        vectors = self.validate_vectors(vectors)
        if not vectors:
            log_event("warning","Aucun vecteur valide à insérer")
            return 0

        start_time = time.time()
        try:
            fields = {
                "vector": [v["vector"] for v in vectors],
                "chunk_id": [v["chunk_id"] for v in vectors],
                "message_id": [v["message_id"] for v in vectors],
                "content": [v["content"] for v in vectors],
                "order": [v["order"] for v in vectors],
                "lang": [v["lang"] for v in vectors]
            }
            self.collection.insert(fields)
            duration = time.time() - start_time
            log_event("info","Insertion batch réussie", count=len(vectors), duration=duration)
            return len(vectors)
        except Exception as e:
            log_event("error","Erreur insertion batch Milvus", error=str(e))
            return 0