# INET 4031: Team 3 Repository

This is the semester-long repository for our team's INET 4031 Systems Administration
project: an incident-tracking application built and operated across nine weeks,
moving from Docker Compose through Kubernetes, Infrastructure as Code, CI/CD,
observability, security hardening, and backup/recovery.

## How to run this

StatusTracker is Team 3’s incident-tracking app. The Cybersecurity and Governance capstone shows how to rebuild the app and collect evidence that its security controls work.

### Rebuild and verify

1. Start on the designated clean demo VM. Clone the team repository and open it.

   ```bash
   git clone https://github.com/JakeBuroker/inet4031-team-3.git
   cd inet4031-team-3
   ```

2. Follow the [capstone runbook](capstone/cybersecurity-governance/RUNBOOK.md) in order. It covers checking the installed tools, creating local database credentials, building the Flask image, starting Docker Compose, and deploying StatusTracker to the `team3` k3d cluster. It also covers applying the security controls and restoring Prometheus.
3. Run the **Environment Checkpoint** (runbook **Step 9**). All health checks must return `{"status":"ok"}`, and the test incident you save must appear in the incident list.
4. Run the evidence collector in **Steps 10–11** of the runbook. It saves the security results in a new timestamped folder. Check that the scans finished and compare the results with the [control matrix](capstone/cybersecurity-governance/controls.csv).

For the demo, delete the environment (runbook **Step 0**), rebuild from GitHub (**Steps 1–8**), then repeat the environment checks and evidence collection (**Steps 9–11**). Record any missing or incorrect instructions in [`REBUILD-GAPS.md`](capstone/cybersecurity-governance/REBUILD-GAPS.md).

## Capstone deliverables

Everything for the Cybersecurity and Governance track is in [`capstone/cybersecurity-governance/`](capstone/cybersecurity-governance/).

| Deliverable | File |
|---|---|
| Runbook (operate, check, recover) | [`RUNBOOK.md`](capstone/cybersecurity-governance/RUNBOOK.md) |
| Rebuild gap log | [`REBUILD-GAPS.md`](capstone/cybersecurity-governance/REBUILD-GAPS.md) |
| Architecture and diagram | [`architecture.md`](capstone/cybersecurity-governance/architecture.md) |
| Architecture decisions | [`ADR.md`](capstone/cybersecurity-governance/ADR.md) |
| Control matrix | [`controls.csv`](capstone/cybersecurity-governance/controls.csv) (baseline: [`controls-baseline.csv`](capstone/cybersecurity-governance/controls-baseline.csv)) |
| Risk register | [`risk-register.md`](capstone/cybersecurity-governance/risk-register.md) |
| Policies | [`policies/`](capstone/cybersecurity-governance/policies/) |
| Evidence collector | [`collect-evidence.py`](capstone/cybersecurity-governance/collect-evidence.py) |
| Evidence (scans, RBAC, NetworkPolicy, Gitleaks) | [`evidence/`](capstone/cybersecurity-governance/evidence/) |
| Tool versions | [`TOOL-VERSIONS.txt`](capstone/cybersecurity-governance/TOOL-VERSIONS.txt), [`requirements.txt`](capstone/cybersecurity-governance/requirements.txt) |
| QA report | [`docs/qa-report-final.md`](docs/qa-report-final.md) |
| Final sprint retrospective | [`docs/final-sprint-retrospective.md`](docs/final-sprint-retrospective.md) |

## Ansible playbooks (reference only)

The `ansible/` folder shows how we automated the environment during Weeks 1–4.
**Do not run these playbooks during the rebuild or demo.** The rebuild uses only the
[capstone runbook](capstone/cybersecurity-governance/RUNBOOK.md).

| File | What it does |
|---|---|
| `ansible/site.yml` | Main playbook. Installs base packages and Docker CE, adds the user to the `docker` group, then runs the roles below |
| `ansible/roles/k3d-setup/` | Installs k3d and creates a cluster with 2 agents, port mapping, and the Team 3 subnet `100.97.3.0/24` |
| `ansible/roles/opentofu-setup/` | Installs and initializes OpenTofu |
| `ansible/roles/app-stack/` | Starts the Docker Compose app (commented out in `site.yml`) |
| `ansible/inventory` | Targets `localhost` |

Why it is reference only:

- The course rules require the rebuild to work without Ansible or OpenTofu.
- `site.yml` uses `become: yes` (sudo), which is not allowed on the Shared VM.
- The playbooks are out of date. For example, `k3d-setup` creates a cluster named `myapp`, but our cluster is `team3`.

## Team

**Team Name:** INET 4031 Team 3

**Team Number:** 3

**Roster:**

- Jake
- Ismail
- Hugo
- Tomas
- Mohamed R
- Yasir

See `team-charter.md` for role assignments and the 7-sprint rotation schedule.

## Directory Structure

```
README.md                         - this file
team-charter.md                   - team roles, rotation schedule, operating agreements
capstone/cybersecurity-governance/ - capstone deliverables: RUNBOOK, controls, risk register,
                                    policies, evidence, evidence collector
manifests/                        - Kubernetes manifests for the app and security controls
ansible/                          - playbooks from Weeks 1-4 (reference only)
scripts/                          - validation check scripts, one per week
docs/                             - sprint retrospectives, environment log, acceptance criteria, QA reports
week-1/ .. week-9/                - per-week working directories (some weeks' real deliverables
                                    live in top-level dirs instead - manifests/, infrastructure/,
                                    .github/workflows/ - see each week-N README for specifics)
```

## Getting Each Week's Starter Content

Starting Week 2, each week has a corresponding `inet4031-week0N` repo with starter
and reference files for that week. You pull only what you need from it into this one
repo, it will never replace this repository.

## Team Documents

**Google Doc:**
https://docs.google.com/document/d/1qiZtpvRZ7LgsnV_6FQqtjsHBYpFukHWmOEciEqmgxG8/edit?tab=t.0

All sprint reflections, screenshots, and storage-check output are recorded in this
document as each week's lab directions require.

**GitHub Projects:**
https://github.com/users/JakeBuroker/projects/3

## Getting Started

1. To run the capstone, start with [How to run this](#how-to-run-this) above.
2. For any single week, read that week's `week-N/README.md` first, then run
   `./scripts/check-weekN.sh` from the repo root to verify the requirements.
3. QA sign-off checklists are in `docs/` (`qa-report-1.md` through `qa-report-final.md`).

## Questions or Issues

1. Check the Troubleshooting section of the
   [runbook](capstone/cybersecurity-governance/RUNBOOK.md) and the week's `week-N/README.md`.
2. Consult with your team's System Admin and QA roles.
3. Contact the course instructor if blocked.
