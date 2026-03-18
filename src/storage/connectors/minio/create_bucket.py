# connectors/minio/create_bucket.py
import json
import io
from datetime import datetime
import logging
from minio import Minio
from minio.error import S3Error
from utils.config import settings

# ====== LOGGING ======
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ====== INIT CLIENT ======
client = Minio(
    settings.minio_endpoint,
    access_key=settings.access_key,
    secret_key=settings.secret_key,
    secure=False
)

# ====== SETTING UP ======
bucket_name_raw_data = "legal-rag-raw-data"
bucket_name_extracted_data = "legal-rag-extracted-data"
bucket_name_translated_data = "legal-rag-translated-data"
prefixes = ["raw-pdfs/", "raw-api/", "raw_urls/"]

# ====== CREATE BUCKET AND PREFIXES ======
def store_raw_data_rag_llm_minio():
    try:
        # Create bucket if not exists
        if not client.bucket_exists(bucket_name_raw_data):
            client.make_bucket(bucket_name_raw_data)
            logger.info(f"✅ Bucket créé : {bucket_name_raw_data}")
        else:
            logger.info(f"🔃 Bucket already exists : {bucket_name_raw_data}")
        
        # Create prefixes (directories)
        for prefix in prefixes:
            client.put_object(
                bucket_name_raw_data,
                prefixes,
                data=b"",
                length=0
            )
            logger.info(f"✅ Prefixes created : {prefixes}")
    
    except Exception as e:
        logger.error(f"❌ Issue during creating : {str(e)}", exc_info=True)

# ====== CREATE BUCKET FOR TRASLATION TO ENGLISH ======
def translate_to_english_rag_llm_minio():
    if not client.bucket_exists(bucket_name_translated_data):
        client.make_bucket(bucket_name_translated_data)
        logger.info(f"Bucket created: {bucket_name_translated_data}")
    else:
        logger.info(f"Bucket already exists: {bucket_name_translated_data}")

# ====== CREATE BUCKET FOR DATA EXTRACTION ======
def extract_text_data_rag_llm_minio():
    if not client.bucket_exists(bucket_name_extracted_data):
        client.make_bucket(bucket_name_extracted_data)
        logger.info(f"Bucket created: {bucket_name_extracted_data}")
    else:
        logger.info(f"Bucket already exists: {bucket_name_translated_data}")