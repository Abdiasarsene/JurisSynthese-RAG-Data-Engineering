# json_validator/validator.py
import json
from jsonschema import validate, ValidationError
from logs.logger import log_event
from json_containers.schema_loader import load_schema

# ====== VALIDATE JSON AGAINST RAW EXTRACTION SCHEMA ======
def validate_extraction_json(json_data: dict, message_id: str = None) -> bool:
    try:
        schema = load_schema("raw_schema.json")
        validate(instance=json_data, schema=schema)
        return True
    except ValidationError as e:
        log_event(
            "error", 
            "Extraction JSON validation failed",
            message_id=message_id, error=e.message)
        return False
    except Exception as e:
        log_event(
            "error", 
            "Unexpected error in extraction validation",
            message_id=message_id, error=str(e))
        raise

# ====== VALIDATE JSON AGAINST RAW TRANSLATED SCHEMA ======
def validate_translated_json(json_data: dict, message_id: str = None) -> bool:
    try:
        schema = load_schema("translated_schema.json")
        validate(instance=json_data, schema=schema)
        return True
    except ValidationError as e:
        log_event(
            "error", 
            "Translated JSON validation failed",
            message_id=message_id, error=e.message)
        return False
    except Exception as e:
        log_event(
            "error", 
            "Unexpected error in translated validation",
            message_id=message_id, error=str(e))
        raise