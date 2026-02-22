"""Async OpenRouter API client with streaming and retry support."""

from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass, field
from typing import AsyncIterator

import httpx

from .config import MAX_RETRIES, OPENROUTER_API_KEY, OPENROUTER_BASE_URL, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    model: str
    content: str
    usage: dict[str, int] = field(default_factory=dict)
    error: str | None = None


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://llm-council.local",
        "X-Title": "LLM Council",
    }


async def chat_completion(
    model: str,
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> LLMResponse:
    """Non-streaming chat completion with retries."""
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    last_err: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 2):
        try:
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
                resp = await client.post(OPENROUTER_BASE_URL, headers=_headers(), json=payload)

            if resp.status_code == 429:
                wait = min(2 ** attempt, 15)
                logger.warning("Rate limited on %s, retrying in %ss", model, wait)
                await asyncio.sleep(wait)
                continue

            resp.raise_for_status()
            data = resp.json()

            if "error" in data:
                return LLMResponse(model=model, content="", error=str(data["error"]))

            choice = data["choices"][0]
            content = choice.get("message", {}).get("content", "")
            usage = data.get("usage", {})

            return LLMResponse(
                model=model,
                content=content,
                usage={
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "total_tokens": usage.get("total_tokens", 0),
                },
            )

        except httpx.HTTPStatusError as exc:
            last_err = exc
            logger.error("HTTP %s from %s (attempt %d): %s", exc.response.status_code, model, attempt, exc)
        except (httpx.RequestError, httpx.TimeoutException) as exc:
            last_err = exc
            logger.error("Request error for %s (attempt %d): %s", model, attempt, exc)

        if attempt <= MAX_RETRIES:
            await asyncio.sleep(2 ** attempt)

    return LLMResponse(model=model, content="", error=str(last_err))


async def chat_completion_stream(
    model: str,
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> AsyncIterator[str]:
    """Streaming chat completion yielding content chunks."""
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": True,
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
        async with client.stream(
            "POST", OPENROUTER_BASE_URL, headers=_headers(), json=payload
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data_str = line[6:]
                if data_str.strip() == "[DONE]":
                    break
                try:
                    chunk = json.loads(data_str)
                    delta = chunk.get("choices", [{}])[0].get("delta", {})
                    text = delta.get("content")
                    if text:
                        yield text
                except json.JSONDecodeError:
                    continue
