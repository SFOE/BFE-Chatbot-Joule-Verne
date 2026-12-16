"""Admin API for the usage statistics page (restricted by e-mail)."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from ..config import settings
from ..services import usage_org, usage_stats
from ..services.security import (
    is_stats_admin,
    limiter,
    verify_cognito_auth,
    verify_stats_admin,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1/admin/stats", tags=["admin-stats"])


@router.get("/access")
@limiter.limit(settings.RATE_LIMIT)
def stats_admin_access(
    request: Request,
    _auth: None = Depends(verify_cognito_auth),
):
    """Tell the UI whether to show the stats link. Never raises 403."""
    return {"allowed": is_stats_admin(request)}


@router.get("/usage")
@limiter.limit(settings.RATE_LIMIT)
def get_usage_stats(
    request: Request,
    _auth: None = Depends(verify_cognito_auth),
    _admin: str = Depends(verify_stats_admin),
):
    """Weekly events / unique users / new users plus totals (no e-mail addresses)."""
    if not usage_stats.is_configured():
        raise HTTPException(status_code=500, detail="Statistics storage is not configured.")
    try:
        return usage_stats.get_stats()
    except Exception:
        logger.exception("Failed to load usage statistics")
        raise HTTPException(status_code=502, detail="Could not load usage statistics.")


@router.get("/activity")
@limiter.limit(settings.RATE_LIMIT)
def get_activity(
    request: Request,
    _auth: None = Depends(verify_cognito_auth),
    _admin: str = Depends(verify_stats_admin),
):
    """Events per week and anonymous user with Abteilung/Sektion (no e-mail addresses).

    Rows are [year, week, user, abteilung, sektion, events]; the page computes all
    statistics for the selected time range from them.
    """
    if not usage_org.is_configured():
        raise HTTPException(status_code=500, detail="Statistics storage is not configured.")
    try:
        return usage_org.get_activity()
    except Exception:
        logger.exception("Failed to load the usage activity")
        raise HTTPException(status_code=502, detail="Could not load statistics.")


class PeopleBody(BaseModel):
    csv_text: str


@router.put("/people")
@limiter.limit(settings.RATE_LIMIT)
def upload_people(
    request: Request,
    body: PeopleBody,
    _auth: None = Depends(verify_cognito_auth),
    _admin: str = Depends(verify_stats_admin),
):
    """Store the people list (Kürzel;Name;Vorname;Abteilung;Sektion) used by the Lambda."""
    if not usage_org.is_configured():
        raise HTTPException(status_code=500, detail="Statistics storage is not configured.")
    try:
        count = usage_org.save_people(body.csv_text)
    except usage_org.InvalidPeopleList as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        logger.exception("Failed to store the people list")
        raise HTTPException(status_code=502, detail="Could not store the people list.")
    # The rebuild is optional: without it the weekly run picks the list up.
    return {"people": count, "recompute_started": usage_org.trigger_recompute()}
