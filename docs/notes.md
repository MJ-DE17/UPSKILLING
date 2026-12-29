# Week 1 experiment: same task, with and without workspace tools

Task: load Yelp business.jsonl (9,250 rows) into bronze, then flatten
attributes and hours into silver. Only business fields used in prompts.

| | Run A (no workspace access) | Run B (MCP) |
|---|---|---|
| Real names found? | No, placeholders | Yes |
| Row counts | 9,250 / 9,250 | 9,250 / 9,250 |
| Nested attributes | Left as text | Parsed to 49 boolean columns |
| Silver columns | 60 | 103 |
| Check | Printed counts only | Compared against source |
| Existing tables | Would overwrite | Asked first, left untouched |
| My corrections | 1 (names) | 1 follow-up (table names) |
| Time | ~20 min | 35 min |

## Where the AI was confidently wrong
- Run A: said it flattens nested attributes, but nested ones stayed as text.
- Run A: its "verification" could never fail.
- Run B: (add anything you find after the B2 check)

## What I verified myself
- Counts matched in both runs.
- Original silver table has only version 0 (not overwritten by Run B).
- Run B parsed values for u''-prefixed rows: passed
- Run B parsed u''-prefixed rows with None: checked 3 rows by hand, all 27 values
  matched the raw text.
- Extra check: 18 rows had raw ambience text but all-null parsed columns.
  Classification: None

## Lesson
Tools let the AI check real data instead of guessing, but I still verify.