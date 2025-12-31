# utils/config.py  
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # MinIO
    minio_endpoint: str
    access_key: str
    secret_key: str
    
    # RabbitMQ
    rabbitmq_host: str
    rabbitmq_port: str
    
    # DeepL
    deepl_api_uri: str
    deepl_api_key: str
    
    # Directories
    schema_json: str
    vector_db: str
    chunking: str
    embedding: str
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

settings = Settings()