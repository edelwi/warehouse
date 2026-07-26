from datetime import datetime
from typing import Any

from app.events.base import Event


class DeadLetterEvent(Event):
    event_type: str = "dead_letter"

    original_topic: str
    partition_key: str
    error_type: str
    error_message: str
    failed_at: datetime
    payload: dict[str, Any]
