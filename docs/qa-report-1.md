# QA Report: Sprint 1 Week 2

QA is responsible for running all validation checks and signing off before deliverables are submitted. This report documents the validation process.

**QA Team Member:** Tomas Fuerst  
**Date Completed:** December 9, 2026 (documentation review)

---

## Validation Checks

### Check 1: All Three Services Are Running and Two Of Them Show Healthy

**Test:** Run `docker compose ps` from the `week-2/` directory.

**Expected:** PostgreSQL, Flask, and Nginx are running. PostgreSQL and Flask show as healthy.

**Actual Result:** The team marked the service check as passing. The terminal output was not saved with the result.

**Status:** [x] Pass [ ] Fail (team record)

**Notes:** Our Compose file defines health checks for PostgreSQL and Flask. Flask waits for PostgreSQL to become healthy, and Nginx waits for Flask.

---

### Check 2: Nginx Is Reachable on the Mapped Port

**Test:** Run `curl -s -o /dev/null -w "%{http_code}" http://localhost:8083/health` using the default Team 3 port.

**Expected:** HTTP 200.

**Actual Result:** The team marked the endpoint check as passing. The actual response code was not saved with the result.

**Status:** [x] Pass [ ] Fail (team record)

**Notes:** Our Compose configuration maps port `8083` to Nginx by default. Nginx forwards the request to Flask.

---

### Check 3: Data Persists Across Container Restart

**Test:** Create a test incident, restart the PostgreSQL container, and retrieve all incidents.

**Steps Performed:** The documented test procedure was to create an incident through `/incidents`, run `docker compose restart db`, and request `/incidents` again to look for the same incident.

**Actual Result:** The team marked the persistence check as passing. The incident ID and the response after the restart were not saved with the result.

**Status:** [x] Pass [ ] Fail (team record)

**Notes:** PostgreSQL stores its data in the named `db-data` volume, which is retained during a normal container restart.

---

### Check 4: Check Script Passes

**Test:** From the repository root, run `chmod +x scripts/check-week2.sh` and then `./scripts/check-week2.sh`.

**Expected:** All checks pass and the script exits with code `0`.

**Actual Result:** The team marked the script check as passing. The full output and actual exit code were not saved with the result.

**Status:** [x] Pass [ ] Fail (team record)

**Notes:** The script is committed at `scripts/check-week2.sh`.

---

## Acceptance Criteria Verification

### Part 1: Service Definition

- [x] All three services start in the correct order (team record).
- [x] Health checks work as specified (team record).

### Part 2: Networking and Persistence

- [x] Data persists across `docker compose restart` (team record).
- [x] Data is lost after `docker compose down -v` (team record, with no saved terminal output for this check).

### Part 3: Environment

- [x] `.gitignore` excludes `week-2/.env`.
- [x] `week-2/.env.example` documents the stack's environment variables.

---

## Deliverables Verification

### Required Files

- [x] `week-2/docker-compose.yml` is committed.
- [x] `week-2/.env.example` is committed.
- [x] `week-2/nginx.conf` is committed.
- [x] `week-2/README.md` is committed.
- [x] `ansible/site.yml` includes the `app-stack` role.
- [x] `ansible/roles/app-stack/tasks/main.yml` is committed.
- [x] `.gitignore` excludes `week-2/.env`.

### GitHub Repository

- [x] The required Week 2 files are on `main`.
- [ ] GitHub Project board shows all tasks completed. The team marked this complete, but it was not verified during this review.
- [ ] PR descriptions explain implementation decisions. The team marked this complete, but it was not verified during this review.

### Google Doc

- [x] Sprint 1 Week 2 reflection answers are recorded.
- [ ] Week 2 storage check values are recorded. The team marked this complete, but the values were not verified during this review.
- [x] Screenshot attachments are present in the Lab 2 tab.

---

## Summary

**Overall Status:** [x] ALL CHECKS PASS [ ] SOME CHECKS FAIL (team record). Independent verification of the live results remains open.

**Blockers:** The saved records do not include enough terminal output to independently verify all four live checks.

**Corrective Actions Taken:** We added `week-2/.env` to `.gitignore` and committed `week-2/.env.example` so teammates have a setup template.

**QA Sign-Off:**

By signing below, QA certifies that all required validation checks have been executed and all deliverables meet the acceptance criteria.

**QA Signature:** __________Tomas Fuerst__________ **Date:** _____9/20/2026_____

---

## Notes for Sprint 2

Use Team 3's assigned port in the test instructions. Save the service status, HTTP response code, incident ID before and after the restart, and full validation script output so another teammate can verify the results.
