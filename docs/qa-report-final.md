# QA Report: Final Sprint — Cybersecurity and Governance

QA is responsible for running the validation checks and signing off before deliverables are submitted. This report records our saved results and the checks for our clean rebuild.

**QA Team Member:** Tomas Fuerst  
**Date Reviewed:** December 9, 2026

Evidence paths in this report are relative to `capstone/cybersecurity-governance/`.

---

## Validation Checks

### Check 1: Control Matrix Has at Least 15 Controls With Evidence

**Test:** Review `controls.csv` and open the evidence referenced by each control.

**Expected:** At least 15 controls across the required areas, each with an ID, description, status, and evidence path.

**Actual Result:** We recorded 15 controls across six areas. Each row points to a saved evidence file. The matrix shows 13 Pass and 2 Fail.

**Status:** Pass for the matrix and its evidence links.

**Notes:** C-14 failed because Trivy skips pull requests. C-15 failed because the manifest scan still reported six HIGH findings. We recorded the remaining risks in `risk-register.md`.

---

### Check 2: Image Findings Decreased and Manifest Results Were Saved

**Test:** Compare the saved Trivy image scans and review the manifest scan.

**Expected:** At least one fewer HIGH or CRITICAL image finding, or a documented reason why none could be fixed. Save the manifest results and record any remaining CRITICAL image findings in the risk register.

**Actual Result:** The image scan dropped from 129 HIGH and 1 CRITICAL to 67 HIGH and 0 CRITICAL. That's 130 to 67 combined findings. The manifest scan reported six HIGH and zero CRITICAL findings.

**Status:** Pass for the image reduction and saved scan reports. C-15 remains Fail.

**Notes:** See `evidence/trivy-image-before.json`, `evidence/trivy-image-after.json`, and `evidence/trivy-config-high-findings.txt`.

---

### Check 3: Full-History Secrets Scan Has Zero Unresolved Findings

**Test:** Review the redacted Gitleaks history scan and the disposition of each finding.

**Expected:** Zero unresolved findings across the Git history scanned.

**Actual Result:** Our December 8 run reported six findings. We documented all six as false positives involving public signing-key fingerprints. Zero findings remained unresolved in that run. The December 9 practice rebuild reported eight findings, all involving the same public signing-key fingerprint; zero remained unresolved in that run.

**Status:** Pass for the saved December 8 and 9 runs. Rerun on the final merged commit pending.

**Notes:** See `evidence/2026-12-08-182725-a5tgbbrj/gitleaks-report.json`, `evidence/2026-12-09-222426-k36h6sco/gitleaks-report.json`, and `evidence/gitleaks-triage.md`.

---

### Check 4: Permission and Network Results Match Predictions

**Test:** Compare the expected and actual results for eight permission checks and at least two blocked network connections.

**Expected:** The permission checks cover `flask-app` and a second identity. Each result matches its written prediction. At least two connections that should be blocked are blocked.

**Actual Result:** The December 8 rerun recorded the expected `no` for all eight permission checks across `flask-app` and `default`. The collector recorded the expected blocked results for Nginx → PostgreSQL and PostgreSQL → Flask. It also recorded successful allowed connections for Nginx → Flask and Flask → PostgreSQL.

**Status:** Saved results match the recorded predictions. The December 9 practice rebuild repeated all eight permission checks and four network tests with the expected exit codes; see `evidence/2026-12-09-222426-k36h6sco/collection-status.tsv`. Shared VM verification is pending.

**Notes:** See `evidence/qa-week12-20261208-172202/rbac-checks.txt` and `evidence/2026-12-08-182725-a5tgbbrj/collection-status.tsv`. A blocked check's exit code can also come from a failed lookup or unavailable service. Save the error output and verify that the destination is healthy on the rerun.

---

### Check 5: Risk Register, Policies, and Evidence Collector Are Complete

**Test:** Review the risk register and policies. Check that the collector creates a new timestamped evidence folder within the time limit.

**Expected:** At least eight scored risks with owners and treatments, three short policies, and a completed evidence collection run in under five minutes.

**Actual Result:** We committed eight scored risks and three policies covering access control, vulnerability management, and secrets handling. Our December 8 collector run finished in **12.52 seconds** and reported `Collection incomplete: False`.

**Status:** Pass for the committed documents and saved collector run.

**Notes:** See `risk-register.md`, `policies/`, and `evidence/2026-12-08-182725-a5tgbbrj/run-summary.txt`. Checkov was unavailable in the expected environment during that run. Record its result separately if it is rerun.

---

### Check 6: StatusTracker and the Checks Work After a Clean Rebuild

**Test:** Start with the designated clean demo setup and follow the GitHub README and runbook. Run the Environment Checkpoint, save a test incident, and run the collector. Compare the fresh results with `controls.csv`.

**Expected:** The checkpoint passes, the app saves and retrieves the test incident, and the collector writes a new timestamped folder in under five minutes. The fresh evidence supports the matrix statuses.

**Actual Result:** Mohamed's December 9 practice rebuild on his own RHEL VM initially stopped at Step 10 because the old branch lacked `collect-evidence.py`. After switching to `main` and pulling, the collector ran in **8.65 seconds** with `Collection incomplete: False` (commit `81dec01`). The gap log records three Ready nodes, running application and monitoring pods, and both health endpoints working. The collector recorded 62 HIGH and 0 CRITICAL image findings, all eight predicted RBAC denials, two unsuccessful blocked connections and two successful allowed connections. The test-incident write/read result is not recorded.

**Status:** Practice rebuild and evidence collection completed. Test-incident verification and the designated Shared VM rebuild remain pending.

**Notes:** See `REBUILD-GAPS.md` and `evidence/2026-12-09-222426-k36h6sco/run-summary.txt`, `collection-status.tsv`, and `image-counts.json`. Record the test-incident result and designated Shared VM verification when completed.

---

## Summary

**Overall Status:** Saved results and successful practice rebuild documented. Final Shared VM verification and QA confirmation of the updated results are pending.

**Blockers:** The missing-script issue was resolved. The designated Shared VM rebuild and test-incident verification are still needed.

**Corrective Actions Taken:** We updated the Flask image and rescanned it. The saved reports show critical findings dropped from one to zero. We also fixed the CI smoke-test setup in PR #73. The subsequent `main` run passed build, load testing, and the security scan. Trivy still skips pull requests.

**QA Sign-Off:**

The signature below is from the December 9 review. QA confirmation of the updated practice rebuild results and final outstanding checks is pending.

**QA Signature:** __________Tomas Fuerst__________ **Date:** _____December 9th, 2026_____
