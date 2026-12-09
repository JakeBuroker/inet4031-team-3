# QA Report: Sprint 5 Week 9

QA is responsible for running all validation checks and signing off before deliverables are submitted. This report documents the validation process.

**QA Team Member:** Tomas Fuerst 
**Date Completed:** November 8, 2026

---

## Validation Checks

### Check 1: Seeded Row Count Is Approximately 50,000

**Test:** Run `kubectl exec deploy/db -- psql -U appuser -d statustracker -c "SELECT COUNT(*) FROM incidents;"`

**Expected:** Approximately 50,000 rows

**Actual Result:**
```text
We verified that the incidents table contained approximately 50,000 rows.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We checked the row count in the Kubernetes database after seeding it.

---

### Check 2: Sequential Scan Is Fixed by the New Index

**Test:** Run `kubectl exec deploy/db -- psql -U appuser -d statustracker -c "\di idx_incidents_status_created"`, then re-run `EXPLAIN (ANALYZE, BUFFERS)` on the status-filtered query from the runbook.

**Expected:** Index listed by name; EXPLAIN output shows Index Scan, not Seq Scan.

**Actual Result:**
```text
We confirmed that idx_incidents_status_created was listed. The status-filtered
query showed an Index Scan after the fix. It had used a Seq Scan before.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We checked `shared_preload_libraries` before querying `pg_stat_statements`.

---

### Check 3: CPU Throttle Rate Is Near Zero After the Fix

**Test:** Run the throttle-rate query from the wiki's Validation Checks section (`rate(container_cpu_cfs_throttled_periods_total{container="flask"}[5m])/rate(container_cpu_cfs_periods_total{container="flask"}[5m])`).

**Expected:** PASS (rate < 0.01)

**Actual Result:**
```text
We checked the throttle rate again after restoring the CPU limit. It was
below 0.01 and passed the check.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We pointed the ramped test at our Kubernetes port and used the throttled-periods metric.

---

### Check 4: k6 Smoke Test Passes Its Threshold

**Test:** Run `k6 run week-9/smoke-test.js`

**Expected:** Both thresholds (`p(95)<500`, `rate<0.01`) show passing (✓) in the summary.

**Actual Result:**
```text
We ran the smoke test against our k3d application. Both thresholds passed:
P95 response time was under 500 ms and the error rate was under 1%.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We checked that the app was running and set `BASE_URL` to the assigned Kubernetes port before running k6.

---

### Check 5: CPU Limit Restored in the Cluster and in flask.tf

**Test:** Run `kubectl get deployment flask -o jsonpath='{.spec.template.spec.containers[0].resources.limits.cpu}'` and `grep -n "cpu" infrastructure/flask.tf`.

**Expected:** No changes. Your infrastructure matches the configuration.

**Actual Result:**
```text
We confirmed that the live Flask deployment and infrastructure/flask.tf
both showed a CPU limit of 500m.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We restored the live limit after the 100m throttling test. The OpenTofu step stayed predict-only.

---

### Check 6: Check Script Passes

**Test:** Run `chmod +x ./scripts/check-week9.sh` then `./scripts/check-week9.sh`.

**Expected:** All checks pass with exit code 0.

**Actual Result:**
```text
We ran ./scripts/check-week9.sh and the checks passed.
```

**Status:** [x] Pass [ ] Fail

**Notes:** We kept the Prometheus port-forward running so the script could check the CPU throttle rate.

---

## Acceptance Criteria Verification

Review the criteria below for each part of this week's deliverables. For each criterion, record whether it was met:

### Part 1: Load the Database

- [x] `seed.py --rows 50000` executed inside the Flask container, using the app's own `DATABASE_URL`
- [x] Row count verified as approximately 50,000

### Part 2: Baseline Load Test

- [x] `week-9/smoke-test.js` created with `p(95)<500` and `rate<0.01` thresholds
- [x] Baseline k6 run completed and screenshotted to the Google Doc

### Part 3: Ramped Load Test and USE Method Diagnosis

- [x] Intentional `100m` CPU limit applied to Flask with `kubectl set resources`, per Step 9
- [x] `week-9/ramped-test.js` created and run with `-e BASE_URL=http://localhost:<your Kubernetes port>`
- [x] Ramped test run while re-running the USE queries with `week-5/pq.sh`
- [x] Non-zero CPU throttle rate captured and screenshotted before the fix
- [x] `pg_stat_statements` enabled via `shared_preload_libraries` (Step 13a) before diagnosis
- [x] `EXPLAIN (ANALYZE, BUFFERS)` captured showing Seq Scan before the index

### Part 4: Fix Both Issues and Measure Improvement

- [x] Index created with `CREATE INDEX CONCURRENTLY idx_incidents_status_created`
- [x] `EXPLAIN (ANALYZE, BUFFERS)` re-run, confirms Index Scan replaces Seq Scan
- [x] `infrastructure/flask.tf` CPU limit confirmed/restored to `500m`
- [x] Live CPU limit restored to `500m` with `kubectl set resources`, `infrastructure/flask.tf` confirmed at `500m`, and the [PREDICT ONLY] prediction recorded (Step 15)
- [x] Ramped test re-run; RPS, P50, P95, and error rate recorded and compared to baseline
- [x] CPU throttle rate re-queried and confirmed near zero

### Part 5: Add k6 Threshold Gate to CI

- [x] `.github/workflows/ci.yml` has a `load-test-gate` job depending on `build-and-push`
- [x] Job brings up the `week-2` Compose stack with `--wait` before running k6
- [x] Job runs `k6 run week-9/smoke-test.js` as the threshold gate
- [x] Teardown step runs `docker compose down -v` with `if: always()`
- [x] All changes committed and pushed to `main`

---

## Deliverables Verification

### Required Files

- [x] `week-9/smoke-test.js` is committed
- [x] `week-9/ramped-test.js` is committed and reads its target from `BASE_URL`
- [x] `week-9/runbook.md` is committed using the two-incident format, with measured values filled in
- [x] `infrastructure/flask.tf` reflects the corrected `500m` CPU limit
- [x] `.github/workflows/ci.yml` includes the `load-test-gate` job
- [x] `scripts/check-week9.sh` present and runs clean

### GitHub Repository

- [x] All changes are pushed to the main branch
- [x] `manifests/db-deployment.yaml` committed with the `pg_stat_statements` startup flag

### Google Doc

- [x] "Week 9 Baseline" k6 screenshot attached
- [x] Non-zero throttle rate screenshot (before fix) attached
- [x] Seq Scan EXPLAIN ANALYZE screenshot (before the index) attached
- [x] Index Scan EXPLAIN ANALYZE screenshot (after the index) attached
- [x] Post-fix k6 threshold-passing screenshot attached
- [x] `./scripts/check-week9.sh` passing screenshot attached
- [x] Discussion answers recorded for Parts 3, 4, and 5
- [x] Week 9 storage check recorded

---

## Summary

**Overall Status:** [x] ALL CHECKS PASS [ ] SOME CHECKS FAIL

**Blockers:** We had no remaining blockers for Week 9.

**Corrective Actions Taken:** We added the index for the status-filtered query, restored Flask’s CPU limit to `500m`, and reran the checks. The query used the new index, the throttle rate dropped below the threshold, and the smoke test passed.

**QA Sign-Off:**

By signing below, QA certifies that all required validation checks have been executed and all deliverables meet the acceptance criteria.

**QA Signature:** Tomas Fuerst 
**Date:** November 8, 2026

---

## Notes for Sprint 6

We’ll record the app URL with each k6 run and keep the before-and-after results together so we can compare tests against the same setup.
