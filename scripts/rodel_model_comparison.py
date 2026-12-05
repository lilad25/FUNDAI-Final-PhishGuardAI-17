"""Audit and compare baseline, tuned, and threshold-selected test results.

Run at the repository root:
    python scripts/rodel_model_comparison.py

Reads saved aggregate CSVs only; no URL visits or model loading.
"""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

METRICS = ("Accuracy", "Precision", "Recall", "F1", "FPR", "FNR")
COUNT_COLUMNS = ("TN", "FP", "FN", "TP")


def safe_fraction(top: int, bottom: int) -> float:
    return top / bottom if bottom else math.nan


def calculate_metrics(tn: int, fp: int, fn: int, tp: int) -> dict[str, float]:
    precision = safe_fraction(tp, tp + fp)
    recall = safe_fraction(tp, tp + fn)
    return {
        "Accuracy": safe_fraction(tn + tp, tn + fp + fn + tp),
        "Precision": precision,
        "Recall": recall,
        "F1": safe_fraction(2 * tp, 2 * tp + fp + fn),
        "FPR": safe_fraction(fp, fp + tn),
        "FNR": safe_fraction(fn, fn + tp),
    }


def read_and_validate(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        data = list(csv.DictReader(handle))
    if len(data) < 2:
        raise ValueError("Expected multiple model comparison rows")
    expected_support = None
    for row in data:
        tn, fp, fn, tp = (int(row[name]) for name in COUNT_COLUMNS)
        if min(tn, fp, fn, tp) < 0:
            raise ValueError("Negative counts in confusion matrix")
        support = (tn + fp, fn + tp)
        if expected_support is not None and support != expected_support:
            raise ValueError("Models were not evaluated on identical class supports")
        expected_support = support
        recalculated = calculate_metrics(tn, fp, fn, tp)
        for name in METRICS:
            observed = float(row[name])
            if not math.isclose(observed, recalculated[name], rel_tol=1e-8, abs_tol=1e-8):
                raise ValueError(f"Incorrect {name} for {row['Model']}")
    return data


def compare(rows: list[dict]) -> dict[str, float]:
    baseline = next((r for r in rows if r["Model"].startswith("Baseline")), None)
    final = next((r for r in rows if "validation threshold" in r["Model"]), None)
    if baseline is None or final is None:
        raise ValueError("Missing baseline or validation-threshold model")
    return {key: (float(final[key]) - float(baseline[key])) * 100 for key in METRICS}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=Path("test_comparison.csv"))
    args = parser.parse_args()
    rows = read_and_validate(args.csv)
    delta = compare(rows)
    print(f"PASS: {len(rows)} model variants have consistent metrics and class support")
    for metric, change in delta.items():
        print(f"{metric}: {change:+.3f} percentage points (final minus baseline)")
    print("Note: compared metrics are from one held-out test split, not a deployment guarantee.")


if __name__ == "__main__":
    main()
