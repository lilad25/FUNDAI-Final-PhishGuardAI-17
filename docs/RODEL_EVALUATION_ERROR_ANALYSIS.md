# Rodel — Held-Out Error Analysis and Ethical Risk Review

**Project:** PhishGuard AI, Topic 17, Group 17  
**Evidence:** [`test_comparison.csv`](../test_comparison.csv), [`subgroup_metrics.csv`](../subgroup_metrics.csv), [`example_predictions.csv`](../example_predictions.csv)

## Held-out evaluation

The selected C+validation-threshold model was evaluated on **11,441 URLs**, with **6,954 benign** and **4,487 phishing** labels. Its confusion matrix is:

| Actual class | Predicted benign/lower-risk | Predicted phishing/high-risk |
|---|---:|---:|
| Benign | **6,637 (TN)** | **317 (FP)** |
| Phishing | **989 (FN)** | **3,498 (TP)** |

From these counts:

- Accuracy: **88.58%**.
- Precision for phishing: **91.69%**.
- Recall for phishing: **77.96%**.
- F1-score for phishing: **84.27%**.
- False-positive rate: **4.56%** among test benign URLs.
- False-negative rate: **22.04%** among test phishing URLs.

**Business risk:** 317 test benign URLs were flagged. Automatic blocking based on those errors could disrupt legitimate emails, business logins, and customer communications. The demo therefore only advises; it does **not** block or visit URLs.

**Security risk:** 989 test phishing URLs were not flagged. “SAFE” must **never** be interpreted as proof a link is legitimate. Human review and independent controls are still required.

## Baseline vs tuned-threshold model

| Metric | Baseline (C=1, t=0.5) | Selected (C=3, validation threshold) |
|---|---:|---:|
| Test accuracy | 88.59% | 88.58% |
| Test precision | 93.26% | 91.69% |
| Test recall | 76.44% | 77.96% |
| Test F1 | 84.02% | 84.27% |
| Test FPR | 3.57% | 4.56% |

The tuned-threshold model improves **recall** by about 1.51 percentage points and F1 by about 0.25 points, while decreasing precision and increasing false positives. Do not claim that every metric improved after tuning.

## URL-type representation gap

| Subgroup | Rows | Benign | Phishing | Interpretation |
|---|---:|---:|---:|---|
| Root-only | 10,278 | 6,954 | 3,324 | Both classes represented |
| Path/query/fragment | 1,163 | **0** | 1,163 | No benign deep-link examples in this test subgroup |

A path/query subgroup FPR cannot be computed with zero benign instances. Its high measured phishing recall is **not** evidence that legitimate URLs with paths or query strings will be classified correctly.

## Qualitative probe and limitation

The saved independent probe examples include:

- `google.com`: **flagged as phishing at 63.26% model score**, a known false positive. The output CSV labels it as belonging to the training group, so this is **not** held-out test evidence.
- `https://github.com`: **lower risk, 39.07% model score**, an illustrative inference output, not proof of safety.
- `http://192.0.2.10/verify-account`: **high-risk, 100% model score**. `192.0.2.10` is a reserved documentation address, not a confirmed active phishing destination.

These scores are **uncalibrated** model scores, not verified real-world risk probabilities. Example predictions must not be cherry-picked or used to override held-out evaluation.

## Reproducible offline checks

```bash
python scripts/rodel_model_comparison.py
python scripts/rodel_subgroup_coverage.py
python -m unittest discover -s tests -p 'test_rodel_*.py' -v
```

## Rodel's verification record (fill after testing)

- Commands and date: _to be completed by Rodel_
- One incorrect classification and its impact: _to be completed by Rodel_
- One test-subgroup limitation: _to be completed by Rodel_
- Mitigation recommendation: _to be completed by Rodel_

**Disclosure:** AI-assisted draft. No assertion of personal authorship or execution is implied until the member reviews and records actual work.
