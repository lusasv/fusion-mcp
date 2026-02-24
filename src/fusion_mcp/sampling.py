"""
Smart sampling with automatic Bedrock fallback.

Primary path:  ctx.sample() — delegates to the MCP client's LLM (zero API key needed).
Fallback path: Amazon Bedrock (Claude Sonnet 4.5) — activated automatically when the
               client doesn't support sampling with tools (e.g. GitHub Copilot).

Set BEDROCK_REGION in .env to enable the fallback.
Credentials are picked up from AWS env vars / ~/.aws/credentials automatically.
"""
from __future__ import annotations

import logging
from typing import TypeVar

from fastmcp import Context
from pydantic import BaseModel

from .config import settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

# Substring present in fastmcp's error when the client lacks the sampling.tools capability
_TOOLS_CAPABILITY_ERROR = "does not support sampling with tools"


async def smart_sample(
    ctx: Context,
    prompt: str,
    *,
    system_prompt: str = "",
    result_type: type[T],
    max_tokens: int = 4096,
    tools: list | None = None,
) -> T:
    """
    ctx.sample() with automatic Bedrock fallback for tool-augmented calls.

    When `tools` is provided and the client doesn't advertise the sampling.tools
    capability, the call is retried against Amazon Bedrock (if BEDROCK_REGION is set),
    or falls back to ctx.sample() without tools as a last resort.
    """
    try:
        kwargs: dict = {}
        if tools:
            kwargs["tools"] = tools
        return await ctx.sample(
            prompt,
            system_prompt=system_prompt,
            result_type=result_type,
            max_tokens=max_tokens,
            **kwargs,
        )
    except Exception as exc:
        if not tools or _TOOLS_CAPABILITY_ERROR not in str(exc):
            raise  # unrelated error — propagate as-is

    # ── Client doesn't support sampling with tools ───────────────────
    logger.info(
        "MCP client does not support sampling.tools — "
        "trying Bedrock fallback (model: %s, region: %s)",
        settings.bedrock_model,
        settings.bedrock_region or "NOT SET",
    )

    if settings.bedrock_region:
        try:
            return await _bedrock_sample(
                prompt=prompt,
                system_prompt=system_prompt,
                result_type=result_type,
                max_tokens=max_tokens,
            )
        except Exception as bedrock_exc:
            logger.warning(
                "Bedrock fallback failed: %s — retrying ctx.sample() without tools",
                bedrock_exc,
            )

    # ── Last resort: ctx.sample() without tools ──────────────────────
    logger.info("Falling back to ctx.sample() without tools (reduced codebase context)")
    return await ctx.sample(
        prompt,
        system_prompt=system_prompt,
        result_type=result_type,
        max_tokens=max_tokens,
    )


async def _bedrock_sample(
    prompt: str,
    *,
    system_prompt: str = "",
    result_type: type[T],
    max_tokens: int = 4096,
) -> T:
    """
    Call Amazon Bedrock and return a validated Pydantic model.

    Uses the Anthropic SDK's tool_use feature to enforce structured output —
    the same pattern fastmcp uses internally for result_type= validation.
    """
    try:
        import anthropic
    except ImportError as exc:
        raise RuntimeError(
            "anthropic package is not installed. Run: uv add 'anthropic[bedrock]'"
        ) from exc

    client = anthropic.AnthropicBedrock(aws_region=settings.bedrock_region)

    schema = result_type.model_json_schema()

    response = client.messages.create(
        model=settings.bedrock_model,
        max_tokens=max_tokens,
        system=system_prompt or "You are a helpful AI assistant.",
        tools=[
            {
                "name": "output",
                "description": (
                    f"Return your response as a structured {result_type.__name__} object. "
                    "Always use this tool — never return plain text."
                ),
                "input_schema": schema,
            }
        ],
        tool_choice={"type": "tool", "name": "output"},
        messages=[{"role": "user", "content": prompt}],
    )

    for block in response.content:
        if block.type == "tool_use" and block.name == "output":
            return result_type.model_validate(block.input)

    raise RuntimeError(
        f"Bedrock response did not contain a structured output block. "
        f"Stop reason: {response.stop_reason}. Content: {response.content}"
    )
