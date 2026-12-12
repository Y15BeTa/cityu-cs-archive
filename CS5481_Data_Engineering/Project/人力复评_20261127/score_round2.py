#!/usr/bin/env python3
"""Compare the second-pass verdicts with the frozen labels.

Usage:  python score_round2.py review_round2.csv .review_round2_key.csv

Reads the filled verdicts and the private key, then prints the agreement count,
the agreement rate and every disagreement.
"""
import csv
import sys


def load(path, column):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return {row["item"].strip(): row[column].strip() for row in csv.DictReader(handle) if row.get("item")}


def main():
    verdicts_path = sys.argv[1] if len(sys.argv) > 1 else "review_round2.csv"
    key_path = sys.argv[2] if len(sys.argv) > 2 else ".review_round2_key.csv"
    verdicts = load(verdicts_path, "verdict")
    key = load(key_path, "frozen_label")
    filled = {k: v for k, v in verdicts.items() if v}
    if not filled:
        raise SystemExit("no verdicts filled in yet")
    agree, disagree = [], []
    for item, label in key.items():
        got = filled.get(item)
        if not got:
            continue
        (agree if got == label else disagree).append((item, got, label))
    n = len(agree) + len(disagree)
    print(f"scored {n} of {len(key)} items")
    print(f"agreement: {len(agree)}/{n} = {100.0 * len(agree) / n:.1f}%")
    for item, got, want in disagree:
        print(f"  item {item}: reviewer {got}, frozen {want}")
    if n < len(key):
        print("warning: incomplete; fill every verdict before using the number in the report")


if __name__ == "__main__":
    main()
