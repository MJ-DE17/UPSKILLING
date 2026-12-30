# Learned: Week 1, AI-Native Ways of Working

## Day 1: Setup

- Installed the AI Dev Kit from the repo and the Gemini SDK.
- Set up and validated a Databricks Asset Bundle (DAB).
- Initialised the Git repository and added a cost log table.
- Uploaded the dataset to a Unity Catalog Volume:
  `/Volumes/mcp_ai_databricks_catalog/yelp_training/raw_files/business.jsonl`
- Working in my personal Free Edition workspace and personal repo.

### Setup Progress

| Date | What I Did | Why It Works | What Broke |
|---|---|---|---|
| 2026-12-10 | Installed skills with `databricks aitools` | Skills = knowledge, MCP = hands | Git was missing for the installer |
| 2026-12-10 | Read the Yelp terms | Academic or non-commercial licence, no sharing | Kept data local and gitignored |
| 2026-12-10 | Uploaded raw files to a UC Volume | Volumes = governed file storage for Bronze | |

### Fixing the MCP Server

The AI Dev Kit installer no longer includes the MCP server, so I installed it separately with `mcp_install.ps1`.

| Problem | Cause | Fix | Lesson |
|---|---|---|---|
| MCP installer failed to parse | Windows PowerShell 5.1 reads UTF-8 without a BOM as ANSI, so the em-dash became a curly quote | Re-saved the `.ps1` files with a BOM | Scattered errors usually mean something invisible, such as encoding |
| Antigravity CLI did not load the Databricks MCP | The installer wrote to `~/.gemini/antigravity/mcp_config.json`, but the CLI reads `~/.gemini/config/mcp_config.json` | Merged the `databricks` entry into the second file and restarted the CLI | Check which config path the client actually reads |

**Command used:**

```powershell
.\mcp_install.ps1 -Tools antigravity -Global -Profile_ Dev
```

**Key takeaway:** Dev Kit = knowledge + tools, not judgment. Evals and guardrails are my job.

### How the Agent Discovers MCP Tools

```text
Antigravity CLI (host/client)                 run_server.py (MCP server)
            |                                          |
            |---- 1. initialize (handshake) ---------->|
            |<--- capabilities and server info --------|
            |                                          |
            |---- 2. tools/list ---------------------->|
            |<--- list of ~50 tools + their schemas ---|
            |                                          |
  [I ask: "List my Unity Catalogs"]                    |
  [The model picks list_catalogs from the tool list]   |
            |                                          |
            |---- 3. tools/call (list_catalogs) ------>|
            |                                          |--> Databricks SDK,
            |                                          |    profile "Dev"
            |<--- JSON result (catalog names) ---------|
```

On startup, the client launches `run_server.py` over stdio and sends a JSON-RPC `tools/list` request.

FastMCP inspects every function decorated with `@mcp.tool()` and returns its name, docstring and type-hint schema. The model sees all available tools before any prompt is processed.

## Dataset

**Yelp, Tucson slice:** 9,250 businesses and 100,000 reviews.

- Only business fields went into prompts, never review text.
- The Yelp licence limits sharing, so the data stays local and gitignored.

### Dataset Structure

*Illustrative values, not real rows.*

```text
business.jsonl   (one JSON object per line)
|-- business_id, name, city, state, stars, review_count, is_open
|-- hours        { Monday: "9:00-17:00", Tuesday: ... }      7 string fields
`-- attributes   39 fields, all strings
    |-- plain:   WiFi: "u'free'", Alcohol: "'none'", ...     32 fields
    `-- nested:  Ambience: "{u'casual': True, u'divey': None}"   7 fields
                 (Python-style text, not JSON)
```

### Bronze to Silver

```text
Bronze (raw copy)                 Silver (flattened)
+-------------+------------+      +----------+------------+-----------------+
| business_id | attributes |      | business | hours_mon  | ambience_casual |
+-------------+------------+  ->  +----------+------------+-----------------+
| b1          | "{u'casual |      | b1       | 9:00-17:00 | true            |
|             |  ': True}" |      |          |            |                 |
+-------------+------------+      +----------+------------+-----------------+
```

## Experiment: Same Task, Without vs. With Workspace Tools

**Task:** Load `business.jsonl` into Bronze, then flatten `attributes` and `hours` into Silver.

Full numbers are in `NOTES.md`.

| | Run A (Files Only) | Run B (MCP) |
|---|---|---|
| Real names | Placeholders | Found by itself |
| Nested attributes | Left as text | Parsed to 49 columns |
| Check | Printed counts | Compared against the source |
| Existing tables | Would have overwritten | Asked first |

## Week 1 Takeaways

