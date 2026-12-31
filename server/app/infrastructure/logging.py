"""Structured logs: one JSON object per line (10.7).

Personal data is never logged, and values are passed in extra= and never put into the message.
As a second guard, any field whose name looks personal is written as ***, also inside nested
values, and an error is logged by its type and stack, without its message.
"""

import json
import logging
import sys
import traceback
from datetime import datetime

from app.application.clock import ISRAEL

# a field whose name holds one of these, in any case, is hidden. identity covers
# identity_number and identityNumber (6.3, Staff)
SENSITIVE = (
    "identity",
    "id_number",
    "name",
    "birth",
    "phone",
    "email",
    "address",
    "bank",
    "account",
    "iban",
    "reason",
    "note",
    "comment",
    "password",
    "token",
)
HIDDEN = "***"
# the fields every LogRecord has. anything else came from extra=
# color_message: uvicorn repeats its message with terminal colors
_STANDARD = set(vars(logging.LogRecord("", 0, "", 0, "", None, None))) | {
    "message",
    "taskName",
    "color_message",
}


def _hide(key: str, value: object) -> object:
    if any(s in key.lower() for s in SENSITIVE):
        return HIDDEN
    if isinstance(value, dict):
        return {str(k): _hide(str(k), v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_hide(key, v) for v in value]
    return value


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        line: dict[str, object] = {
            # when the line was written, not a business date, so it does not come from Clock
            "time": datetime.fromtimestamp(record.created, ISRAEL).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in vars(record).items():
            if key not in _STANDARD:
                line[key] = _hide(key, value)
        if record.exc_info and record.exc_info[1] is not None:
            exc = record.exc_info[1]
            line["error"] = type(exc).__name__
            line["stack"] = "".join(traceback.format_tb(exc.__traceback__))
        return json.dumps(line, ensure_ascii=False, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Sends every log of the process to stdout as JSON. Safe to call more than once."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)
    # uvicorn writes its own lines with the full address, which may hold personal data.
    # the api writes one line per request by its route instead
    for name in ("uvicorn", "uvicorn.error"):
        logging.getLogger(name).handlers = []
        logging.getLogger(name).propagate = True
    logging.getLogger("uvicorn.access").disabled = True
