import asyncio

import httpx
import pytest

from pulse.client import FetchError, fetch_feed
from pulse.report import to_markdown
from pulse.transform import parse

GOOD = {"id": "a", "properties": {"mag": 4.2, "place": "A | B", "time": 1700000000000}}
BAD = {"id": "b", "properties": {"mag": None, "place": "x", "time": 1700000000000}}


async def no_sleep(_):
    pass


def fetch(responses):
    queue = iter(responses)

    async def go():
        transport = httpx.MockTransport(lambda request: next(queue))
        async with httpx.AsyncClient(transport=transport) as client:
            return await fetch_feed(client, "day", sleep=no_sleep)

    return asyncio.run(go())


def test_retries_after_rate_limit():
    feed = fetch([httpx.Response(429), httpx.Response(200, json={"features": [GOOD]})])
    assert feed.features == [GOOD]


def test_does_not_retry_404():
    # Only one response is queued, so a retry would raise StopIteration
    with pytest.raises(FetchError, match="404"):
        fetch([httpx.Response(404)])


def test_gives_up_after_repeated_errors():
    with pytest.raises(FetchError, match="503"):
        fetch([httpx.Response(503)] * 4)


def test_skips_invalid_records_and_reports():
    quakes, skipped = parse([GOOD, BAD])
    assert (len(quakes), skipped) == (1, 1)
    assert "A \\| B" in to_markdown(quakes, skipped)
