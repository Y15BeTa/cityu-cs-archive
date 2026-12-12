#!/usr/bin/env python3
"""Score the review directly from the filled packet workbook.

Usage:  python score_from_packet.py [review_round2_packet.xlsx] [.review_round2_key.csv]

Reads the Record sheet (item, verdict), joins the private key and prints the
agreement count and every disagreement. Keep the key away from the reviewer.
"""
import csv
import sys

from openpyxl import load_workbook


def main():
    packet = sys.argv[1] if len(sys.argv) > 1 else "review_round2_packet.xlsx"
    key_path = sys.argv[2] if len(sys.argv) > 2 else ".review_round2_key.csv"

    workbook = load_workbook(packet, data_only=True)
    sheet = workbook["Record"]
    verdicts = {}
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        item = str(row[0]).strip()
        verdict = (row[1] or "").strip() if len(row) > 1 else ""
        if verdict:
            verdicts[item] = verdict

    with open(key_path, encoding="utf-8-sig", newline="") as handle:
        key = {row["item"].strip(): row["frozen_label"].strip() for row in csv.DictReader(handle) if row.get("item")}

    if not verdicts:
        raise SystemExit("the Record sheet has no verdicts yet")

    agree, disagree = [], []
    for item, label in key.items():
        got = verdicts.get(item)
        if not got:
            continue
        (agree if got == label else disagree).append((item, got, label))

    n = len(agree) + len(disagree)
    print(f"scored {n} of {len(key)} items")
    print(f"agreement: {len(agree)}/{n} = {100.0 * len(agree) / n:.1f}%")
    for item, got, want in disagree:
        print(f"  item {item}: reviewer {got}, frozen {want}")
    if n < len(key):
        print("warning: incomplete; fill every verdict before quoting the number")


if __name__ == "__main__":
    main()
