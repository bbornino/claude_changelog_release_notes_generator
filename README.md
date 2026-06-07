# AI Changelog + Release Notes Generator

> Paste a `git log` → get polished, client-ready release notes in your team's voice.

Every dev shop ships code. Almost none of them enjoy writing the changelog. This tool takes the raw output of `git log` and transforms it into structured, human-readable release notes using the Anthropic Claude API — formatted in Markdown, tuned to your audience (internal team, end users, or executive stakeholders), and delivered via a clean FastAPI endpoint.

---

## What It Does

- **Accepts raw `git log` output** via API or web form paste
- **Categorizes commits** automatically: Features, Bug Fixes, Performance, Breaking Changes, Chores
- **Generates release notes** in three audience modes: `developer`, `client`, `executive`
- **Preserves your voice** via an optional custom style prompt / tone instructions
- **Outputs clean Markdown** ready to paste into GitHub Releases, Notion, Confluence, or a client email
- **Optionally wraps output** in a version header (e.g. `## v2.4.1 — June 2026`)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| API Framework | FastAPI |
| ASGI Server | uvicorn |
| AI Backend | Anthropic Claude API (`claude-sonnet-4-20250514`) |
| Output Format | Markdown |
| Env Management | `python-dotenv` |
| Testing | `pytest` + `pytest-asyncio` + `httpx` |
| Linting | `ruff` |

---

## Project Structure

```
claude-changelog-release-notes-generator/
├── app/
│   ├── __init__.py
│   ├── main.py                # FastAPI app, health check, logging setup
│   ├── routers/
│   │   └── changelog.py       # POST /generate/ endpoint
│   ├── services/
│   │   └── claude_service.py  # Anthropic API calls, async + lru_cache client
│   ├── models/
│   │   └── schemas.py         # Pydantic v2 request/response models
│   └── prompts/
│       └── templates.py       # System prompt + per-audience instruction blocks
├── tests/
│   ├── conftest.py            # Shared fixtures (mock_claude, async_client)
│   ├── test_changelog.py      # 55 tests across 7 classes
│   └── fixtures/
│       ├── sample_git_log.txt
│       └── ...                # 15 additional commit-style fixture files
├── .env.example
├── .gitignore
├── CLAUDE.md
├── README.md
├── requirements.txt
└── pyproject.toml
```

---

## Quickstart

### 1. Clone and install

```bash
git clone https://github.com/yourusername/ai-changelog-generator.git
cd ai-changelog-generator
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

**.env.example:**
```
ANTHROPIC_API_KEY=sk-ant-...
DEFAULT_MODEL=claude-sonnet-4-20250514
MAX_TOKENS=1024
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

API docs available at: `http://localhost:8000/docs`

---

## API Usage

### `POST /generate/`

**Request body:**

```json
{
  "git_log": "abc1234 Fix login redirect loop\ndef5678 Add dark mode toggle\n...",
  "version": "v2.4.1",
  "audience": "client",
  "tone_instructions": "Keep it friendly and non-technical. Focus on user benefit.",
  "date": "2026-06-07"
}
```

**Fields:**

| Field | Type | Required | Validation | Description |
|---|---|---|---|---|
| `git_log` | string | ✅ | min 10 chars | Raw output from `git log --oneline` or similar |
| `version` | string | ❌ | — | Version tag for the header (e.g. `v2.4.1`) |
| `audience` | enum | ❌ | `developer` \| `client` \| `executive` | Defaults to `developer` |
| `tone_instructions` | string | ❌ | max 500 chars | Optional freeform style/voice instructions |
| `date` | string | ❌ | — | ISO 8601 date string; defaults to today |

**Response:**

```json
{
  "version": "v2.4.1",
  "audience": "client",
  "release_notes": "## v2.4.1 — June 7, 2026\n\n### What's New\n- Users can now switch...",
  "token_usage": {
    "input_tokens": 312,
    "output_tokens": 198
  }
}
```

---

## Audience Modes

| Mode | Output Style | Intended For |
|---|---|---|
| `developer` | Technical, grouped by commit type, includes SHAs | Internal team, PR descriptions, GitHub Releases |
| `client` | Plain English, benefit-focused, no jargon | Client-facing emails, Notion pages, sprint reviews |
| `executive` | High-level summary, business impact framing | Stakeholder updates, leadership decks |

---

## Generating a Git Log

Run this in any repo to get a paste-able log:

```bash
# Last 20 commits, one line each
git log --oneline -20

# Since last tag
git log $(git describe --tags --abbrev=0)..HEAD --oneline

# Between two tags
git log v2.3.0..v2.4.1 --oneline
```

---

## Running Tests

```bash
pytest tests/ -v
```

55 tests across 7 classes — all Claude calls are mocked with `AsyncMock`, so no API key is required to run the suite:

- **Happy path** — all three audience modes, optional fields, version echoing
- **Input validation** — `min_length`, `max_length`, invalid enum values, null fields, extra fields
- **Commit style chaos** — 16 fixture files covering conventional, emoji, ticket-prefix, all-caps, non-English, merge commits, WIP noise, and 120-commit large logs
- **Prompt injection** — adversarial `git_log` and `tone_instructions` inputs
- **Error handling** — 502 on `anthropic.APIError`, 500 on unexpected exceptions
- **Response contract** — shape, types, and exact field echoing
- **HTTP & routing** — method enforcement (405), unknown routes (404), wrong content-type

---

## Prompt Engineering Notes

The prompt engineering in `app/prompts/templates.py` is intentional and worth reading. Key decisions:

- **System prompt sets the persona**: "You are a senior technical writer who specializes in developer-facing release documentation."
- **Audience mode injects a separate instruction block** rather than rewriting the whole prompt — this makes A/B testing tone easy.
- **Commits are passed as a structured block** with a clear delimiter so the model doesn't confuse them with instructions.
- **Output contract is enforced in the system prompt** — the model is explicitly told to return clean Markdown only, with no preamble, explanation, or code fences. No post-processing required.

This is the kind of prompt design that scales: clear persona, structured input, explicit output contract, and modular tone injection.

---

## Extending This

Some ideas for v2:

- **GitHub Actions integration**: trigger on tag push, auto-generate and commit `CHANGELOG.md`
- **Slack / email delivery**: pipe output to a webhook
- **Style profiles**: save named tone presets per client or project
- **Multi-repo aggregation**: merge logs from microservices into one unified changelog
- **Web UI**: a simple paste-and-click frontend (HTMX or plain HTML)

---

## License

MIT

---

## Author

Built by [Your Name](https://yoursite.com) as part of a portfolio of production-grade AI developer tools.
If you're looking for someone to build workflow automation with the Claude API, [let's talk](mailto:you@example.com).
