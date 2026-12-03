# Task 8 — Dataset Quality, Privacy and Limitations Review

**Status:** Prepared review checklist; Joshua should review the actual notebook, run the audits, and replace the questions and placeholders with his own findings before committing.

## 1. Dataset and correct label mapping

The final notebook uses the *PhiUSIIL Phishing URL (Website) Dataset* from UCI (dataset 967). The **source** label is `1 = legitimate` and `0 = phishing`. The project's training pipeline inverts this so `1 = phishing` (positive class). Confusing these conventions reverses the interpretation of precision and recall.

- Source: https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
- Reported source rows: **235,795**, of which 134,850 source legitimate and 100,945 source phishing.
- Final project sample: **60,000** cleaned, normalized URLs.
- The code uses normalization, conflict removal and domain-group disjoint splitting before evaluation.

## 2. Data quality checks — Joshua to run and record

Use `python scripts/audit_dataset.py --demo` first; then audit the UCI CSV if available. Do **not** paste private user URLs into the repository or screenshots. Record the aggregate counts below after verifying the actual dataset:

| Check | Joshua's verified result |
|---|---|
| Source file and its citation | TODO — verify |
| Raw rows read | TODO — verify |
| Missing or invalid URL/label rows | TODO — verify |
| Unsupported or malformed HTTP(S) URLs | TODO — verify |
| Duplicate normalized URL rows | TODO — verify |
| Distinct normalized URLs with conflicting labels | TODO — verify |
| Dataset license/attribution | TODO — verify |

## 3. Observed risks in the submitted run

- The trained model's held-out test evaluation showed **88.58% accuracy**, **91.69% precision**, **77.96% recall** and **84.27% F1**; these are dataset-specific, not deployment guarantees.
- A sample well-known domain `google.com` was incorrectly flagged as phishing. This is a false positive; no hard-coded whitelist should be introduced to conceal it.
- The test **path/query/fragment** subgroup had phishing entries but **no benign entries**, so the model's behavior for benign deep links is insufficiently evaluated.
- Model scores are not calibrated probabilities. A low score is not proof of safety.
- Pasted email headers are parsed through heuristics and not independently authenticated. Untrusted `Authentication-Results` lines can be forged.

## 4. Privacy and ethics checks

- Use public or synthetic URLs only. Do not include real email headers, personal addresses, private links, tokens or credentials in committed test fixtures.
- Keep all demonstrations synthetic; never visit suspicious URLs to test.
- Do not automatically block legitimate business communications on the basis of this experimental model.
- Share limitations, false positives and false negatives prominently in the report.
- Respect source license and do not redistribute the full dataset without reviewing its license terms.

## 5. Joshua's review notes (complete before submission)

1. One preprocessing rule I validated and why it matters: **TODO**
2. One failing or difficult input I investigated and what I observed: **TODO**
3. Data quality audit command and result I checked: **TODO**
4. One dataset bias relevant to false positives: **TODO**
5. One change I actually made and personally tested: **TODO**

**Academic transparency:** Do not claim authorship or personal implementation of AI-prepared files without reviewing, testing and making the work your own. Individual defense questions may cover any project module.
