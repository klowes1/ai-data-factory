# Decisions

A running log of design choices, data-quality findings, and the reasoning behind them. Newest entries go at the bottom. Add a date to each entry when you write it.

---

## 1. DuckDB as the SQL engine

**Context:** The agent needs a SQL engine to validate against and run queries on, ideally something that runs locally with no infrastructure.

**Decision:** Use DuckDB, loaded from the source CSVs into a single local database file.

**Why:** It's free, needs no server, reads CSV directly, handles millions of rows quickly, and its SQL dialect is close to what Databricks SQL users would write, so the approach carries over to a warehouse.

**Trade offs:** It's single node and the database file is rebuilt from the CSVs rather than shared, which is fine for a project at this scale.

---

## 2. Scope: one year of data (2024)

**Decision:** Use the *Iowa Liquor Sales, 2024* dataset only (2,590,975 rows, January 1 to December 31, 2024).

**Why:** A complete calendar year supports realistic questions by month, county, category, and vendor, and it's small enough to iterate on quickly. The source publishes one dataset per year, so adding years later is a matter of adding files.

---

## 3. Data grain is one row per invoice line item

**Finding:** Row count and distinct `invoice_id` count are identical (2,590,975), so `invoice_id` identifies a line item, not a whole invoice.

**Decision:** Document the grain in the dictionary, and add a note that counting rows counts line items; use `COUNT(DISTINCT ...)` for stores or other entities.

**Why:** Getting the grain wrong is a classic source of plausible-but-wrong SQL, such as double counting or counting line items when the question is about stores.

---

## 4. Dropped two entirely empty columns

**Finding:** `state_bottle_cost` and `state_bottle_retail` are 100% empty in the 2024 source CSV (verified in the raw file, not just after loading). DuckDB inferred them as text, which broke arithmetic in my first verification query.

**Decision:** Exclude both columns at ingest and remove them from the dictionary.

**Why:** If they stayed in the schema, a model would write queries against columns that can only return nothing. Per-bottle price can still be derived as `SUM(sales_dollars) / SUM(sales_bottles)`, and the dictionary says so.

---

## 5. Checked assumptions in the dictionary against the data

**Context:** My first draft of the `sales_dollars` description said it equals bottles sold times the state retail price. That claim came from an AI-assisted outline of what this dataset usually contains.

**Finding:** The retail price column turned out to be empty, so the claim couldn't be verified.

**Decision:** Reword it to what I can verify: "Total dollar amount of the line item." Run the verification script before trusting any description that makes a claim about the data.

**Why:** AI suggested documentation reads confidently whether or not it's right. The dictionary feeds the model's prompt, so an unverified claim becomes an unverified answer later.

---

## 6. Data dictionary is JSON, stored in `config/`

**Decision:** A single `config/dictionary.json`, committed to the repo, with per table description, grain, and notes, and per column description, role (`dimension`, `measure`, `identifier`, `date`), and a `sensitive` flag.

**Why JSON:** No extra dependency, one format across the project, and the same format the model's structured output and the API will use. YAML would have allowed comments and nicer multi-line text, but consistency won.

**Why roles:** Numeric codes like store, item, and county IDs are identifiers, not measures. Labeling them tells the model not to sum them. The `sensitive` flag will drive guardrails later.

**Guard rails for the dictionary itself:** Tests fail if the dictionary and the database disagree on column names, if any placeholder remains, or if a role isn't one of the allowed values.

---

## 7. Validator parses SQL instead of pattern matching

**Decision:** Use sqlglot to parse generated SQL into a syntax tree, then check it: SELECT statements only, every table and column must exist in the catalog, and table aliases, CTEs, and select aliases are handled.

**Also blocked:** Table functions such as `read_csv('...')`. DuckDB can read local files through them, so allowing them would let generated SQL bypass the schema entirely.

**Known limits:** The validator checks names, not meaning. It can't tell whether a query answers the user's question correctly. That's what the evaluation harness is for.

---

## 8. Executor is read-only with a row cap

**Decision:** Run queries on a read only DuckDB connection, wrap them in an outer `LIMIT`, and return errors as data instead of raising.

**Why:** Even if something gets past validation, it can't modify the data. Returning errors as data lets the agent feed them back to the model for a retry.

**Still to add:** Query timeouts, restricted column enforcement, and the approval gate (guardrails phase).

---

## 9. Code layout: `src/` for the package, `scripts/` for one off tools

**Decision:** Library code lives in `src/factory/`. Ingest and data checking scripts live in `scripts/`. Paths and settings come from one `config.py`.

**Why:** Scripts are run once; library code is imported and tested. Central path handling means everything works regardless of which directory a command is run from.

---

## Upcoming decisions

- Which model provider to use first, and how to keep the provider swappable behind a single function
- Evaluation design: number of cases, repeated runs per case, and how to score "correct"
- How the approval gate works so that the model can never approve its own output
- Deployment: how the CI pipeline reaches the server, and how to keep a public demo safe and cheap

---

## How I use AI coding assistants

I use an AI assistant for planning, drafting code, and debugging, and I treat everything it produces as a draft to verify. Practices I follow:

- Run the code and the tests myself before committing anything
- Check claims about the data against the data (see entry 5)
- Keep a record here of what I changed or rejected
