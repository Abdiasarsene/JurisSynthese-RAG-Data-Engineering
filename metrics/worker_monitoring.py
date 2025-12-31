# metrics/worker_monitoring.py
from prometheus_client import Counter, Histogram

# Count number of processed messages
worker_messages = Counter(
    "rag_worker_messages_total",
    "Number of messages processed by worker",
    ["worker", "status"]
)

# Processing time per worker
worker_processing_time = Histogram(
    "rag_worker_processing_time_seconds",
    "Time spent processing a message in seconds",
    ["worker"]
)

# ===== Convenience API =====
def record_success(worker_name: str):
    worker_messages.labels(worker=worker_name, status="success").inc()

def record_failure(worker_name: str):
    worker_messages.labels(worker=worker_name, status="failure").inc()

def record_processing_time(worker_name: str, duration: float):
    worker_processing_time.labels(worker=worker_name).observe(duration)
