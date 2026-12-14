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