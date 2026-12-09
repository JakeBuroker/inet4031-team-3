# Risk register — Week 12 draft

Started 2026-12-08 from committed Team 3 evidence. Likelihood and impact use 1 (lowest) to 5 (highest); score = likelihood × impact. Scores are draft pre-treatment judgments, not scanner severity conversions; residual status is listed separately. Review all open risks at the mid-sprint check-in and before the next release.

Owners are assigned from the track README: Sam Whitfield (Platform Team lead) owns technical mitigation; Elena Brandt (Compliance Officer) owns risk disposition and evidence review. These are proposed governance assignments, not proof that either has approved an exception. No open risk is formally accepted.

| ID | Risk | L | I | Score | Harborlight owner | Treatment | Status | Evidence (under evidence/) |
|---|---|---:|---:|---:|---|---|---|---|
| R-01 | Original libbrotli1 CRITICAL image vulnerability could compromise the app | 3 | 5 | 15 | Sam Whitfield | Mitigated by C-01 package update; 1 → 0 CRITICAL. Retain before/after evidence. | Mitigated; residual HIGH tracked separately | trivy-image-before.json; trivy-image-after.json; c01-package-after.txt |
| R-02 | Fixable OS package HIGH vulnerabilities remain in deployed v2 image | 3 | 4 | 12 | Sam Whitfield | Mitigate: evaluate the 14 OS finding instances with fixed versions, test compatible package refresh in a later authorized change. | Open; not accepted | trivy-image-after.json |
| R-03 | Python packaging dependencies jaraco.context and wheel have HIGH findings | 2 | 4 | 8 | Sam Whitfield | Mitigate: assess runtime/build exposure and compatible updates (6.1.0 and 0.46.2 per scan); verify with rescan and app tests. | Open; not accepted | trivy-image-after.json |
| R-04 | 51 HIGH image finding instances have no fixed version reported | 3 | 4 | 12 | Elena Brandt | Monitor vendor fixes and rescan before next release; preserve non-root/read-only/least privilege controls. Proposed temporary tolerance requires cast-owner approval. | Open; approval not recorded | trivy-image-after.json; flask-security-controls.txt |
| R-05 | Scanned Flask manifests omit read-only root and explicit security context; rebuild may lose live hardening | 3 | 4 | 12 | Sam Whitfield | Mitigate later: reconcile scanned source with captured live configuration and verify reproducibility. Three HIGH instances remain; no YAML changes in Week 12. | Open; C-15 Fail | trivy-config-high-findings.txt; flask-security-controls.txt |
| R-06 | Scanned Nginx manifests omit read-only root and explicit security context | 3 | 4 | 12 | Sam Whitfield | Mitigate later: assess required writable paths and non-root compatibility before a tested configuration change. Three HIGH instances remain. | Open; C-15 Fail | trivy-config-high-findings.txt |
| R-07 | New vulnerable images may enter through PRs without automated Trivy scanning | 3 | 4 | 12 | Sam Whitfield | Manual image/config scan and evidence review before release; optional PR scanner deferred. C-14 stays Fail. | Open; compensating manual review | ci-before.yml; trivy-image-after.json |
| R-08 | Unreproduced deployment and stale evidence may hide RBAC/network regressions | 2 | 4 | 8 | Sam Whitfield | Re-run existing predictions on Team 3 server after changes; preserve dated evidence. Independent QA and clean rebuild remain unverified. | Open; independent QA and clean rebuild pending | qa-week12-20261208-172202/rbac-checks.txt; networkpolicy-tests.txt; 2026-12-08-182725-a5tgbbrj/collection-status.tsv |

## Remaining image finding dispositions (Dec 8 scan)

The saved `evidence/trivy-image-after.json` is the source of truth. Count finding instances, not unique CVEs. For each HIGH result, use its result Class and FixedVersion to select the applicable risk and treatment below; all 67 instances are covered, and no CRITICAL finding remains. These are proposed treatments, not sign-off.

| Risk | Selection from saved report | Count | Treatment |
|---|---|---:|---|
| R-02 | HIGH, Class os-pkgs, nonempty FixedVersion (apt, libapt-pkg7.0, libpcre2-8-0, libssl3t64, libzstd1, openssl, openssl-provider-legacy, zlib1g) | 14 | Fix: prioritize compatible updates and test before release; fixes not yet applied. |
| R-03 | HIGH, Class lang-pkgs, nonempty FixedVersion (jaraco.context CVE-2026-23949; wheel CVE-2026-24049) | 2 | Fix: assess dependency compatibility and rescan. |
| R-04 | HIGH, empty or missing FixedVersion (any Class) | 51 | Proposed temporary acceptance: vendor fix not reported; monitor and rescan, with existing workload controls as mitigation. Elena's approval is not recorded. |

Six HIGH manifest findings are tracked under R-05 and R-06 (three per deployment, KSV-0014 and KSV-0118). No additional triage document is required. See the original reports for each package, CVE, installed version and fixed version.
