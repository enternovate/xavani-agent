"""ASGI app for the Xavani Omera API surface."""

from __future__ import annotations

import hmac
import json
import time
import uuid

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

from xavani_omera import inference, keyless
from xavani_omera.capabilities import omera_service_payload
from xavani_omera.chat_research import research_result_for, research_system_block
from xavani_omera.config import Settings

MAX_BODY_BYTES = 256_000
MIN_MESSAGES = 2
MAX_MESSAGES = 41
MAX_SYSTEM_CHARS = 16_000
MAX_MESSAGE_CHARS = 8000
MAX_TOTAL_CHARS = 32_000
ROOT_KEYS = {"model", "messages", "stream", "xavani_research"}
REQUIRED_KEYS = {"model", "stream", "messages"}

app = FastAPI(title="Xavani Omera API", docs_url=None, redoc_url=None, openapi_url=None)
router = APIRouter()


def _error(
    message: str, status: int, kind: str = "invalid_request_error"
) -> JSONResponse:
    return JSONResponse(
        {"error": {"message": message, "type": kind}}, status_code=status
    )


def _authorized(request: Request, settings: Settings) -> bool:
    header = request.headers.get("authorization", "")
    if not header.startswith("Bearer "):
        return False
    supplied = header[7:]
    for candidate in (settings.api_key, settings.api_key_previous):
        if candidate and hmac.compare_digest(supplied, candidate):
            return True
    return False


def _parse(
    body: dict, model_name: str
) -> tuple[str | None, list[dict], str, bool, bool]:
    """Validate against the gateway's Omera contract.

    Mirrors ``APIServerAdapter._handle_omera_http`` exactly: required root
    keys, exact model match, JSON-bool flags, 2-41 messages with the system
    message first, and the same size caps.  Return (system prompt,
    conversation, last user text, stream, research).
    """
    keys = set(body)
    if not REQUIRED_KEYS <= keys or keys - ROOT_KEYS:
        raise ValueError("INVALID_ROOT")
    if body["model"] != model_name:
        raise ValueError("INVALID_MODEL")
    stream = body["stream"]
    if type(stream) is not bool:
        raise ValueError("INVALID_STREAM_FLAG")
    research = body.get("xavani_research", True)
    if type(research) is not bool:
        raise ValueError("INVALID_RESEARCH_FLAG")

    messages = body["messages"]
    if (
        not isinstance(messages, list)
        or not MIN_MESSAGES <= len(messages) <= MAX_MESSAGES
    ):
        raise ValueError("INVALID_MESSAGES")

    conversation: list[dict] = []
    total = 0
    for index, item in enumerate(messages):
        if not isinstance(item, dict) or set(item) != {"role", "content"}:
            raise ValueError("INVALID_MESSAGE")
        role = item["role"]
        content = item["content"]
        allowed = {"system"} if index == 0 else {"user", "assistant"}
        limit = MAX_SYSTEM_CHARS if index == 0 else MAX_MESSAGE_CHARS
        if not isinstance(role, str) or role not in allowed:
            raise ValueError("INVALID_ROLE")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("INVALID_CONTENT")
        if len(content) > limit:
            raise ValueError("MESSAGE_TOO_LONG")
        if index > 0:
            total += len(content)
            conversation.append({"role": role, "content": content})

    if total > MAX_TOTAL_CHARS or not conversation:
        raise ValueError("INVALID_CONVERSATION")
    if conversation[-1]["role"] != "user":
        raise ValueError("LAST_MESSAGE_MUST_BE_USER")

    return (
        messages[0]["content"],
        conversation,
        conversation[-1]["content"],
        stream,
        research,
    )


@router.get("/health")
async def health():
    # Unauthenticated by design (Render health checks); disclose nothing
    # beyond liveness — no model, mode, backend, or configuration state.
    return {"status": "ok"}


