# Learned: Week 1, AI-Native Ways of Working

## Day 1: setup

- Installed the AI Dev Kit from the repo and the Gemini SDK.
- Set up and validated a Databricks Asset Bundle (DAB).
- Initialised the git repository and added a cost log table.
- Uploaded the dataset to a Unity Catalog volume:
  `/Volumes/mcp_ai_databricks_catalog/yelp_training/raw_files/business.jsonl`
- Working in my personal Free Edition workspace and personal repo.

| Date | What I did | Why it works | What broke |
|---|---|---|---|
| 2026-12-10 | Installed skills with `databricks aitools` | Skills = knowledge, MCP = hands | git was missing for the installer |
| 2026-12-10 | Read the Yelp terms | Academic or non-commercial licence, no sharing | Kept data local and gitignored |
| 2026-12-10 | Uploaded raw files to a UC volume | Volumes = governed file storage for bronze | |

### Fixing the MCP server

The AI Dev Kit installer no longer includes the MCP server, so I installed it
separately with `mcp_install.ps1`.

| Problem | Cause | Fix | Lesson |
|---|---|---|---|
| MCP installer failed to parse | Windows PowerShell 5.1 reads UTF-8 without a BOM as ANSI, so the em-dash became a curly quote | Re-saved the `.ps1` files with a BOM | Scattered errors usually mean something invisible, such as encoding |
| Antigravity CLI did not load the Databricks MCP | The installer wrote to `~/.gemini/antigravity/mcp_config.json`, but the CLI reads `~/.gemini/config/mcp_config.json` | Merged the `databricks` entry into the second file and restarted the CLI | Check which config path the client actually reads |

Command used:

```powershell
.\mcp_install.ps1 -Tools antigravity -Global -Profile_ Dev
```

Dev kit = knowledge + tools, not judgment. Evals and guardrails are my job.

### How the agent discovers MCP tools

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

On startup the client launches `run_server.py` over stdio and sends a JSON-RPC
`tools/list` request. FastMCP inspects every function decorated with
`@mcp.tool()` and returns its name, docstring and type-hint schema. The model
sees all available tools before any prompt is processed.

## Dataset

Yelp, Tucson slice: 9,250 businesses and 100,000 reviews. Only business fields
went into prompts, never review text. The Yelp licence limits sharing, so the
data stays local and gitignored.

### Structure (illustrative values, not real rows)

```text
business.jsonl   (one JSON object per line)
|-- business_id, name, city, state, stars, review_count, is_open
|-- hours        { Monday: "9:00-17:00", Tuesday: ... }      7 string fields
`-- attributes   39 fields, all strings
    |-- plain:   WiFi: "u'free'", Alcohol: "'none'", ...     32 fields
    `-- nested:  Ambience: "{u'casual': True, u'divey': None}"   7 fields
                 (Python-style text, not JSON)
```

### Bronze to silver

```text
Bronze (raw copy)                 Silver (flattened)
+-------------+------------+      +----------+------------+-----------------+
| business_id | attributes |      | business | hours_mon  | ambience_casual |
+-------------+------------+  ->  +----------+------------+-----------------+
| b1          | "{u'casual |      | b1       | 9:00-17:00 | true            |
|             |  ': True}" |      |          |            |                 |
+-------------+------------+      +----------+------------+-----------------+
```

## Experiment: same task, without vs with workspace tools

Task: load `business.jsonl` into bronze, then flatten `attributes` and `hours`
into silver. Full numbers are in `NOTES.md`.

| | Run A (files only) | Run B (MCP) |
|---|---|---|
| Real names | Placeholders | Found by itself |
| Nested attributes | Left as text | Parsed to 49 columns |
| Check | Printed counts | Compared against the source |
| Existing tables | Would have overwritten | Asked first |

## Takeaways

1. Tools let the agent check real data instead of guessing.
2. Spotting a problem is not the same as fixing it.
3. Sample several rows (the `u''` prefix appeared in only some).
4. A check that only prints a number can never fail. Compare to the source.
5. Allow tool calls once, read the SQL, and check side effects (it created a job).
6. Never paste secrets, client data or review text into a model.


## Week 2: Embeddings
- It's dimensions of the whole sentence (or text), not of single words.
- An embedding turns text into 3,072 numbers (a location on a meaning map).
  Similar meaning = nearby. Compared with cosine similarity.
- "Create a table" vs "make a new table" scored 0.77 with few shared words:
  embeddings match meaning, not words.
- "Create" vs "delete" scored highest (0.84): they capture topic more than
  exact intent. Retrieval can return a wrong-but-similar chunk.
- Unrelated text still scored ~0.43, so scores are relative. Rank, don't threshold blindly.