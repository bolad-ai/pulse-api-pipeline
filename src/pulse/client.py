import asyncio

import httpx

from .models import Feed

BASE_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary"
RETRY_STATUSES = {429, 500, 502, 503, 504}


class FetchError(Exception):
    pass


def _delay(response: httpx.Response | None, attempt: int) -> float:
    header = response.headers.get("Retry-After", "") if response is not None else ""
    seconds = float(header) if header.isdecimal() else 2.0**attempt
    return min(seconds, 60.0)


async def fetch_feed(
    client: httpx.AsyncClient, window: str, attempts: int = 4, sleep=asyncio.sleep
) -> Feed:
    url = f"{BASE_URL}/all_{window}.geojson"
    for attempt in range(attempts):
        response = None
        try:
            response = await client.get(url)
        except httpx.TransportError as exc:
            reason = type(exc).__name__
        else:
            if response.is_success:
                try:
                    return Feed.model_validate_json(response.content)
                except ValueError as exc:
                    raise FetchError(f"unexpected response shape: {exc}") from exc
            reason = f"HTTP {response.status_code}"
            if response.status_code not in RETRY_STATUSES:
                break
        if attempt < attempts - 1:
            await sleep(_delay(response, attempt))
    raise FetchError(f"could not fetch {url}: {reason}")
