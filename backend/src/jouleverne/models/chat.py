from typing import Any

from pydantic import BaseModel


class CodeInterpreterFile(BaseModel):
    """A file to send to Bedrock Code Interpreter."""

    name: str
    media_type: str
    data: str  # base64-encoded


class Capabilities(BaseModel):
    """Explicit capability grant for "own choice" mode.

    When present, the agent is composed from exactly these capabilities:
    - static: capability keys (e.g. "kb_search", "aramis", "web_search",
      "code_interpreter") matching the agent's CAPABILITY_REGISTRY.
    - kb_ids: specific Knowledge Base IDs to attach (validated agent-side).
    """

    static: list[str] = []
    kb_ids: list[str] = []


class CodeInterpreterFileRef(BaseModel):
    """A reference to a Code Interpreter file stored server-side.

    Sent instead of the file bytes: the agent loads it from S3 on demand via
    load_session_file_into_sandbox(file_id).
    """

    file_id: str
    name: str
    media_type: str = ""


class ChatRequest(BaseModel):
    """Incoming chat message from the frontend."""

    message: str
    session_id: str
    web_search: bool = False
    locale: str = "de"
    session_attributes: dict[str, str] | None = None
    files: list[CodeInterpreterFile] | None = None
    file_refs: list[CodeInterpreterFileRef] | None = None
    agent_type: str = "default"
    specific_kb_id: str | None = None
    capabilities: Capabilities | None = None


class TokenEvent(BaseModel):
    """A streamed text chunk from the agent."""

    text: str


class TraceEvent(BaseModel):
    """A reasoning/trace step from the agent."""

    label: str
    detail: str | None = None
    tool: str | None = None


class ModelEvent(BaseModel):
    """Which model the agent selected to answer this request."""

    tier: str = ""
    model_id: str = ""
      
      
class ConfirmationEvent(BaseModel):
    """A change the agent wants to make and that needs the user's confirmation.

    The UI shows it as a card with Confirm / Cancel buttons. `token` identifies the
    plan; the Confirm button sends it back inside the user's message.
    """

    tool: str = ""
    planned_action: str
    arguments: dict[str, Any] = {}
    token: str


class CitationEvent(BaseModel):
    """A source citation returned by the agent."""

    source: str
    text: str
    source_type: str = ""
