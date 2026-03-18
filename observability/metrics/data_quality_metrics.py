# metrics/data_quality_metrics.py  
from prometheus_client import Counter, Gauge, Histogram

# Ratio of valid document
valid_documents = Counter(
    "rag_valid_dcuments_total",
    " Ratio of valid documents"
)

invalid_documents = Counter(
    "rag_invalid_documents_total",
    "Invalid Documents"
)

# Percentage pf duplication
duplicate_documents = Counter(
    "rag_duplicate_documents_total",
    "Duplicate documents"
)

unique_document = Counter(
    "rag_extraction_success_total",
    "Unique Documents"
)

# Extraction success rate
extraction_success = Counter(
    "rag_extraction_success_total",
    "Extraction Success Total"
)

extraction_failure = Counter(
    "rag_extraction_failure_total",
    "Extraction Failure Total"
)

# Average of length documents
document_length_tokens = Histogram(
    "rag_documents_length_tokens",
    "Average of Length documents"
)

# Language detection accuracy
language_detect_success = Counter(
    "rag_language_detect_success_total",
    "Detection of correct languages"
)

language_detect_failure = Counter(
    "rag_language_detect_failure_total",
    "Detection of incorrect languages"
)

# ====== CONVENIENCE API ======
def record_valid():
    valid_documents.inc()

def record_invalid():
    invalid_documents.inc()

def record_duplicate():
    duplicate_documents.inc()

def record_unique():
    unique_document.inc()

def record_extraction_success():
    extraction_success.inc()

def record_extraction_failure():
    extraction_failure.inc()

def record_document_length(tokens: int):
    document_length_tokens.observe(tokens)

def record_language_success():
    language_detect_success.inc()

def record_language_failure():
    language_detect_failure.inc()