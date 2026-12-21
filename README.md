# AI Product Manager

A Python toolkit for product management workflows: product and feature records, RICE/WSJF prioritization, sprint and release planning, research connectors and synthesis, hypothesis evaluation, and Markdown stakeholder reports. Data is stored in SQLite through SQLModel/Alembic, with a CLI demo, a weekly planning agent, and an optional Streamlit dashboard.

## Requirements

- Python 3.9+
- SQLite (bundled with Python)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r ai_product_manager/requirements.txt
python3 -m pip install -e ai_product_manager
```

Optional environment variables:

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | PRD drafting and LLM research synthesis |
| `GEMINI_MODEL` | Gemini model name (default `gemini-1.5-flash`) |
| `GITHUB_TOKEN` | Higher GitHub API rate limits for the issue connector |
| `SERPAPI_API_KEY` | SerpAPI Google News connector |
| `AIPM_DB_PATH` / `AIPM_DB_URL` | SQLite file path or SQLAlchemy URL |
| `AIPM_ARTIFACTS_DIR` | Output directory for generated Markdown artifacts |
| `AIPM_AGENT_CONFIG` | Path to an optional `agent_config.yaml` |

## Usage

Run the seeded demo, which creates a sample product, objectives, metrics, features, a release plan, a PRD, and Markdown reports in `artifacts/`:

```bash
python3 -m ai_product_manager
```

Run the weekly planning agent (requires a seeded database):

```bash
python3 -m ai_product_manager.agent
```

Run the optional Streamlit dashboard:

```bash
streamlit run ai_product_manager/ui/app.py
```

## Database migrations

```bash
python3 -m ai_product_manager.tools.migrate upgrade head
python3 -m ai_product_manager.tools.migrate revision -m "describe change" --autogenerate
python3 -m ai_product_manager.tools.check_migrations
```

The migration tools use Alembic with SQLite-compatible revisions. Avoid `ALTER COLUMN TYPE` in generated migrations.

## Tests and lint

```bash
python3 -m pytest ai_product_manager/tests -v
flake8 ai_product_manager --max-line-length=120 --exclude ui/.venv
```

## Project layout

```
ai_product_manager/
├── __main__.py          # Seeded CLI demo
├── agent/               # Weekly planning and retro agent loop
├── communication/       # Markdown status reports, PRDs, artifact writer
├── core/                # Product, Feature, AIProductManager models
├── evaluation/          # Hypothesis proposal and evaluation summaries
├── llm/                 # Optional Google Gemini client
├── persistence/         # SQLModel tables, engine setup, repositories
├── planning/            # Sprint/release planner and RICE/WSJF scoring
├── research/            # Market/user researchers, connectors, synthesis
├── strategy/            # Vision, objectives, success metrics
├── tools/               # Alembic migration and drift-check entry points
├── ui/                  # Streamlit dashboard
├── utils/               # Configuration and logging helpers
└── tests/               # Pytest suite
```

