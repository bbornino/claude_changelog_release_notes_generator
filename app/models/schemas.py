"""Pydantic v2 request and response models for the changelog generation API.

Defines the input schema for the POST /generate endpoint and the output
shape returned to the caller. Contains validation only — no business logic.
"""

import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ChangelogRequest(BaseModel):
    """Input payload for the POST /generate endpoint.

    All fields except git_log are optional. Pydantic validates field
    constraints (min/max length, literal values) before the request
    reaches the service layer.

    Attributes:
        git_log: Raw git log text to transform. Minimum 10 characters.
        version: Optional version label for the release header (e.g. "v2.4.1").
        audience: Target reader — controls tone and grouping of the output.
        tone_instructions: Freeform style guidance injected into the prompt.
        date: Release date in ISO 8601 format. Defaults to today.
    """

    git_log: str = Field(
        min_length=10,
        description="Raw git log output to transform into release notes.",
    )
    version: str | None = Field(
        default=None,
        description="Optional version tag to include in the release header.",
    )
    audience: Literal["developer", "client", "executive"] = Field(
        default="developer",
        description="Target audience — controls tone, grouping, and level of detail.",
    )
    tone_instructions: str | None = Field(
        default=None,
        max_length=500,
        description="Optional freeform style guidance injected into the prompt.",
    )
    date: str | None = Field(
        default_factory=lambda: datetime.date.today().isoformat(),
        description="Release date as an ISO 8601 string. Defaults to today.",
    )


class ChangelogResponse(BaseModel):
    """Output payload returned by the POST /generate endpoint.

    Attributes:
        version: Echoed from the request; None if not supplied.
        audience: Echoed from the request.
        release_notes: Claude-generated release notes in Markdown format.
        token_usage: Input and output token counts from the Claude API call.
    """

    version: str | None = Field(description="Version echoed from the request.")
    audience: str = Field(description="Audience echoed from the request.")
    release_notes: str = Field(description="Generated release notes in Markdown format.")
    token_usage: dict[str, int] = Field(
        description='Token counts from the API call: {"input_tokens": int, "output_tokens": int}.',
    )
