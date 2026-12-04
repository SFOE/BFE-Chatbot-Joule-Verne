"""Usage activity per week, user and Abteilung / Sektion.

Two objects in the feedback bucket:

* ``reports/usage/people/people.csv`` - the people list (``Kürzel;Name;Vorname;
  Abteilung;Sektion``) uploaded on the stats page. Only the usage-report Lambda
  reads it; the backend never returns it.
* ``reports/usage/usage_users.csv`` - written by the usage-report Lambda. Columns
  ``year,week,user,abteilung,sektion,events``: one row per week and anonymous user
  number (no e-mail addresses). Abteilung/Sektion are empty for people who are not
  in the list. The frontend derives all statistics for a chosen time range from it.
"""

import csv
import io
import json
import logging
import threading
import time

from botocore.exceptions import ClientError

from ..config import settings
from .clients import lambda_client, s3_client

logger = logging.getLogger(__name__)

PEOPLE_KEY = "reports/usage/people/people.csv"
ACTIVITY_KEY = "reports/usage/usage_users.csv"

MAX_PEOPLE_BYTES = 1_000_000
REQUIRED_COLUMNS = ("Name", "Vorname", "Abteilung", "Sektion")

_TTL_SECONDS = 300
_lock = threading.Lock()
_cache: tuple[float, dict] | None = None

# Without s3:ListBucket S3 answers a missing object with 403 instead of 404.
_MISSING_CODES = ("NoSuchKey", "404", "AccessDenied", "403")


class InvalidPeopleList(ValueError):
    """The uploaded CSV is not a usable people list."""


def is_configured() -> bool:
    return bool(settings.FEEDBACK_BUCKET)


def _to_int(value: str | None) -> int:
    try:
        return int((value or "").strip())
    except ValueError:
        return 0


def validate_people_csv(text: str) -> int:
    """Return the number of people in the list or raise InvalidPeopleList."""
    if len(text.encode("utf-8")) > MAX_PEOPLE_BYTES:
        raise InvalidPeopleList("too_large")
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")), delimiter=";")
    missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
    if missing:
        raise InvalidPeopleList("missing_columns:" + ",".join(missing))
    count = sum(1 for r in reader if (r.get("Name") or r.get("Vorname") or "").strip())
    if count == 0:
        raise InvalidPeopleList("empty")
    return count


def save_people(text: str) -> int:
    """Validate and store the people list. Returns the number of people."""
    count = validate_people_csv(text)
    s3_client.put_object(
        Bucket=settings.FEEDBACK_BUCKET,
        Key=PEOPLE_KEY,
        Body=text.lstrip("\ufeff").encode("utf-8"),
        ContentType="text/csv",
    )
    clear_cache()
    return count


def trigger_recompute() -> bool:
    """Ask the usage-report Lambda to rebuild the org statistics (fire and forget)."""
    if not settings.USAGE_REPORT_LAMBDA:
        return False
    try:
        lambda_client.invoke(
            FunctionName=settings.USAGE_REPORT_LAMBDA,
            InvocationType="Event",
            Payload=json.dumps({"org_only": True}).encode("utf-8"),
        )
        return True
    except Exception:
        logger.exception("Could not trigger the usage-report Lambda")
        return False


def parse_activity_csv(text: str) -> dict:
    """Parse usage_users.csv into compact rows
    [year, week, user, abteilung, sektion, events]."""
    rows: list[list] = []
    for row in csv.DictReader(io.StringIO(text)):
        year, week = (row.get("year") or "").strip(), (row.get("week") or "").strip()
        if not (year.isdigit() and week.isdigit()):
            continue
        rows.append(
            [
                int(year),
                int(week),
                _to_int(row.get("user")),
                (row.get("abteilung") or "").strip(),
                (row.get("sektion") or "").strip(),
                _to_int(row.get("events")),
            ]
        )
    return {"rows": rows}


def _read_activity() -> dict:
    try:
        obj = s3_client.get_object(Bucket=settings.FEEDBACK_BUCKET, Key=ACTIVITY_KEY)
    except ClientError as e:
        if e.response.get("Error", {}).get("Code") in _MISSING_CODES:
            return {"rows": []}
        raise
    return parse_activity_csv(obj["Body"].read().decode("utf-8"))


def get_activity() -> dict:
    """Cached activity rows (empty until the Lambda has produced them)."""
    global _cache
    now = time.monotonic()
    with _lock:
        cached = _cache
    if cached and now - cached[0] < _TTL_SECONDS:
        return cached[1]
    activity = _read_activity()
    with _lock:
        _cache = (now, activity)
    return activity


def clear_cache() -> None:
    global _cache
    with _lock:
        _cache = None
