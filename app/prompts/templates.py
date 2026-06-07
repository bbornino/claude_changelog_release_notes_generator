"""Prompt templates for the changelog generation service.

Owns the system prompt, per-audience instruction blocks, and the two
assembly functions consumed by the Claude service. Prompt text lives here
and nowhere else — do not inline prompt strings in the service or router.
"""

from app.models.schemas import ChangelogRequest

# Static — never use an f-string here; static text is cache-friendly.
# The output contract ("clean Markdown only") is enforced in the prompt
# rather than post-processed, so the model has no ambiguity about format.
SYSTEM_PROMPT = """\
You are a senior technical writer who specializes in developer-facing release documentation.
Your job is to transform raw git commit messages into structured, readable release notes.
Always respond with clean Markdown only — no preamble, no explanation, no code fences.\
"""

# Each block is a self-contained instruction for a specific reader type.
# Kept as module-level constants so they are cache-stable and easy to tune
# independently without touching business logic.
#
# developer: technical readers who shipped the code — wants type-grouped detail.
# client:    non-technical stakeholders — wants benefits, plain English, no jargon.
# executive: leadership — wants impact, brevity, zero implementation detail.
_AUDIENCE_INSTRUCTIONS: dict[str, str] = {
    "developer": (
        "Write for a technical audience. "
        "Group commits by type using these headings (omit any that have no entries): "
        "Features, Bug Fixes, Performance, Breaking Changes, Chores. "
        "Include technical detail and precise terminology. "
        "Preserve function names, file paths, and version numbers where relevant."
    ),
    "client": (
        "Write for a non-technical client audience. "
        "Focus exclusively on user-visible benefits and outcomes — not implementation. "
        "Avoid all technical jargon: no function names, no stack references, no acronyms. "
        "Use plain English. "
        "Group changes under these headings (omit any that have no entries): "
        "'What's New', 'Fixes', 'Under the Hood'. "
        "Under the Hood is for infrastructure or dependency changes; only include it if "
        "those changes have a meaningful impact the client would care about."
    ),
    "executive": (
        "Write a high-level executive summary. "
        "Lead with business impact: what improved, what risk was reduced, what was delivered. "
        "Maximum 3–5 bullet points — no more. "
        "Do not include implementation details, technical terminology, or commit hashes. "
        "Every bullet must answer: 'Why does this matter to the business?'"
    ),
}


def build_system_prompt() -> str:
    """Return the static system prompt for all changelog generation requests.

    Returns:
        The system prompt string. Callers should pass this as the ``system``
        parameter to the Anthropic messages API.
    """
    return SYSTEM_PROMPT


def build_user_message(request: ChangelogRequest) -> str:
    """Assemble the user-turn message from a ChangelogRequest.

    Constructs the message by concatenating up to four blocks in a fixed
    order: audience instruction (always), tone instructions (if provided),
    version header directive (if version supplied), and the git log (always
    last, clearly delimited). Blocks are separated by a blank line so the
    model reads them as distinct instructions.

    The git log is always the final block so commit messages cannot be
    misread as additional prompt instructions.

    Args:
        request: The validated incoming request containing the git log and
            optional metadata fields.

    Returns:
        The fully assembled user message string ready for API submission.
    """
    blocks: list[str] = [_AUDIENCE_INSTRUCTIONS[request.audience]]

    if request.tone_instructions:
        blocks.append(
            f"Additional tone/style instructions from the requester:\n"
            f"{request.tone_instructions}"
        )

    if request.version:
        blocks.append(
            f"Begin the release notes with this header: ## {request.version} — {request.date}"
        )

    blocks.append(
        f"Here are the raw git commits to transform into release notes:\n\n"
        f"---\n{request.git_log}\n---"
    )

    return "\n\n".join(blocks)
