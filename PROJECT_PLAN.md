# OpenCanvas BI — Canonical project plan

**Subtitle:** Multi-Agent AI Business Intelligence Platform  
**Purpose:** Learning-first AI engineering portfolio project building on ResolvePilot.  
**Project name decision:** OpenCanvas BI replaces the name InsightPilot used in the original specification.

## Product objective

Build an AI-powered business intelligence platform that answers natural-language business questions using structured business data and documentation, performs statistical analysis, produces suitable visualizations, validates findings, and generates evidence-based reports. Use the Olist historical e-commerce dataset as the main business data source, plus isolated, deterministic synthetic fixtures for evaluation; distinguish verified observations, possible explanations, and unsupported causal claims.

## Minimum viable product

The first local MVP is a natural-language question converted to SQL using relevant schema context, validated and executed with authorized read-only access, and answered with verified evidence through the Python service and a runnable local demonstration. Tabular data and verified answers come first; validated charts are added in Phase 7. By user decision, defer the HTTP interface until Phase 12, immediately before AWS deployment in Phase 13. Start with one clear execution path and keep it working before expanding.

## Delivery approach

Use modular, incremental delivery in one codebase: each phase has a narrow responsibility, stable input/output contracts, a runnable demonstration, tests and a completion gate. Build independently testable services and tools before connecting them. Integration does not require rewriting a working module. Keep an independently runnable local vertical slice early; integrate the core services in LangGraph before adding the HTTP interface in the production-readiness stage. Use CI, tests, configuration and security from the start, expanding them as capabilities arrive. No microservices solely for the sake of complexity; MCP boundaries are introduced only when useful.

## Target responsibilities

- **Data Analyst Agent:** handle user-requested analysis end to end using existing RAG, schema discovery, validated read-only SQL, deterministic statistical calculations, and validated chart selection/rendering. Use LangGraph for controlled tool calls, shared state, conditional routing and bounded SQL recovery. Return structured evidence and results without requiring the second agent.
- **Business Insight Agent:** use verified analytical results, relevant analysis history and business knowledge to identify unusual patterns, trends and potential business issues, suggest follow-up questions and formulate evidence-based recommendations. When necessary, request additional investigations from the Data Analyst Agent through a bounded, structured interface. Distinguish verified observations from hypotheses and avoid unsupported causal claims.
- **Validation and reporting:** keep deterministic SQL, numerical and chart checks within the analyst workflow. Both agents ground their outputs in verified evidence; do not introduce an always-on reviewer agent or split a single analytical query across agents.

**Multi-agent target decision (2026-12-29):** the user approved a two-agent architecture with distinct analytical and proactive insight responsibilities, replacing the earlier four-agent functional supervisor-worker proposal. Phase 8 delivers the independently usable Data Analyst Agent; Phase 9 adds the Business Insight Agent as a required learning and portfolio milestone. Ordinary questions must work without the Insight Agent. Insight generation is initially explicitly requested or enabled; optional background execution can be explored after the direct integration works. Reuse existing service contracts and model provider rather than duplicating analytics tools. Measure benefit, latency and additional model calls; persistent history and autonomous investigation are introduced incrementally.

## Technology choices

Initial: Python 3.12 (verify compatibility), uv with a committed lockfile, Pydantic, PostgreSQL, SQLAlchemy, Psycopg 3, Alembic, Pytest, Ruff, Docker Compose. Introduce later at the relevant phase: FastAPI (Phase 12), LangChain, LangGraph, Ollama with optional cloud provider, SQLGlot, pgvector, hybrid retrieval with BM25/RRF/cross-encoder reranking, Pandas/NumPy/SciPy, Plotly, MCP, Langfuse or LangSmith, SSE, GitHub Actions, AWS. React/TypeScript frontend is optional and comes last. Verify versions against official documentation at implementation time.

Use a simple model-provider boundary to allow model substitution without redesigning workflows. Avoid premature abstractions or installing later-phase dependencies before needed.

## Canonical roadmap (revised modular delivery)

### Stage A — Foundations

#### Phase 1 — Project setup and engineering foundation
- Initialize repository and Python/uv environment, lockfile, project layout and environment configuration.
- Configure Ruff, Pytest, Git ignore rules and basic CI; document local run/test instructions.
- **Exit gate:** clean install, smoke test and lint/test command work. No AI or database dependencies yet beyond those justified by this task.

#### Phase 2 — Database initialization and business dataset
- Set up PostgreSQL and Docker Compose; define schema, relationships, SQLAlchemy connection/models and Alembic migrations.
- Import the nine Olist CSVs as needed from the local `data/` directory; develop reproducible, isolated fixed-seed synthetic evaluation fixtures for known results and edge cases. Keep raw downloads out of Git and document source, limitations and license/redistribution terms before publishing data. Configure separate migration, application and analytics roles, with read-only analytics access.
- **Exit gate:** fresh database can be migrated and seeded reproducibly; manual benchmark queries work; write attempts by analytics credentials fail.

