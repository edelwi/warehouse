from pydantic import BaseModel, ConfigDict


class Event(BaseModel):
    event_type: str = "event"
    model_config = ConfigDict(
        frozen=True,
    )
