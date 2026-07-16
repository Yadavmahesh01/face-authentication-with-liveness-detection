import logging 
import os
from app.core.config import settings

log_path = settings.LOG_PATH
if os.path.isabs(log_path):
    abs_log_path = log_path
else:
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    abs_log_path = os.path.abspath(os.path.join(project_root, log_path))

log_dir = os.path.dirname(abs_log_path)
os.makedirs(log_dir, exist_ok=True)

def get_logger(name: str):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        file_handler = logging.FileHandler(
            abs_log_path
        )

        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
