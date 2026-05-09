#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent


def _load_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open() as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def _run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, cwd=str(ROOT))
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)


def _find_promoted_csvs(search_root: Path) -> list[Path]:
    return sorted(search_root.rglob("sol_ai_live_tail_promoted.csv"))


def main() -> int:
    p = argparse.ArgumentParser(
        description="Aggregate promoted live-tail rows from many bundles and run historical SOL studies."
    )
    p.add_argument("--base-dataset-csv", required=True)
    p.add_argument(
        "--search-root",
        default=str(ROOT / "studies"),
        help="Root directory to search for `sol_ai_live_tail_promoted.csv` files.",
    )
    p.add_argument("--out-dir", required=True)
    args = p.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    base_path = Path(args.base_dataset_csv)
    promoted_paths = _find_promoted_csvs(Path(args.search_root))
    if not promoted_paths:
        raise FileNotFoundError(f"No promoted CSVs found under {args.search_root}")

    base_fields, base_rows = _load_csv(base_path)
    merged_rows = list(base_rows)
    seen = {row["ts"] for row in base_rows}
    per_file_added: List[tuple[str, int, int]] = []

    for path in promoted_paths:
        fields, rows = _load_csv(path)
        if fields != base_fields:
            continue
        added = 0
        for row in rows:
            ts = row["ts"]
            if ts in seen:
                continue
            merged_rows.append(row)
            seen.add(ts)
            added += 1
        per_file_added.append((str(path), len(rows), added))

    merged_rows.sort(key=lambda row: row["ts"])
    merged_csv = out_dir / "sol_historical_aggregated.csv"
    _write_csv(merged_csv, base_fields, merged_rows)

    conditional_report = out_dir / "sol_conditional_strategy_aggregated.md"
    micro_report = out_dir / "sol_microstructure_history_aggregated.md"

    _run(
        [
            sys.executable,
            str(ROOT / "scripts" / "study" / "study_sol_conditional_strategy.py"),
            "--dataset-csv",
            str(merged_csv),
            "--report-md",
            str(conditional_report),
        ]
    )
    _run(
        [
            sys.executable,
            str(ROOT / "scripts" / "study" / "study_sol_microstructure_history.py"),
            "--dataset-csv",
            str(merged_csv),
            "--report-md",
            str(micro_report),
        ]
    )

    bundle_report = out_dir / "historical_research_bundle_report.md"
    micro_rows = sum(1 for row in merged_rows if _to_float(row.get("ms_has_window", "")) > 0)
    with bundle_report.open("w") as f:
        f.write("# SOL Historical Research Bundle\n\n")
        f.write(f"- Base dataset: `{base_path}`\n")
        f.write(f"- Promoted files found: `{len(promoted_paths)}`\n")
        f.write(f"- Base rows: `{len(base_rows)}`\n")
        f.write(f"- Aggregated rows: `{len(merged_rows)}`\n")
        f.write(f"- Rows with microstructure coverage: `{micro_rows}`\n")
        f.write(f"- Aggregated dataset: `{merged_csv}`\n")
        f.write(f"- Conditional study: `{conditional_report}`\n")
        f.write(f"- Microstructure study: `{micro_report}`\n")
        f.write("\n## Promoted Files\n\n")
        for path, count, added in per_file_added:
            f.write(f"- `{path}`: rows={count} added={added}\n")

    print(merged_csv)
    print(conditional_report)
    print(micro_report)
    print(bundle_report)
    return 0


def _to_float(value: str) -> float:
    if value is None or value == "":
        return 0.0
    return float(value)


if __name__ == "__main__":
    raise SystemExit(main())
