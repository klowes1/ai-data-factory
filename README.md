# AI Data Factory (mini)

A small, governed natural language to SQL agent over public Iowa data. A user asks a question in plain English, a language model proposes a query, and **deterministic code checks that query against the real database schema before anything runs.**

> **Status: in progress.** Phase 1 (schema catalog, data dictionary, SQL validator, read only executor) is built and tested. The LLM agent, evaluation harness, guardrails, API/UI, and deployment are planned (see [Roadmap](#roadmap)).

## Why this project

AI output is only useful if you can tell when it's trustworthy. This project is built around that idea:

- **The model proposes; code verifies.** Generated SQL is parsed and every table and column it names is checked against the live schema.
- **Nothing the model writes can approve itself.** Execution is read only and gated by checks that live outside the model.
- **Quality is measured, not assumed.** An evaluation suite (planned) will report pass rates and failure modes across models and prompts.

## Data

[Iowa Liquor Sales, 2024](https://data.iowa.gov/catalog/dataset/1261), published by the State of Iowa Alcohol Operations Bureau. It contains spirits purchases by Iowa Class E liquor licensees (grocery, liquor, and convenience stores), by product and purchase date.

- 2,590,975 rows, January 1 to December 31, 2024
- Grain: one row per product line item on a store purchase invoice
- Amounts reflect what stores purchased, not consumer retail prices
- License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Two columns in the source (`state_bottle_cost`, `state_bottle_retail`) are entirely empty, so they are excluded. See [DECISIONS.md](DECISIONS.md).

The data is not stored in this repo.

## Setup

Requires macOS or Linux, [Homebrew](https://brew.sh) (or another way to install `uv`), and Python 3.12.

```bash
brew install uv
git clone https://github.com/klowes1/ai-data-factory
cd ai-data-factory
uv sync
```

Download the data and build the database:

```bash
mkdir -p data
curl -L -o data/liquor_2024.csv "https://idh-be.iowa.gov/api/v1/datasets/1261/rows.csv"
uv run python scripts/ingest.py
```

Run the tests:

```bash
uv run pytest
```

## How it works

```
question ──► LLM (planned) ──► proposed SQL
                                   │
                     validator: parse, allow SELECT only,
                     verify tables and columns exist
                                   │
                     executor: read-only connection, row cap
                                   │
                                results
```

| Component | File | What it does |
|---|---|---|
| Catalog | `src/factory/catalog.py` | Reads tables, columns, and types straight from DuckDB |
| Dictionary | `config/dictionary.json` | Plain-English description, role (dimension, measure, identifier, date), and sensitivity flag for every column |
| Validator | `src/factory/validator.py` | Parses SQL with sqlglot, allows SELECT only, rejects unknown tables and columns and table functions such as `read_csv` |
| Executor | `src/factory/executor.py` | Runs queries on a read-only connection with a row limit and returns errors instead of raising |

## Project layout

```
config/        data dictionary
data/          CSVs and the DuckDB file (gitignored)
scripts/       ingest and data-checking scripts
src/factory/   the package
tests/         pytest suite
DECISIONS.md   design decisions and data-quality findings
```

## Roadmap

- [x] Ingest the CSV into DuckDB
- [x] Schema catalog and data dictionary, with tests that keep them in sync
- [x] SQL validator (aliases, CTEs, table aliases, table functions blocked)
- [x] Read only query executor with a row cap
- [ ] LLM agent: structured output, validation, retries with error feedback
- [ ] Guardrails: restricted columns, approval gate, prompt injection tests
- [ ] Evaluation harness: test cases, repeated runs, model and prompt comparison
- [ ] FastAPI backend and a small UI showing inputs, outputs, and eval results
- [ ] Docker and CI (tests and evals on every push)
- [ ] Deployment to a self hosted server
- [ ] MCP server or retrieval with citations

## Attribution

Data: State of Iowa, Alcohol Operations Bureau, *Iowa Liquor Sales, 2024*, via the Iowa Data Hub (data.iowa.gov), licensed under CC BY 4.0.
