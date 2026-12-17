"""AgentCore Runtime interaction — invoke and stream responses."""

import base64
import json
import logging
from collections.abc import Generator

from ..config import settings
from .clients import agentcore_client
from ..models.chat import TokenEvent, TraceEvent, CitationEvent, ModelEvent, ConfirmationEvent

# Parse KB display names from config
# Format: "id1:DE_Name|FR_Name|IT_Name|EN_Name, id2:DE|FR|IT|EN"
# Or simple (German-only): "id1:Name1,id2:Name2"
_kb_names: dict[str, dict[str, str]] = {}
for pair in settings.KB_DISPLAY_NAMES.split(","):
    pair = pair.strip()
    if ":" in pair:
        kb_id, names_str = pair.split(":", 1)
        parts = names_str.strip().split("|")
        if len(parts) == 4:
            _kb_names[kb_id.strip()] = {
                "de": parts[0].strip(),
                "fr": parts[1].strip(),
                "it": parts[2].strip(),
                "en": parts[3].strip(),
            }
        else:
            # Single name — use for all locales
            name = names_str.strip()
            _kb_names[kb_id.strip()] = {"de": name, "fr": name, "it": name, "en": name}


def _kb_display_name(kb_id: str, locale: str = "de") -> str:
    """Return a human-friendly name for a knowledge base ID."""
    if kb_id in _kb_names:
        return _kb_names[kb_id].get(locale, _kb_names[kb_id].get("de", kb_id))
    # Map human-readable tool parameter values to localized names
    _readable_names: dict[str, dict[str, str]] = {
        "documents": {
            "de": "BFE-Dokumente",
            "fr": "Documents OFEN",
            "it": "Documenti UFE",
            "en": "SFOE Documents",
        },
        "website": {
            "de": "BFE-Website",
            "fr": "Site web OFEN",
            "it": "Sito web UFE",
            "en": "SFOE Website",
        },
        "legislation": {
            "de": "Gesetzgebung (Fedlex)",
            "fr": "Législation (Fedlex)",
            "it": "Legislazione (Fedlex)",
            "en": "Legislation (Fedlex)",
        },
        "all": {
            "de": "Alle Wissensdatenbanken",
            "fr": "Toutes les bases de connaissances",
            "it": "Tutte le basi di conoscenza",
            "en": "All knowledge bases",
        },
    }
    if kb_id in _readable_names:
        return _readable_names[kb_id].get(locale, _readable_names[kb_id].get("de", kb_id))
    # Fallback name per locale
    _fallback_names = {
        "de": "BFE-Wissensdatenbank",
        "fr": "Base de connaissances OFEN",
        "it": "Base di conoscenze UFE",
        "en": "SFOE knowledge base",
    }
    return _fallback_names.get(locale, _fallback_names["de"])


