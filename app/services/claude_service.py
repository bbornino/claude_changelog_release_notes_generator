"""Claude API integration for changelog generation.

Owns the generate_changelog() coroutine that calls the Anthropic messages
API and returns a ChangelogResponse. Prompt assembly lives in
app/prompts/templates.py; schemas live in app/models/schemas.py.
"""

import asyncio
import functools
import logging
import os

import anthropic
from fastapi import HTTPException

from app.models.schemas import ChangelogRequest, ChangelogResponse
from app.prompts.templates import build_system_prompt, build_user_message

logger = logging.getLogger(__name__)


@functools.lru_cache(maxsize=1)
def _get_client() -> anthropic.Anthropic:
    """Return the shared Anthropic client, created on first call.

    Deferred until call time so that load_dotenv() in main.py has already
    run before ANTHROPIC_API_KEY is read from the environment.

    Returns:
        A cached Anthropic client instance.
    """
    return anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


async def generate_changelog(request: ChangelogRequest) -> ChangelogResponse:
    """Call the Claude API and return structured release notes.

    Assembles the system prompt and user message from the request, dispatches
    the blocking Anthropic SDK call on a thread via asyncio.to_thread() so the
    event loop is not blocked, and maps the response onto a ChangelogResponse.

    Args:
        request: Validated request containing the git log and optional metadata.

    Returns:
        ChangelogResponse with generated Markdown release notes and token usage.

    Raises:
        HTTPException: 502 if the Anthropic API returns any error.
    """
    system_prompt = build_system_prompt()
    user_message = build_user_message(request)
    model = os.getenv("DEFAULT_MODEL", "claude-sonnet-4-20250514")
    max_tokens = int(os.getenv("MAX_TOKENS", "1024"))

    def _call_api() -> anthropic.types.Message:
        return _get_client().messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )

    try:
        response = await asyncio.to_thread(_call_api)
    except anthropic.APIError as e:
        logger.error("Claude API call failed: %s", e, exc_info=True)
        raise HTTPException(status_code=502, detail=f"Claude API error: {str(e)}")

    logger.info(
        "Tokens — input: %d, output: %d, cache_read: %d, cache_write: %d",
        response.usage.input_tokens,
        response.usage.output_tokens,
        getattr(response.usage, "cache_read_input_tokens", 0),
        getattr(response.usage, "cache_creation_input_tokens", 0),
    )

    return ChangelogResponse(
        version=request.version,
        audience=request.audience,
        release_notes=response.content[0].text,
        token_usage={
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        },
    )
