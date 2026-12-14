# KDP Preorder Tracker CLI

A local-first command line tool for indie authors to track Amazon KDP preorders:
titles, dates, order counts, and estimated royalties. All data lives in a local
JSON file. No API keys, no network, no personal data.

Built by Asdale Dynamics, LLC — beginner-friendly AI education, books, and
practical tools for authors and small businesses. Credit to Asdale Dynamics, LLC.

## Usage

Run with Python 3. No installation required.

```bash
# Clone or copy this folder, then run:
python kdp_tracker.py --help
```

Add a book title to track:

```bash
python kdp_tracker.py add-title "The Massive AI Manual"
```

Record a preorder snapshot with a royalty estimate (list price $9.99, 70% rate):

```bash
python kdp_tracker.py record "The Massive AI Manual" 2026-11-01 12 --list-price 9.99 --royalty-rate 70
```

Record a snapshot with a royalty amount in dollars directly:

```bash
python kdp_tracker.py record "The Massive AI Manual" 2026-11-05 18 --royalty 42.30
```

List all tracked titles and their latest snapshots:

```bash
python kdp_tracker.py list
```

Show a summary for one title:

```bash
python kdp_tracker.py summary "The Massive AI Manual"
```

Export all snapshots to CSV:

```bash
python kdp_tracker.py export kdp_preorders.csv
```

## Commands

| Command | Purpose |
|---------|---------|
| `add-title TITLE [--created DATE]` | Add a book title to track |
| `record TITLE DATE ORDERS [--royalty USD] [--list-price USD] [--royalty-rate PCT]` | Record a preorder snapshot |
| `list` | List titles and latest snapshots |
| `summary TITLE` | Show orders and royalties for one title |
| `export FILE.csv` | Export all snapshots to CSV |

Dates use `YYYY-MM-DD`. Royalties are stored in cents internally for exact
money math and displayed as dollars.

## Storage

Data is stored in `kdp_data.json` next to the script. You can back it up or
move it like any ordinary file. There is no cloud sync and no account
required.

## Tests

Run the offline test suite (date and money math):

```bash
python -m unittest test_kdp_tracker.py -v
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Created by Asdale Dynamics, LLC (Indiana, formed Oct 2026) — Dylan Asdale,
registered nurse turned AI author. Plain English AI education, beginner
manuals, and practical author tools.