# ---------------------------------------------------------------------------
# Trace label translations
# ---------------------------------------------------------------------------
_TRACE_LABELS: dict[str, dict[str, str]] = {
    "analyzing_question": {
        "de": "Analysiere Frage...",
        "fr": "Analyse de la question...",
        "it": "Analisi della domanda...",
        "en": "Analyzing question...",
    },
    "reasoning": {
        "de": "Überlegung",
        "fr": "Réflexion",
        "it": "Riflessione",
        "en": "Reasoning",
    },
    "searching_kb": {
        "de": "{kb_name} wird durchsucht",
        "fr": "Recherche dans {kb_name}",
        "it": "Ricerca in {kb_name}",
        "en": "Searching {kb_name}",
    },
    "query_prefix": {
        "de": "Abfrage: {text}",
        "fr": "Requête : {text}",
        "it": "Query: {text}",
        "en": "Query: {text}",
    },
    "calling": {
        "de": "Aufruf: {name}",
        "fr": "Appel : {name}",
        "it": "Chiamata: {name}",
        "en": "Calling: {name}",
    },
    "action_detail": {
        "de": "Aktion: {name}\nAPI-Pfad: {path}",
        "fr": "Action : {name}\nChemin API : {path}",
        "it": "Azione: {name}\nPercorso API: {path}",
        "en": "Action: {name}\nAPI path: {path}",
    },
    "action_detail_short": {
        "de": "Aktion: {name}",
        "fr": "Action : {name}",
        "it": "Azione: {name}",
        "en": "Action: {name}",
    },
    "code_interpreter_error": {
        "de": "Code Interpreter Fehler",
        "fr": "Erreur Code Interpreter",
        "it": "Errore Code Interpreter",
        "en": "Code Interpreter Error",
    },
    "code_interpreter": {
        "de": "Code Interpreter",
        "fr": "Code Interpreter",
        "it": "Code Interpreter",
        "en": "Code Interpreter",
    },
    "code_executed": {
        "de": "Code ausgeführt",
        "fr": "Code exécuté",
        "it": "Codice eseguito",
        "en": "Code executed",
    },
    "error": {
        "de": "Fehler",
        "fr": "Erreur",
        "it": "Errore",
        "en": "Error",
    },
    "unknown_error": {
        "de": "Unbekannter Fehler",
        "fr": "Erreur inconnue",
        "it": "Errore sconosciuto",
        "en": "Unknown error",
    },
    "results_found": {
        "de": "{kb_name}: {count} Ergebnis(se) gefunden",
        "fr": "{kb_name}: {count} résultat(s) trouvé(s)",
        "it": "{kb_name}: {count} risultato/i trovato/i",
        "en": "{kb_name}: {count} result(s) found",
    },
    "results_found_generic": {
        "de": "{count} Ergebnis(se) gefunden",
        "fr": "{count} résultat(s) trouvé(s)",
        "it": "{count} risultato/i trovato/i",
        "en": "{count} result(s) found",
    },
    "result_received": {
        "de": "{kb_name}: Ergebnis erhalten",
        "fr": "{kb_name}: Résultat reçu",
        "it": "{kb_name}: Risultato ricevuto",
        "en": "{kb_name}: Result received",
    },
    "result_received_generic": {
        "de": "Ergebnis erhalten",
        "fr": "Résultat reçu",
        "it": "Risultato ricevuto",
        "en": "Result received",
    },
    "tool_kb_search": {
        "de": "Wissensdatenbank wird durchsucht...",
        "fr": "Recherche dans la base de connaissances...",
        "it": "Ricerca nella base di conoscenze...",
        "en": "Searching knowledge base...",
    },
    "tool_kb_documents": {
        "de": "BFE-Dokumente werden durchsucht...",
        "fr": "Recherche dans les documents OFEN...",
        "it": "Ricerca nei documenti UFE...",
        "en": "Searching SFOE documents...",
    },
    "tool_kb_website": {
        "de": "BFE-Website wird durchsucht...",
        "fr": "Recherche sur le site web OFEN...",
        "it": "Ricerca nel sito web UFE...",
        "en": "Searching SFOE website...",
    },
    "tool_kb_legislation": {
        "de": "Gesetzgebung wird durchsucht...",
        "fr": "Recherche dans la législation...",
        "it": "Ricerca nella legislazione...",
        "en": "Searching legislation...",
    },
    "tool_aramis_search": {
        "de": "ARAMIS wird durchsucht...",
        "fr": "Recherche dans ARAMIS...",
        "it": "Ricerca in ARAMIS...",
        "en": "Searching ARAMIS...",
    },
    "tool_aramis_details": {
        "de": "Projektdetails werden geladen...",
        "fr": "Chargement des détails du projet...",
        "it": "Caricamento dei dettagli del progetto...",
        "en": "Loading project details...",
    },
    "tool_web_search": {
        "de": "Websuche wird durchgeführt...",
        "fr": "Recherche web en cours...",
        "it": "Ricerca web in corso...",
        "en": "Performing web search...",
    },
    "tool_code_interpreter": {
        "de": "Code wird ausgeführt...",
        "fr": "Exécution du code...",
        "it": "Esecuzione del codice...",
        "en": "Executing code...",
    },
}


