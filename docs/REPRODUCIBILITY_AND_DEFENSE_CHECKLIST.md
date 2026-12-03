# Reproducibility, testing and defense checklist

This runbook is for **FUNDAI Topic 17 / Group 17**. It helps a reviewer reproduce the code and identify limitations without visiting suspicious links.

## 1. Local offline verification (safe to repeat)

From the repository root, use Python 3.11 with NumPy and pandas installed:

```bash
python -m pip install "numpy>=1.26,<3" "pandas>=2.2,<3"
python -m unittest discover -s tests -p "test_*.py" -v
python scripts/verify_project.py
python scripts/audit_dataset.py --demo
python scripts/audit_model_results.py --csv test_comparison.csv
```

These steps test URL parsing, feature extraction, email-header heuristics and exported-table consistency. They **do not** reload the trained model, connect to URLs, or demonstrate phishing detection accuracy by themselves. GitHub Actions runs the same checks after repository updates.

## 2. Reproduce training and deployment in Colab

1. Open `PhishGuard_AI_Revised_Colab (1).ipynb` from the repository in Google Colab.
2. Choose **Runtime → Restart session and run all** with internet enabled (dependencies and UCI dataset require downloading).
3. Confirm successful download, data cleaning, and domain-group train/validation/test splitting.
4. Check baseline and tuned evaluation tables and the held-out confusion matrix.
5. Confirm the Gradio URL and email-header tabs open. Use **synthetic/public** inputs only.
6. Download any newly generated export ZIP and check that its CSV metrics agree with the notebook.

Be cautious comparing results across separate runs or different data splits. No reported score is a live-safety guarantee.

## 3. Test-case matrix

| Test | Input | What to verify |
|---|---|---|
| Bare hostname | `example.com` | Normalization adds `/` and returns a model assessment |
| Explicit HTTPS | `https://www.example.com` | Normalized result matches bare hostname |
| Domain with path | `example.com/docs?q=1` | Path and query are preserved |
| IP example | `http://192.0.2.10/verify-account` | IP and HTTP warnings displayed; no URL is visited |
| Invalid scheme | `ftp://example.com` | Input is rejected without model inference |
| Sample header | Built-in synthetic `SAFE_HEADER` | Pass results only *reported*, not authenticated |
| Risky header | Built-in synthetic `RISK_HEADER` | Sender mismatch and SPF/DKIM/DMARC failure indicators |
| Missing authentication | `From: user@example.com` | Header output is inconclusive |

**Important:** `192.0.2.10` is a documentation-only IP address. Its presence is a *synthetic indicator test*, not evidence of a live phishing host. Example domain outputs are model predictions, not guaranteed expected classifications.

## 4. Evaluation interpretation

- **Precision:** Of URLs predicted as phishing, how many were labeled phishing in the test set?
- **Recall:** Of actually labeled phishing URLs, how many did the model detect?
- **F1-score:** Harmonic mean of precision and recall.
- **False positive:** Legitimate URL wrongly flagged as phishing (risk of blocking business communications).
- **False negative:** Phishing URL wrongly labeled lower risk (security risk).
- **Domain-separated test set:** Helps reduce URL/hostname leakage across partitions. It is not a substitute for real-world external validation.
- **Email header analysis:** Rule-based heuristic; not a trained email classification model and not genuine SPF/DKIM/DMARC validation.

The existing evaluation shows that `google.com` may be falsely flagged. Do not hard-code exceptions to hide that failure.

## 5. Before submission

- [ ] Repository is readable by the instructor and includes notebook, app, config, model, results and README
- [ ] Colab was successfully restarted and run top-to-bottom (record date)
- [ ] Gradio tests were performed using **non-sensitive** example inputs
- [ ] Results quoted in slides/documentation match the checked-in evaluation CSV
- [ ] Public-demo privacy disclaimer and known false-positive/false-negative limitations are visible
- [ ] Dataset attribution and actual license were reviewed
- [ ] Each group member personally checked and can explain their assigned work
- [ ] Group member task distribution, AI assistance and any signatures are recorded truthfully
- [ ] GitHub commits reflect actual meaningful contribution, not placeholder churn

## 6. Suggested group defense prompts

Explain why character n-grams capture URL structure, why the numerical features provide additional signals, why the model used Logistic Regression instead of an ANN, why domain-disjoint splitting matters, and what happens to legitimate email if a false positive is automatically blocked.

**Safety:** This is an educational advisory classifier. No URL visiting, no email-content storage by design, no automated message blocking, and no live reputation lookup.
