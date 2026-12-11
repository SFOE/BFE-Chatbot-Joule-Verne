"""Weekly usage statistics — read the aggregated CSV written by the usage-report Lambda.

The Lambda writes ``reports/usage/usage_stats.csv`` to the feedback bucket with
the columns ``year,week,events,unique_users,new_users``. One row per ISO week
(weeks without usage are listed with 0) and a final row with ``year == "total"``.

Only this aggregated file is read here. It contains no e-mail addresses.
"""

import csv
import io
import logging
import threading
import time

from botocore.exceptions import ClientError

from ..config import settings
from .clients import s3_client

logger = logging.getLogger(__name__)

STATS_KEY = "reports/usage/usage_stats.csv"

# The data changes once a week, so a few minutes of caching is plenty.
_TTL_SECONDS = 300

_lock = threading.Lock()
_cache: tuple[float, dict] | None = None


def is_configured() -> bool:
    return bool(settings.FEEDBACK_BUCKET)


def _to_int(value: str | None) -> int:
    try:
        return int((value or "").strip())
    except ValueError:
        return 0


def parse_stats_csv(text: str) -> dict:
    """Parse usage_stats.csv into {"weeks": [...], "total": {...} | None}."""
    weeks: list[dict] = []
    total: dict | None = None
    for row in csv.DictReader(io.StringIO(text)):
        year = (row.get("year") or "").strip()
        values = {
            "events": _to_int(row.get("events")),
            "unique_users": _to_int(row.get("unique_users")),
            "new_users": _to_int(row.get("new_users")),
        }
        if year == "total":
            total = values
        elif year.isdigit() and (row.get("week") or "").strip().isdigit():
            weeks.append({"year": int(year), "week": int(row["week"]), **values})
    weeks.sort(key=lambda w: (w["year"], w["week"]))
    return {"weeks": weeks, "total": total}


def _read_stats() -> dict:
    """Read and parse the CSV. A missing file (Lambda has not run yet) is empty."""
    try:
        obj = s3_client.get_object(Bucket=settings.FEEDBACK_BUCKET, Key=STATS_KEY)
    except ClientError as e:
        if e.response.get("Error", {}).get("Code") in ("NoSuchKey", "404"):
            return {"weeks": [], "total": None}
        raise
    return parse_stats_csv(obj["Body"].read().decode("utf-8"))


def get_stats() -> dict:
    """Cached usage statistics. Raises on S3 errors other than 'not found'."""
    global _cache
    now = time.monotonic()
    with _lock:
        cached = _cache
    if cached and now - cached[0] < _TTL_SECONDS:
        return cached[1]
    stats = _read_stats()
    with _lock:
        _cache = (now, stats)
    return stats


def clear_cache() -> None:
    global _cache
    with _lock:
        _cache = None
