# QA report — final sprint, Week 12 evidence review

Reviewed 2026-12-08. Status: draft; saved-evidence review completed, independent live QA pending. Author: assisted documentation handoff. Independent tester/date/sign-off: not recorded. Cases were created in this handoff after implementation; no claim of pre-implementation QA is made.

## Success criteria

| Criterion | Evidence and observed result | Disposition |
|---|---|---|
| 1: 15 controls with evidence | controls.csv has C-01–C-15, six areas, 13 Pass/2 Fail; all evidence paths resolve | Structure verified locally; statuses reflect saved captures |
| 2: image/manifests scans and reduction ≥1 | Baseline 130 vs after 67 HIGH/CRITICAL; CRITICAL 1→0; config scan has six HIGH | Image reduction verified; config findings remain open |
| 3: full-history secrets scan, zero unresolved | gitleaks-report.json = [] | No findings in artifact; full-history/redact command and execution summary absent, live rerun pending |
| 4: 8 RBAC + 2 blocked NetworkPolicy tests with predictions | Cases below; all saved results match recorded expectations | Saved evidence verified; timing of predictions and independent rerun unverified |
| 5: risk/governance | Eight scored risks with cast owners; triage documented | Register started; policies/script timing deferred to Week 13 |

## Control cases and saved results

Paths below are relative to capstone/cybersecurity-governance. These observations do not claim fresh execution.

| Case | Test/prediction | Saved actual | Evidence | Review |
|---|---|---|---|---|
| C-01 | Trivy image scan; expected: Zero fixable CRITICAL findings | 0 CRITICAL; 67 HIGH | evidence/trivy-image-after.json | Pass (saved matrix) |
| C-02 | Gitleaks full-history scan; expected: Zero unresolved secrets | []; invocation coverage unverified | evidence/gitleaks-report.json | Pass (saved matrix) |
| C-03 | Inspect Flask Deployment securityContext; expected: Non-root user configured | runAsUser=1000; runAsNonRoot=true | evidence/flask-security-controls.txt | Pass (saved matrix) |
| C-04 | Inspect Flask container securityContext; expected: Read-only root filesystem enabled | readOnlyRootFilesystem=true | evidence/flask-security-controls.txt | Pass (saved matrix) |
| C-05 | Test permissions using kubectl auth can-i; expected: Permission denied | no | evidence/rbac-controls.txt | Pass (saved matrix) |
| C-06 | Inspect Kubernetes NetworkPolicies; expected: Default-deny policy applies | default-deny-ingress selects all pods | evidence/networkpolicy-inspection.txt | Pass (saved matrix) |
| C-07 | Inspect NetworkPolicies and test blocked connections; expected: Unauthorized connections blocked | Nginx→db exit 1 | evidence/networkpolicy-tests.txt | Pass (saved matrix) |
| C-08 | Inspect GitHub rules and workflow results; expected: Pull requests and passing checks required | saved settings require PR/build-and-push; current PR workflow has a failure | evidence/github-branch-protection-before.txt | Pass (saved matrix) |
| C-09 | Inspect container securityContext; expected: allowPrivilegeEscalation false | allowPrivilegeEscalation=false | evidence/flask-security-controls.txt | Pass (saved matrix) |
| C-10 | Inspect container securityContext; expected: All Linux capabilities dropped | drop=[ALL] | evidence/flask-security-controls.txt | Pass (saved matrix) |
| C-11 | Inspect Flask Deployment resources; expected: CPU and memory limits configured | limits cpu=500m; memory=256Mi | evidence/flask-security-controls.txt | Pass (saved matrix) |
| C-12 | Inspect Pod and ServiceAccount configuration; expected: Automatic token mounting disabled | automatic token mount disabled in saved capture | evidence/c12-token-mount.txt | Pass (saved matrix) |
| C-13 | Run kubectl auth can-i create deployments; expected: Permission denied | no | evidence/rbac-controls.txt | Pass (saved matrix) |
| C-14 | Inspect GitHub Actions workflows and runs; expected: Trivy runs on pull requests | security-scan skipped for PRs | evidence/ci-before.yml | Fail (saved matrix) |
| C-15 | Review Trivy configuration scan; expected: Zero unresolved HIGH or CRITICAL findings | 6 HIGH; 0 CRITICAL | evidence/trivy-config-high-findings.txt | Fail (saved matrix) |

