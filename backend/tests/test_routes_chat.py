"""Tests for the chat SSE endpoint."""

import pytest
from unittest.mock import patch


@pytest.mark.asyncio
async def test_chat_returns_sse_stream(client):
    """POST /v1/chat should return a text/event-stream response."""
    mock_events = [
        ("token", '{"text": "Hello"}'),
        ("token", '{"text": " world"}'),
        ("done", "{}"),
    ]

    with patch("jouleverne.routes.chat.stream_agent_response", return_value=iter(mock_events)):
        response = await client.post(
            "/v1/chat",
            json={"message": "Hi", "session_id": "s1"},
        )

    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]


@pytest.mark.asyncio
async def test_chat_streams_events(client):
    """Verify individual SSE events are present in the response body."""
    mock_events = [
        ("token", '{"text": "Hello"}'),
        ("trace", '{"label": "Thinking..."}'),
        ("citation", '{"source": "s3://b/k", "text": "ref"}'),
        ("done", "{}"),
    ]

    with patch("jouleverne.routes.chat.stream_agent_response", return_value=iter(mock_events)):
        response = await client.post(
            "/v1/chat",
            json={"message": "test", "session_id": "s1"},
        )

    body = response.text
    assert "event: token" in body
    assert "event: trace" in body
    assert "event: citation" in body
    assert "event: done" in body


@pytest.mark.asyncio
async def test_chat_passes_web_search_flag(client):
    """Verify web_search flag is forwarded to the agent service."""
    with patch("jouleverne.routes.chat.stream_agent_response", return_value=iter([("done", "{}")])) as mock:
        await client.post(
            "/v1/chat",
            json={"message": "search", "session_id": "s1", "web_search": True},
        )

    mock.assert_called_once()
    _, kwargs = mock.call_args
    assert kwargs["web_search"] is True


@pytest.mark.asyncio
async def test_chat_passes_session_attributes(client):
    """Verify session_attributes are forwarded."""
    attrs = {"uploaded_document": "some text", "document_name": "test.pdf"}

    with patch("jouleverne.routes.chat.stream_agent_response", return_value=iter([("done", "{}")])) as mock:
        await client.post(
            "/v1/chat",
            json={
                "message": "question",
                "session_id": "s1",
                "session_attributes": attrs,
            },
        )

    _, kwargs = mock.call_args
    assert kwargs["session_attributes"] == attrs


@pytest.mark.asyncio
async def test_chat_requires_message_and_session_id(client):
    """Missing required fields should return 422."""
    response = await client.post("/v1/chat", json={})
    assert response.status_code == 422

    response = await client.post("/v1/chat", json={"message": "hi"})
    assert response.status_code == 422


def _oidc_header(sub: str) -> dict:
    import base64
    import json
    header = base64.urlsafe_b64encode(b'{"alg":"RS256"}').rstrip(b"=").decode()
    payload = base64.urlsafe_b64encode(json.dumps({"sub": sub}).encode()).rstrip(b"=").decode()
    return {"x-amzn-oidc-data": f"{header}.{payload}.sig"}


@pytest.mark.asyncio
async def test_chat_save_history_reflects_opt_in(client):
    """save_history forwarded to the agent follows the user's opt-in."""
    with patch(
        "jouleverne.routes.chat.stream_agent_response", return_value=iter([("done", "{}")])
    ) as mock, patch(
        "jouleverne.routes.chat.convo.get_save_enabled", return_value=True
    ):
        await client.post(
            "/v1/chat",
            headers=_oidc_header("user-1"),
            json={"message": "hi", "session_id": "s1"},
        )
    assert mock.call_args.kwargs["save_history"] is True
    assert mock.call_args.kwargs["user_id"] == "user-1"


@pytest.mark.asyncio
async def test_chat_save_history_false_when_opt_out(client):
    with patch(
        "jouleverne.routes.chat.stream_agent_response", return_value=iter([("done", "{}")])
    ) as mock, patch(
        "jouleverne.routes.chat.convo.get_save_enabled", return_value=False
    ):
        await client.post(
            "/v1/chat",
            headers=_oidc_header("user-1"),
            json={"message": "hi", "session_id": "s1"},
        )
    assert mock.call_args.kwargs["save_history"] is False


@pytest.mark.asyncio
async def test_chat_save_history_false_without_identity(client):
    """No sub (local dev) => treated as opt-out, never persisted."""
    with patch(
        "jouleverne.routes.chat.stream_agent_response", return_value=iter([("done", "{}")])
    ) as mock:
        await client.post("/v1/chat", json={"message": "hi", "session_id": "s1"})
    assert mock.call_args.kwargs["save_history"] is False
    assert mock.call_args.kwargs["user_id"] is None


@pytest.mark.asyncio
async def test_superset_mode_denied_for_non_allowlisted_user(client):
    """agent_type=superset is refused (403) unless the user is allowlisted."""
    with patch("jouleverne.routes.chat.stream_agent_response") as mock:
        response = await client.post(
            "/v1/chat",
            json={"message": "list dashboards", "session_id": "s1", "agent_type": "superset"},
        )
    assert response.status_code == 403
    mock.assert_not_called()


@pytest.mark.asyncio
async def test_superset_mode_is_exclusive(client):
    """Allowlisted users get superset mode with everything else stripped."""
    with patch("jouleverne.routes.chat.is_superset_user", return_value=True), patch(
        "jouleverne.routes.chat.stream_agent_response", return_value=iter([("done", "{}")])
    ) as mock:
        response = await client.post(
            "/v1/chat",
            json={
                "message": "list dashboards",
                "session_id": "s1",
                "agent_type": "superset",
                "web_search": True,
                "specific_kb_id": "kb-1",
                "capabilities": {"static": ["web_search"], "kb_ids": ["kb-1"]},
                "session_attributes": {"uploaded_document": "secret"},
            },
        )
    assert response.status_code == 200
    _, kwargs = mock.call_args
    assert kwargs["agent_type"] == "superset"
    assert kwargs["web_search"] is False
    assert kwargs["specific_kb_id"] is None
    assert kwargs["capabilities"] is None
    assert kwargs["session_attributes"] is None
    assert kwargs["files"] is None and kwargs["file_refs"] is None


@pytest.mark.asyncio
async def test_superset_access_endpoint(client):
    """The access endpoint reports allowed=false for non-allowlisted users."""
    response = await client.get("/v1/superset/access")
    assert response.status_code == 200
    assert response.json() == {"allowed": False}
