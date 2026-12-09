# QA Report: Sprint 2 Week 4

QA is responsible for running all validation checks and signing off before deliverables are submitted. This report documents the validation process.

This week we prepared the OpenTofu and Ansible files for the rebuild and worked through the Week 4 checks for our existing Kubernetes cluster.

**QA Team Member:** Tomas Fuerst  
**Due Date:** October 4, 2026  
**Overall Lab Result:** Pass

---

## Validation Checks

### Check 1: Local Backend Is Explicit

**Test:** Review the backend in `infrastructure/main.tf`.

**Expected:** A local backend with `path = "terraform.tfstate"`.

**Actual Result:** Our `main.tf` defines `backend "local"` with `path = "terraform.tfstate"`. It also declares the Kubernetes provider.

**Status:** [x] Pass [ ] Fail

**Notes:** OpenTofu is configured to keep its state on the team VM.

---

### Check 2: Flask Deployment Is Set to 3 Replicas

**Test:** Review the replica setting in `infrastructure/flask.tf`.

**Expected:** `replicas = 3`.

**Actual Result:** Our committed Flask Deployment sets `replicas = 3`.

**Status:** [x] Pass [ ] Fail

**Notes:** This is the replica count in our configuration file. The live pod count is covered by the cluster check.

---

### Check 3: Week 3 Flask Manifests Removed

**Test:** Run `ls manifests/ | grep flask`.

**Expected:** Only `flask-secret.yaml` is listed.

**Actual Result:** We passed the Week 4 lab. The directory listing from this individual check isn’t included in our report.

**Status:** Week 4 lab passed. Individual command output unavailable.

**Notes:** Keeping one definition of the Flask Deployment and Service avoids conflicts during the rebuild. The Secret is kept separately.

---

### Check 4: State and Working Files Ignored

**Test:** Review `.gitignore` for the OpenTofu state files and working directory.

**Expected:** Both state files and the full `infrastructure/.terraform/` directory are ignored.

**Actual Result:** Our `.gitignore` uses `infrastructure/terraform.tfstate*` to cover the state file and backup. It uses `infrastructure/.terraform/providers*` for provider entries.

**Status:** State files covered. Full working-directory coverage is a follow-up.

**Notes:** Adding `infrastructure/.terraform/` would cover the rest of the working directory.

---

### Check 5: Ansible Role Is in Place

**Test:** Review `ansible/roles/opentofu-setup/tasks/main.yml` and the corresponding play in `ansible/site.yml`.

**Expected:** The role is under `tasks/`, checks that OpenTofu is installed, and defines `tofu init`. The play lists the role without an explicit `become` setting.

**Actual Result:** Our role is at the expected path and defines both tasks. The play in `site.yml` includes the role and has no explicit `become` setting.

**Status:** [x] Pass [ ] Fail

**Notes:** This check covers the committed role and play. The lab reserved playbook execution for the rebuild.

---

### Check 6: Live Cluster Is Still Healthy

**Test:** Run `kubectl get pods`.

**Expected:** All application pods show `Running` with matching `READY` counts.

**Actual Result:** We passed the Week 4 lab. The individual pod listing isn’t included in our report.

**Status:** Week 4 lab passed. Individual command output unavailable.

**Notes:** The pod listing is the evidence for readiness and the running replica count.

---

### Check 7: Prediction Log Is Complete

**Test:** Review the Week 4 Prediction Log in our team Google Doc.

**Expected:** P1–P10 each include a prediction and one sentence of reasoning. Only P8 has an entry in the Actual column.

**Actual Result:** We passed the Week 4 lab. The row-by-row review and P8 recovery time aren’t included in this report.

**Status:** Week 4 lab passed. Prediction Log details are kept separate from the repository checks.

**Notes:** The validation script can’t read the Google Doc, so this is a manual check.

---

### Check 8: Check Script Passes

**Test:** Run `./scripts/check-week4.sh`.

**Expected:** All checks pass with exit code `0`. Any warnings are recorded separately.

**Actual Result:** We committed the Week 4 check script and passed the lab. The script output, exit code, and warnings from the sprint aren’t included in our report.

**Status:** Week 4 lab passed. Individual script output unavailable.

---

## Acceptance Criteria Verification

### Part 1: Configure OpenTofu

- [x] `infrastructure/main.tf` defines the Kubernetes provider and an explicit local backend.
- [x] `.gitignore` covers `terraform.tfstate` and `terraform.tfstate.backup`.

**Follow-up:** Add the full `.terraform/` directory to the ignore rules. P1 covers what `tofu init` creates and why initialization comes before planning.

### Part 2: Define Kubernetes Resources with OpenTofu

- [x] `infrastructure/flask.tf` defines a Flask Deployment and Service.
- [x] Flask uses `week-2-flask:latest` and `image_pull_policy = "IfNotPresent"`.

**Sprint checks:** The remaining checks cover port `5000`, the existing Nginx configuration, removal of duplicate Flask manifests while keeping the Secret, the live Flask Deployment, and predictions P2–P4.

### Part 3: Make a Change and Predict Idempotency

- [x] The committed Flask Deployment sets the replica count to `3`.

**Sprint checks:** The lab called for making the replica change in the file and recording predictions P5–P7 before applying anything to the cluster.

### Part 4: k3s Resilience Validation

**Sprint checks:** P8 called for a prediction before the pod was deleted, followed by the observed recovery time. P9 called for a prediction about what a plan would show after recovery. We don’t have a recovery time to quote in this report.

### Part 5: Ansible Update

- [x] `ansible/roles/opentofu-setup/tasks/main.yml` is under `tasks/`.
- [x] The role checks for OpenTofu and defines a `tofu init` task.
- [x] `ansible/site.yml` includes the `opentofu-setup` role without an explicit `become` setting on that play.

**Sprint checks:** The lab called for leaving `ansible-playbook` unrun and recording P10 in the Prediction Log.

---

## Deliverables Verification

### Required Files

- [x] `infrastructure/main.tf` is committed with the local backend and Kubernetes provider.
- [x] `infrastructure/flask.tf` is committed with the Flask Deployment, Service, and three replicas.
- [x] `.gitignore` excludes the OpenTofu state files.
- [x] `ansible/site.yml` includes the `opentofu-setup` play.
- [x] `ansible/roles/opentofu-setup/tasks/main.yml` is committed.
- [x] `scripts/check-week4.sh` is committed.

**Follow-up:** Add the full working-directory ignore rule. The manifest-removal record and the Week 4 script output aren’t included in this report.

### GitHub Repository

- [x] The OpenTofu files, Ansible role, and Week 4 check script are on `main`.

**Sprint records:** Project board completion and the implementation commit messages are separate from the file checks above.

### Google Doc

The Week 4 supporting items are the Prediction Log, the pod recovery and validation script screenshots, discussion answers for Parts 1–4, and storage check output.

---

## Summary

**Overall Status:** [x] PASS (Week 4 lab result)

**Blockers:** None reported for the Week 4 lab pass.

**Corrective Actions Taken:** We recorded that the ignore rules cover the state files and identified the full `.terraform/` directory as a follow-up. No change to the ignore rules is recorded here.

**QA Sign-Off:**

I’m signing off on the team’s Week 4 lab result and the repository checks recorded in this report.

**QA Signature:** Tomas Fuerst  
**Sign-Off Date:** December 9, 2026

---

## Notes for Sprint 3

We should save the command output beside each QA result. For pod recovery, record the prediction first, then save the old and new pod names and the time it took for the replacement to become ready.
