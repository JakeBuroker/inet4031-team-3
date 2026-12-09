# Gitleaks Finding Review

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
