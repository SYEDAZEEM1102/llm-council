"""FastAPI server for the LLM Council."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from .config import CHAIRMAN_MODEL, DEFAULT_MODELS
from .council import CouncilResult, run_council
from .storage import delete_conversation, get_conversation, list_conversations, save_conversation

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI(title="LLM Council", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store for active council sessions (id → asyncio.Queue of events)
_sessions: dict[str, asyncio.Queue[dict[str, Any] | None]] = {}
_results: dict[str, CouncilResult] = {}


class CouncilRequest(BaseModel):
    question: str
    models: list[str] | None = None
    chairman: str | None = None


class CouncilStartResponse(BaseModel):
    id: str
    status: str


# ── Endpoints ──


@app.post("/api/council", response_model=CouncilStartResponse)
async def start_council(req: CouncilRequest) -> CouncilStartResponse:
    """Start a council deliberation. Returns an ID to stream progress via SSE."""
    council_id = uuid4().hex[:12]
    queue: asyncio.Queue[dict[str, Any] | None] = asyncio.Queue()
    _sessions[council_id] = queue

    models = req.models or DEFAULT_MODELS
    chairman = req.chairman or CHAIRMAN_MODEL

    async def _run() -> None:
        try:
            async def emit(event_type: str, data: dict[str, Any]) -> None:
                await queue.put({"event": event_type, "data": data})

            result = await run_council(req.question, models, chairman, on_event=emit)
            _results[council_id] = result

            # Persist
            save_conversation(
                question=result.question,
                stage1_responses=result.stage1_responses,
                stage2_reviews=result.stage2_reviews,
                stage3_synthesis=result.stage3_synthesis,
                conv_id=council_id,
            )
            await queue.put({"event": "done", "data": {"id": council_id}})
        except Exception as exc:
            await queue.put({"event": "error", "data": {"message": str(exc)}})
        finally:
            await queue.put(None)  # sentinel

    asyncio.create_task(_run())
    return CouncilStartResponse(id=council_id, status="started")


@app.get("/api/council/{council_id}/stream")
async def stream_council(council_id: str) -> EventSourceResponse:
    """SSE endpoint that streams council progress events."""
    queue = _sessions.get(council_id)
    if queue is None:
        raise HTTPException(404, "Council session not found")

    async def event_generator():
        while True:
            msg = await queue.get()
            if msg is None:
                break
            yield {"event": msg["event"], "data": json.dumps(msg["data"])}
        # Cleanup
        _sessions.pop(council_id, None)
        _results.pop(council_id, None)

    return EventSourceResponse(event_generator())


@app.get("/api/conversations")
async def api_list_conversations():
    return list_conversations()


@app.get("/api/conversations/{conv_id}")
async def api_get_conversation(conv_id: str):
    conv = get_conversation(conv_id)
    if conv is None:
        raise HTTPException(404, "Conversation not found")
    return conv


@app.delete("/api/conversations/{conv_id}")
async def api_delete_conversation(conv_id: str):
    if not delete_conversation(conv_id):
        raise HTTPException(404, "Conversation not found")
    return {"status": "deleted"}


@app.get("/api/models")
async def api_models():
    return {"models": DEFAULT_MODELS, "chairman": CHAIRMAN_MODEL}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="0.0.0.0", port=8001, reload=True)
