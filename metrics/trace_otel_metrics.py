# metrics/trace_otel_metrics.py  
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

# ====== SETTING UP TRACINg ======
def setup_tracing(
    service_name: str = "legal-rag-data-engineering",
    environment: str = "local",
    pipeline_stage: str = "ingestion"
) :
    # Configure OpenTelemetry tracing for RAG Data Engineering pipeline
    resource = Resource.create({
        "service.name": service_name,
        "service.namespace":"legal-llm-rag",
        "service.environment":environment,
        "pipeline.stage": pipeline_stage
    })
    
    # Tracer povider
    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)
    
    # Exporter → OTEL Collector (default http://localhost:4318)
    otlp_exporter = OTLPSpanExporter()
    
    # Async processing of spans
    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))

# ====== RETURN A TRACER WITH PROPER NAMING ======
def get_tracer(module_name: str):
    return trace.get_tracer(module_name)