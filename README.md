# 🛡️ PhishGuard AI
**Phishing URL & Email Header Analyzer** | Fundamentals of Artificial Intelligence (FUNDAI) | **Topic 17 · Group 17 · BSIT-4F**

**Instructor:** Wilson Gayo  
**Members:** Joshua Gianne De Paz, Rodel B. Cuyos, Adrian N. Badon

## Project overview
PhishGuard AI is an educational prototype that assesses pasted URLs using **character-level TF-IDF** (2–4 character n-grams), 17 numerical URL features, and **Logistic Regression**. It also checks pasted email headers using clearly identified **rule-based heuristics**, such as SPF/DKIM/DMARC reported results and sender/reply-to mismatches. The **Gradio** interface presents predictions and suspicious indicators. The application does not visit URLs, verify live domain reputation, or automatically block messages.

> **Safety limitation:** A “SAFE” prediction means *lower model-estimated risk*, **not that a link is verified safe**. Scores are uncalibrated model outputs. False positives and false negatives occur.

## Dataset
- **Name:** PhiUSIIL Phishing URL (Website) Dataset (UCI Machine Learning Repository, dataset 967).
- **Authors:** Prasad, A., and Chandra, S. (2024).
- **Source:** https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
- **License indicated by source:** CC BY 4.0 (verify repository license details before redistributing original data).
- **Process:** Use URL and class-label columns, invert the source's class mapping so positive class = phishing, normalize, remove invalid/conflicting/duplicate rows, and sample 60,000 rows. Email-header results are **not** learned from this dataset.

## Model and evaluation
The notebook uses registrable-domain-grouped train/validation/test splits to reduce hostname leakage. The final decision threshold and regularization choice were selected **on validation data**, and then evaluated on a held-out test split.

| Metric | Final held-out test result |
|:--|--:|
| Accuracy | **88.58%** |
| Precision (phishing) | **91.69%** |
| Recall (phishing) | **77.96%** |
| F1-score (phishing) | **84.27%** |
| False positive rate | **4.56%** |
| False negative rate | **22.04%** |
| Test set | **11,441 URLs** |

**Training:** 35,744 URLs; **validation:** 12,815 URLs; **test:** 11,441 URLs. The model can make mistakes on well-known domains: in a qualitative check, `google.com` was incorrectly flagged. Results are dataset-dependent and should not be generalized to real-world security performance without more representative independent testing.

## Run in Google Colab
1. Open `PhishGuard_AI_Revised_Colab (1).ipynb` in https://colab.research.google.com/.
2. Select **Runtime → Restart and run all**. Google Colab needs internet connectivity to download dependencies and the UCI dataset.
3. Review the train/validation/test results and screenshots.
4. At the Gradio cell, open the generated **temporary** share link.
5. Download `PhishGuard_AI_Final_Export.zip` from Colab if desired. The temporary Gradio link expires and requires a running Colab session.

## Run the exported app locally
After extracting the model ZIP into one directory:

```bash
python -m pip install -r requirements.txt
python app.py
```

Files required in the same folder: `app.py`, `phishguard_core.py`, `phishguard_model.joblib`, `model_config.json`. Only load model files from trusted sources: Python joblib/pickle deserialization can execute code.

## Main files
- `PhishGuard_AI_Revised_Colab (1).ipynb` — complete Google Colab training, evaluation and Gradio workflow.
- `app.py` / `phishguard_core.py` — reusable local Gradio application and shared feature extraction.
- `phishguard_model.joblib` / `model_config.json` — trained model and decision threshold.
- `test_comparison_percent.csv`, `validation_tuning.csv`, `split_summary.csv` — evidence for experiments.
- `confusion_matrix.png`, `model_comparison.png` — evaluation charts.
- `documentation/` — final technical report and screenshots (to be added).

## Ethics and limitations
- **Privacy:** Use only public or synthetic URLs and headers. Do not paste confidential email headers, message content, personal data, credentials, or private links into a publicly shared demo. The prototype does not intentionally retain submissions, but public Gradio traffic is transmitted to hosting infrastructure.
- **False positives:** Legitimate websites and business communications can be wrongly flagged. No automatic message or domain blocking.
- **False negatives:** Malicious URLs can be marked as lower risk. Never rely on this tool as the only security control.
- **Dataset bias:** Domain and formatting patterns can distort classification; benign URL paths/queries are inadequately represented in the evaluated sample. The email-header analyzer uses heuristic patterns, not authenticated verification of the origin or machine-learned header classification.
- **Scope:** Educational prototype, not a production phishing detection service.

## Academic integrity
Each student must make **real, meaningful contributions under their own GitHub identity** and understand the full project for individual defense. AI assistance should be disclosed in the final technical documentation, and members should accurately report what they personally reviewed, implemented and tested.

## References
Prasad, A., & Chandra, S. (2024). *PhiUSIIL Phishing URL (Website)* [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
