import json
import logging
from datetime import datetime, timezone

class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {"timestamp": datetime.fromtimestamp(record.created, timezone.utc).isoformat(), "level": record.levelname, "logger": record.name, "message": record.getMessage()}
        for key in ("request_id", "method", "path", "status_code", "service"):
            value = getattr(record, key, None)
            if value is not None: payload[key] = value
        if record.exc_info: payload["exception_type"] = record.exc_info[0].__name__
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

def configure_logging(level="INFO"):
    root = logging.getLogger()
    if not any(getattr(h, "_bentech_json", False) for h in root.handlers):
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        handler._bentech_json = True
        root.addHandler(handler)
    root.setLevel(level.upper())

def get_logger(name):
    return logging.getLogger(name)