def _t(key: str, locale: str, **kwargs: str) -> str:
    """Get a translated trace label, with optional format parameters."""
    translations = _TRACE_LABELS.get(key, {})
    template = translations.get(locale, translations.get("de", key))
    return template.format(**kwargs) if kwargs else template

logger = logging.getLogger(__name__)

# Map tool names to translation keys for user-facing status labels
TOOL_LABEL_MAP: dict[str, str] = {
    "filtered_kb_search": "tool_kb_search",
    "documents_search": "tool_kb_documents",
    "website_search": "tool_kb_website",
    "legislation_search": "tool_kb_legislation",
    "aramis_search": "tool_aramis_search",
    "aramis_project_details": "tool_aramis_details",
    "web_search": "tool_web_search",
    "code_interpreter": "tool_code_interpreter",
}


def invoke_agent(
    message: str,
    session_id: str,
    *,
    user_id: str | None = None,
    save_history: bool = True,
    web_search: bool = False,
    agent_type: str = "default",
    specific_kb_id: str | None = None,
    capabilities: dict | None = None,
    session_attributes: dict[str, str] | None = None,
    files: list[dict] | None = None,
    file_refs: list[dict] | None = None,
    kb_instructions: dict[str, str] | None = None,
    prompt_overrides: dict[str, str] | None = None,
) -> dict:
    """Call AgentCore invoke_agent_runtime and return the raw streaming response.

    Args:
        message: User message text.
        session_id: Session identifier for conversation continuity.
        user_id: Pseudonymous user id (Cognito `sub`) scoping the stored
            transcript to the person. Omitted => legacy un-scoped layout.
        save_history: Whether the user opted in to persisting this chat. When
            False the agent writes to a short-lived ephemeral prefix (still
            keeps in-session memory). Defaults True.
        web_search: Whether to enable the web search tool.
        agent_type: Agent routing type ("default" or "specific").
        specific_kb_id: KB ID to use when agent_type is "specific".
        session_attributes: Dict with uploaded_document, document_name, context_mode.
        files: Code Interpreter files to upload to the sandbox before agent invocation.

    Returns:
        AgentCore Runtime streaming response dict.
    """
    payload: dict = {
        "prompt": message,
        "session_id": session_id,
        "enable_web_search": web_search,
    }

    # Forward the pseudonymous user id so the agent isolates the stored
    # transcript per person (sessions/<user_id>/). Never includes PII.
    if user_id:
        payload["user_id"] = user_id

    # Opt-out => agent stores the transcript in the short-lived ephemeral
    # prefix instead of the persistent one. Only sent when False to keep the
    # payload minimal and the default (persistent) behaviour implicit.
    if not save_history:
        payload["save_history"] = False

    # Explicit capabilities ("own choice" mode) take precedence over legacy
    # routing. The agent composes from exactly this grant.
    if capabilities is not None:
        payload["capabilities"] = capabilities

    # Specific KB routing (legacy)
    if agent_type != "default":
        payload["agent_type"] = agent_type
    if specific_kb_id:
        payload["specific_kb_id"] = specific_kb_id
    # Per-KB instructions maintained by KB writers; loaded server-side by the
    # chat route (never taken from the client) and appended to the agent prompt.
    if kb_instructions:
        payload["kb_instructions"] = kb_instructions
    # Admin-edited system prompt overrides ({part key: text}); loaded
    # server-side, never taken from the client.
    if prompt_overrides:
        payload["prompt_overrides"] = prompt_overrides

    # Document context (replaces Classic's sessionState.promptSessionAttributes)
    if session_attributes:
        if "uploaded_document" in session_attributes:
            payload["uploaded_document"] = session_attributes["uploaded_document"]
        if "document_name" in session_attributes:
            payload["document_name"] = session_attributes["document_name"]
        if "context_mode" in session_attributes:
            payload["context_mode"] = session_attributes["context_mode"]
        # Metadata block describing indexed ("teilweise") documents whose text
        # is not inlined, so the agent knows they exist and to search them.
        if session_attributes.get("document_summary"):
            payload["document_summary"] = session_attributes["document_summary"]

    # Code Interpreter files. Prefer the reference approach: when file_refs are
    # given, send only {file_id, name, media_type} and let the agent load each
    # from S3 on demand (load_session_file_into_sandbox). Fall back to shipping
    # base64 bytes when no refs are available (e.g. no identity/persistence).
    if file_refs:
        payload["code_interpreter_file_refs"] = file_refs
    elif files:
        payload["code_interpreter_files"] = [
            {
                "name": f["name"],
                "media_type": f["source"]["byteContent"]["mediaType"],
                "data": base64.b64encode(f["source"]["byteContent"]["data"]).decode("ascii"),
            }
            for f in files
        ]

    return agentcore_client.invoke_agent_runtime(
        agentRuntimeArn=settings.AGENTCORE_RUNTIME_ARN,
        payload=json.dumps(payload).encode("utf-8"),
    )


