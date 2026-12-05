"""Review Logistic Regression C tuning using VALIDATION data, not the test set.

Run: python scripts/rodel_validation_review.py
Purely tabular analysis; does not retrain or load a model.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path


def load_tuning(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("No validation tuning results")
    seen = set()
    for row in rows:
        c = float(row["C"])
        if not math.isfinite(c) or c <= 0 or c in seen:
            raise ValueError("Invalid or repeated C")
        seen.add(c)
        for metric in ("Accuracy", "Precision", "Recall", "F1", "FPR", "FNR"):
            v = float(row[metric])
            if not math.isfinite(v) or not (0 <= v <= 1):
                raise ValueError(f"Invalid {metric}")
        if float(row["Training seconds"]) <= 0:
            raise ValueError("Training time must be positive")
    return rows


def select_best(rows: list[dict]) -> dict:
    """Higher validation F1 wins; ties prefer smaller regularization C."""
    return max(rows, key=lambda r: (float(r["F1"]), -float(r["C"])))


def validate_selection(rows: list[dict], config: dict) -> dict:
    best = select_best(rows)
    if not math.isclose(float(config["C"]), float(best["C"]), abs_tol=1e-9):
        raise ValueError("Configured C does not match the best validation F1")
    threshold = float(config["threshold"])
    if not 0 < threshold < 1:
        raise ValueError("Decision threshold must lie strictly between 0 and 1")
    return best


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=Path("validation_tuning.csv"))
    parser.add_argument("--config", type=Path, default=Path("model_config.json"))
    args = parser.parse_args()
    rows = load_tuning(args.csv)
    with args.config.open(encoding="utf-8") as handle:
        config = json.load(handle)
    chosen = validate_selection(rows, config)
    print(f"PASS: selected C={float(chosen['C']):g}; validation F1={float(chosen['F1']):.2%}")
    print(f"Saved decision threshold: {float(config['threshold']):.4f}")
    for row in sorted(rows, key=lambda r: float(r["C"])):
        print(f"  C={float(row['C']):g}  precision={float(row['Precision']):.2%} "
              f"recall={float(row['Recall']):.2%} F1={float(row['F1']):.2%}")
    print("Selection is based on validation; the held-out test data is for evaluation only.")


if __name__ == "__main__":
    main()
