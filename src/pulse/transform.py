import logging

from pydantic import ValidationError

from .models import Quake

log = logging.getLogger(__name__)


def parse(records: list[dict]) -> tuple[list[Quake], int]:
    """Return valid quakes, strongest first, and the number of records skipped."""
    quakes, skipped = [], 0
    for record in records:
        try:
            quakes.append(Quake.model_validate(record))
        except ValidationError as exc:
            skipped += 1
            log.debug("skipped record: %s", exc)
    quakes.sort(key=lambda q: q.properties.mag, reverse=True)
    return quakes, skipped
