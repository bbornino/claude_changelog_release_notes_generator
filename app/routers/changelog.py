"""Router for the changelog generation endpoint.

Exposes POST /generate. Delegates all business logic to
app/services/claude_service.py — this module is routing only.
"""

from fastapi import APIRouter

from app.models.schemas import ChangelogRequest, ChangelogResponse
from app.services.claude_service import generate_changelog

router = APIRouter(prefix="/generate", tags=["changelog"])


@router.post("/", response_model=ChangelogResponse)
async def generate(request: ChangelogRequest) -> ChangelogResponse:
    """Transform raw git log output into polished release notes.

    Args:
        request: Validated request body containing the git log and optional
            metadata (version, audience, tone instructions, date).

    Returns:
        ChangelogResponse with generated Markdown release notes and token usage.
    """
    return await generate_changelog(request)
