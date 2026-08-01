import logging
import os
import sys
from logging.handlers import RotatingFileHandler
import contextvars

# Variabel konteks aman untuk async/await
correlation_id_var = contextvars.ContextVar("correlation_id", default="SYSTEM")

class CorrelationIdFilter(logging.Filter):
    """Filter untuk menyuntikkan correlation_id ke setiap log."""
    def filter(self, record):
        record.correlation_id = correlation_id_var.get()
        return True

class CustomFormatter(logging.Formatter):
    def format(self, record):
        if not hasattr(record, 'correlation_id'):
            record.correlation_id = correlation_id_var.get() # Ensure it's set even if filter was missed
        return super().format(record)

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_FILE = os.getenv("LOG_FILE", "app.log")
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 5


def setup_logging() -> logging.Logger:
    root = logging.getLogger()
    root.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))

    # Tambahkan filter ke root logger
    root.addFilter(CorrelationIdFilter())

    # Update format untuk memasukkan correlation_id
    fmt = CustomFormatter( # Use CustomFormatter
        "%(asctime)s | [%(correlation_id)s] | %(name)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    root.addHandler(console)

    # Rotating file
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=LOG_MAX_BYTES, backupCount=LOG_BACKUP_COUNT, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)
    root.addHandler(file_handler)

    return logging.getLogger("mountain_ai")


logger = setup_logging()