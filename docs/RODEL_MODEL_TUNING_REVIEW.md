# Rodel — Model Tuning and Validation Review

**Project:** PhishGuard AI, Group 17, Topic 17  
**Focus:** Logistic Regression tuning and evaluation design  
**Evidence files:** [`validation_tuning.csv`](../validation_tuning.csv), [`model_config.json`](../model_config.json), [`test_comparison.csv`](../test_comparison.csv)

## What was trained?

The URL classifier combines character-level TF-IDF (2–4 character n-grams) with 17 normalized numerical URL features in a Logistic Regression pipeline. This is supervised binary classification; email-header detection is a separate **rule-based** function, not part of the training labels.

The saved pipeline configuration uses **regularization parameter C = 3.0** and **decision threshold 0.5002804268**. These settings are reported in `model_config.json`, not guessed from demo predictions. In Logistic Regression, larger C generally means weaker regularization; it does **not** guarantee better generalization.

## Validation comparisons

The following are **validation-set**, not final test-set, values. Percentages rounded to two decimals:

| C | Validation precision | Validation recall | Validation F1 | Validation FPR | Training time |
|---:|---:|---:|---:|---:|---:|
| 0.1 | 95.54% | 79.02% | 86.50% | 3.08% | 6.07 s |
| 1.0 | 94.67% | 82.59% | 88.22% | 3.88% | 5.95 s |
| **3.0** | **93.69%** | **83.93%** | **88.54%** | **4.71%** | **8.27 s** |

**Interpretation:** C=3.0 has the highest observed validation F1 of the three candidates, but C=0.1 has better precision and fewer false positives. The chosen configuration prioritizes the reported validation F1 score, not the lowest false-positive rate.

## Evaluation discipline

- **Train** on training data. Select C and threshold from validation data, not the held-out test labels.
- **Test** once on the held-out group-separated test set, and report test results even when they are worse than validation results.
- The selected C+threshold's **held-out test F1 is 84.27%**, below its 88.54% validation F1. This gap reinforces why validation is not the final performance estimate.
- A domain-disjoint split reduces leakage due to related URLs, but does not eliminate all bias or predict performance on entirely new campaigns.
- The stored score is not a calibrated phishing probability.

## Technical checks Rodel can independently perform

```bash
python scripts/rodel_validation_review.py
python -m unittest discover -s tests -p 'test_rodel_validation_review.py' -v
```

## Rodel's verified contribution notes

Before claiming this review as personally completed, record the observations after **running the commands and reviewing the notebook**:

- Date and environment tested: _to be completed by Rodel_
- Actual command output: _to be completed by Rodel_
- Why validation F1 selected C=3 rather than C=0.1: _to be completed by Rodel_
- A trade-off I would explain in defense: _to be completed by Rodel_

**Academic disclosure:** This draft was prepared with AI assistance. Students must verify, adapt, and accurately report their own implementation/testing.
