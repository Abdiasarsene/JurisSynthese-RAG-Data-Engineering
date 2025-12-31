# json_validator/schema_loader.py
import json
from pathlib import Path
from utils.config import settings

# ====== SCHEMA DIR ======
SCHEMA_DIR = Path(settings.schema_json)

# ====== LOAD SCHEMA JSON FILE BY NAME ======
def load_schema(schema_name: str) -> dict:
    schema_path = SCHEMA_DIR / schema_name
    with open(schema_path, "r", encoding="utf-8") as f:
        return json.load(f)