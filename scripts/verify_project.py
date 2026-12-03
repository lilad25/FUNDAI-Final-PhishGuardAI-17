"""Offline consistency checks for PhishGuard AI repository exports.

Use this to check checked-in training artifacts without loading a joblib model,
opening URLs, or sending data to any service. It validates data consistency,
not real-world phishing-detection accuracy.

Run from repository root: python scripts/verify_project.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from phishguard_core import FEATURES  # noqa: E402
from audit_model_results import validate_row  # noqa: E402


def check_exports(root: Path = ROOT) -> dict[str, int]:
    """Raise AssertionError when checked-in artifacts disagree."""
    with (root / "model_config.json").open(encoding="utf-8") as handle:
        cfg = json.load(handle)
    assert cfg["feature_columns"] == FEATURES, (
        "Model configuration's numerical feature ordering differs from phishguard_core.FEATURES"
    )
    assert cfg["positive_class"] == "phishing", "Positive class is not declared as phishing"
    assert 0 < float(cfg["threshold"]) < 1, "Decision threshold outside (0, 1)"

    with (root / "test_comparison.csv").open(newline="", encoding="utf-8-sig") as handle:
        results = list(csv.DictReader(handle))
    assert len(results) >= 2, "Missing baseline/tuned comparison rows"
    for row in results:
        metrics, n = validate_row(row)
        assert n > 0, "Test comparison row is empty"
        for value in metrics.values():
            assert math.isfinite(value) and 0 <= value <= 1, "Metric out of range"
    sizes = {sum(int(row[k]) for k in ("TN", "FP", "FN", "TP")) for row in results}
    assert len(sizes) == 1, "Compared models have unequal test sizes"
    test_count = sizes.pop()

    with (root / "split_summary.csv").open(newline="", encoding="utf-8-sig") as handle:
        splits = {row["Split"].strip().lower(): int(row["Rows"]) for row in csv.DictReader(handle)}
    assert {"train", "validation", "test"}.issubset(splits), "Missing a data split"
    assert all(n > 0 for n in splits.values()), "Data split has zero rows"
    assert splits["test"] == test_count, "Test split size differs from reported evaluation"
    assert sum(splits.values()) == int(cfg["sample_rows"]), "Split rows do not match sample size"
    return {"features": len(FEATURES), "comparison_rows": len(results), **splits}


def main() -> None:
    summary = check_exports()
    print("PASS: consistent feature schema, threshold, class label, metrics and split counts")
    for key, value in summary.items():
        print(f"  {key}: {value}")
    print("Note: checks verify artifact consistency, not phishing performance or model safety.")


if __name__ == "__main__":
    main()
