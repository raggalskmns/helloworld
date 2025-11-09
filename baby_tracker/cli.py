"""Command-line interface for the baby tracker."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, Iterable

from . import storage
from .models import DiaperEntry, FeedEntry, GrowthEntry, parse_time


CATEGORY_NAMES = {
    "feeds": "Feeding sessions",
    "diapers": "Diaper changes",
    "growth": "Growth measurements",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track feedings, diaper changes, and growth milestones.")
    parser.add_argument(
        "--data-file",
        type=Path,
        default=None,
        help="Path to the JSON file where data is stored.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Feed entry command
    feed_parser = subparsers.add_parser("add-feed", help="Record a feeding session.")
    feed_parser.add_argument("--time", help="Time of the feeding (YYYY-MM-DD HH:MM).", default=None)
    feed_parser.add_argument("--amount", type=float, help="Amount consumed in milliliters.")
    feed_parser.add_argument("--side", choices=["left", "right"], help="Breast side used for feeding.")
    feed_parser.add_argument("--notes", help="Additional notes about the feeding.")

    diaper_parser = subparsers.add_parser("add-diaper", help="Record a diaper change.")
    diaper_parser.add_argument("--time", help="Time of the change (YYYY-MM-DD HH:MM).", default=None)
    diaper_parser.add_argument(
        "--type",
        dest="change_type",
        choices=["wet", "dirty", "mixed"],
        default="wet",
        help="Type of diaper change.",
    )
    diaper_parser.add_argument("--notes", help="Additional notes about the diaper change.")

    growth_parser = subparsers.add_parser("add-growth", help="Record a growth measurement.")
    growth_parser.add_argument("--time", help="Time of the measurement (YYYY-MM-DD HH:MM).", default=None)
    growth_parser.add_argument("--weight", type=float, dest="weight_kg", help="Weight in kilograms.")
    growth_parser.add_argument("--length", type=float, dest="length_cm", help="Length in centimeters.")
    growth_parser.add_argument(
        "--head",
        type=float,
        dest="head_circumference_cm",
        help="Head circumference in centimeters.",
    )
    growth_parser.add_argument("--notes", help="Additional notes about the measurement.")

    list_parser = subparsers.add_parser("list", help="List recorded entries.")
    list_parser.add_argument(
        "--category",
        choices=["feeds", "diapers", "growth"],
        help="Only show entries for the selected category.",
    )

    subparsers.add_parser("summary", help="Show per-day summaries of feeds and diapers.")

    demo_parser = subparsers.add_parser(
        "demo",
        help="Populate a demo data file and display example tracker output.",
    )
    demo_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow overwriting an existing demo data file.",
    )

    return parser


def _print_entries(entries: Dict[str, Any]) -> None:
    for category, records in entries.items():
        title = CATEGORY_NAMES.get(category, category.title())
        print(f"\n{title} ({len(records)})")
        print("-" * (len(title) + 5))
        for record in records:
            time = record.get("time")
            print(f"• {time}")
            for key, value in record.items():
                if key == "time" or value in (None, ""):
                    continue
                print(f"    {key.replace('_', ' ').title()}: {value}")


def _print_summary(data: Dict[str, Iterable[Dict[str, Any]]]) -> None:
    feeds_by_day: Dict[str, Dict[str, Any]] = {}
    diapers_by_day: Dict[str, Dict[str, Any]] = {}

    for feed in data.get("feeds", []):
        day = feed["time"][:10]
        day_record = feeds_by_day.setdefault(day, {"count": 0, "total_ml": 0.0})
        day_record["count"] += 1
        amount = feed.get("amount_ml")
        if isinstance(amount, (int, float)):
            day_record["total_ml"] += amount

    for diaper in data.get("diapers", []):
        day = diaper["time"][:10]
        day_record = diapers_by_day.setdefault(day, {"total": 0, "wet": 0, "dirty": 0, "mixed": 0})
        day_record["total"] += 1
        diaper_type = diaper.get("change_type", "")
        if diaper_type in day_record:
            day_record[diaper_type] += 1

    days = sorted(set(feeds_by_day) | set(diapers_by_day))
    if not days:
        print("No entries recorded yet. Use `add-feed` or `add-diaper` to get started.")
        return

    for day in days:
        print(f"\n{day}")
        print("-" * len(day))
        feed_summary = feeds_by_day.get(day)
        if feed_summary:
            total_ml = feed_summary["total_ml"]
            avg_ml = total_ml / feed_summary["count"] if feed_summary["count"] else 0
            print(
                f"Feeds: {feed_summary['count']} (total {total_ml:.0f} ml, average {avg_ml:.0f} ml)"
            )
        else:
            print("Feeds: 0")

        diaper_summary = diapers_by_day.get(day)
        if diaper_summary:
            print(
                "Diapers: {total} (wet {wet}, dirty {dirty}, mixed {mixed})".format(
                    **diaper_summary
                )
            )
        else:
            print("Diapers: 0")


def main(args: list[str] | None = None) -> None:
    parser = build_parser()
    parsed = parser.parse_args(args)
    data_file = parsed.data_file or storage.DEFAULT_DATA_FILE

    if parsed.command == "add-feed":
        entry = FeedEntry(
            time=parse_time(parsed.time),
            amount_ml=parsed.amount,
            side=parsed.side,
            notes=parsed.notes,
        )
        storage.append_entry("feeds", entry, data_file)
        print("Feed recorded.")

    elif parsed.command == "add-diaper":
        entry = DiaperEntry(
            time=parse_time(parsed.time),
            change_type=parsed.change_type,
            notes=parsed.notes,
        )
        storage.append_entry("diapers", entry, data_file)
        print("Diaper change recorded.")

    elif parsed.command == "add-growth":
        entry = GrowthEntry(
            time=parse_time(parsed.time),
            weight_kg=parsed.weight_kg,
            length_cm=parsed.length_cm,
            head_circumference_cm=parsed.head_circumference_cm,
            notes=parsed.notes,
        )
        storage.append_entry("growth", entry, data_file)
        print("Growth measurement recorded.")

    elif parsed.command == "list":
        entries = storage.list_entries(parsed.category, data_file)
        _print_entries(entries)

    elif parsed.command == "summary":
        data = storage.list_entries(path=data_file)
        _print_summary(data)

    elif parsed.command == "demo":
        demo_file = parsed.data_file or (Path.cwd() / "baby_tracker_demo.json")
        if demo_file.exists() and not parsed.overwrite:
            parser.error(
                f"{demo_file} already exists. Pass --overwrite to replace the existing demo file."
            )

        sample_data: Dict[str, Any] = {
            "feeds": [
                {
                    "time": "2024-03-15T07:30:00",
                    "amount_ml": 110,
                    "side": "left",
                    "notes": "Morning feed",
                },
                {
                    "time": "2024-03-15T10:45:00",
                    "amount_ml": 95,
                    "side": "right",
                    "notes": "Post-nap",
                },
                {
                    "time": "2024-03-16T01:15:00",
                    "amount_ml": 120,
                    "side": "left",
                    "notes": "Night feed",
                },
            ],
            "diapers": [
                {
                    "time": "2024-03-15T08:05:00",
                    "change_type": "wet",
                    "notes": "Light yellow",
                },
                {
                    "time": "2024-03-15T12:20:00",
                    "change_type": "dirty",
                    "notes": "Needed outfit change",
                },
                {
                    "time": "2024-03-16T02:00:00",
                    "change_type": "mixed",
                },
            ],
            "growth": [
                {
                    "time": "2024-03-15T14:00:00",
                    "weight_kg": 6.2,
                    "length_cm": 61.5,
                    "head_circumference_cm": 40.1,
                    "notes": "Pediatrician visit",
                }
            ],
        }

        storage.ensure_storage_directory(demo_file)
        storage.save_data(sample_data, demo_file)

        print(f"Demo data written to {demo_file}.")
        print("Here's what your tracker looks like with a day of entries:\n")

        entries = storage.list_entries(path=demo_file)
        _print_entries(entries)

        print("\nDaily summary")
        print("--------------")
        _print_summary(entries)

        print(
            "\nTry commands such as:\n"
            f"  python -m baby_tracker list --data-file \"{demo_file}\"\n"
            f"  python -m baby_tracker summary --data-file \"{demo_file}\""
        )

    else:
        parser.error("Unknown command")


if __name__ == "__main__":
    main()
