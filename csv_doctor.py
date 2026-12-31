#!/usr/bin/env python3
"""Clean a messy CSV into a new file. The original is never modified."""
import argparse
import csv
import io
import os
import sys


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def clean(text, dedupe=True):
    # The header line is the most reliable clue; rows below it may be ragged.
    header = next((line for line in text.splitlines() if line.strip()), "")
    delimiter = max(",;\t|", key=lambda d: len(next(csv.reader([header], delimiter=d), [])))
    rows, seen = [], set()
    report = {"blank_rows": 0, "duplicate_rows": 0, "padded_rows": 0}
    for row in csv.reader(io.StringIO(text, newline=""), delimiter=delimiter):
        row = [cell.replace("\xa0", " ").strip() for cell in row]
        if not any(row):
            report["blank_rows"] += 1
            continue
        key = tuple(row)
        if dedupe and rows and key in seen:
            report["duplicate_rows"] += 1
            continue
        seen.add(key)
        rows.append(row)
    width = max((len(r) for r in rows), default=0)
    for i, row in enumerate(rows):
        if len(row) < width:
            report["padded_rows"] += i > 0
            row += [""] * (width - len(row))
    if rows:
        # Name empty headers so spreadsheet tools don't choke. No data is dropped.
        rows[0] = [h or f"column_{n}" for n, h in enumerate(rows[0], 1)]
    return rows, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("-o", "--output")
    parser.add_argument("--keep-duplicates", action="store_true",
                        help="keep identical rows (use for transaction data)")
    args = parser.parse_args()
    output = args.output or os.path.splitext(args.input)[0] + ".clean.csv"
    if os.path.exists(output):
        sys.exit(f"{output} already exists; choose another with -o.")
    rows, report = clean(read_text(args.input), not args.keep_duplicates)
    with open(output, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    print(f"Wrote {output} ({len(rows)} rows including header)")
    for name, count in report.items():
        print(f"  {name.replace('_', ' ')}: {count}")


if __name__ == "__main__":
    main()
