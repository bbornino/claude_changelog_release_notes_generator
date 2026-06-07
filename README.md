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
| AI Backend | Anthropic Claude API (`claude-sonnet-4-20250514`) |
| Output Format | Markdown |
| Env Management | `python-dotenv` |
| Testing | `pytest` + `httpx` |
| Linting | `ruff` |

---

## Project Structure

```
ai-changelog-generator/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entrypoint
│   ├── routers/
│   │   └── changelog.py     # POST /generate endpoint
│   ├── services/
│   │   └── claude_service.py  # Anthropic API calls + prompt logic
│   ├── models/
│   │   └── schemas.py       # Pydantic request/response models
│   └── prompts/
│       └── templates.py     # Prompt templates by audience mode
├── tests/
│   ├── test_changelog.py
│   └── fixtures/
│       └── sample_git_log.txt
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

### `POST /generate`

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

| Field | Type | Required | Description |
|---|---|---|---|
| `git_log` | string | ✅ | Raw output from `git log --oneline` or similar |
| `version` | string | ❌ | Version tag for the header (e.g. `v2.4.1`) |
| `audience` | enum | ❌ | `developer` (default), `client`, or `executive` |
| `tone_instructions` | string | ❌ | Optional freeform style/voice instructions |
| `date` | string | ❌ | Release date (defaults to today) |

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

Tests cover:
- Valid request → valid Markdown response
- Missing `git_log` → 422 validation error
- Empty `git_log` string → graceful error message
- All three audience modes return distinct output shapes
- Token usage is returned in every successful response

---

## Prompt Engineering Notes

The prompt engineering in `app/prompts/templates.py` is intentional and worth reading. Key decisions:

- **System prompt sets the persona**: "You are a senior technical writer who specializes in developer-facing release documentation."
- **Audience mode injects a separate instruction block** rather than rewriting the whole prompt — this makes A/B testing tone easy.
- **Commits are passed as a structured block** with a clear delimiter so the model doesn't confuse them with instructions.
- **Output format is explicitly specified** in the prompt using a Markdown skeleton, reducing hallucinated structure.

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
