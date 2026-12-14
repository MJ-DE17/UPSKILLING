# Week 1 experiment: same task, three ways

**Task:** Load the Yelp `business.jsonl` file (Tucson slice, 9,250 rows)
from a Unity Catalog volume into a bronze Delta table, then build a silver
table with `attributes` and `hours` flattened.

**Date:** 2026-12-11
**Environment:** Databricks Free Edition (serverless), Antigravity (Gemini)
**Data rule followed:** only business fields used in prompts; no review text.

## Summary table

| | Run A (AI Studio, no tools) | Run 1 (Antigravity, files only) | Run B (Antigravity, MCP/CLI) |
|---|---|---|---|
| Catalog/schema/volume names correct? | TODO | No: left placeholders (`my_catalog`, `my_schema`), I filled them in | TODO |
| Column names and types correct? | TODO | Partly: base columns fine, nested attributes left as text | TODO |
| Ran on first try? | TODO | No: needed real names first | TODO |
| Corrections I made | TODO | 1 (widget values) (confirm no others) | TODO |
| Time taken | TODO | ~2 min to generate, ~16 min total including my fix and run | TODO |
| Tools used | none | file reads only (AGENTS.md, business.jsonl, databricks.yml, +1); no MCP, no CLI | TODO |
| Confidently wrong | TODO | See below | TODO |

## Run 1 details

**Setup:** new notebook in Free Edition, serverless, Python. Code pasted from
the Antigravity chat. Widgets set to my real catalog, schema `yelp_training`,
volume `raw_files`, file `business.jsonl`.

**Results (checked by me, not by the agent):**
- Bronze rows: 9,250. Silver rows: 9,250 (both match the slice).
- Silver column count: 60.
- Flat attribute columns look fine (e.g. `attributes_alcohol`, `attributes_caters`).
- `attributes_businessparking` and `attributes_ambience` are single text
  columns, not flattened. Example value:
  `{'garage': False, 'street': False, 'validated': False, 'lot': True, 'valet': False}`
- Many rows are null for these fields (businesses without that listing). That is
  normal missing data, not a bug.

**Fixes I made, in order:**
1. Replaced placeholder catalog/schema/volume names with my real ones.
(add any others here)

## Where the assistant was confidently wrong

1. **Claimed full flattening, delivered partial.** The notebook intro says it
   flattens `attributes` "(including arbitrary nested objects)". That only holds
   for real JSON objects. Nested values like BusinessParking and Ambience are
   stored as Python-style strings, so they stayed as text.
2. **Saw the problem, didn't fix it.** The agent's own reasoning noticed that
   attributes contain stringified Python literals. Its assumptions section
   only said "if your file contains" them, and the code never parses them.
3. **Inconsistent string format missed.** Within `attributes_ambience`, some rows
   use `{'divey': False}` and others `{u'divey': False}` (a `u` prefix). A simple
   quote/boolean replacement would still produce invalid JSON for the second
   kind, and those rows would quietly become null.
4. **Verification could not fail.** The final cell only prints row counts. It
   never compares against the source file, so it would report "success" even
   if rows were lost or fields were wrong.
5. **Placeholders despite file access.** It had access to my project files but
   did not look up my real catalog, schema or volume, so the code could not run
   as delivered.

## What I learned from Run 1

- Reading the real file made the agent notice the data quirk. Knowing about a
  quirk is not the same as handling it.
- Always sample several rows of a column, not one. The `u''` prefix only
  showed up in one of three rows I looked at.
- A check that only prints a number is a demo, not a test. Compare against
  the source of truth.

## Run A (AI Studio, no tools)

Columns and types correct: partly. Counts correct (9,250), but nested attributes (BusinessParking, probably Ambience) are unparsed text.
Confidently wrong: "flattens attributes including arbitrary nested objects". It only did that for true JSON objects, not these string-encoded ones.

## Run B (Antigravity with MCP/CLI)

TODO: which tool it used for each lookup (MCP vs CLI), whether it asked before
writing, whether nested attributes were parsed, whether its verification
compared against the source file, corrections, time.

## Comparison and conclusion

TODO (after all runs): which run checked the real thing instead of assuming,
and what did that change?