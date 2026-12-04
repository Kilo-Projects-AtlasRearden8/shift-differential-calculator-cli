#!/usr/bin/env python3
"""Shift differential pay calculator for nurses.

Local-first command line tool. Store shift logs in JSON, compute night,
weekend, and holiday differential pay, and export CSV payroll records.
No accounts, no API keys, no network access.

Copyright (c) 2026 Asdale Dynamics, LLC
"""

import argparse
import csv
import json
import os
import sys
import uuid
from datetime import date, datetime, time, timedelta

DEFAULT_STORAGE = "shifts.json"
DEFAULT_CONFIG = "shift_diff_config.json"

DEFAULT_NIGHT_START = "19:00"
DEFAULT_NIGHT_END = "07:00"
DEFAULT_NIGHT_RATE = 0.15
DEFAULT_WEEKEND_RATE = 0.10
DEFAULT_HOLIDAY_RATE = 0.20

DATE_FMT = "%Y-%m-%d"
TIME_FMT = "%H:%M"


def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")


def parse_date(text):
    return datetime.strptime(text, DATE_FMT).date()


def parse_time(text):
    return datetime.strptime(text, TIME_FMT).time()


def default_config():
    return {
        "night_start": DEFAULT_NIGHT_START,
        "night_end": DEFAULT_NIGHT_END,
        "night_rate": DEFAULT_NIGHT_RATE,
        "weekend_rate": DEFAULT_WEEKEND_RATE,
        "holiday_rate": DEFAULT_HOLIDAY_RATE,
        "holidays": ["2026-12-25"],
    }


def resolve_config(path):
    config = default_config()
    if path and os.path.exists(path):
        user = load_json(path)
        if isinstance(user, dict):
            config.update(user)
    return config


def shift_interval(shift):
    start = datetime.combine(parse_date(shift["date"]), parse_time(shift["start"]))
    end = datetime.combine(parse_date(shift["date"]), parse_time(shift["end"]))
    if end <= start:
        end += timedelta(days=1)
    return start, end


def night_overlap(start, end, night_start, night_end):
    """Total minutes of [start, end) falling inside the night window."""
    total = timedelta()
    day = start.date() - timedelta(days=1)
    last_day = end.date()
    while day <= last_day:
        window_start = datetime.combine(day, night_start)
        window_end = datetime.combine(day + timedelta(days=1), night_end)
        lo = max(start, window_start)
        hi = min(end, window_end)
        if hi > lo:
            total += hi - lo
        day += timedelta(days=1)
    return total


def day_overlap(start, end, day):
    """Hours of [start, end) falling inside a single calendar day."""
    day_start = datetime.combine(day, time(0, 0))
    day_end = day_start + timedelta(days=1)
    lo = max(start, day_start)
    hi = min(end, day_end)
    delta = hi - lo
    return delta if delta > timedelta() else timedelta()


def weekend_hours(start, end):
    total = timedelta()
    day = start.date()
    last_day = end.date()
    while day <= last_day:
        if day.weekday() >= 5:
            total += day_overlap(start, end, day)
        day += timedelta(days=1)
    return total


def holiday_hours(start, end, holidays):
    total = timedelta()
    day = start.date()
    last_day = end.date()
    while day <= last_day:
        if day in holidays:
            total += day_overlap(start, end, day)
        day += timedelta(days=1)
    return total


def hours(delta):
    return delta.total_seconds() / 3600.0


def compute_shift(shift, config):
    start, end = shift_interval(shift)
    base_rate = float(shift["base_rate"])
    total_hours = hours(end - start)

    night_start = parse_time(config["night_start"])
    night_end = parse_time(config["night_end"])
    night_h = hours(night_overlap(start, end, night_start, night_end))
    week_h = hours(weekend_hours(start, end))

    holidays = {parse_date(d) for d in config.get("holidays", [])}
    hol_h = hours(holiday_hours(start, end, holidays))

    night_rate = float(config["night_rate"])
    weekend_rate = float(config["weekend_rate"])
    holiday_rate = float(config["holiday_rate"])

    base_pay = round(total_hours * base_rate, 2)
    night_pay = round(night_h * base_rate * night_rate, 2)
    weekend_pay = round(week_h * base_rate * weekend_rate, 2)
    holiday_pay = round(hol_h * base_rate * holiday_rate, 2)
    total_pay = round(base_pay + night_pay + weekend_pay + holiday_pay, 2)

    return {
        "id": shift.get("id", str(uuid.uuid4())),
        "date": shift["date"],
        "start": shift["start"],
        "end": shift["end"],
        "hours": round(total_hours, 2),
        "base_rate": base_rate,
        "night_hours": round(night_h, 2),
        "weekend_hours": round(week_h, 2),
        "holiday_hours": round(hol_h, 2),
        "base_pay": base_pay,
        "night_pay": night_pay,
        "weekend_pay": weekend_pay,
        "holiday_pay": holiday_pay,
        "total_pay": total_pay,
        "notes": shift.get("notes", ""),
    }


def load_shifts(path):
    data = load_json(path)
    if data is None:
        return []
    if isinstance(data, dict):
        return data.get("shifts", [])
    return data


def save_shifts(path, shifts):
    save_json(path, {"shifts": shifts})


