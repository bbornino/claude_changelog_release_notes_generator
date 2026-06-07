"""FastAPI application entry point.

Wires together the router and configures the app instance. No business
logic lives here — see app/routers/, app/services/, and app/prompts/.
"""

import logging

from dotenv import load_dotenv
from fastapi import FastAPI

from app.routers.changelog import router as changelog_router

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
    ],
)

app = FastAPI(
    title="AI Changelog Generator",
    description="Paste git log → get client-ready release notes powered by Claude",
    version="1.0.0",
)

app.include_router(changelog_router)


@app.get("/health")
async def health() -> dict[str, str]:
    """Return service liveness status.

    Returns:
        A dict with a single ``status`` key set to ``"ok"``.
    """
    return {"status": "ok"}
