# connectors/rabbitmq/rabbitmq_client.py  
import pika
import json 
import time 
from utils.config import settings
from logs.logger import log_event

# ====== CLASSE RABBITMQ CLIENT ======
class RabbitMQClient:
    # Set Up
    def __init__(self):
        self.host = settings.rabbitmq_host
        self.port = int(settings.rabbitmq_port)
        self.connect()
    
    # Connect
    def connect(self):
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=self.host, port=self.port)
        )
        self.channel = self.connection.channel()
        log_event("info",f"Connected to RabbitMQ at {self.host} : {self.port}")
    
    def reconnect(self):
        while True:
            try:
                self.connect()
                log_event("info", "Reconnected to RabbitMQ")
                break 
            except Exception as e:
                log_event("error", "Reconnect failed")
                time.sleep(5)
    
    # Declare Queue
    def declare_queue(self, queue_name: str):
        self.channel.queue_declare(queue=queue_name, durable=True)
    
    # Publish 
    def publish(self, queue_name: str, data: dict):
        try:
            self.channel.basic_publish(
                exchange="",
                routing_key=queue_name,
                body=json.dump(data),
                properties=pika.BasicProperties(delivery_mode=2)
            )
            log_event("info", f"Published message to {queue_name}")
        except (pika.exceptions.AMQPConnectionError, pika.exception.StreamLostError):
            log_event("warning", "Lost connection, trying to reconnect...")
            self.reconnect()
            self.publish(queue_name, data)
    
    # Consume
    def consume(self, queue_name: str, callback, auto_ack=False):
        def _callback(ch, method, properties, body):
            try:
                msg = json.loads(body)
                callback(msg)
                if not auto_ack:
                    ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception as e:
                log_event("error", "Error processing message")
                if not auto_ack:
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                    self.channel.basic_qos(prefetch_count=1)
                    self.channel.basic_consume(queue=queue_name, on_message_callback=_callback)
    
    # Start Consuming
    def start_consuming(self):
        self.channel.start_consuming()
    
    # Close
    def close(self):
        self.connection.close()
        log_event("info", "Connection closed")