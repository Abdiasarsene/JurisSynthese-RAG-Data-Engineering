# workers/base_worker.py
import time
import traceback
from abc import ABC, abstractmethod
from logs.logger import log_event
from connectors.rabbitmq.rabbitmq_client import RabbitMQClient
from metrics.worker_monitoring import (
    record_success,
    record_failure,
    record_processing_time
)
from metrics.trace_otel_metrics import tracer

# ====== PARENT BASEWORKER ======
class BaseWorker(ABC):
    # Set up 
    input_queue: str = None
    output_queue: str = None
    max_retries: int = 3
    worker_name: str = "BaseWorker"

    # Implemente RabbitMQ
    def __init__(self, worker_name: str = None):
        if worker_name:
            self.worker_name = worker_name

        self.rabbitmq = RabbitMQClient()

        if self.input_queue:
            self.rabbitmq.declare_queue(self.input_queue)

        if self.output_queue:
            self.rabbitmq.declare_queue(self.output_queue)

    def start(self):
        if not self.input_queue:
            raise ValueError("input_queue must be defined in the subclass")

        log_event("info","Starting worker", worker=self.worker_name, queue=self.input_queue)

        try:
            self.rabbitmq.consume(self.input_queue, self._process_wrapper)
        except KeyboardInterrupt:
            log_event("info","Worker stopped manually", worker=self.worker_name)
        finally:
            self.rabbitmq.close()

    # ====== WRAPPER ======
    def _process_wrapper(self, msg: dict):
        retries = 0

        while retries <= self.max_retries:
            start_time = time.time()

            # Start OTel span
            with tracer.start_as_current_span(f"{self.worker_name}_process") as span:
                try:
                    span.set_attribute("worker.name", self.worker_name)
                    span.set_attribute("message.id", msg.get("id"))
                    span.set_attribute("retry", retries)

                    log_event(
                        "info"
                        "Processing message started",
                        worker=self.worker_name,
                        message_id=msg.get("id"),
                        retry=retries
                    )

                    # → Child implements logic
                    result = self.process_message(msg)

                    # Duration
                    duration = time.time() - start_time
                    record_processing_time(self.worker_name, duration)
                    record_success(self.worker_name)

                    span.set_attribute("worker.status", "success")
                    span.set_attribute("worker.duration_ms", duration * 1000)

                    log_event(
                        "info",
                        "Message processed successfully",
                        worker=self.worker_name,
                        message_id=msg.get("id"),
                        duration=duration
                    )

                    # Publish next queue
                    if self.output_queue and result is not None:
                        self.rabbitmq.publish(self.output_queue, result)

                    break  # success

                except Exception as e:
                    duration = time.time() - start_time
                    record_failure(self.worker_name)

                    span.record_exception(e)
                    span.set_attribute("worker.status", "failure")

                    log_event(
                        "info",
                        "Message processing failed",
                        worker=self.worker_name,
                        message_id=msg.get("id"),
                        error=str(e),
                        traceback=traceback.format_exc(),
                        attempt=retries + 1
                    )

                    retries += 1

                    if retries > self.max_retries:
                        log_event(
                            "info",
                            "Max retries exceeded, skipping message",
                            worker=self.worker_name,
                            message_id=msg.get("id")
                        )
                        break
                    else:
                        time.sleep(1)

    # ====== ABSTRACT — children implement business logic ======
    @abstractmethod
    def process_message(self, msg: dict):
        raise NotImplementedError
