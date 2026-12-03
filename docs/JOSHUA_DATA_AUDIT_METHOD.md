# PhishGuard AI: Dataset Audit Method and Label Sanity Checks

**Scope:** UCI PhiUSIIL phishing-URL training data. This is a repeatable audit method, not a claim that a new independent source audit has been completed.

## Why this audit matters

URL phishing data may contain repeated URLs, a single URL with conflicting labels, input strings unsupported by the inference parser, and strong formatting differences between benign and phishing rows. Such defects can exaggerate performance, contaminate training partitions, or cause the same URL to receive contradictory supervision.

## Labels and privacy

For the source PhiUSIIL dataset, `label=1` represents **legitimate** and `label=0` represents **phishing**. The PhishGuard model pipeline recodes its *positive class* to `1 = phishing`. Always state which mapping a table uses. Do not upload raw email headers, private URLs, passwords, tokens, or raw sensitive test data into a public repository. The dataset does not contain the email-header training labels required to claim a learned header classifier.

## Auditing steps

From the repository root:

```bash
python scripts/audit_dataset.py --demo
# Optional, after obtaining the source CSV legally and checking its license:
python scripts/audit_dataset.py --csv PhiUSIIL_Phishing_URL_Dataset.csv
```

The `--demo` mode uses **six synthetic rows**, including one intentionally conflicting URL, duplicate normalized URLs, a missing URL, and an unsupported URL scheme. Verify that this small fixture produces two distinct normalized URLs with one conflicting label. Its counts are illustrative, not the source dataset's actual data quality counts.

For the actual CSV, record: source file date/identifier; rows read; valid label+URL count; invalid protocol/hostname count; duplicates after normalization; unique normalized URLs with conflicting labels; and usable distinct URLs after conflict exclusion. Note that normalized duplicates may be semantically different in production, so explain the normalization assumptions.

## Interpretation and controls

A legitimate site can contain phishing-associated terms in its path, and malicious sites can use HTTPS. Character n-gram lexical features are therefore **patterns, not proof**. The evaluation uses group-separated domains; confirm that registration-domain overlaps are zero and that a stratified/representative out-of-domain test was not assumed without evidence. In the current experiment, the benign-path/query subgroup is underrepresented and well-known `google.com` can be falsely flagged. Avoid hiding this failure with a whitelist selected from the test set.

## Member validation log (fill in after personally running)

- Command executed and environment:
- Input source and label mapping checked:
- Aggregate statistics observed:
- One data-quality risk and proposed remedy:
- One test/input the member personally added:

**Ethics disclosure:** This guide and starter tests were AI-assisted. Record each member's actual review, testing, and modifications in the final signed contribution statement.
