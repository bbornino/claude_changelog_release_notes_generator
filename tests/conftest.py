"""Shared fixtures for the changelog generator test suite."""

from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.models.schemas import ChangelogResponse

FIXTURES_DIR = Path(__file__).parent / "fixtures"

MOCK_RESPONSE = ChangelogResponse(
    version="v1.0.0",
    audience="developer",
    release_notes=(
        "## v1.0.0\n\n### Features\n- Added dark mode\n\n### Bug Fixes\n- Fixed login loop"
    ),
    token_usage={"input_tokens": 300, "output_tokens": 150},
)


@pytest.fixture
def mock_claude():
    """Patch generate_changelog with an AsyncMock returning MOCK_RESPONSE.

    Yields:
        The AsyncMock so individual tests can override return_value or
        set side_effect as needed.
    """
    with patch(
        "app.routers.changelog.generate_changelog", new_callable=AsyncMock
    ) as mock:
        mock.return_value = MOCK_RESPONSE
        yield mock


@pytest.fixture
def sample_git_log() -> str:
    """Return the content of the baseline sample_git_log.txt fixture.

    Returns:
        Raw text of the sample git log fixture file.
    """
    return (FIXTURES_DIR / "sample_git_log.txt").read_text(encoding="utf-8")


@pytest_asyncio.fixture
async def async_client() -> AsyncClient:
    """Yield an httpx AsyncClient wired to the FastAPI test app.

    Yields:
        AsyncClient configured with ASGITransport for in-process testing.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client