1. Tools let the agent check real data instead of guessing.
2. Spotting a problem is not the same as fixing it.
3. Sample several rows (the `u''` prefix appeared in only some).
4. A check that only prints a number can never fail. Compare against the source.
5. Allow tool calls once, read the SQL, and check side effects (it created a job).
6. Never paste secrets, client data or review text into a model.

**Key takeaway:** Dev Kit = knowledge + tools, not judgment. Evals and guardrails are my job.

---

# Week 2: Embeddings

## Understanding Embeddings

- It's dimensions of the whole sentence (or text), not of single words.
- An embedding turns text into 3,072 numbers (a location on a meaning map).
- Similar meaning = nearby. Compared with cosine similarity.

### Experiment Results

| Text Comparison | Similarity Score | Observation |
|---|---:|---|
| "Create a table" vs. "make a new table" | 0.77 | Embeddings match meaning, not just words. |
| "Create" vs. "delete" | 0.84 | They capture topic more than exact intent. |
| Unrelated text | ~0.43 | Even unrelated text can have a similarity score. |

### What I Learned

- Embeddings match meaning, not just words.
- Retrieval can return a wrong-but-similar chunk.
- Similarity scores are relative. Rank results instead of blindly applying a threshold.

---

# Week 2: RAG and Databricks AI Search

What I learned while building a RAG pipeline and agent on Databricks.

## RAG Concepts

- **RAG:** Search your own documents first, then let an LLM answer from what was found.
- **Chunking:** Splits text into small pieces so search is precise. I used about 1,000 characters with 150 overlap.
- **Embeddings:** Lists of numbers that capture meaning, so similar text sits close together. `databricks-gte-large-en` gives 1,024 numbers per chunk.
- **`chunk_to_retrieve`:** The text shown to the model.
- **`chunk_to_embed`:** The text that gets embedded. It can add context like titles.

## Databricks Building Blocks

| Component | Purpose | Learning |
|---|---|---|
| Volumes | Store files | Volumes store files. Tables store rows. |
| Auto Loader | Incremental file ingestion | Remembers which files it already read, so re-runs don't duplicate. |
| `cloudFiles.allowOverwrites` | Handle overwritten files | Needed when a file with the same name is re-uploaded. |
| Bronze | Raw file storage | Stores raw file bytes. |
| Silver | Processed data | Stores parsed chunks and vectors. |
| AI Search Index | Document retrieval | Makes document chunks searchable. |
| Change Data Feed | Track table changes | Must be enabled on the Silver table so a Delta Sync index can follow it. |

### Additional Points

- Keep checkpoints in a separate Volume so they never fire a file trigger.
- A file-arrival trigger starts a job when a file lands in a Volume (path must end with `/`).
- **AI Functions:**
  - `ai_parse_document`
  - `ai_prep_search`
  - `ai_query` (for embeddings)

## AI Search (Formerly Vector Search)

### Index Types

| Index Type | Description |
|---|---|
| **Delta Sync** | Follows a source table. |
| **Direct Access** | You write and manage vectors directly. |

### Embedding Types

| Embedding Type | Description |
|---|---|
| **Managed** | Databricks computes embeddings. Text queries work, and managed embeddings are needed by Playground. |
| **Self-managed** | You store your own vectors in Silver. |

### Sync Modes

| Mode | Description |
|---|---|
| **Triggered** | Manual or job-based synchronization. |
| **Continuous** | Continuously follows source table changes. |

### Additional Learnings

- Hybrid search mixes meaning with keywords.
- The index stores `source_uri` next to each chunk, so answers can cite the source file.
- A recreated index is a **new object**: grants on the old one are gone.
- A Triggered index fails to sync if the gap since the last sync is longer than the table's `delta.deletedFileRetentionDuration` (default 7 days). Set it to 30 days.

## Agents

| Concept | Learning |
|---|---|
| Agent | Decides when to call a tool. |
| Plain RAG | Always searches once. |
| System Prompt | Keeps answers grounded in the supplied documents. |
| Tools in Code | Functions defined using `@tool` in `agent/tools/` show under "Defined in code". |
| Connected Tools | Only lists managed tools (MCP, UC function, Genie, sandbox). |
| Deployed Databricks App | Runs as its own service principal and needs its own grants. |
| Genie Agents | Read tables with SQL and can attach Volumes. They cannot search a vector index. |
| Knowledge Assistant | Now marked legacy. Genie Agents are the newer route for unstructured files. |

## Errors That Taught Me

