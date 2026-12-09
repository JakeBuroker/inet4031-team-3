# INET 4031: Team 3 Repository

This is the semester-long repository for our team's INET 4031 Systems Administration
project: an incident-tracking application built and operated across nine weeks,
moving from Docker Compose through Kubernetes, Infrastructure as Code, CI/CD,
observability, security hardening, and backup/recovery.

**The full in-depth lab instructions for every week are in the "Wiki" tab of each week's lab repository.**

## How to run this

StatusTracker is Team 3’s incident-tracking app. The Cybersecurity and Governance capstone shows how to rebuild the app and collect evidence that its security controls work.

### Rebuild and verify

1. Start on the designated clean demo VM. Clone the team repository and open it.

   ```bash
   git clone https://github.com/JakeBuroker/inet4031-team-3.git
   cd inet4031-team-3
   ```

2. Follow the [capstone runbook](capstone/cybersecurity-governance/RUNBOOK.md) in order. It covers checking the installed tools, creating local database credentials, building the Flask image, starting Docker Compose, and deploying StatusTracker to the `team3` k3d cluster. It also covers applying the security controls and restoring Prometheus.
3. Run the Environment Checkpoint described in the runbook. Open StatusTracker, save a test incident, and refresh the page to confirm the incident is still there.
4. Run the evidence collector using the runbook instructions. It saves the security results in a new timestamped folder. Check that the scans finished and compare the results with the [control matrix](capstone/cybersecurity-governance/controls.csv).

For the demo, use the runbook’s cleanup steps for the designated demo environment. Rebuild from GitHub, then repeat the checkpoint, app test, and evidence collection. Record any missing or incorrect instructions in `capstone/cybersecurity-governance/REBUILD-GAPS.md`.


## Team

**Team Name:** INET 4031 Team 3 

**Team Number:** 3

**Roster:**

Jake
Ismail
Hugo
Tomas
Mohamed R
Yasir

See `team-charter.md` for role assignments and the 7-sprint rotation schedule.

## Directory Structure

```
README.md              - this file
team-charter.md         - team roles, rotation schedule, operating agreements
ansible/                - playbook that grows one role per week (Weeks 1-4)
scripts/                - validation check scripts, one per week
docs/                   - sprint retrospectives, environment log, acceptance criteria, QA reports
week-1/ .. week-9/      - per-week working directories (some weeks' real deliverables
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
document as each week's wiki directions require.

**GitHub Projects:**
https://github.com/users/JakeBuroker/projects/3

Link to GitHub Projects

## Getting Started

1. Read the Week 1 wiki directions completely before beginning.
2. Follow Part 1, then Part 2, then Part 3 in order.
3. Before submitting, run `./scripts/check-week1.sh` from the repo root to verify
   all Week 1 requirements are met.
4. Reference `docs/qa-report-1.md` for the sign-off checklist.

## Questions or Issues

1. Check the troubleshooting notes in the wiki.
2. Consult with your team's System Admin and QA roles.
3. Contact the course instructor if blocked.
