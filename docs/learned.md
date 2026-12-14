# Learned

- 2026-12-10 | Installed skills with databricks aitools | skills = knowledge, MCP = hands | git was missing for the installer
- 2026-12-10 | Read Yelp terms | academic-only license, no sharing | switched dataset
- Uploaded raw files to a UC volume "/Volumes/mcp_ai_databricks_catalog/yelp_training/raw_files/business.jsonl" | volumes = governed file storage for bronze 
|"

# What i learnt on day 1 : 
- insatlled dev kit from repo, insatlled the sdk for gemini, set up the dab validated that , intiiated the git repository , added the cost log table , mcp check , then data set has been adde to the voume in the databricks account.

the ai dev kit was mssign with the mcpserver , so installe dhtem seperatly to fix 
- MCP installer failed to parse | PS 5.1 reads BOM-less UTF-8 as ANSI, em-dash -> curly quote | fix: re-save with BOM | lesson: scattered errors = suspect encoding
- Dev kit = knowledge + tools, not judgment | evals/guardrails are my job
- .\mcp_install.ps1 -Tools antigravity -Global -Profile_ Dev
It builds the virtual environment, which takes a few minutes, then writes the MCP config entry. Paste the output when it finishes, or the next error if there is one.
- Antigravity CLI didn't load Databricks MCP | installer wrote to ~/.gemini/antigravity/mcp_config.json, CLI reads ~/.gemini/config/mcp_config.json | fix: merged databricks entry into config/mcp_config.json and restarted CLI | lesson: verify which config path the host client actually reads

Antigravity CLI (Host/Client)                run_server.py (MCP Server)
             │                                           │
             │──── 1. initialize (protocol handshake) ──>│
             │<─── capabilities & server info ───────────│
             │                                           │
             │──── 2. tools/list ───────────────────────>│
             │<─── JSON list of all ~50 tools + schemas ─│
             │                                           │
   [You ask: "List my Unity Catalogs"]                   │
   [LLM picks `list_catalogs` from the tool list]        │
             │                                           │
             │──── 3. tools/call (name: list_catalogs) ─>│
             │                                           ├──> Calls Databricks SDK
             │                                           │    using profile "Dev"
             │<─── JSON result (catalog names) ──────────│

How the agent discovers tools: On startup, the host client (Antigravity CLI) spawns run_server.py over stdio and sends a JSON-RPC tools/list request. FastMCP inspects all functions decorated with @mcp.tool()—extracting their function names, docstrings, and Python type-hint JSON schemas—and returns that manifest so the LLM sees every available tool and its required parameters before any prompt is even processed.


# Learned: Week 1 summary

**Setup:** Antigravity (Gemini), Databricks CLI, AI Dev Kit skills, and the MCP
server (separate installer; needed a BOM fix for PowerShell 5.1). Working in
my personal Free Edition workspace and personal repo.
**Dataset:** Yelp, Tucson slice (9,250 businesses, 100,000 reviews). Only business
fields in prompts. Data stays local and gitignored (Yelp licence limits sharing).

## Dataset structure (illustrative values, not real rows)

    business.jsonl  (one JSON object per line)
    ├── business_id, name, city, state, stars, review_count, is_open
    ├── hours        { Monday: "9:00-17:00", Tuesday: ... }      7 string fields
    └── attributes   39 fields, all strings
        ├── plain:  WiFi: "u'free'", Alcohol: "'none'", ...      32 fields
        └── nested: Ambience: "{u'casual': True, u'divey': None}"  7 fields
                    (Python-style text, not JSON)

    Bronze (raw copy)                 Silver (flattened)
    ┌─────────────┬────────────┐      ┌──────────┬────────────┬──────────────────┐
    │ business_id │ attributes │  ->  │ business │ hours_mon  │ ambience_casual  │
    │ b1          │ "{u'casual │      │ b1       │ 9:00-17:00 │ true             │
    │             │ ': True}"  │      │          │            │                  │
    └─────────────┴────────────┘      └──────────┴────────────┴──────────────────┘

## Experiment: same task, without vs with workspace tools
| | Run A (files only) | Run B (MCP) |
|---|---|---|
| Real names | placeholders | found itself |
| Nested attributes | left as text | parsed to 49 columns |
| Check | printed counts | compared to source |
| Existing tables | would overwrite | asked first |
Details and numbers are in NOTES.md.

## Takeaways
1. Tools let the agent check real data instead of guessing.
2. Spotting a problem is not the same as fixing it.
3. Sample several rows (the u'' prefix showed in only some).
4. A check that only prints a number can't fail. Compare to the source.
5. Allow tool calls once; read the SQL; check side effects (it made a job).
6. Never paste secrets, client data or review text into a model.