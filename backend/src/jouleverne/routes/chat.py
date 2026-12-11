"""Chat endpoint — streams agent responses via SSE."""

import base64

from fastapi import APIRouter, Request, Depends, HTTPException
from sse_starlette.sse import EventSourceResponse

from ..models.chat import ChatRequest
from ..services.agent import stream_agent_response
from ..services.security import (
    limiter,
    verify_cognito_auth,
    extract_user_email,
    extract_user_sub,
    is_superset_user,
)
from ..services import conversations as convo
from ..services import kb_instructions
from ..services import prompt_overrides as prompt_overrides_service
from .kbs import get_prefix_for_kb
from ..services.usage import log_usage
from ..config import settings

router = APIRouter(prefix="/v1", tags=["chat"])

# Exclusive agent mode: the agent gets ONLY the Superset MCP tools and its own
# prompt. Restricted to SUPERSET_ALLOWED_EMAILS because the tools can modify
# Superset.
SUPERSET_AGENT_TYPE = "superset"


@router.get("/superset/access")
@limiter.limit(settings.RATE_LIMIT)
def superset_access(
    request: Request,
    _auth: None = Depends(verify_cognito_auth),
):
    """Tell the UI whether to offer the Superset mode. Never raises 403."""
    return {"allowed": is_superset_user(request)}


def _build_agent_files(body: ChatRequest) -> list[dict] | None:
    """Convert frontend file payloads to Bedrock sessionState.files format."""
    if not body.files:
        return None
    agent_files = []
    for f in body.files:
        agent_files.append({
            "name": f.name,
            "source": {
                "sourceType": "BYTE_CONTENT",
                "byteContent": {
                    "data": base64.b64decode(f.data),
                    "mediaType": f.media_type,
                },
            },
            "useCase": "CODE_INTERPRETER",
        })
    return agent_files


@router.post("/chat")
@limiter.limit(settings.RATE_LIMIT)
async def chat(
    request: Request,
    body: ChatRequest,
    _auth: None = Depends(verify_cognito_auth),
):
    """Stream agent response as Server-Sent Events.

    Event types:
    - token: text chunk from the agent
    - trace: reasoning/tool call step
    - citation: source reference
    - done: stream complete
    - error: something went wrong
    """
    superset_mode = body.agent_type == SUPERSET_AGENT_TYPE
    if superset_mode and not is_superset_user(request):
        raise HTTPException(status_code=403, detail="Access denied: not allowed to use Superset")
    if superset_mode:
        # Exclusive mode: ignore everything else the client sent so nothing can
        # be combined with the Superset tools (also enforced agent-side).
        body = body.model_copy(
            update={
                "web_search": False,
                "specific_kb_id": None,
                "capabilities": None,
                "files": None,
                "file_refs": None,
                "session_attributes": None,
            }
        )

    log_usage(extract_user_email(request), locale=body.locale, web_search=body.web_search)

    # Pseudonymous user id scopes the agent's stored transcript to the person.
    # None in local dev (no ALB headers) => agent uses the legacy un-scoped
    # layout, so chat keeps working without an identity.
    user_id = extract_user_sub(request)

    # Honour the save opt-in: when the user has NOT opted in, the agent stores
    # the transcript in the short-lived ephemeral prefix (full in-session memory
    # preserved, but cleaned up within a day). Unknown user => treat as opt-out.
    save_history = bool(user_id) and convo.get_save_enabled(user_id)

    agent_files = _build_agent_files(body)
    file_refs = [r.model_dump() for r in body.file_refs] if body.file_refs else None
    # Instructions for the selected specific KB(s). Only known KB ids are read.
    selected_kb_ids = list(body.capabilities.kb_ids) if body.capabilities else []
    if body.specific_kb_id:
        selected_kb_ids.append(body.specific_kb_id)
    selected_kb_ids = [k for k in selected_kb_ids if get_prefix_for_kb(k) is not None]
    kb_instr = kb_instructions.get_instructions_for(selected_kb_ids) if selected_kb_ids else None
    # Admin-edited prompt overrides (global, cached for a few seconds).
    prompt_overrides = prompt_overrides_service.get_overrides() or None

    def event_generator():
        for event_type, data in stream_agent_response(
            message=body.message,
            session_id=body.session_id,
            user_id=user_id,
            save_history=save_history,
            web_search=body.web_search,
            agent_type=body.agent_type,
            specific_kb_id=body.specific_kb_id,
            capabilities=body.capabilities.model_dump() if body.capabilities else None,
            locale=body.locale,
            session_attributes=body.session_attributes,
            files=agent_files,
            file_refs=file_refs,
            kb_instructions=kb_instr,
            prompt_overrides=prompt_overrides,
        ):
            yield {"event": event_type, "data": data}

    return EventSourceResponse(event_generator())
