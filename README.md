# pulse-api-pipeline
Async Python CLI tool that ingests live REST API data, validates JSON with Pydantic, and exports clean summary reports.

Data source: the USGS earthquake GeoJSON feed (no API key needed).

## Usage
```bash
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pulse --window day --output report.md
pytest
```

## Design decisions
- Retries 429, 5xx and network errors with exponential backoff, honouring `Retry-After` in seconds (capped at 60).
- Validates records one at a time, so a bad record is counted and skipped.
- Tests use `httpx.MockTransport` and never call the live API.