#### Phase 3 — LLM generation layer
- Configure Ollama and a narrow provider interface for model substitution. Learn messages, prompts, model parameters, structured output, error/timeout handling and token metadata when available. Choose explicitly where LangChain owns model integration.
- **Exit gate:** standalone model invocation and validated structured output work; provider is mockable for offline tests. No RAG or autonomous agents yet.

### Stage B — Independently working capabilities and a local MVP

#### Phase 4 — Secure Text-to-SQL
- Build schema discovery, SQLGlot parser-based validation, authorized read-only execution with limits/timeouts, SQL generation and fail-fast, user-friendly error reporting (automatic correction deferred by user decision). Return typed question/query/result/evidence objects. Compare against independently calculated expected results.
- **Exit gate:** known business questions return correct results; prohibited statements, unauthorized access and oversized queries are rejected or bounded. Run independently from FastAPI and agents.

#### Phase 5 — FastAPI and HTTP MVP (deferred to Phase 12)
- User decision (2026-12-28): skip API implementation at this point; retain phase numbering for continuity and move this milestone into Phase 12 immediately before AWS deployment. Do not install FastAPI or create endpoints in Phases 6–11.
- **Deferred exit gate:** one HTTP request returns verified business evidence via the existing service contracts; health/readiness and API integration tests pass in Phase 12. This milestone is not completed merely by deferring it.

#### Phase 6 — RAG / knowledge retrieval module
- Prepare business documentation and KPI definitions. Explicitly document framework versus custom ownership for ingestion, chunking, embeddings, vector storage, BM25, hybrid fusion, reranking and citations. Start with one retrieval path, then add justified improvements as measured experiments, not parallel competing defaults.
- **Exit gate:** independently testable retrieval with known expected sources and measured precision/recall. Expose a stable knowledge retrieval service; test it separately before integrating orchestration.

#### Phase 7 — Analytics and visualization module
- Implement deterministic statistical calculations, comparisons, growth, anomaly detection and correlation, with verified units and source data. Return validated Plotly-compatible chart specs (bar/line/pie/scatter/histogram/heatmap/box as useful). Only consider isolated generated Python execution later if needed.
- **Exit gate:** given a known data table, correct statistics and chart specifications are produced without a language model inventing data. The MVP can now present chart data when applicable.

### Stage C — Agent engineering

#### Phase 8 — Data Analyst Agent with LangGraph
- User decision (2026-12-29): replace repeated LLM-driven tool selection with a single structured SQL-and-operations plan, followed by deterministic LangGraph routing for data requests. Start with hybrid RAG and existing schema-grounded SQL generation; reuse validated read-only execution and deterministic calculations/chart rendering. Preserve the existing standalone SQL service/benchmarks and prior tool-calling experiment for comparison rather than running competing default paths.
- Return an optional summary column and chart specification from the SQL generation call; validate against actual query results, then route to summary, chart, both or completion. Do not make additional LLM calls solely to select tools. Add bounded SQL/plan recovery and evaluate accuracy, routing and latency. Handle knowledge-only questions through a separate explicit entry path later; the initial SQL-first workflow is for data questions only.
- **Exit gate:** independently usable analyst returns verified SQL results, applicable statistics and charts through existing services, supports knowledge/combined questions via an appropriate route, and has representative evaluation before Phase 9. Distinguish the plan-driven workflow from a fully autonomous tool-calling loop.

#### Phase 9 — Business Insight Agent and multi-agent coordination
- Implement a second independently reasoning agent with its own prompt, structured insight output and explicit access to verified analysis results, relevant history and business knowledge. Identify anomalies and trends, highlight meaningful changes, and suggest evidence-backed follow-up investigations.
- Introduce appropriately scoped analysis history and agent-to-agent requests: the Insight Agent can request new analyses through the Data Analyst Agent, without duplicating SQL generation, splitting a single query into domain workers or bypassing existing database permissions. Bound follow-up iterations and handle errors. Treat potential causes as hypotheses until supported by evidence.
- Keep ordinary analytical requests on the Phase 8 path; enable proactive insights optionally and explore background execution only after the direct integration is verified. Record agent/tool calls, evidence, errors/retries, latency and available token counts without exposing private reasoning.
- **Exit gate:** the analyst works independently; the insight agent produces useful, grounded findings and follow-up suggestions from real results/history, can request a bounded additional analysis, and is evaluated for usefulness, faithfulness, latency and additional model calls.

#### Phase 10 — MCP integration
- Learn MCP hosts, clients, servers, tools, resources, prompts, transport and discovery. Expose the existing controlled database, analytics and knowledge tools through MCP; compare direct integration and MCP via the same contracts.
- **Exit gate:** a selected MCP tool produces the same authorized result as the direct tool, with tests. Do not duplicate underlying business logic.

