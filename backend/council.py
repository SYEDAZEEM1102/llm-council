"""3-stage LLM Council orchestration."""

from __future__ import annotations

import asyncio
import logging
import string
from dataclasses import dataclass, field
from typing import Any, Callable, Coroutine

from .openrouter import LLMResponse, chat_completion

logger = logging.getLogger(__name__)

# Event callback type: async fn(event_type, data)
EventCallback = Callable[[str, dict[str, Any]], Coroutine[Any, Any, None]]

# Labels for anonymization
_LABELS = list(string.ascii_uppercase)  # A-Z


@dataclass
class CouncilResult:
    question: str
    stage1_responses: list[dict[str, Any]] = field(default_factory=list)
    stage2_reviews: list[dict[str, Any]] = field(default_factory=list)
    stage3_synthesis: dict[str, Any] = field(default_factory=dict)


async def _noop_callback(_event: str, _data: dict[str, Any]) -> None:
    pass


async def run_council(
    question: str,
    models: list[str],
    chairman: str,
    on_event: EventCallback | None = None,
) -> CouncilResult:
    """Run the full 3-stage council deliberation."""
    emit = on_event or _noop_callback
    result = CouncilResult(question=question)

    # ── Stage 1: Independent Opinions ──
    await emit("stage_start", {"stage": 1, "description": "Independent Opinions"})

    stage1_tasks = [
        _stage1_query(model, question, emit) for model in models
    ]
    stage1_responses: list[LLMResponse] = await asyncio.gather(*stage1_tasks)
    result.stage1_responses = [
        {"model": r.model, "content": r.content, "usage": r.usage, "error": r.error}
        for r in stage1_responses
    ]
    await emit("stage_complete", {"stage": 1, "count": len(result.stage1_responses)})

    # ── Stage 2: Anonymized Peer Review ──
    await emit("stage_start", {"stage": 2, "description": "Anonymized Peer Review"})

    # Build anonymized summary
    anon_responses = _build_anonymized_block(stage1_responses)

    stage2_tasks = [
        _stage2_review(model, question, anon_responses, emit) for model in models
    ]
    stage2_reviews: list[LLMResponse] = await asyncio.gather(*stage2_tasks)
    result.stage2_reviews = [
        {"model": r.model, "content": r.content, "usage": r.usage, "error": r.error}
        for r in stage2_reviews
    ]
    await emit("stage_complete", {"stage": 2, "count": len(result.stage2_reviews)})

    # ── Stage 3: Chairman Synthesis ──
    await emit("stage_start", {"stage": 3, "description": "Chairman Synthesis"})

    synthesis = await _stage3_synthesize(
        chairman, question, stage1_responses, stage2_reviews, emit
    )
    result.stage3_synthesis = {
        "model": synthesis.model,
        "content": synthesis.content,
        "usage": synthesis.usage,
        "error": synthesis.error,
    }
    await emit("stage_complete", {"stage": 3})

    return result


def _build_anonymized_block(responses: list[LLMResponse]) -> str:
    parts: list[str] = []
    for i, r in enumerate(responses):
        label = _LABELS[i] if i < len(_LABELS) else f"Model {i+1}"
        parts.append(f"**Model {label}** said:\n{r.content}")
    return "\n\n---\n\n".join(parts)


async def _stage1_query(model: str, question: str, emit: EventCallback) -> LLMResponse:
    await emit("model_start", {"stage": 1, "model": model})
    messages = [
        {
            "role": "system",
            "content": (
                "You are a knowledgeable expert participating in a council of AI models. "
                "Answer the following question thoughtfully and thoroughly. "
                "Provide your independent perspective."
            ),
        },
        {"role": "user", "content": question},
    ]
    resp = await chat_completion(model, messages)
    await emit("model_complete", {"stage": 1, "model": model, "error": resp.error})
    return resp


async def _stage2_review(
    model: str, question: str, anon_responses: str, emit: EventCallback
) -> LLMResponse:
    await emit("model_start", {"stage": 2, "model": model})
    messages = [
        {
            "role": "system",
            "content": (
                "You are a critical reviewer in a council of AI models. "
                "You have been given multiple anonymized responses to a question. "
                "Analyze each response: identify strengths, weaknesses, errors, and gaps. "
                "Be constructive but rigorous. You do not know which response is yours."
            ),
        },
        {
            "role": "user",
            "content": (
                f"## Original Question\n{question}\n\n"
                f"## Responses to Review\n\n{anon_responses}\n\n"
                "Please provide a detailed critical review of each response."
            ),
        },
    ]
    resp = await chat_completion(model, messages)
    await emit("model_complete", {"stage": 2, "model": model, "error": resp.error})
    return resp


async def _stage3_synthesize(
    chairman: str,
    question: str,
    responses: list[LLMResponse],
    reviews: list[LLMResponse],
    emit: EventCallback,
) -> LLMResponse:
    await emit("model_start", {"stage": 3, "model": chairman})

    anon_responses = _build_anonymized_block(responses)

    reviews_block = "\n\n---\n\n".join(
        f"**Reviewer ({r.model}):**\n{r.content}" for r in reviews
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are the Chairman of a council of AI models. "
                "You have received the original question, multiple independent responses, "
                "and peer reviews of those responses. "
                "Your task is to synthesize the best possible final answer by: "
                "incorporating the strongest arguments, addressing criticisms raised in reviews, "
                "correcting any errors identified, and producing a comprehensive, well-structured response. "
                "Credit diverse perspectives where relevant."
            ),
        },
        {
            "role": "user",
            "content": (
                f"## Original Question\n{question}\n\n"
                f"## Stage 1: Independent Responses\n\n{anon_responses}\n\n"
                f"## Stage 2: Peer Reviews\n\n{reviews_block}\n\n"
                "## Your Task\n"
                "Synthesize a final, definitive answer that incorporates the best insights "
                "from all responses while addressing the criticisms raised."
            ),
        },
    ]
    resp = await chat_completion(chairman, messages, max_tokens=8192)
    await emit("model_complete", {"stage": 3, "model": chairman, "error": resp.error})
    return resp
