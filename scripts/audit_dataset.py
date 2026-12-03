"""Task 6: UCI PhiUSIIL URL quality audit, without downloading or visiting URLs.

From project root:
  python scripts/audit_dataset.py --demo
  python scripts/audit_dataset.py --csv PhiUSIIL_Phishing_URL_Dataset.csv

Report only aggregate statistics to avoid printing sensitive raw URLs.
Source class map: 1=legitimate (benign), 0=phishing. The model inverts it.
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys

# Enable import when invoked as `python scripts/audit_dataset.py` from project root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from phishguard_core import parse_url

SYNTHETIC_ROWS = [
    {'URL': 'https://www.example.com/', 'label': '1'},
    {'URL': 'example.com', 'label': '1'},  # same normalized benign URL
    {'URL': 'https://example.org/login', 'label': '0'},
    {'URL': 'https://example.org/login', 'label': '1'},  # deliberately conflicting
    {'URL': 'ftp://example.com', 'label': '0'},  # unsupported protocol
    {'URL': '', 'label': '1'},  # invalid input
]


def audit(rows):
    counts = Counter()
    normalized_labels = defaultdict(set)
    normalized_counts = Counter()
    for row in rows:
        counts['rows_read'] += 1
        url, label = row.get('URL'), str(row.get('label', '')).strip()
        if url is None or not str(url).strip() or label not in ('0', '1'):
            counts['missing_or_invalid_label_url'] += 1
            continue
        try:
            normalized, _, _, _ = parse_url(url)
        except (ValueError, TypeError, UnicodeError):
            counts['unsupported_or_malformed_url'] += 1
            continue
        counts['valid_rows'] += 1
        counts['source_phishing' if label == '0' else 'source_benign'] += 1
        normalized_labels[normalized].add(label)
        normalized_counts[normalized] += 1
    counts['distinct_normalized_urls'] = len(normalized_counts)
    counts['duplicate_normalized_rows'] = sum(v - 1 for v in normalized_counts.values())
    counts['urls_with_conflicting_labels'] = sum(len(v) > 1 for v in normalized_labels.values())
    counts['rows_with_conflicting_labels'] = sum(normalized_counts[u] for u, ls in normalized_labels.items() if len(ls) > 1)
    counts['usable_distinct_urls_after_conflicts'] = sum(len(ls) == 1 for ls in normalized_labels.values())
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--csv', type=Path, help='Official dataset CSV with URL,label columns')
    p.add_argument('--demo', action='store_true', help='Run synthetic privacy-safe example')
    a = p.parse_args()
    if a.demo == bool(a.csv):
        p.error('Choose exactly one: --demo or --csv PATH')
    if a.demo:
        counts = audit(SYNTHETIC_ROWS)
    else:
        with a.csv.open(newline='', encoding='utf-8-sig', errors='replace') as f:
            reader = csv.DictReader(f)
            if not {'URL', 'label'}.issubset(reader.fieldnames or []):
                p.error('Dataset must have URL and label columns')
            counts = audit(reader)
    print('DATA QUALITY AUDIT — aggregated counts (no URL strings shown)')
    for key in (
        'rows_read', 'missing_or_invalid_label_url', 'unsupported_or_malformed_url',
        'valid_rows', 'source_benign', 'source_phishing', 'distinct_normalized_urls',
        'duplicate_normalized_rows', 'urls_with_conflicting_labels',
        'rows_with_conflicting_labels', 'usable_distinct_urls_after_conflicts'
    ):
        print(f'{key}: {counts[key]}')
    print('Important: counts are descriptive; independently review the source license and labeling.')


if __name__ == '__main__':
    main()
