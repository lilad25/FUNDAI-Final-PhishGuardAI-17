# PhishGuard AI: Unit-Test Evidence and Risk Analysis

This note documents what automated testing establishes and what it **does not** establish. It supports a transparent, reproducible defense.

## Offline test layers

1. **Parser regression:** Checks normalization, valid URL forms, hostnames, ports, punycode and invalid schemes. Any failure can cause incorrect feature values and unpredictable inference.
2. **Feature-schema regression:** Confirms the 17 numeric features and ordering expected by the trained model.
3. **Dataset-audit regression:** Checks how invalid, duplicate and conflicting URLs are counted without printing raw URL values.
4. **Evaluation-audit regression:** Recalculates precision, recall, F1, false-positive and false-negative rates from confusion counts, catching inconsistent reported metrics.
5. **Email heuristic regression:** Confirms reported SPF/DKIM/DMARC failures, sender mismatch and missing authentication evidence are described without claiming cryptographic verification.
6. **Prediction-interface regression:** Uses a stub model to verify threshold behavior, invalid-input handling and advisory wording without loading an untrusted pickle or accessing the network.

## How to run

```bash
python -m pip install 'numpy>=1.26,<3' 'pandas>=2.2,<3'
python -m unittest discover -s tests -p 'test_*.py' -v
python scripts/verify_project.py
python scripts/audit_model_results.py --csv test_comparison.csv
```

**AI-assisted local preparation check:** After adding the four accompanying test files to the existing suite, the local unit-test run completed **66 tests** with no failures. This is a code-unit result; it is not a real-world phishing-detection success rate. The GitHub CI result and member's own reproduction should be checked separately.

## Limitations that should be spoken during defense

- A test labeled `SAFE` is not proof that the URL is secure; the model provides an advisory text-based classification, not live reputation verification.
- The model's score is **not calibrated** as an actual probability of harm.
- Labeling a legitimate URL as phishing can block legitimate business communications if automated blocking is added. This project does not auto-block.
- Missing phishing URLs can expose users to attacks; false negatives matter as much as accuracy.
- A user can forge a pasted `Authentication-Results` header. The email-header analyzer does **not** independently verify SPF, DKIM or DMARC.
- Public Gradio links transmit entered text to third-party infrastructure. Use **only public or synthetic examples**.
- Dataset bias, noisy annotations and missing benign URL paths/queries mean test metrics should not be presented as deployed-system safety guarantees.

## Before committing or presenting

- [ ] Ran the suite in the repository root and checked the actual number of passing tests
- [ ] Reviewed a failing edge case or an interesting successful case
- [ ] Verified that no private data or live malicious addresses appear in fixtures
- [ ] Explained one false-positive and one false-negative consequence
- [ ] Stated what changes, if any, the member personally made to this AI-prepared content

## Sample defense answer

**Question:** Does passing the tests show 100% phishing detection accuracy?

**Answer:** No. Unit tests check code behavior on defined examples. Held-out model evaluation measures classification performance on a particular dataset; both can still fail on real-world unseen URLs. Our system is advisory and has documented false positives and false negatives.
