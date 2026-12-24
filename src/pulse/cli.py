import argparse
import asyncio
import sys
from pathlib import Path

import httpx

from .client import FetchError, fetch_feed
from .report import to_markdown
from .transform import parse


async def run(window: str, output: Path) -> None:
    async with httpx.AsyncClient(timeout=10) as client:
        feed = await fetch_feed(client, window)
    output.write_text(to_markdown(*parse(feed.features)), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(prog="pulse", description="Summarise recent earthquakes")
    parser.add_argument("--window", choices=["hour", "day", "week"], default="day")
    parser.add_argument("--output", type=Path, default=Path("report.md"))
    args = parser.parse_args()
    try:
        asyncio.run(run(args.window, args.output))
    except (FetchError, OSError) as exc:
        sys.exit(f"error: {exc}")
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
