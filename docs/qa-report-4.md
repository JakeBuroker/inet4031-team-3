# QA Report: Sprint 4 Week 8

QA is responsible for running all validation checks and signing off before deliverables are submitted. This report documents the validation process.

**QA Team Member:** Tomas Fuerst 
**Date Completed:** November 1, 2026

---

## Validation Checks

### Check 1: MinIO Is Running

**Test:** Run `kubectl get pods -n backup -l app=minio`.

**Expected:** One pod, `1/1 Running`.

**Actual Result:**
```text
We checked the backup namespace and saw one MinIO pod at 1/1 Running.
```

**Status:** [x] Pass [ ] Fail

**Notes:** MinIO was running before we started the backup and restore checks.

---

### Check 2: At Least One restic Snapshot Exists

**Test:** Run `source week-8/restic-env.sh && restic snapshots`.

**Expected:** At least one snapshot row.

**Actual Result:**
```text
We ran restic snapshots and saw at least one snapshot in the repository.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We checked the snapshots from the VM with the MinIO port-forward running.

---

### Check 3: Recovery Drill Succeeded

**Test:** Compare the row count recorded before the drill (Step 15) to the row count after recovery (Step 22).

**Expected:** Post-restore count matches pre-drill count.

**Actual Result:**
```text
Pre-drill count: 3
Post-restore count: 3
```

**Status:** [x] Pass [ ] Fail

**Notes:** We restored all three rows in 5 minutes and 27 seconds, within our 15-minute target. We recorded the counts and recovery time in [the Week 8 runbook](../week-8/runbook.md).

---

### Check 4: Check Script Passes

**Test:** Run `chmod +x ./scripts/check-week8.sh`, then `./scripts/check-week8.sh`.

**Expected:** All checks pass with exit code `0`.

**Actual Result:**
```text
We ran ./scripts/check-week8.sh and the checks passed.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We verified the recovery drill separately by comparing the row counts before and after the restore.

---

## Acceptance Criteria Verification

Review the criteria below for each part of this week's deliverables. For each criterion, record whether it was met:

### Part 1: Provision MinIO

- [x] `week-8/.env.backup` created with `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD`, and `RESTIC_PASSWORD`, added to `.gitignore`
- [x] `minio-credentials` Secret created in the `backup` namespace
- [x] `week-8/minio.yaml` applied and MinIO pod `1/1 Running` in the `backup` namespace
- [x] MinIO port-forward running on the team's assigned MinIO port
- [x] `backups` bucket created in a single combined `docker run` session so the `mc` alias was available

### Part 2: Configure restic Backups

- [x] `week-8/restic-env.sh` updated with the team's MinIO port and contains no literal passwords
- [x] restic repository initialized with `restic init`
- [x] At least one test backup taken by piping `kubectl exec deploy/db -- pg_dump ...` into `restic backup --stdin`, and `restic dump latest /statustracker.sql | wc -l` shows a non-zero line count
- [x] Retention policy applied with `restic forget --prune --keep-daily 7 --keep-weekly 4 --keep-monthly 3`

### Part 3: Automated Backups via GitHub Actions

- [x] `.github/workflows/backup.yml` committed with a daily cron trigger and `workflow_dispatch`
- [x] `RESTIC_REPOSITORY`, `RESTIC_PASSWORD`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` stored as GitHub Actions secrets
- [x] Workflow manually triggered and screenshot captured of `restic snapshots` failing with connection refused. This was the expected result because the GitHub-hosted runner couldn’t reach the MinIO port forwarded to `localhost` on our VM.

### Part 4: Recovery Drill

- [x] Application healthy in the k3d cluster, MinIO port-forward running, and Flask replica count recorded before starting the drill
- [x] Pre-drill row count recorded (Step 16)
- [x] Fresh pre-drill backup taken with the `pre-drill` tag (Step 17)
- [x] `incidents` table dropped and `curl http://localhost:<your Kubernetes port>/incidents` confirmed an error response (Steps 18–19)
- [x] Flask scaled to 0 replicas before restoring, with the database still running (Step 20)
- [x] Pre-drill dump replayed into the database with `restic dump ... | kubectl exec -i deploy/db -- psql ...` (Step 21)
- [x] Flask scaled back to its recorded replica count and post-restore row count matched the pre-drill count (Steps 22–23)
- [x] RTO measured and recorded. We recovered in 5 minutes and 27 seconds against the 15-minute target (Step 24).

---

## Deliverables Verification

### Required Files

- [x] `week-8/minio.yaml` committed
- [x] `week-8/restic-env.sh` committed with the MinIO port set and no passwords in the file
- [x] `.github/workflows/backup.yml` committed
- [x] `week-8/runbook.md` committed using the required format (Symptom, Root Cause, Fix, Measured Before/After)
- [x] `scripts/check-week8.sh` present and runs clean

### GitHub Repository

- [x] All changes merged into `main` through a pull request
- [x] No real MinIO/restic credentials appear anywhere in Git history

### Google Doc

- [x] Screenshot of `restic snapshots` showing at least one snapshot is attached
- [x] Screenshot of the application error after `DROP TABLE` is attached
- [x] Screenshot of the application returning the correct row count after restore is attached
- [x] Screenshot of the backup workflow failing at `restic snapshots` with connection refused is attached, with the reachability discussion answered
- [x] Screenshot of `./scripts/check-week8.sh` passing is attached
- [x] Recovery drill results recorded, including start time, end time, measured RTO, and row counts before and after
- [x] Discussion answers recorded for Parts 1–4 (backup target failure domain, retention policy risk, RPO, and RTO vs. target)
- [x] Week 8 storage check recorded and compared to the Week 7 baseline

---

## Summary

**Overall Status:** [x] ALL CHECKS PASS [ ] SOME CHECKS FAIL

**Blockers:** None. We saw the expected connection refusal in the hosted workflow and completed the backup and restore checks from our VM.

**Corrective Actions Taken:** During the drill, we stopped Flask, restored the database from the pre-drill backup, restarted Flask, and checked that all three rows were back.

**QA Sign-Off:**

By signing below, QA certifies that all required validation checks have been executed and all deliverables meet the acceptance criteria.

**QA Signature:** Tomas Fuerst **Date:** November 1, 2026

---

## Notes for Sprint 5

We’ll keep the backup timestamp, restore time, and before-and-after row counts together in the runbook so we can compare results the next time we test recovery.