| Error | What It Really Meant |
|---|---|
| "Access to this model is disabled for your workspace" | Account/workspace needs verification or model access for `ai_parse_document`. |
| "Only indexes with managed embeddings are supported" | Playground needs a managed-embeddings index. |
| "The given endpoint does not exist" | The default LLM endpoint was not available in my workspace. |
| "Please specify either personal access token or service principal..." | The search client had no credentials inside the deployed app. |
| "Conversation roles must alternate" | A crashed tool call corrupted the session history. Start a New session. |
| "You do not have the SELECT privilege on ...idx_managed" | The app's service principal needed a grant. |
| Search returned only a blank chunk | The index was stale (sync had failed). |
| `ONLINE_PIPELINE_FAILED` | Index fell behind the source table's retention window. |

---

# Week 2: Retrieval and Evaluation

## What I Built

- A pipeline that takes a PDF from a Volume, stores it raw (Bronze), splits it into chunks with embeddings (Silver), and puts it in an AI Search index.
- Testing in Playground, then a deployed agent that answers from my own PDF and says "I couldn't find this" when it doesn't know.

## What I Learned

- **RAG:** Search my documents first, then let the model answer from what it found.
- **Chunks:** Small pieces of text. Too big and quality drops; too small and I get noise.
- **Embeddings:** Numbers that capture meaning, so similar text sits close together.
- **Managed vs. Own Embeddings:** Databricks can create them for me (needed by Playground), or I store my own.
- **Syncing:** An index only updates when I sync it. If it falls too far behind, it breaks and must be recreated.
- **Evaluation:** A list of questions with expected answers, scored by judge models in MLflow. Without it, RAG is only a demo.
- **Judges Make Mistakes:** I have to read why something failed before changing the app. A failure can be bad retrieval, a bad answer, a wrong expected answer, or a bad judge.
- **Noise:** The same setup scored 0.69 and 0.85. Always repeat a run before trusting a change.
- **One Change Per Run:** 8 results looked best, chunk size 500 was cheaper, and chunk 1500, a longer prompt, and other models didn't help.
- **Structured Output:** The model can return JSON with `answer`, `found`, and `source_files`, which I can check automatically.

---

# Week 3 (First Half): Agents and Tools

## What I Built

- A LangGraph agent from the Agent Bricks CLI, deployed as a Databricks App, with a `search_docs` tool and a system prompt.

## What I Learned

- **Agent vs. Plain RAG:** An agent decides when to call a tool. RAG always searches once.
- **Tools:** A function the agent can call. A new file in `agent/tools` is picked up automatically.
- **System Prompt:** Without one, a model answers from its own memory. The prompt keeps it inside my documents.
- **Deployed App = Its Own Identity:** It needs its own permissions (catalog, schema, index) and its own login.
- **Tracing:** Every step is recorded (search, tool call, answer), so I can see where things went wrong.
- **Human Approval:** The template's `send_message` tool pauses for approval before it runs. That idea is how risky actions get a gate.
- **Genie Agents:** Read tables and Volumes. They can't search my vector index.

## Not Covered Yet

- [ ] A Unity Catalog function tool and a managed MCP tool (the Week 3 minimum is three tools, including these two).
- [ ] An approval gate on a real action I built myself.
- [ ] Memory and state with Lakebase.
- [ ] Traces from three real questions saved as evidence.
- [ ] Genie Agent answer from the program, and the file-arrival job automation.

---

# Overall Learning Takeaway

AI-native data engineering is not just about connecting an LLM to tools. It involves understanding the underlying systems, validating data and retrieval results, evaluating model outputs, managing permissions, tracing execution, and implementing guardrails.

**My key takeaway:** AI can accelerate development, but reliable results still depend on validation, evaluation, and human judgment.

# Week 3: Unity Catalog function tool

## What I built
- A SQL table function, `mcp_ai_databricks_catalog.rag_lab.document_stats()`, that returns each document's chunk count and total characters.
- Added it to my LangGraph agent as a tool through `agent.toml`, and deployed with the Agent Bricks CLI.

## Commands
- `agentbricks tools add uc-function <catalog.schema.function>`
- `agentbricks tools remove <tool_id>`
- `agentbricks deploy`

## What I learned
- UC function: logic stored and governed in Unity Catalog that an agent can call as a tool.
- Why it was needed: search returns only a few passages, so it cannot list or count all documents.
- Descriptions matter: the function comment and system prompt help the agent choose the right tool.
- Agent Bricks projects declare managed tools in `agent.toml`, not `databricks.yml`.
- A UC function binding runs as the app, so it should not have `auth = "user"`.

## Problems I hit
- `agentbricks: command not found`: the CLI had to be installed and added to PATH.
- `MCP_PERMISSION_DENIED`: `agent.toml` had a misspelled function name (`document_statss`), and every question failed.
- `databricks-connect` import error: running the function from my own Python code needs that package.