def stream_agent_response(
    message: str,
    session_id: str,
    *,
    user_id: str | None = None,
    save_history: bool = True,
    web_search: bool = False,
    agent_type: str = "default",
    specific_kb_id: str | None = None,
    capabilities: dict | None = None,
    locale: str = "de",
    session_attributes: dict[str, str] | None = None,
    files: list[dict] | None = None,
    file_refs: list[dict] | None = None,
    kb_instructions: dict[str, str] | None = None,
    prompt_overrides: dict[str, str] | None = None,
) -> Generator[tuple[str, str], None, None]:
    """Invoke the agent and yield (event_type, json_data) tuples.

    Event types: "token", "trace", "citation", "done", "error"

    The AgentCore runtime streams chunks that are either:
    - JSON objects with a "type" field (trace events, citations)
    - Plain text (response tokens to display)
    """
    try:
        response = invoke_agent(
            message,
            session_id,
            user_id=user_id,
            save_history=save_history,
            web_search=web_search,
            agent_type=agent_type,
            specific_kb_id=specific_kb_id,
            capabilities=capabilities,
            session_attributes=session_attributes,
            files=files,
            file_refs=file_refs,
            kb_instructions=kb_instructions,
            prompt_overrides=prompt_overrides,
        )
    except Exception as e:
        logger.error("Failed to invoke agent: %s", e)
        yield "error", '{"detail": "Failed to invoke agent"}'
        return

    try:
        # AgentCore returns a StreamingBody in response["response"]
        stream = response.get("response")
        if stream is None:
            logger.error("No 'response' key in AgentCore response: %s", list(response.keys()))
            yield "error", '{"detail": "Invalid agent response format"}'
            return

        # Stream chunks incrementally so SSE events (tokens, citations, traces)
        # are forwarded to the frontend as soon as they arrive rather than
        # buffering the entire response first.
        buffer = ""
        chunk_size = 1024  # bytes per read iteration
        # Use incremental decoder to handle multi-byte UTF-8 characters
        # that may be split across chunk boundaries (e.g. ä, ö, ü, é)
        import codecs
        utf8_decoder = codecs.getincrementaldecoder("utf-8")("ignore")

        # StreamingBody supports iter_chunks(); fall back to reading all at once
        # if the method isn't available (defensive against API changes).
        if hasattr(stream, "iter_chunks"):
            chunk_iter = stream.iter_chunks(chunk_size=chunk_size)
        else:
            # Fallback: read everything and yield as a single "chunk"
            raw = stream.read()
            chunk_iter = [raw]

        for chunk in chunk_iter:
            if isinstance(chunk, bytes):
                chunk = utf8_decoder.decode(chunk, final=False)
            buffer += chunk

            # Process all complete messages currently in the buffer
            gen = _process_buffer(buffer, locale, final=False)
            try:
                while True:
                    event = next(gen)
                    yield event
            except StopIteration as e:
                # Generator return value is the remaining unprocessed buffer
                buffer = e.value if e.value else ""

        # Process any remaining content in the buffer (final flush)
        # Flush any remaining bytes in the incremental decoder
        remaining_decoded = utf8_decoder.decode(b"", final=True)
        if remaining_decoded:
            buffer += remaining_decoded
        if buffer.strip():
            gen = _process_buffer(buffer, locale, final=True)
            try:
                while True:
                    event = next(gen)
                    yield event
            except StopIteration:
                pass

    except Exception as e:
        logger.error("Error during agent stream: %s", e)
        yield "error", '{"detail": "Stream interrupted"}'
        return

    yield "done", "{}"