def validate_shift(date_text, start_text, end_text, rate):
    """Validate shift inputs. Returns (error_message or None)."""
    try:
        parse_date(date_text)
    except (ValueError, TypeError):
        return f"Invalid date '{date_text}'. Use YYYY-MM-DD."
    try:
        parse_time(start_text)
    except (ValueError, TypeError):
        return f"Invalid start time '{start_text}'. Use HH:MM."
    try:
        parse_time(end_text)
    except (ValueError, TypeError):
        return f"Invalid end time '{end_text}'. Use HH:MM."
    try:
        rate_value = float(rate)
    except (ValueError, TypeError):
        return f"Invalid rate '{rate}'. Must be a number."
    if rate_value < 0:
        return "Rate cannot be negative."
    start = datetime.combine(parse_date(date_text), parse_time(start_text))
    end = datetime.combine(parse_date(date_text), parse_time(end_text))
    if end <= start:
        end += timedelta(days=1)
    if end <= start:
        return "Shift must be longer than zero hours."
    return None


def cmd_add(args):
    error = validate_shift(args.date, args.start, args.end, args.rate)
    if error:
        print(f"Error: {error}")
        return 1
    shifts = load_shifts(args.storage)
    shift = {
        "id": str(uuid.uuid4()),
        "date": args.date,
        "start": args.start,
        "end": args.end,
        "base_rate": float(args.rate),
        "notes": args.notes or "",
    }
    shifts.append(shift)
    save_shifts(args.storage, shifts)
    print(f"Added shift {shift['id']} on {args.date} ({args.start}-{args.end})")
    return 0


def cmd_list(args):
    shifts = load_shifts(args.storage)
    if not shifts:
        print("No shifts recorded.")
        return
    for shift in shifts:
        print(f"{shift.get('id','')} | {shift['date']} {shift['start']}-{shift['end']} | "
              f"${float(shift['base_rate']):.2f}/hr | {shift.get('notes','')}")


def filter_shifts(shifts, start_date, end_date):
    result = []
    for shift in shifts:
        d = parse_date(shift["date"])
        if start_date and d < start_date:
            continue
        if end_date and d > end_date:
            continue
        result.append(shift)
    return result


def cmd_compute(args):
    config = resolve_config(args.config)
    shifts = filter_shifts(load_shifts(args.storage), args.from_date and parse_date(args.from_date),
                           args.to_date and parse_date(args.to_date))
    if not shifts:
        print("No shifts to compute.")
        return
    grand_total = 0.0
    for shift in shifts:
        result = compute_shift(shift, config)
        grand_total += result["total_pay"]
        print(f"{result['date']} {result['start']}-{result['end']} | "
              f"{result['hours']:.2f} hrs | base ${result['base_pay']:.2f} | "
              f"night ${result['night_pay']:.2f} | weekend ${result['weekend_pay']:.2f} | "
              f"holiday ${result['holiday_pay']:.2f} | total ${result['total_pay']:.2f}")
    print("-" * 40)
    print(f"Grand total: ${grand_total:.2f}")


def cmd_export(args):
    config = resolve_config(args.config)
    shifts = filter_shifts(load_shifts(args.storage), args.from_date and parse_date(args.from_date),
                           args.to_date and parse_date(args.to_date))
    fieldnames = ["id", "date", "start", "end", "hours", "base_rate", "night_hours",
                  "weekend_hours", "holiday_hours", "base_pay", "night_pay",
                  "weekend_pay", "holiday_pay", "total_pay", "notes"]
    with open(args.output, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        count = 0
        for shift in shifts:
            result = compute_shift(shift, config)
            writer.writerow(result)
            count += 1
    print(f"Exported {count} shifts to {args.output}")


def cmd_init_config(args):
    path = args.config or DEFAULT_CONFIG
    if os.path.exists(path) and not args.force:
        print(f"Config already exists at {path}. Use --force to overwrite.")
        return 1
    save_json(path, default_config())
    print(f"Wrote default config to {path}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Compute night/weekend/holiday shift differential pay from shift logs.")
    parser.add_argument("--storage", default=DEFAULT_STORAGE,
                        help="Path to JSON shift storage file (default: shifts.json)")
    parser.add_argument("--config", default=DEFAULT_CONFIG,
                        help="Path to differential config JSON (default: shift_diff_config.json)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Record a new shift")
    p_add.add_argument("--date", required=True, help="Shift date (YYYY-MM-DD)")
    p_add.add_argument("--start", required=True, help="Start time (HH:MM)")
    p_add.add_argument("--end", required=True, help="End time (HH:MM)")
    p_add.add_argument("--rate", required=True, type=float, help="Base hourly rate")
    p_add.add_argument("--notes", default="", help="Optional notes")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List recorded shifts")
    p_list.set_defaults(func=cmd_list)

    p_compute = sub.add_parser("compute", help="Compute differential pay")
    p_compute.add_argument("--from", dest="from_date", help="Start date (YYYY-MM-DD)")
    p_compute.add_argument("--to", dest="to_date", help="End date (YYYY-MM-DD)")
    p_compute.set_defaults(func=cmd_compute)

    p_export = sub.add_parser("export", help="Export pay records to CSV")
    p_export.add_argument("--output", required=True, help="Output CSV path")
    p_export.add_argument("--from", dest="from_date", help="Start date (YYYY-MM-DD)")
    p_export.add_argument("--to", dest="to_date", help="End date (YYYY-MM-DD)")
    p_export.set_defaults(func=cmd_export)

    p_init = sub.add_parser("init-config", help="Write a default config file")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing config")
    p_init.set_defaults(func=cmd_init_config)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
