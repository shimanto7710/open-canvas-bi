# OpenCanvas BI — Project status

## Current milestone

- Phase: **3 — LLM generation layer**
- Current task: **3.5 — Error handling and testing (verified)**
- State: Phase 1 verified complete. Phase 2 approved and started. Docker CLI and Compose installed; PostgreSQL 17 Compose configuration and private environment verified. PostgreSQL container and SQL query reported working by user; assistant verified Compose interpolation and configuration but cannot independently access Docker socket. Task 2.2 complete; nine Olist source CSVs verified, raw data excluded from Git. Task 2.3 design reviewed and approved to proceed. Task 2.4 complete: connection layer and all eight ORM models implemented and verified. Task 2.5 complete: initial revision 92a5b83ab584 applied; all eight business tables and the Alembic version table verified, no schema drift. Task 2.6 complete: all eight core tables imported and independently verified (550,761 records). Task 2.7 complete: analytics role created; all eight business tables verified SELECT-only, no public schema CREATE privilege. User confirmed login and negative write test. Analytics Python configuration and live login verified; all eight business tables are SELECT-only and public schema CREATE is denied. Migration role created, all nine tables transferred to it, and Alembic verified at head with no schema drift using the migration role. Analytics access remains read-only. Application role and live Python login verified; no business-table access. Configuration template updated and lint passed. Automated role initialization, migration, analytics grants and ingestion independently verified on isolated PostgreSQL port 5434; all eight row counts match (550,761 records), and repeat ingestion was rejected. Task 2.8 complete: deterministic JSON fixture and guarded transactional synthetic loader implemented and verified in the separate `opencanvas_eval` database on port 5434. Ten rows loaded across three tables; all eight expected measures verified through analytics credentials; duplicate import and main-database targeting rejected. Eight existing tests and Ruff checks passed.
- Completed implementation phases: 2 of 14.

## Completed planning

- Reviewed the original project specification and identified architecture improvements.
- Defined the MVP and revised the roadmap into fourteen independently verifiable phases (the last is optional), grouped into four delivery stages.
- Recorded learning-first mentoring rules, especially drift warnings and explicit architecture consistency.
- Confirmed project name OpenCanvas BI.

## Architecture decisions

| Decision | Status |
|---|---|
| Incremental, task-by-task implementation | Agreed direction |
| Olist historical data primary; synthetic fixtures separate | Agreed |
| Independent database, LLM, Text-to-SQL, RAG and analytics modules | Planned |
| Thin FastAPI MVP after Text-to-SQL; full API later | Planned |
| UI is optional after core deployment; tests and CI begin early | Planned |
| Direct tools before MCP | Planned |
| Deterministic calculations and validated chart specifications | Planned |
| Independent agents only for responsibilities requiring reasoning | Planned |
| Separate migration, application and read-only analytics roles | Implemented and verified |
| ORM models in `app/database/models/` alongside the database layer | Agreed |
| Preserve single-agent baseline before multi-agent comparison | Planned |
| Choose and document retrieval implementation ownership before RAG development | Required |
| Exact dependency versions and concrete module designs | To be decided at the relevant task |

## Verification

Git repository initialization and uv 0.14.0 verified. User ran `uv run python --version` successfully (Python 3.12.16); `.venv/bin/python --version`, `pyproject.toml` and `uv.lock` independently verified. `.python-version` now exists and contains `3.12`. Minimal `app/__init__.py`, `.gitignore`, `.env.example` and `README.md` verified; Git ignores `.env`, `.venv/` and test/lint caches. Pytest 9.2.0 and Ruff 0.17.8 installed as development dependencies. Verified 1 smoke test passed, Ruff lint passed and formatting check passed. No business functionality yet. Phase 2: SQLAlchemy 2.1, Psycopg 3.3, Pydantic and Pydantic Settings added via uv. Verified five tests, Ruff checks, and live SQLAlchemy `SELECT 1` through the local PostgreSQL connection. All eight model definitions compiled for PostgreSQL, required foreign keys resolved, and the live public schema was confirmed empty before migration. Initial Alembic revision `92a5b83ab584` then applied and verified; `alembic check` detects no changes; five tests and Ruff checks passed. Task 2.6: `scripts/ingest_olist.py` committed 550,761 business records in one transaction; all expected table counts verified, repeated import rejected without changing data, eight tests and Ruff checks passed. First commit `1ae29e4` pushed to `origin/main`. GitHub Actions CI run [51666907007](https://github.com/shimanto7710/open-canvas-bi/actions/runs/51666907007) verified completed with success.

ORM package relocation: user approved moving models to `app/database/models/`. Imports, migration environment and ingestion/tests updated; eight tests passed, changed files passed Ruff lint, all files passed formatting, and `alembic check` found no schema changes. The earlier import-order lint issue was subsequently resolved.

## Deferred ideas / questions

None yet. Record off-roadmap ideas here without implementing them prematurely.

## Next step

Task 3.1: user approved moving to Phase 3. Ollama CLI and local `qwen3:4b` model verified installed; user reports standalone inference works. Task 3.2: LangChain ChatOllama selected as the single Python model integration; settings, factory, and live invocation verified. A bounded 256-token invocation took about 8.33 seconds in one diagnostic run; notebook delays remain unconfirmed. Keep exploratory notebooks separate from application code. Task 3.3: message roles exercised; reasoning, token limit and HTTP timeout configured via LLMSettings and model factory verified. Task 3.4 complete: BusinessConcept schema and live LangChain structured invocation verified; received a valid Pydantic object in 2.21 seconds (one diagnostic run). Task 3.5: added LLMInvocationError and invoke_model; mocked success and timeout failure handling verified, all nine tests passed (local diagnostic environment without proxy variables), and changed Python files passed Ruff. Notebook lint warnings remain before committing Phase 3. Phase 3 functional exit gate met; next clean up notebook and commit before Phase 4. Phase 2 commit `61274df` pushed; GitHub Actions run 52035108403 succeeded.

Task 2.8: user completed three manual benchmarks (99,441 orders; 16,008,872.12 total recorded payments; eight order-status counts) and requested to skip further manual queries for now. Synthetic fixture and importer independently verified; retain further SQL benchmarks for the Text-to-SQL evaluation milestone. Phase 3 approved and started. Fresh database setup, duplicate-import rejection and README setup instructions verified. Geolocation remains deferred; expand evaluation fixture coverage when needed. User performs implementation unless explicitly requesting specific changes. Raw CSVs remain excluded from Git; source redistribution terms still require verification before publication.
