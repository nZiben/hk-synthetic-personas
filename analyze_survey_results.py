#!/usr/bin/env python3
"""Summarize JSONL survey results by persona fields."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


def load_jsonl(path: str) -> list[dict]:
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--personas", default="hk_personas_100.jsonl")
    parser.add_argument("--results", required=True, help="JSONL with persona_id and selected_answer")
    parser.add_argument("--out", default="survey_summary.csv")
    args = parser.parse_args()

    personas = {p["persona_id"]: p for p in load_jsonl(args.personas)}
    results = load_jsonl(args.results)
    rows = []
    for field in ["group_label", "age_group", "district", "income_level", "housing_type", "language_profile"]:
        buckets = defaultdict(Counter)
        for result in results:
            persona = personas.get(result.get("persona_id"))
            if not persona:
                continue
            buckets[persona[field]][result.get("selected_answer", "<missing>")] += 1
        for bucket, counts in buckets.items():
            for answer, count in counts.items():
                rows.append({"field": field, "bucket": bucket, "selected_answer": answer, "count": count})

    with Path(args.out).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["field", "bucket", "selected_answer", "count"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
