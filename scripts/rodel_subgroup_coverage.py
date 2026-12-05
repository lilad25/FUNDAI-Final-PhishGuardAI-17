"""Audit held-out subgroup representation and compare with whole-test counts.

Run: python scripts/rodel_subgroup_coverage.py
Avoid computing a false-positive rate when the subgroup has zero benign URLs.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

FIELDS = ("TN", "FP", "FN", "TP")


def read_subgroups(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("Subgroup results are missing")
    for row in rows:
        counts = {key: int(row[key]) for key in FIELDS}
        if min(counts.values()) < 0:
            raise ValueError("Negative subgroup confusion-matrix counts")
        benign = int(row["Benign"])
        phishing = int(row["Phishing"])
        if benign != counts["TN"] + counts["FP"]:
            raise ValueError("Benign support does not match confusion matrix")
        if phishing != counts["FN"] + counts["TP"]:
            raise ValueError("Phishing support does not match confusion matrix")
        if int(row["Rows"]) != benign + phishing:
            raise ValueError("Subgroup size does not match class support")
        if benign == 0 and str(row.get("FPR") or "").strip():
            raise ValueError("Undefined FPR must be empty when subgroup has no benign URLs")
    return rows


def totals(rows: list[dict]) -> dict[str, int]:
    return {key: sum(int(row[key]) for row in rows) for key in FIELDS}


def compare_to_final(rows: list[dict], comparison_path: Path) -> dict[str, int]:
    with comparison_path.open(newline="", encoding="utf-8-sig") as handle:
        models = list(csv.DictReader(handle))
    final = next((m for m in models if "validation threshold" in m["Model"]), None)
    if final is None:
        raise ValueError("Missing final model comparison row")
    summed = totals(rows)
    if any(summed[k] != int(final[k]) for k in FIELDS):
        raise ValueError("Subgroup confusion matrices do not sum to the final test results")
    return summed


def coverage_warnings(rows: list[dict]) -> list[str]:
    warnings = []
    for row in rows:
        if int(row["Benign"]) == 0:
            warnings.append(f"{row['URL subgroup']}: no benign examples; false-positive rate cannot be assessed")
        if int(row["Phishing"]) == 0:
            warnings.append(f"{row['URL subgroup']}: no phishing examples; recall cannot be assessed")
    return warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subgroups", type=Path, default=Path("subgroup_metrics.csv"))
    parser.add_argument("--comparison", type=Path, default=Path("test_comparison.csv"))
    args = parser.parse_args()
    rows = read_subgroups(args.subgroups)
    aggregate = compare_to_final(rows, args.comparison)
    print("PASS: subgroup confusion matrices match held-out model evaluation")
    print("Whole-test counts: " + ", ".join(f"{k}={v}" for k, v in aggregate.items()))
    for warning in coverage_warnings(rows):
        print("LIMITATION: " + warning)
    print("Subgroup proportions are not representative of every real-world URL pattern.")


if __name__ == "__main__":
    main()