# ---------------------------------------------------------------------------
# JSON-aware SSE stream parsing helpers
# ---------------------------------------------------------------------------

def _extract_json_value(payload: str) -> tuple[object | None, str]:
    """Extract one complete JSON value from the start of a string.

    Returns (parsed_value, remaining_string) or (None, "") if incomplete.

    Handles: strings ("..."), objects ({...}), arrays ([...]), numbers,
    booleans, and null.
    """
    # Skip any leading whitespace
    i = 0
    while i < len(payload) and payload[i] in " \t\r\n":
        i += 1

    if i >= len(payload):
        return None, ""

    ch = payload[i]

    if ch == '"':
        # JSON string — find the closing quote, respecting escapes
        j = i + 1
        while j < len(payload):
            if payload[j] == '\\':
                j += 2  # skip escaped character
                continue
            if payload[j] == '"':
                # Found closing quote — extract the complete string
                raw = payload[i:j + 1]
                try:
                    value = json.loads(raw)
                    return value, payload[j + 1:]
                except json.JSONDecodeError:
                    return None, ""
            j += 1
        # No closing quote found — incomplete
        return None, ""

    elif ch == '{':
        # JSON object — find matching closing brace
        end = _find_balanced(payload, i, '{', '}')
        if end == -1:
            return None, ""
        raw = payload[i:end + 1]
        try:
            value = json.loads(raw)
            return value, payload[end + 1:]
        except json.JSONDecodeError:
            return None, ""

    elif ch == '[':
        # JSON array — find matching closing bracket
        end = _find_balanced(payload, i, '[', ']')
        if end == -1:
            return None, ""
        raw = payload[i:end + 1]
        try:
            value = json.loads(raw)
            return value, payload[end + 1:]
        except json.JSONDecodeError:
            return None, ""

    else:
        # Number, boolean, or null — read until we hit something that
        # can't be part of a primitive value
        j = i
        while j < len(payload) and payload[j] not in ' \t\r\n,}]':
            j += 1
        if j == i:
            return None, ""
        raw = payload[i:j]
        try:
            value = json.loads(raw)
            return value, payload[j:]
        except json.JSONDecodeError:
            return None, ""


def _find_balanced(s: str, start: int, open_ch: str, close_ch: str) -> int:
    """Find the index of the closing bracket/brace that balances s[start].

    Respects JSON string quoting (skips content inside double quotes).
    Returns -1 if not found (incomplete).
    """
    depth = 0
    i = start
    in_string = False
    while i < len(s):
        ch = s[i]
        if in_string:
            if ch == '\\':
                i += 2
                continue
            if ch == '"':
                in_string = False
        else:
            if ch == '"':
                in_string = True
            elif ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1


