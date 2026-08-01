from contextlib import contextmanager
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource

class TracingService:
    _instance = None

    def __new__(cls, service_name: str = "mountain-ai"):
        if cls._instance is None:
            cls._instance = super(TracingService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, service_name: str = "mountain-ai"):
        if self._initialized:
            return
        resource = Resource.create({"service.name": service_name})
        provider = TracerProvider(resource=resource)
        
        # Default to OTLP exporter (Jaeger/Tempo/etc)
        exporter = OTLPSpanExporter()
        processor = BatchSpanProcessor(exporter)
        provider.add_span_processor(processor)
        
        try:
            trace.set_tracer_provider(provider)
        except Exception:
            pass
        self.tracer = trace.get_tracer(service_name)
        self._initialized = True

    @contextmanager
    def start_span(self, name: str, attributes: dict = None):
        with self.tracer.start_as_current_span(name) as span:
            if attributes:
                for key, value in attributes.items():
                    span.set_attribute(key, value)
            yield span

    def get_status(self):
        return "active"