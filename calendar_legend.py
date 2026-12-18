"""Build a calendar heatmap and a matching daily table from date,count observations."""
import argparse
import csv
from datetime import date, timedelta
import json
import re
import sys


DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
COLORS = ["#ecf2ee", "#c1dfce", "#5b9574", "#22533c", "#d2cfd5"]
MAX_SAFE_INTEGER = 2 ** 53 - 1


def civil_date(text):
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise ValueError("Dates must use YYYY-MM-DD")
    return date.fromisoformat(text)


def read_counts(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != ["date", "count"]:
        raise ValueError("Expected a CSV with date,count columns")
    counts = {}
    for row in reader:
        if None in row or row["count"] is None:
            raise ValueError(f"Line {reader.line_num}: expected exactly two columns")
        day = civil_date(row["date"])
        if day in counts:
            raise ValueError(f"Line {reader.line_num}: duplicate date {day}")
        value = row["count"].strip()
        if not value:
            counts[day] = None
        elif re.fullmatch(r"[0-9]+", value) and int(value) <= MAX_SAFE_INTEGER:
            counts[day] = int(value)
        else:
            raise ValueError(f"Line {reader.line_num}: use a blank or a nonnegative safe integer")
    return counts


def calendar_rows(counts, start, end, low, medium):
    if end < start:
        raise ValueError("End date must be on or after start date")
    if not 1 <= low < medium < MAX_SAFE_INTEGER:
        raise ValueError("Use two positive increasing integer cutoffs below 2^53 - 1")
    labels = ["0", f"1–{low}" if low > 1 else "1",
              f"{low + 1}–{medium}" if medium > low + 1 else str(medium),
              f"{medium + 1}+", "No data"]
    rows = []
    for offset in range((end - start).days + 1):
        day = start + timedelta(days=offset)
        count = counts.get(day)
        if count is None:
            category = labels[4]
        elif count == 0:
            category = labels[0]
        elif count <= low:
            category = labels[1]
        elif count <= medium:
            category = labels[2]
        else:
            category = labels[3]
        week = 1 + (start.weekday() + offset) // 7
        rows.append({"date": day.isoformat(), "week": week, "weekday": DAYS[day.weekday()],
                     "count": count, "band": category})
    return rows, labels


def vega_spec(rows, labels):
    first, last = rows[0]["date"], rows[-1]["date"]
    return {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": f"Daily counts from {first} to {last}",
        "description": "Calendar of daily counts. Weeks start Monday. Gray means no observation.",
        "data": {"values": rows},
        "mark": {"type": "rect", "aria": True},
        "encoding": {
            "x": {"field": "week", "type": "ordinal", "sort": "ascending", "title": "Week"},
            "y": {"field": "weekday", "type": "ordinal", "sort": DAYS, "title": None},
            "color": {"field": "band", "type": "nominal", "title": "Daily count",
                      "scale": {"domain": labels, "range": COLORS}},
            "tooltip": [{"field": "date", "type": "nominal", "title": "Date"},
                        {"field": "count", "type": "quantitative", "title": "Count"},
                        {"field": "band", "type": "nominal", "title": "Legend"}],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--start", required=True, help="First local calendar date, inclusive")
    parser.add_argument("--end", required=True, help="Last local calendar date, inclusive")
    parser.add_argument("--cutoffs", type=int, nargs=2, metavar=("LOW", "MEDIUM"), default=(3, 7))
    parser.add_argument("--format", choices=("vega", "csv"), default="vega")
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            counts = read_counts(stream)
        rows, labels = calendar_rows(counts, civil_date(args.start), civil_date(args.end), *args.cutoffs)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"{exc}\n")
    if args.format == "vega":
        print(json.dumps(vega_spec(rows, labels), indent=2))
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