def _process_buffer(
    buffer: str, locale: str, final: bool = False
) -> Generator[tuple[str, str], None, str]:
    """Extract and yield all complete SSE messages from the buffer.

    Returns the remaining (unprocessed) buffer content via generator return.
    Usage: buffer = yield from _process_buffer(buffer, locale)

    When final=True, any remaining unparseable content is yielded as a token
    instead of being held in the buffer.

    Handles two formats:
    - SSE wrapped: data: <json_value>
    - Raw: <json_value> (newline-separated, no prefix)
    """
    while buffer:
        # Skip leading whitespace/newlines between messages
        stripped = buffer.lstrip(" \t\r\n")
        if not stripped:
            return ""

        # Determine if this message has an SSE "data:" prefix
        if stripped.startswith("data: "):
            payload = stripped[6:]
        elif stripped.startswith("data:"):
            payload = stripped[5:]
        else:
            # No "data:" prefix — try to parse as raw JSON value directly.
            # If that fails, it could be plain text up to the next newline.
            payload = stripped

        # Extract one complete JSON value
        json_value, remainder = _extract_json_value(payload)
        if json_value is None:
            # Could not parse JSON — check if there's a newline-delimited
            # plain text line we can yield as a token
            newline_idx = stripped.find("\n")
            if newline_idx != -1:
                # Yield the line up to the newline as plain text
                line = stripped[:newline_idx].strip()
                # Strip data: prefix from the line if present
                if line.startswith("data: "):
                    line = line[6:]
                elif line.startswith("data:"):
                    line = line[5:]
                if line:
                    logger.warning("Fallback: unparseable stream line (%d chars)", len(line))
                    evt = TokenEvent(text=line)
                    yield "token", evt.model_dump_json()
                buffer = stripped[newline_idx + 1:]
                continue
            elif final:
                # No more data coming — yield whatever is left as text
                text = stripped.strip()
                # Strip data: prefix if present
                if text.startswith("data: "):
                    text = text[6:]
                elif text.startswith("data:"):
                    text = text[5:]
                if text:
                    logger.warning("Fallback: unparseable final stream text (%d chars)", len(text))
                    evt = TokenEvent(text=text)
                    yield "token", evt.model_dump_json()
                return ""
            else:
                # Incomplete — wait for more data
                return stripped

        buffer = remainder

        # Unwrap double-encoded JSON: if the parsed value is a string that
        # is itself valid JSON (e.g. '{"type":"citations",...}'), parse it
        # again so _route_parsed_value receives the actual dict/list.
        if isinstance(json_value, str):
            try:
                inner = json.loads(json_value)
                if isinstance(inner, (dict, list)):
                    json_value = inner
            except (json.JSONDecodeError, ValueError):
                pass

        # Route the parsed value to the appropriate event type
        yield from _route_parsed_value(json_value, locale)

    return ""


def _route_parsed_value(
    value: object, locale: str
) -> Generator[tuple[str, str], None, None]:
    """Route a parsed JSON value to the correct event type and yield it."""
    if isinstance(value, str):
        # Text delta from the model (legacy string format)
        # Strip any residual SSE "data:" prefix that survived earlier parsing
        text = value
        if text.startswith("data: "):
            text = text[6:]
        elif text.startswith("data:"):
            text = text[5:]
        # Remove surrounding quotes if the text is a JSON-encoded string
        if len(text) >= 2 and text.startswith('"') and text.endswith('"'):
            try:
                text = json.loads(text)
            except json.JSONDecodeError:
                pass
        evt = TokenEvent(text=text)
        yield "token", evt.model_dump_json()

    elif isinstance(value, dict):
        msg_type = value.get("type", "")

        if msg_type == "answer":
            # Explicit answer payload: {"type": "answer", "text": "..."}
            evt = TokenEvent(text=value.get("text", ""))
            yield "token", evt.model_dump_json()
        elif msg_type == "error":
            # Error from agent: {"type": "error", "detail": "..."}
            yield "error", json.dumps({"detail": value.get("detail", "Unknown agent error")}, ensure_ascii=False)
        elif msg_type == "trace":
            yield from _parse_agentcore_trace(value, locale)
        elif msg_type == "model_selected":
            # Which model answers this request (sent by agents with a model
            # router). Agents without one never send it; the UI then shows nothing.
            evt = ModelEvent(
                tier=str(value.get("tier", "")),
                model_id=str(value.get("model_id", "")),
            )
            yield "model", evt.model_dump_json()
        elif msg_type == "confirmation":
            # A change that waits for the user's click on Confirm / Cancel.
            if value.get("token") and value.get("planned_action"):
                evt = ConfirmationEvent(
                    tool=value.get("tool", ""),
                    planned_action=value["planned_action"],
                    arguments=value.get("arguments") or {},
                    token=value["token"],
                )
                yield "confirmation", evt.model_dump_json()
        elif msg_type == "citations":
            for citation in value.get("citations", []):
                url = citation.get("url", "")
                source_type = citation.get("source_type", "")
                title = citation.get("title", "")
                text = citation.get("text", "") or title
                if url or text:
                    evt = CitationEvent(source=url, text=text, source_type=source_type)
                    yield "citation", evt.model_dump_json()
        elif "text" in value and len(value) == 1:
            # Simple text response wrapped in {"text": "..."}
            evt = TokenEvent(text=value["text"])
            yield "token", evt.model_dump_json()
        elif msg_type:
            # Recognised as a typed control event but not one we display
            # (e.g. "heartbeat"/keep-alive signals). Ignore it silently so
            # the raw JSON never leaks into the chat as text.
            logger.debug("Ignoring control event of type %r", msg_type)
            return
        else:
            # Unknown dict without a type — yield as token for safety
            evt = TokenEvent(text=json.dumps(value, ensure_ascii=False))
            yield "token", evt.model_dump_json()

    # Other types (numbers, arrays, etc.) — unlikely but handle gracefully
    elif value is not None:
        evt = TokenEvent(text=str(value))
        yield "token", evt.model_dump_json()


