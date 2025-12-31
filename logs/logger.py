# logs/logger.py  
import logging
from pythonjsonlogger import jsonlogger

# ====== CREATE LOGGER ======
logger = logging.getLogger("legal_rag_llm                 ")
logger.setLevel(logging.INFO)

# ====== JSON FORMAT FOR FLUENTD ======
logHandler = logging.FileHandler("logs/legal_rag.log")
formatter = jsonlogger.JsonFormatter(
    fmt="%(asctime)s %(levelname)s %(name)s %(message)s %(extra)s"
)
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)

# ====== HELPER TO LOGS STRUCTURED ======
def log_event(level, message, **kwargs):
    extra = {"extra" : kwargs}
    if level == "info":
        logger.info(message, extra=extra)
    elif level == "warning":
        logger.warning(message, extra=extra)
    elif level == "error":
        logger.error(message, extra=extra)
    elif level == "debug":
        logger.debug(message, extra=extra)