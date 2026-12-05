import json
import logging
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent / "app.log"


class JSONFormatter(logging.Formatter):
    """Format log records as structured JSON."""

    def format(self, record):
        log_entry = {
            "timestamp": datetime.fromtimestamp(
                record.created, timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        optional_fields = [
            "event",
            "endpoint",
            "username",
            "attempt",
            "duration_ms",
            "status_code",
            "outcome",
            "successful_count",
            "failed_count",
            "error",
        ]

        for field in optional_fields:
            value = getattr(record, field, None)
            if value is not None:
                log_entry[field] = value

        return json.dumps(log_entry)


def configure_logging():
    """Configure the shared ClientBridge file logger."""

    logger = logging.getLogger("clientbridge")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Avoid adding duplicate handlers during Streamlit reruns.
    for handler in logger.handlers:
        if isinstance(handler, logging.FileHandler):
            if Path(handler.baseFilename) == LOG_FILE:
                return logger

    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8",
    )
    file_handler.setFormatter(JSONFormatter())

    logger.addHandler(file_handler)

    return logger
