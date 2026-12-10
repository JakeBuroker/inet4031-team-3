# Gitleaks Finding Review

## December 8, 2026

- Total findings: 6
- False positives: 6
- Unresolved findings: 0

All six findings triggered the generic-api-key rule on
GPG_KEY metadata at lines 65 and 176 in the before,
after, and intermediate Trivy image reports.

The value matches the publicly documented Python 3.11
release signing-key fingerprint. It is not a secret
or authentication credential.

Disposition: False positive.

Reference:
https://github.com/docker-library/python/blob/master/3.11/slim-bookworm/Dockerfile

## December 9, 2026 — practice rebuild

- Total findings: 8
- False positives: 8
- Unresolved findings: 0

Report: `2026-12-09-222426-k36h6sco/gitleaks-report.json`.

The two additional findings are the same public Python 3.11 signing-key fingerprint at lines 65 and 176 of `2026-12-08-182725-a5tgbbrj/trivy-image.json`. All eight matches are false positives. This disposition applies to the saved December 9 scan, not later commits; review new findings on future scans.