def _parse_agentcore_trace(data: dict, locale: str = "de") -> Generator[tuple[str, str], None, None]:
    """Parse an AgentCore trace event and yield (event_type, json_data) tuples.

    Trace events from AgentCore:
    - tool_start: agent is calling a tool (with tool name + input)
    - tool_result: tool returned its result (with full output)
    - error: an error occurred during processing
    """
    event_name = data.get("event", "")

    if event_name == "tool_start":
        tool_name = data.get("tool", "unknown")
        tool_input = data.get("input", {})

        # For KB search, use the specific KB name instead of generic label
        if tool_name == "filtered_kb_search":
            kb_value = tool_input.get("knowledge_base", "all")
            kb_name = _kb_display_name(kb_value, locale)
            label = _t("searching_kb", locale, kb_name=kb_name)
        else:
            label_key = TOOL_LABEL_MAP.get(tool_name)
            label = _t(label_key, locale) if label_key else _t("calling", locale, name=tool_name)

        evt = TraceEvent(label=label, detail=None, tool=tool_name)
        yield "trace", evt.model_dump_json()

    elif event_name == "tool_result":
        result = data.get("result", {})
        result_count = result.get("result_count", result.get("total_matches", ""))

        # Use KB display name for filtered_kb_search results
        tool_name = data.get("tool", "")
        if tool_name == "filtered_kb_search":
            kb_id = data.get("input", {}).get("knowledge_base_id", "") or data.get("input", {}).get("knowledge_base", "")
            kb_name = _kb_display_name(kb_id, locale)
            if result_count:
                evt = TraceEvent(
                    label=_t("results_found", locale, kb_name=kb_name, count=str(result_count)),
                    detail=json.dumps(result, ensure_ascii=False)[:500],
                )
            else:
                evt = TraceEvent(
                    label=_t("result_received", locale, kb_name=kb_name),
                    detail=json.dumps(result, ensure_ascii=False)[:500],
                )
        elif result_count:
            evt = TraceEvent(
                label=_t("results_found_generic", locale, count=str(result_count)),
                detail=json.dumps(result, ensure_ascii=False)[:500],
            )
        else:
            evt = TraceEvent(
                label=_t("result_received_generic", locale),
                detail=json.dumps(result, ensure_ascii=False)[:500],
            )
        yield "trace", evt.model_dump_json()

    elif event_name == "error":
        reason = data.get("message", data.get("detail", _t("unknown_error", locale)))
        evt = TraceEvent(label=_t("error", locale), detail=reason)
        yield "trace", evt.model_dump_json()