## RBAC: predictions and actuals

Captured Dec 3 on k3d-team3. All tests use `kubectl auth can-i <verb> <resource> --as=<identity>`. Expected is present in the original capture before the displayed actual, but independent proof it was written before execution is unavailable.

| Case | Identity in default namespace | Verb/resource | Expected | Actual | Source |
|---|---|---|---|---|---|
| RB-01 | flask-app | get secrets | no | no | rbac-controls.txt |
| RB-02 | flask-app | create deployments | no | no | rbac-controls.txt |
| RB-03 | flask-app | list secrets | no | no | rbac-additional-tests.txt |
| RB-04 | flask-app | delete deployments | no | no | rbac-additional-tests.txt |
| RB-05 | flask-app | create pods/exec | no | no | rbac-additional-tests.txt |
| RB-06 | default | get secrets | no | no | rbac-additional-tests.txt |
| RB-07 | default | create deployments | no | no | rbac-additional-tests.txt |
| RB-08 | default | delete pods | no | no | rbac-additional-tests.txt |

Full identity prefix is `system:serviceaccount:default:`. Original command lines are retained in evidence; rerun these exact eight with explicit `--context k3d-team3` and timestamped output. A denial is the expected result, not a failed security test.

## NetworkPolicy: predictions and actuals

Captured Dec 3; networkpolicy-inspection.txt supplies policy selectors, pod labels and service addresses. networkpolicy-tests.txt supplies commands/results.

| Case | Command after kubectl --context k3d-team3 | Prediction | Saved actual | Assessment |
|---|---|---|---|---|
| NP-01 | exec deployment/nginx -- nc -zvw3 db 5432 | blocked | exit 1 | matches recorded prediction |
| NP-02 | exec deployment/db -- nc -zvw3 flask 5000 | blocked | exit 1 | matches recorded prediction |
| NP-03 | exec deployment/nginx -- nc -zvw3 flask 5000 | allowed | port open; exit 0 | matches recorded prediction |

Blocked captures lack a specific timeout/refusal message. Policy inspection and the successful positive case support the intended result, but exit 1 alone cannot exclude DNS/tool/service failure. Independent rerun should capture stderr and check destination readiness plus an allowed Flask→db connection, without new infrastructure or YAML changes. No stronger claim of causal isolation is made here.

## C-01 deployment regression cases

- File readability: Dockerfile now uses COPY --chmod=644; live readability test output is not saved. Rerun the reference command in NOTES-week12.md. Pending.
- Package update: saved libbrotli1=1.1.0-2+deb13u1. Reviewed.
- Rollout: two saved pods use v2 image and are ready. Reviewed; rollout-status transcript/digest association pending.
- Flask health and Nginx→Flask health: saved {"status":"ok"} for both. Reviewed; fresh command/timestamp capture pending.
- CI: original PR #70 build passes; load-test-gate fails on host-network build entitlement before k6; security-scan skipped. No overall CI pass or independent app load-test result claimed.

## Rerun and sign-off

Rerun this document's cases on the Team 3 server and save new timestamped captures without overwriting the baseline/final reports. Recount all scan findings, inspect current security/token settings, rerun redacted full-history gitleaks and record its command/exit summary. Record actual tester, date, new evidence paths, deviations and disposition. Current SSH access reset before authentication, so this review could not perform those runs. No independent QA sign-off, TA check-in or clean rebuild is recorded. Week 13 final QA remains open.
