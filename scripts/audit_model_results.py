"""Task 7: reproduce precision, recall, F1, FPR, FNR from stored confusion matrix.

From project root:
  python scripts/audit_model_results.py --csv test_comparison.csv

No training, model loading or network access required.
"""
import argparse
import csv
import math
from pathlib import Path


def safe_ratio(a, b):
    return a / b if b else math.nan


def compute(tn, fp, fn, tp):
    total = tn + fp + fn + tp
    precision = safe_ratio(tp, tp + fp)
    recall = safe_ratio(tp, tp + fn)
    f1 = safe_ratio(2 * precision * recall, precision + recall)
    return {
        'Accuracy': safe_ratio(tn + tp, total),
        'Precision': precision,
        'Recall': recall,
        'F1': f1,
        'FPR': safe_ratio(fp, fp + tn),
        'FNR': safe_ratio(fn, fn + tp),
    }


def validate_row(row, tolerance=1e-9):
    tn, fp, fn, tp = (int(row[k]) for k in ('TN', 'FP', 'FN', 'TP'))
    if min(tn, fp, fn, tp) < 0:
        raise ValueError('Confusion matrix counts cannot be negative.')
    recalculated = compute(tn, fp, fn, tp)
    for metric, new_value in recalculated.items():
        recorded = float(row[metric])
        if not math.isclose(new_value, recorded, rel_tol=tolerance, abs_tol=tolerance):
            raise ValueError(f"{row.get('Model', '(unnamed)')} incorrect {metric}: recorded={recorded:.8f}, derived={new_value:.8f}")
    return recalculated, tn + fp + fn + tp


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--csv', type=Path, default=Path('test_comparison.csv'))
    args = ap.parse_args()
    with args.csv.open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    if not rows:
        ap.error('The evaluation CSV is empty.')
    for row in rows:
        metrics, n = validate_row(row)
        print(f"PASS {row.get('Model','Model')}: {n:,} records; accuracy={metrics['Accuracy']:.2%}; precision={metrics['Precision']:.2%}; recall={metrics['Recall']:.2%}; F1={metrics['F1']:.2%}; FPR={metrics['FPR']:.2%}")
    print(f'Validated {len(rows)} model comparison rows against their confusion matrices.')


if __name__ == '__main__':
    main()
