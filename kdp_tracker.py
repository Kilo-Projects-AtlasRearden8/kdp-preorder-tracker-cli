"""KDP preorder tracker CLI for indie authors.

Local-first command line tool that tracks KDP preorders per title:
titles, dates, order counts, and estimated royalties. All data is stored
in a local JSON file. No API keys, no network, no personal data.
"""

import argparse
import csv
import json
import os
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

DEFAULT_STORAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kdp_data.json")


class KDPError(Exception):
    """Raised for user-facing errors in the KDP tracker."""


# ----------------------------- money math -----------------------------


def to_cents(amount):
    """Convert a dollar amount string or number to an integer count of cents.

    Uses Decimal with ROUND_HALF_UP so money math is exact and never
    suffers from binary floating point drift.
    """
    value = Decimal(str(amount))
    cents = (value * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(cents)


def format_currency(cents):
    """Format an integer number of cents as a dollar string, e.g. $12.34."""
    dollars = abs(cents) // 100
    remaining_cents = abs(cents) % 100
    sign = "-" if cents < 0 else ""
    return f"{sign}${dollars}.{remaining_cents:02d}"


def royalty_estimate(list_price_usd, royalty_rate_percent, orders):
    """Estimate royalty cents for a title given list price, royalty rate, orders."""
    price_cents = to_cents(list_price_usd)
    rate = Decimal(str(royalty_rate_percent)) / Decimal(100)
    per_order = (Decimal(price_cents) * rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(per_order) * int(orders)


# ----------------------------- date math -----------------------------


def parse_date(value):
    """Parse a YYYY-MM-DD string into a date. Raises KDPError on bad input."""
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise KDPError(f"Invalid date '{value}'. Use YYYY-MM-DD.")


def format_date(d):
    """Format a date as YYYY-MM-DD."""
    return d.isoformat() if isinstance(d, date) else str(d)


def days_between(start, end):
    """Return the number of days from start to end (end - start)."""
    return (end - start).days


def days_until(target):
    """Return days from today until the target date."""
    return days_between(date.today(), parse_date(target) if isinstance(target, str) else target)


# ----------------------------- storage -----------------------------


def load_data(path=DEFAULT_STORAGE):
    """Load the JSON data file, creating an empty structure if missing."""
    if not os.path.exists(path):
        return {"titles": []}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (json.JSONDecodeError, OSError) as exc:
        raise KDPError(f"Could not read storage file {path}: {exc}")
    if "titles" not in data or not isinstance(data["titles"], list):
        data["titles"] = []
    return data


def save_data(data, path=DEFAULT_STORAGE):
    """Persist the data structure to the JSON file atomically."""
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    os.replace(tmp_path, path)


def find_title(data, title):
    """Return the title dict matching title (case-insensitive), or None."""
    for entry in data["titles"]:
        if entry.get("title", "").lower() == title.lower():
            return entry
    return None


def add_title(data, title, created=None):
    """Add a new title. Returns the title entry."""
    if find_title(data, title) is not None:
        raise KDPError(f"Title already exists: {title}")
    created = created or format_date(date.today())
    entry = {"title": title, "created": created, "snapshots": []}
    data["titles"].append(entry)
    return entry


def record_snapshot(data, title, snapshot_date, orders, royalty_usd=None,
                    list_price_usd=None, royalty_rate_percent=None):
    """Record a preorder snapshot for a title.

    orders must be a non-negative int. royalty_usd may be given directly or
    estimated from list price, royalty rate, and orders.
    """
    entry = find_title(data, title)
    if entry is None:
        raise KDPError(f"Unknown title: {title}")
    snap_date = parse_date(snapshot_date)
    orders_int = int(orders)
    if orders_int < 0:
        raise KDPError("Orders cannot be negative.")
    if royalty_usd is not None:
        royalty_cents = to_cents(royalty_usd)
    else:
        if list_price_usd is None or royalty_rate_percent is None:
            raise KDPError("Provide royalty_usd or both list_price_usd and royalty_rate_percent.")
        royalty_cents = royalty_estimate(list_price_usd, royalty_rate_percent, orders_int)
    snapshot = {
        "date": format_date(snap_date),
        "orders": orders_int,
        "royalty_cents": royalty_cents,
        "recorded": format_date(date.today()),
    }
    entry["snapshots"].append(snapshot)
    entry["snapshots"].sort(key=lambda s: s["date"])
    return snapshot


def latest_snapshot(entry):
    """Return the most recent snapshot for a title entry, or None."""
    if not entry.get("snapshots"):
        return None
    return entry["snapshots"][-1]


def total_orders(entry):
    """Sum of orders across all snapshots for a title."""
    return sum(s.get("orders", 0) for s in entry.get("snapshots", []))


def total_royalty_cents(entry):
    """Sum of royalty cents across the latest snapshot per date... actually sum of all snapshots."""
    return sum(s.get("royalty_cents", 0) for s in entry.get("snapshots", []))


# ----------------------------- CLI -----------------------------


def cmd_add_title(args, data):
    add_title(data, args.title, args.created)
    save_data(data)
    print(f"Added title: {args.title}")


def cmd_record(args, data):
    snapshot = record_snapshot(
        data,
        args.title,
        args.date,
        args.orders,
        royalty_usd=args.royalty,
        list_price_usd=args.list_price,
        royalty_rate_percent=args.royalty_rate,
    )
    save_data(data)
    print(
        f"Recorded {args.title} on {snapshot['date']}: "
        f"{snapshot['orders']} orders, {format_currency(snapshot['royalty_cents'])} royalties"
    )


def cmd_list(args, data):
    if not data["titles"]:
        print("No titles tracked yet.")
        return
    for entry in data["titles"]:
        latest = latest_snapshot(entry)
        if latest:
            line = (
                f"{entry['title']} | latest {latest['date']}: "
                f"{latest['orders']} orders, {format_currency(latest['royalty_cents'])}"
            )
        else:
            line = f"{entry['title']} | no snapshots"
        print(line)


def cmd_export(args, data):
    with open(args.output, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["title", "date", "orders", "royalty_cents", "royalty_usd", "recorded"])
        for entry in data["titles"]:
            for snapshot in entry.get("snapshots", []):
                writer.writerow([
                    entry["title"],
                    snapshot["date"],
                    snapshot["orders"],
                    snapshot["royalty_cents"],
                    format_currency(snapshot["royalty_cents"]),
                    snapshot.get("recorded", ""),
                ])
    print(f"Exported {sum(len(t.get('snapshots', [])) for t in data['titles'])} rows to {args.output}")


def cmd_summary(args, data):
    entry = find_title(data, args.title)
    if entry is None:
        raise KDPError(f"Unknown title: {args.title}")
    snapshots = entry.get("snapshots", [])
    print(f"Title: {entry['title']} (created {entry['created']})")
    print(f"Snapshots: {len(snapshots)}")
    print(f"Total orders logged: {total_orders(entry)}")
    print(f"Total royalties logged: {format_currency(total_royalty_cents(entry))}")
    if snapshots:
        latest = snapshots[-1]
        print(f"Latest: {latest['date']} - {latest['orders']} orders, {format_currency(latest['royalty_cents'])}")
        remaining = days_until(latest["date"])
        print(f"Days since latest snapshot: {abs(remaining)}")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="kdp-tracker",
        description="Track KDP preorders locally for indie authors.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add-title", help="Add a book title to track")
    p_add.add_argument("title", help="Book title")
    p_add.add_argument("--created", help="Creation date YYYY-MM-DD (defaults to today)")
    p_add.set_defaults(func=cmd_add_title)

    p_record = sub.add_parser("record", help="Record a preorder snapshot")
    p_record.add_argument("title", help="Book title")
    p_record.add_argument("date", help="Snapshot date YYYY-MM-DD")
    p_record.add_argument("orders", type=int, help="Preorder count")
    p_record.add_argument("--royalty", type=float, help="Royalty in dollars (overrides estimate)")
    p_record.add_argument("--list-price", type=float, help="List price in dollars for royalty estimate")
    p_record.add_argument("--royalty-rate", type=float, help="Royalty rate percent for royalty estimate")
    p_record.set_defaults(func=cmd_record)

    p_list = sub.add_parser("list", help="List tracked titles and latest snapshots")
    p_list.set_defaults(func=cmd_list)

    p_export = sub.add_parser("export", help="Export all snapshots to CSV")
    p_export.add_argument("output", help="Output CSV path")
    p_export.set_defaults(func=cmd_export)

    p_summary = sub.add_parser("summary", help="Show summary for a title")
    p_summary.add_argument("title", help="Book title")
    p_summary.set_defaults(func=cmd_summary)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    data = load_data()
    try:
        args.func(args, data)
    except KDPError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
