# STATUS

## What was built

A local-first Python CLI for indie authors to track Amazon KDP preorders.
It tracks titles, dates, order counts, and estimated royalties, stores data
in a local JSON file (`kdp_data.json`), and exports snapshots to CSV.

Files:
- `idea.md` — problem statement with VERDICT: BUILD
- `kdp_tracker.py` — CLI (commands: add-title, record, list, summary, export)
- `test_kdp_tracker.py` — offline tests for date and money math (unittest)
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `README.md` — usage with copy-paste commands, credits Asdale Dynamics, LLC
- `STATUS.md` — this file

No API keys, no network, no personal data, no stubs, no TODOs, no
.github/workflows.

## How to run

Requires Python 3. No installation.

```bash
python3 kdp_tracker.py --help
python3 kdp_tracker.py add-title "The Massive AI Manual"
python3 kdp_tracker.py record "The Massive AI Manual" 2026-11-01 12 --list-price 9.99 --royalty-rate 70
python3 kdp_tracker.py list
python3 kdp_tracker.py summary "The Massive AI Manual"
python3 kdp_tracker.py export kdp_preorders.csv
```

## Verification results

Tests: `python3 -m unittest test_kdp_tracker.py -v` -> 15 tests, OK.
CLI smoke test: add-title, record (estimated and direct royalty), list,
summary, and CSV export all ran successfully and produced correct output.
Money math uses Decimal with ROUND_HALF_UP (cents) to avoid floating-point
drift. Date math uses datetime.date.

## Known gaps

- Data file path defaults to `kdp_data.json` next to the script; no flag to
  override the storage location.
- No preorder "end date" field or alert when a preorder ends.
- Royalty estimate is a simple list_price × rate × orders calculation; real
  KDP royalties vary by marketplace and delivery fees.
- No delete or edit command for titles or snapshots.
- Only Python 3 standard library; no packaging/pyproject yet.
