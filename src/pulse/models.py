from datetime import datetime

from pydantic import BaseModel, Field


class Properties(BaseModel):
    mag: float
    place: str
    time: datetime  # USGS sends epoch milliseconds; pydantic converts them


class Quake(BaseModel):
    id: str
    properties: Properties


class Feed(BaseModel):
    # Raw dicts, so one bad record cannot reject the whole feed
    features: list[dict] = Field(...)
