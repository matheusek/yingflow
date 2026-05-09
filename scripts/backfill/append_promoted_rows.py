#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os


def _load(path: str) -> tuple[list[str], list[dict[str, str]]]:
    with open(path) as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def main() -> int:
    p = argparse.ArgumentParser(description="Append newly promoted live-tail rows into an existing training dataset without duplicates.")
    p.add_argument("--base-dataset-csv", required=True)
    p.add_argument("--promoted-csv", required=True)
    p.add_argument("--out-csv", required=True)
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.out_csv), exist_ok=True)

    base_fields, base_rows = _load(args.base_dataset_csv)
    promoted_fields, promoted_rows = _load(args.promoted_csv)
    if base_fields != promoted_fields:
        raise ValueError("CSV schemas do not match between base dataset and promoted rows.")

    seen = {row["ts"] for row in base_rows}
    merged = list(base_rows)
    added = 0
    for row in promoted_rows:
        if row["ts"] in seen:
            continue
        merged.append(row)
        seen.add(row["ts"])
        added += 1

    merged.sort(key=lambda row: row["ts"])
    with open(args.out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=base_fields)
        w.writeheader()
        w.writerows(merged)

    print(f"base_rows={len(base_rows)} promoted_rows={len(promoted_rows)} added={added} out_rows={len(merged)}")
    print(args.out_csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
