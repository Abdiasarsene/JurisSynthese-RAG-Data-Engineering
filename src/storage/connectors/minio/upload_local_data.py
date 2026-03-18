# connectors/minio/upload_local_data.py  
import os
import logging
from minio import Minio
from utils.config import settings

# ====== LOGGING ======
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ====== SETTING UP ======
bucket = "legal-rag"
local_root = "./legal-rag"

# ===== UPLOAD LOCAL DATA ======
def upload_local_data_to_minio():
    try:
        # Connect to MinIO
        client = Minio(
            settings.minio_endpoint, 
            access_key=settings.access_key,
            secret_key=settings.secret_key,
            secure=False
        )
        
        if not client.bucket_exists(bucket):
            raise Exception(f"Bucket {bucket} doesn't exist. Create one")
        
        # Walk through each subfolder
        for prefix in ["raw-pdfs", "raw-api","raw-urls"]:
            local_path = os.path.join(local_root, prefix)
            
            if not os.path.exists(local_path):
                logger.warning(f"⚠️ Missing Local Directory : {local_path}")
                continue
            
            for root, _, files in os.walk(local_path):
                for f in files:
                    files_path = os.path.join(root,f)
                    object_name = f"{prefix}/{f}"
                    
                    client.fput_object(bucket, object_name, files_path)
                    logger.info(f"✅ Upload : {files_path} → {object_name}")

        logger.info(f"✅ Data Imported successfully")
        
    except Exception as e: 
        logger.error(f"❌ Error during uploading : {str(e)}", exc_info=True)