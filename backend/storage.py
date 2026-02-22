"""Simple JSON file persistence for council conversations."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from .config import DATA_DIR

logger = logging.getLogger(__name__)


def _conv_path(conv_id: str) -> Path:
    return DATA_DIR / f"{conv_id}.json"


def save_conversation(
    question: str,
    stage1_responses: list[dict[str, Any]],
    stage2_reviews: list[dict[str, Any]],
    stage3_synthesis: dict[str, Any],
    conv_id: str | None = None,
) -> dict[str, Any]:
    """Save a conversation and return it."""
    cid = conv_id or uuid4().hex[:12]
    conv = {
        "id": cid,
        "question": question,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "stage1_responses": stage1_responses,
        "stage2_reviews": stage2_reviews,
        "stage3_synthesis": stage3_synthesis,
    }
    _conv_path(cid).write_text(json.dumps(conv, indent=2, ensure_ascii=False))
    logger.info("Saved conversation %s", cid)
    return conv


def get_conversation(conv_id: str) -> dict[str, Any] | None:
    p = _conv_path(conv_id)
    if not p.exists():
        return None
    return json.loads(p.read_text())


def list_conversations() -> list[dict[str, Any]]:
    """Return summaries (id, question, timestamp) sorted by newest first."""
    convs: list[dict[str, Any]] = []
    for p in DATA_DIR.glob("*.json"):
        try:
            data = json.loads(p.read_text())
            convs.append({
                "id": data["id"],
                "question": data["question"],
                "timestamp": data["timestamp"],
            })
        except (json.JSONDecodeError, KeyError):
            continue
    convs.sort(key=lambda c: c["timestamp"], reverse=True)
    return convs


def delete_conversation(conv_id: str) -> bool:
    p = _conv_path(conv_id)
    if p.exists():
        p.unlink()
        return True
    return False
