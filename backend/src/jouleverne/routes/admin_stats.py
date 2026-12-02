"""Admin API for the usage statistics page (restricted by e-mail)."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Request

from ..config import settings
from ..services import usage_stats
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
