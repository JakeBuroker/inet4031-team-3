# Secrets Handling Policy

**Organization:** Harborlight Logistics  
**Application:** StatusTracker

## Purpose

This policy is intended to prevent sensitive credentials from being exposed through source code, configuration files, or security reports. Exposed credentials could allow unauthorized users to access the application or its infrastructure.

## Scope

This policy applies to the Platform Team, GitHub repository, application configurations, Kubernetes workloads, deployment files, and security documentation.

## Policy Statements

- Passwords, API keys, tokens, and other credentials must not be hardcoded into source code or committed to GitHub.
- Application ServiceAccounts must not have unnecessary access to Kubernetes Secrets or authentication tokens.
- The full Git repository history must be scanned using Gitleaks to identify exposed credentials.
- Any exposed credentials must be reported, removed from affected configurations, and rotated or revoked. Real credential exposures discovered during the capstone must also be reported to the TA or professor.
- All Gitleaks findings must be resolved or documented as false positives with an explanation.
- Real credential values must be redacted from scan reports, documentation, and other audit evidence.

## Roles and Responsibilities

- Elena Brandt (Compliance Officer) reviews secrets scanning reports and documented findings.
- Sam Whitfield (Platform Team Lead) manages credential security and coordinates credential rotation. The Platform Team is responsible for handling credentials securely.
- Marcus Reyes (CTO) oversees significant risks involving credential exposure.

## Compliance Verification

The following controls in `controls.csv` are used to check compliance:

- C-02: Exposed secrets in Git history
- C-05: ServiceAccount access to Secrets
- C-12: ServiceAccount token mounting

Compliance is checked through full-history Gitleaks scans, RBAC permission checks, and ServiceAccount configuration reviews.

## Exceptions

Any exception must be reviewed by Sam Whitfield and Elena Brandt and documented in `risk-register.md` with a reason, owner, risk score, and treatment plan. Exceptions do not allow real credentials to be published.
