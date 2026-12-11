# content-publisher

A [CrewAI](https://docs.crewai.com) flow that publishes a weekly web post, plus X and Instagram messages, based on the book *L'alçada dels campanars* (bell towers of Catalonia). Each run takes the next bell tower in the ordered list, drafts a post from the book, and sends it to a human supervisor for approval on Telegram before anything goes live.

> **Status: early prototype.** The content crew reads a tower's pages from the book and drafts the Catalan post, fact check and social messages. The flow does not yet pick towers from the list, pick photos, check links, ask for approval, or publish. Those, and the WordPress/Telegram/X/Instagram integrations, are the target design (see [`docs/`](docs/)).

## Contents

- [What it does](#what-it-does)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Data files](#data-files)
- [Development](#development)
- [Documentation](#documentation)
- [License](#license)
- [Changelog](#changelog)

## What it does

Target workflow, from [`docs/design-agent-brief.md`](docs/design-agent-brief.md) and [`docs/decisions.md`](docs/decisions.md):

1. **Trigger:** every Thursday at 19:00.
2. **Select:** read the last post published (`inputs/last-posted.csv`) and take the next entry from the ordered list (`inputs/llista-esglesies-campanars.csv`).
3. **Draft:** write a Catalan web post (at least 100 words) from the book's section for that tower, paraphrasing and crediting the book. Find photos for it in `inputs/images/campanars/<index>/` and match them to the entry through `state/photo_map.csv`.
4. **Messages:** write the X and Instagram messages for the post.
5. **Approve:** send the post and both messages to the supervisor on Telegram and wait for yes or no. Without an answer by 21:00, save everything as WordPress drafts.
6. **Publish:** on yes, publish to WordPress, then X, then Instagram, and update `last-posted.csv`. On no, save the three items as WordPress drafts.

The agent never publishes without approval and never adds facts that are not in the book.

## Project structure

```
proto-content-publisher/
├── pyproject.toml              # Package metadata, dependencies, console scripts, CrewAI project id
├── uv.lock                     # Locked dependency versions (commit this)
├── .env.example                # Template for the required environment variables
├── .env                        # Your local secrets (git-ignored, never commit)
├── .gitignore
├── LICENSE                     # MIT
├── README.md                   # This file
├── SETUP.md                    # Original environment setup notes from the CrewAI template
├── AGENTS.md                   # Shared instructions for coding agents (CrewAI conventions)
├── CLAUDE.md                   # Claude Code entry point; imports AGENTS.md
├── CURSOR.md                   # Cursor entry point; imports AGENTS.md
├── GEMINI.md                   # Gemini CLI entry point; imports AGENTS.md
│
├── src/content_publisher/      # Python package (installed as `content_publisher`)
│   ├── __init__.py
│   ├── main.py                 # ContentFlow: the flow, plus the entry points kickoff/plot/run_with_trigger
│   ├── crews/
│   │   └── content_crew/
│   │       ├── content_crew.py # ContentCrew: @CrewBase class, agents, tasks, guardrails
│   │       ├── models.py       # Pydantic outputs: BookSection, WebPost, FactCheckReport, SocialMessages
│   │       └── config/
│   │           ├── agents.yaml # Roles, goals, backstories (book_researcher, post_writer, fact_checker, social_writer)
│   │           └── tasks.yaml  # Task descriptions and expected outputs
│   └── tools/
│       ├── __init__.py
│       ├── wordpress_client.py # create_post(): creates a WordPress post from markdown (REST API)
│       ├── social_client.py    # post_to_x() and post_to_instagram() (X API v2, Instagram Graph API)
│       ├── telegram_client.py  # Sends messages and waits for the supervisor's yes or no (long polling)
│       ├── book_section_tool.py # BookSectionTool: reads a PDF page range of the book
│       └── custom_tool.py      # Example BaseTool from the template (MyCustomTool), unused
│
├── inputs/                     # Source material; read-only for the flow
│   ├── alçadescampanars2.pdf   # The book (text-readable PDF)
│   ├── llista-esglesies-campanars.csv  # Ordered list of 1,475 parish bell towers
│   ├── last-posted.csv         # Last post published; the only state file the flow updates
│   └── images/
│       ├── background5.jpg     # Background images
│       ├── background6.jpg
│       └── campanars/<index>/  # Photos per tower, one folder per index (1–1505)
│
├── state/                      # Generated data (git-ignored)
│   └── photo_map.csv           # Index → municipality, parish, photo count, first photo
│
├── docs/
│   ├── design-agent-brief.md   # Agent brief: problem, workflow, boundaries, risks
│   └── decisions.md            # Decisions from the refinement session and open questions
│
└── output/                     # Created at run time by the flow; holds post.md
```

### Key files

| Path | Purpose |
|---|---|
| `src/content_publisher/main.py` | Defines `ContentState` and `ContentFlow`. The `@start` step reads an optional trigger payload with `index`, `municipality`, `parish` and `pages`; `generate_content` runs `ContentCrew`; `save_content` writes `output/post.md`; `request_approval` (a `@router`) sends the post to Telegram and waits; on yes, `publish_to_wordpress` and `publish_social` run; otherwise `abort_publishing` runs and nothing is published. |
| `src/content_publisher/crews/content_crew/content_crew.py` | `ContentCrew`, a sequential crew with four agents and four tasks. Agents and tasks are loaded from `config/*.yaml`. Two guardrails (minimum words, X length) make the agent retry when a draft fails. |
| `src/content_publisher/crews/content_crew/config/*.yaml` | Prompts for the crew. Placeholders such as `{municipality}` and `{pages}` are filled from `kickoff(inputs=...)`. |
| `src/content_publisher/tools/book_section_tool.py` | `BookSectionTool`: reads a PDF page range of the book with `pdfplumber`. |
| `src/content_publisher/tools/custom_tool.py` | Template tool, not used by the crew. |
| `inputs/llista-esglesies-campanars.csv` | Semicolon-separated list. Columns: type, comarca, municipality, parish, tower type, height, PDF line, note. The list order decides which post comes next. |
| `inputs/last-posted.csv` | Same format as the list. Holds the last published entry; updated after each successful publish. |
| `state/photo_map.csv` | Semicolon-separated mapping from the list index to its photo folder: `Index;Municipi;Advocacio;Fotos;Primera foto`. Generated for review before the first run. |

## Requirements

- Python 3.10 to 3.13 (`requires-python = ">=3.10,<3.14"`)
- [uv](https://docs.astral.sh/uv/) for dependencies (do not use pip)
- An Anthropic API key (the default model is `anthropic/claude-sonnet-5-5`)
- Optional: the [CrewAI CLI](https://docs.crewai.com/en/installation), `uv tool install crewai`

## Installation

```bash
git clone <repository-url> proto-content-publisher
cd proto-content-publisher

# Install the locked dependencies into .venv
uv sync

# Create your local environment file and fill in the values (see Configuration)
cp .env.example .env
```

`uv sync` reads `pyproject.toml` and `uv.lock`, so everyone gets the same versions. To update CrewAI, see the instructions in [`AGENTS.md`](AGENTS.md).

## Configuration

All settings live in `.env`. Copy `.env.example` and fill in the blanks. Never commit `.env`.

| Variable | Used for |
|---|---|
| `CONTENT_LLM_MODEL` | Model for the drafting agents, as a CrewAI model string (default `anthropic/claude-sonnet-5-5`). |
| `ANTHROPIC_API_KEY` | Key for the model above. |
| `CONTENT_MIN_WORDS` | Minimum length of a web post (default `100`). |
| `CONTENT_EXCLUDE_CREDITED_PHOTOS` | Skip photos whose filename credits a photographer until rights are confirmed (default `true`). |
| `INVENTARI_URL` | Second external link in every post. To be confirmed. |
| `WP_URL`, `WP_USER`, `WP_APP_PASSWORD` | WordPress site and an application password for the account that creates posts. |
| `WP_POST_STATUS` | `draft` (default, saved but not public) or `publish`. The flow's last step creates the post with this status. |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Bot token and the supervisor's chat. The flow sends the post there and only answers from this chat count. |
| `APPROVAL_DEADLINE` | Local time, today, to wait for the supervisor (default `21:00`). No answer by then means the post is not published. |
| `SOCIAL_PUBLISH` | `true` sends the X and Instagram posts from the flow. Default `false`: the messages are printed only. Needs `WP_POST_STATUS=publish`, because both posts link to the WordPress post. |
| `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_SECRET` | X API credentials; the app must have write access. |
| `IG_USER_ID`, `IG_ACCESS_TOKEN`, `IG_GRAPH_VERSION` | Instagram business account and Graph API version (default `v21.0`). |

> The `.env.example` declares all of these, but the code only reads `CONTENT_LLM_MODEL` (the drafting agents' model, with `ANTHROPIC_API_KEY` as its key). The rest are for integrations still to be built.

## Usage

Run commands from the project root.

### Run the flow

```bash
uv run kickoff          # or: uv run run_crew, or: crewai run
```

This creates `output/post.md` with the Catalan web post drafted for the tower set in `ContentState` (default: Adons, PDF page 11). The fact check result is printed to the console.

### Run with a trigger payload

```bash
uv run run_with_trigger '{"municipality": "Adons", "parish": "Sant Vicenç", "pages": "11-11"}'
```

The payload can also set `index`. The page range is still a placeholder until the tower-to-page mapping is decided (see `docs/decisions.md`).

The payload must be a JSON object. The flow reads `topic` from it.

### Draw the flow

```bash
uv run plot             # writes a diagram of the flow
```

### Run through the CrewAI CLI

```bash
crewai run
```

### Inspect the inputs

```bash
# Number of towers in the list
wc -l inputs/llista-esglesies-campanars.csv

# Photos available for tower number 1000
ls inputs/images/campanars/1000/
```

## Data files

| File | Format | Notes |
|---|---|---|
| `inputs/llista-esglesies-campanars.csv` | UTF-8 with BOM, `;` separated | Never modified by the flow. |
| `inputs/last-posted.csv` | Same as above | Only state file; updated after a successful publish. |
| `state/photo_map.csv` | `;` separated, 1,475 rows | Ignored by git. Review before the first publish. |
| `inputs/images/campanars/<n>/` | JPG and some TIF | 42 folders are empty; 2 `.tif` files need converting to JPG. Folder numbers do not follow the CSV order, so match by municipality and parish. |

## Development

- **Add an agent or task:** edit the YAML files in `config/`, then add the matching `@agent` or `@task` method in `content_crew.py`.
- **Add a tool:** subclass `BaseTool` in `src/content_publisher/tools/`, or use `@tool` from `crewai.tools`, and attach it to an agent.
- **Change the flow:** edit `ContentFlow` in `main.py`. Each `@listen(step)` runs after `step` and receives its return value.
- **Add a dependency:** `uv add <package>`, then commit `pyproject.toml` and `uv.lock`.
- **Check the CrewAI version:** `uv run python -c "import crewai; print(crewai.__version__)"`.

## Documentation

- [`docs/design-agent-brief.md`](docs/design-agent-brief.md): the full agent brief (problem, workflow, boundaries, risks, acceptance criteria).
- [`docs/decisions.md`](docs/decisions.md): decisions taken and open questions before the first build.
- [`AGENTS.md`](AGENTS.md): working conventions for coding agents on this CrewAI project.
- [`SETUP.md`](SETUP.md): environment setup notes inherited from the CrewAI template.

## Open questions

From [`docs/decisions.md`](docs/decisions.md):

1. Confirm that the book's permission covers photos credited to a photographer (for example, `Girona, Sant Feliu, d'Artur Gonzàlez, 1995, 1.tif`).
2. Confirm the photo-to-entry matching, using the generated `state/photo_map.csv`.

## License

MIT. See [LICENSE](LICENSE).

## Changelog

### v0.2.0 — 2026-12-11

**Added**
- Content flow that takes the next bell tower from the ordered list, drafts a Catalan web post from the book, and writes X and Instagram messages for it.
- Content crew with four agents (book researcher, post writer, fact checker, social writer) and guardrails for minimum post length and X message length.
- Telegram approval step: the post is sent to the supervisor, and nothing is published without a yes.
- Publishing clients for WordPress (posts as drafts or published), X and Instagram, switched off by default.
- Book section tool that reads a page range of the PDF.
- Project documentation: agent brief, design decisions and setup notes.

**Changed**
- Social messages are printed and not sent unless `SOCIAL_PUBLISH=true` is set and `WP_POST_STATUS=publish`.