@router.get("/v1/capabilities")
async def capabilities(request: Request):
    settings = Settings.from_env()
    if not settings.api_key or not _authorized(request, settings):
        return _error("Unauthorized.", 401, "authentication_error")
    payload = omera_service_payload(settings.model_name)
    return {
        "object": "xavani.api_server.capabilities",
        **payload,
        "features": {
            "chat_completions": True,
            "chat_completions_streaming": True,
            "responses_api": False,
            "run_submission": False,
            "profiles_api": False,
            "skills_api": False,
            "session_continuity_header": None,
            "session_key_header": None,
        },
    }


@router.post("/v1/chat/completions")
async def chat_completions(request: Request):
    settings = Settings.from_env()
    try:
        settings.validate()
    except ValueError:
        return _error("Service is not configured.", 503, "service_unavailable")
    if not _authorized(request, settings):
        return _error("Unauthorized.", 401, "authentication_error")

    raw = await request.body()
    if len(raw) > MAX_BODY_BYTES:
        return _error("Request body too large.", 413)
    try:
        body = json.loads(raw)
        if not isinstance(body, dict):
            raise ValueError("INVALID_BODY")
        system_prompt, conversation, user_message, stream, research = _parse(
            body, settings.model_name
        )
    except (json.JSONDecodeError, ValueError, RecursionError):
        return _error("Invalid request.", 400)

    completion_id = f"chatcmpl-{uuid.uuid4().hex[:29]}"
    created = int(time.time())

    if not settings.model_available:
        result = await research_result_for(user_message) if research else None
        content = await keyless.answer(
            user_message,
            result,
            system_prompt=system_prompt,
        )
        if not stream:
            return _completion(completion_id, created, settings.model_name, content)
        return _stream_text(content, completion_id, created, settings.model_name)

    if research:
        block = await research_system_block(user_message)
        if block:
            system_prompt = f"{system_prompt}\n\n{block}" if system_prompt else block

    upstream = (
        [{"role": "system", "content": system_prompt}] if system_prompt else []
    ) + conversation

    if not stream:
        try:
            content = await inference.complete(upstream, settings)
        except Exception:
            return _error("Model is unavailable.", 502, "upstream_error")
        return _completion(completion_id, created, settings.model_name, content)

    iterator = inference.stream(upstream, settings)
    try:
        first = await iterator.__anext__()
    except StopAsyncIteration:
        return _error("Model returned no content.", 502, "upstream_error")
    except Exception:
        return _error("Model is unavailable.", 502, "upstream_error")

    async def frames():
        try:
            yield _chunk(completion_id, created, settings.model_name, first)
            async for token in iterator:
                yield _chunk(completion_id, created, settings.model_name, token)
        except Exception:
            yield _final(completion_id, created, settings.model_name, "error")
            yield "data: [DONE]\n\n"
            return
        # Clean exhaustion is completion evidence: inference.stream only
        # returns after an upstream [DONE]/finish_reason marker and
        # raises on truncation, so "stop" here is never speculative.
        yield _final(completion_id, created, settings.model_name, "stop")
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        frames(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        },
    )


def _completion(completion_id, created, model, content) -> dict:
    return {
        "id": completion_id,
        "object": "chat.completion",
        "created": created,
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
        "xavani": {"completed": True, "partial": False, "failed": False},
    }


def _stream_text(text, completion_id, created, model) -> StreamingResponse:
    async def frames():
        for start in range(0, len(text), 48):
            yield _chunk(completion_id, created, model, text[start : start + 48])
        yield _final(completion_id, created, model, "stop")
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        frames(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        },
    )


def _chunk(completion_id, created, model, token) -> str:
    return (
        "data: "
        + json.dumps({
            "id": completion_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model,
            "choices": [
                {"index": 0, "delta": {"content": token}, "finish_reason": None}
            ],
        })
        + "\n\n"
    )


def _final(completion_id, created, model, reason) -> str:
    return (
        "data: "
        + json.dumps({
            "id": completion_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model,
            "choices": [{"index": 0, "delta": {}, "finish_reason": reason}],
        })
        + "\n\n"
    )


app.include_router(router)
app.include_router(router, prefix="/api/index")
