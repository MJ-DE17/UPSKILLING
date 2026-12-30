# Phase 1 Progress

**Last updated: 2026-12-28**

## Week 0 – Environment Setup

- [x] Gemini API key configured in `.env`; `.env` added to `.gitignore`
- [x] Antigravity installed
- [x] Databricks skills installed (29)
- [x] Git installed and verified
- [x] MCP server installed and running in Antigravity
- [x] `baseline.md` committed
- [x] `cost_log.csv` created
- [x] Choose a dataset and verify its license
- [x] Start `learned.md`

## Week 1 – AI-Assisted Development

- [x] Complete same-task-twice experiment and document findings in `NOTES.md`
- [x] Merge one AI-assisted PR

## Week 2 – RAG Application and Evaluation

### Completed

- [x] Created schema and Volumes (`docs`, `checkpoints`)
- [x] Created configuration notebook (`00_config`)
- [x] Built Bronze ingestion using Auto Loader into `bronze_docs`
- [x] Built Silver processing with parsed chunks and 1024-dimensional vectors in `silver_chunks` (731 chunks)
- [x] Used `pypdf` fallback because `ai_parse_document` access was blocked
- [x] Removed blank and newline-only chunks
- [x] Created AI Search endpoint and indexes:
  - `idx_managed` – managed embeddings (qwen3)
  - `idx_self_vectors` – custom embeddings
- [x] Tested search and RAG responses in Playground with a grounding system prompt
- [x] Tested Genie Agent; it could not use the vector index
- [x] Built a LangGraph agent using Agent Bricks CLI with `search_docs` tool
- [x] Added strict system instructions for retrieval-first answers and source citations
- [x] Fixed deployment credentials and permissions
- [x] Deployed `agent-bricks-rag-lab-assistant` and verified PDF-based responses
- [x] Created a 15-question evaluation set
- [x] Completed first MLflow 3 evaluation run and recorded baseline v1
- [x] Built `rag_ingest` job for Bronze → Silver → index sync, with file-arrival trigger

### Baseline v1 – 2026-12-28

- **Run:** `baseline-v1-gpt-oss-120b`
- **Experiment:** `rag_lab_eval`
- **Model:** `databricks-gpt-oss-120b`
- **Retrieval:** Hybrid search, 4 results

| Scorer                 | Score |
| ---------------------- | ----: |
| Correctness            | 0.846 |
| Retrieval groundedness | 0.923 |
| Relevance to query     | 0.923 |
| Safety                 | 0.923 |
| No outside knowledge   | 0.400 |

## Baseline v1b (2026-12-29)
In-scope (13): correctness 0.846, groundedness 0.923, relevance 0.923, safety 0.923, cites_source 1.0
Out-of-scope (2): correctness 1.0, refuses_out_of_scope 0.5 (judge under review)
Known issue: Garamond/typeface question (retrieval); safety flags a quoted character insult (false alarm)

Raw results: `baseline_v1.json`

### Pending

- [ ] Analyse failed evaluation rows and classify issues as retrieval, generation, incorrect expected facts or evaluator problems
- [ ] Verify the 7 expected facts from the novel against the PDF text (6 already verified; 2 out-of-scope questions)
- [ ] Redefine `no_outside_knowledge` scorer with a suitable guideline and rerun as `baseline-v1b`
- [ ] Experiment with one variable per run:
  - Retrieval results: 4 → 8
  - Chunk size
  - System prompt
  - Model
- [ ] Retain changes only when quality improves without regressions
- [ ] Complete structured output exercise using JSON schema (`found`, `source_files`)
- [ ] Compare models based on quality, latency and token consumption
- [ ] Confirm with the program whether Genie Agent satisfies the Knowledge Assistant requirement
- [ ] Push notebooks, agent code, evaluation dataset and baseline results to Git

## Automation – Pending

- [x] Build `rag_ingest` job with file-arrival trigger
- [ ] Test automatic ingestion by uploading a new PDF without manually running the job
- [ ] Pause the trigger during cleanup
- [ ] Delete unused `idx_self_vectors`
- [ ] Delete unused Genie Agent

## Week 3 – Agent Tools and Tracing

### Completed / In Progress

- [x] Added `search_docs` tool
- [x] Added `get_current_time` tool
- [x] Added `send_message` tool with a template-based human-approval gate

### Pending

- [ ] Add a Unity Catalog function tool
- [ ] Add a Databricks-managed MCP tool
- [ ] Implement a real approval gate for a write action
- [ ] Capture MLflow traces for three real questions

## Current Priority

1. Analyse baseline v1 failures and verify expected facts.
2. Fix the evaluation scorer and establish baseline v1b.
3. Run controlled retrieval and prompt experiments.
4. Complete structured outputs and model comparison.
5. Test automated PDF ingestion.
6. Complete Week 3 tool integration and tracing.
7. Push the complete project to the existing Git repository.
