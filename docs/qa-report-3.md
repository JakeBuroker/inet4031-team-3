# QA Report: Sprint 3 Week 6

QA is responsible for running all validation checks and signing off before deliverables are submitted. This report documents the validation process.

**QA Team Member:** Tomas Fuerst 
**Date Completed:** October 18, 2026

---

## Validation Checks

### Check 1: CI Workflow Passes on main

**Test:** Navigate to the Actions tab. Check the most recent run on `main`.

**Expected:** Green checkmark -- CI workflow completed successfully.

**Actual Result:**
```text
We checked the CI run on main and it passed.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We didn’t see any errors in the passing run.

---

### Check 2: Branch Protection Configured

**Test:** Navigate to Settings > Branches and inspect the `main` rule.

**Expected:** Rule exists, requires the `build-and-push` status check, requires a PR before merging, requires branches to be up to date.

**Actual Result:**
```text
We confirmed that main required a pull request, a passing build-and-push
check, and an up-to-date branch before merging.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We broke the Dockerfile on purpose and checked that we couldn’t merge while CI was failing.

---

### Check 3: Scheduled Workflow Runs Successfully

**Test:** In the Actions tab, manually trigger "Scheduled Maintenance" (`workflow_dispatch`).

**Expected:** Workflow shows a green checkmark on completion.

**Actual Result:**
```text
We started Scheduled Maintenance manually and the run passed.
```

**Status:** [x] Pass [ ] Fail

**Notes:** The Trivy step and the rest of the workflow completed successfully.

---

### Check 4: Check Script Passes

**Test:** Run `./scripts/check-week6.sh`

**Expected:** All automatable checks pass with exit code 0

**Actual Result:**
```text
We ran ./scripts/check-week6.sh and it passed.
```

**Status:** [x] Pass [ ] Fail

**Notes:** This script only checks what's verifiable from inside the container (workflow files exist, are valid YAML, have the right triggers). It cannot check CI passing on main, branch protection, or the scheduled workflow's own run history -- those three still need manual confirmation in the GitHub UI per Checks 1-3 above.

---

## Acceptance Criteria Verification

Review the criteria below for each part of this week's deliverables. For each criterion, record whether it was met:

### Part 1: CI Pipeline for Docker Build and Push

- [x] `.github/workflows/ci.yml` created and committed
- [x] Workflow triggers on `push` to main, `pull_request` to main, and `workflow_dispatch`
- [x] Logs in to `ghcr.io` using `GITHUB_TOKEN` (no personal access token needed)
- [x] Image tagged via `docker/metadata-action` (sha, branch ref, and `latest` on main)
- [x] Push step conditional on not being a `pull_request` event (PRs build but don't push)
- [x] First workflow run after push completed successfully

### Part 2: Workflow Secrets and Branch Protection

- [x] `SLACK_WEBHOOK_URL` secret created under Settings > Secrets and variables > Actions
- [x] Branch protection rule added on `main` requiring the `build-and-push` status check
- [x] "Require branches to be up to date before merging" enabled
- [x] `test/failing-build` branch created with an intentional Dockerfile syntax error
- [x] PR from `test/failing-build` showed the merge button disabled while CI failed (screenshot captured)
- [x] Dockerfile fixed, CI re-ran and passed, PR merged, test branch deleted (screenshot captured)

### Part 3: Scheduled Maintenance Workflow

- [x] `.github/workflows/scheduled-maintenance.yml` created and committed
- [x] Cron trigger set to `0 8 * * 1` (08:00 UTC every Monday), plus `workflow_dispatch` for manual runs
- [x] Job has `permissions: packages: read` and logs in to `ghcr.io` before scanning (the image is a private package -- Trivy needs credentials, not just a valid reference)
- [x] Image reference is lowercased before being passed to Trivy (`${{ github.repository }}` includes the org name as-cased on GitHub, which breaks reference parsing if it contains uppercase letters)
- [x] Manually triggered run completed successfully (screenshot captured)

---

## Deliverables Verification

### Required Files

- [x] `.github/workflows/ci.yml` is committed (build and push, manual trigger)
- [x] `.github/workflows/scheduled-maintenance.yml` is committed
- [x] `scripts/check-week6.sh` is present and runs clean

### GitHub Repository

- [x] Branch protection rule configured on `main`
- [x] `test/failing-build` branch deleted after merge
- [x] All changes pushed to the main branch

### Google Doc

- [x] Screenshot of failed CI blocking a merge is attached
- [x] Screenshot of passing CI after the fix is attached
- [x] Screenshot of the Scheduled Maintenance workflow run showing success is attached
- [x] Screenshot of `./scripts/check-week6.sh` passing is attached
- [x] Discussion answers recorded (CI trigger tradeoffs, secret masking limitations, branch protection bypass governance, cron vs. systemd timers)
- [x] Week 6 storage check values recorded (`df -h`, `docker system df`)

---

## Summary

**Overall Status:** [x] ALL CHECKS PASS [ ] SOME CHECKS FAIL

**Blockers:** We had no remaining blockers for Week 6.

**Corrective Actions Taken:** After we saw that the failed check blocked the merge, we fixed the Dockerfile and reran CI. The check passed after the fix.

**QA Sign-Off:**

By signing below, QA certifies that all required validation checks have been executed and all deliverables meet the acceptance criteria.

**QA Signature:** Tomas Fuerst **Date:** December 9, 2026

---

## Notes for Sprint 4

We’ll save the GitHub Actions run links next to the screenshots so we can find the failed and passing runs later.