#### Phase 11 — Durable workflows and human-in-the-loop
- Expand persistence/checkpointing for pause, resume, approvals, rejection and expiration. Apply approvals to resource-intensive queries, isolated code execution if introduced, sensitive exports and authorized restricted data. Database writes remain prohibited for analytics, even with approval.
- **Exit gate:** an authorized workflow pauses and resumes after approval, survives a restart where configured, and handles rejection consistently.

### Stage D — Production readiness and delivery

#### Phase 12 — FastAPI, full API, evaluation, observability and hardening
- First implement the deferred Phase 5 FastAPI interface with health/readiness, analysis endpoint, typed request/response contracts, error mapping and HTTP integration tests. Keep the existing services independently runnable; verify an end-to-end HTTP business question.
- Then expand REST API for conversations, runs/status, reports, approvals and documents; implement SSE, authentication, authorization, error handling, rate limits, audit logging and sensitive data redaction. Stream user-facing progress and summaries, never private reasoning.
- Consolidate benchmark datasets built throughout earlier phases; compare deterministic baseline when useful, single-agent, multi-agent and validated/corrected systems. Measure SQL/result accuracy, retrieval relevance, routing, tool selection, task success, numerical accuracy, citations, faithfulness, latency, tokens, cost and retries. Integrate Langfuse or LangSmith to trace and monitor without leaking sensitive information.
- **Exit gate:** reproducible benchmark report, meaningful traces, security and integration tests, CI checks, README and architecture documentation.

#### Phase 13 — Containerization and AWS deployment
- Finalize production Docker image and configuration; select cost-conscious AWS compute, database, secret/configuration and networking options at implementation time. Deploy to a staging environment, run health/readiness checks and smoke tests, configure logs/monitoring, document deployment and rollback.
- **Exit gate:** deployed backend reachable as intended, secure configuration, successful end-to-end smoke tests and documented costs/tradeoffs. Deployment is not considered completed until verified.

#### Phase 14 — Optional portfolio frontend
- Add a small, visually distinct dashboard for natural-language business questions, conversation history, live progress, interactive charts, evidence, reports and approval controls. Keep the backend contract stable; do not make frontend work a prerequisite to core AI engineering.
- **Exit gate:** demo of the real deployed or local backend with an example business investigation, source results and chart; no fabricated live results.

### Phase 1 detailed tasks

- 1.1 Initialize repository and Python environment.
- 1.2 Configure `pyproject.toml`, uv lockfile and initial dependency management.
- 1.3 Configure `.env.example`, `.gitignore` and minimal project layout.
- 1.4 Configure Ruff and Pytest with a meaningful initial smoke test.
- 1.5 Configure a basic CI workflow and document local development commands.
- 1.6 Verify the setup; update status and obtain approval before Phase 2.

### Phase completion contract

For each phase, document scope and ownership, interface contracts, prerequisites, file changes, small tasks, run/test instructions, verified results, known limitations and the next dependency. Keep the working implementation consistent between phases. Prefer a reviewable commit after each verified milestone when the user requests Git operations. Unit/integration tests and security are incremental, not deferred wholesale until Phase 12. Exploratory alternatives stay separate and are only adopted with explicit approval.

## Data domains

Business tables initially follow available Olist data: customers, product categories/translations, products, sellers, orders, order_items, order_payments and order_reviews; consider geolocation separately. Refunds, campaigns, traffic and inventory are not present in the downloaded Olist CSVs and must not be presented as real source data. Application tables as needed: users, conversations, messages, analysis_runs, agent_executions, generated_reports, knowledge_documents, document_chunks, evaluation_results, approval_requests. Introduce models incrementally rather than creating all tables in advance.

## API direction

REST endpoints under `/api/v1` for conversations, analysis (including `/stream`, run detail/status), reports, approvals (approve/reject), and documents. System endpoints `/health` and `/ready`. Finalize request/response schemas and APIs when implementing their phases.

## Security boundaries

Read-only analytics credentials, authorized schemas/tables, SQL parser-based statement validation, reject unauthorized/write statements, query timeouts and row limits, authentication and role checks, tool validation, prompt-injection defense (documents and tool results are untrusted data), rate limits, masking, audit logging, and secure configuration. Never run unrestricted model-generated code in the FastAPI process; if later needed, use an isolated runner with restricted network, filesystem, time, CPU and memory.

## Initial directory direction

Start with a minimal `app/` package, `tests/`, `pyproject.toml`, `.env.example`, `.gitignore`, `README.md` and `PROJECT_STATUS.md` as needed. Add `core/`, `database/` (with ORM models in `database/models/`), `api/`, `main.py`, `scripts/` and `docs/` at their relevant milestones. Add agent, workflow, tool, retrieval, evaluation and MCP modules only at the relevant milestones. Do not create empty placeholder directories or competing directory layouts.

See `AGENTS.md` for the required mentoring and architecture-change process. See `PROJECT_STATUS.md` for the current task, decisions and deferred ideas.
