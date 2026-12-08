# Week 12 evidence and C-01 handoff

## Assignment basis

Reviewed 2026-12-08: [Weekly plan](https://github.com/INET4031-Labs/inet4031-capstone-guide/blob/3aa51405ba480f280785159f0f3170f72f55bd5b/WEEKLY-PLAN.md), [track README](https://github.com/INET4031-Labs/inet4031-track-cybersecurity-governance/blob/main/README.md) (blob a1dd565651fe81b7677b0c8ec6c83a271a537059), and the guide evidence checklist. The prior uploaded Pasted text file could not be retrieved; the published course repositories supply the original rules used here.

Week 12 requires remediation and rescan, access/network tests with written predictions, a started risk register and 15 control rows with evidence. The general plan also requires QA reruns, ongoing RUNBOOK notes and an actual mid-sprint check-in. Policies, evidence script, final docs and clean rebuild remain Week 13 work. Existing main-branch policy work is outside this change.

## C-01 verified in GitHub

Commit `29301bd1dfc8b55228f73db897657a87ec7ff44a` already contains the image fix and Dec 8 evidence; the push is verified. The Dockerfile installs `libbrotli1` and copies app.py/seed.py with `--chmod=644`, addressing the non-root file-read failure described in the prior conversation. The intermediate attempt scan is retained; it is not the final deployed result.

The final scan reports 0 CRITICAL and 67 HIGH, versus baseline 1 CRITICAL and 129 HIGH. Package capture shows libbrotli1 1.1.0-2+deb13u1. Deployment capture lists two ready pods on `week-2-flask:team3-remediated-v2`; both saved health responses are {"status":"ok"}. These are saved results, not fresh live checks from this review. The deployment file lacks a timestamp/image digest and the health file lacks commands/timestamps; reruns should record these details.

## C-01 reproduction reference for Google Doc RUNBOOK

The user's RUNBOOK draft remains in Google Docs. No RUNBOOK.md is created or overwritten. The following steps describe the already-established C-01 procedure and future verification; they have not been rerun in this session. A complete cluster rebuild is not performed here.

From the Team 3 repository on RHEL, after the existing Team 3 cluster and security controls are established:

```bash
kubectl config use-context k3d-team3
IMAGE=week-2-flask:team3-remediated-v2
E=capstone/cybersecurity-governance/evidence/$(date +%Y-%m-%d-%H%M%S)-c01
mkdir -p "$E"
docker build --network host -t "$IMAGE" week-2/app
docker run --rm --read-only --user 1000 --entrypoint sh "$IMAGE" -c 'id && ls -l /app && test -r /app/app.py && test -r /app/seed.py && echo PASS'
trivy image --scanners vuln --format json --output "$E/trivy-image.json" "$IMAGE"
trivy image --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 "$IMAGE"
docker run --rm --entrypoint dpkg-query "$IMAGE" -W libbrotli1
```

A rebuild can produce different packages/findings because python:3.11-slim and package repositories are mutable. Preserve the saved baseline and after JSON; never overwrite them. Import/deploy only when intentionally repeating the authorized Team 3 image rollout, with a new tag if content changes:

```bash
k3d image import "$IMAGE" -c team3
kubectl --context k3d-team3 set image deployment/flask flask="$IMAGE"
kubectl --context k3d-team3 rollout status deployment/flask --timeout=120s
kubectl --context k3d-team3 get pods -l app=flask -o wide
kubectl --context k3d-team3 exec deployment/flask -- curl -fsS http://localhost:5000/health
kubectl --context k3d-team3 exec deployment/nginx -- wget -qO- http://flask:5000/health
```

Expected: readable app files, zero fixable CRITICAL, ready Flask pods and both health responses {"status":"ok"}. If rollout fails, inspect logs, then `kubectl --context k3d-team3 rollout undo deployment/flask` and wait for rollout status. Do not change replicas, manifests, host settings or other teams' resources. Record timestamps, exact commands, image ID and exit codes in the new folder. No rollback was performed in this review.

## CI and merge status

PR #70 is already open for capstone-week12 → main. Original run [48181147800](https://github.com/JakeBuroker/inet4031-team-3/actions/runs/48181147800) at head 29301bd: build-and-push succeeded; load-test-gate failed during Compose build with `additional privileges requested: pass "--allow=network.host"`; k6 never ran; security-scan was skipped by its PR condition. The existing Compose build.network=host is also contrary to the current track guidance to use docker build --network host directly. This is a documented CI/rebuild gap; no YAML changes or privilege expansions are made in this scope. Do not represent a passing image build as an entirely green workflow. Main branch metadata reports build-and-push as required; C-08 retains its baseline process-configuration Pass, not a claim that this PR passed all jobs. No merge is authorized by this work.

## Still to execute on the RHEL server / by the team

SSH to the host was reset before authentication; no server command ran in this review. Independently rerun the QA cases in docs/qa-report-final.md on k3d-team3, including fresh image/config scans, full-history redacted gitleaks, all eight RBAC predictions, both blocked and one allowed network case, security context/token checks and health. Capture timestamp/command/actual/exit code before updating results. An empty saved gitleaks JSON does not prove full-history/redact invocation; retain the original but capture the command and scan summary on rerun. Capture missing tool verification (kube-score, kubectl, jq, git) and the Python virtualenv requirements.txt; existing TOOL-VERSIONS.txt records only Trivy, gitleaks and Checkov and was renamed without inventing versions. Do not install system software.

The QA document was drafted after implementation in this handoff; earlier pre-implementation QA and independent execution cannot be claimed. Rebuild remains Week 13. Follow up on open risks at the check-in and before release.

## Mid-sprint check-in packet — prepared, not completed

Bring controls.csv (15 rows: 13 Pass, 2 Fail), the baseline/final image JSON and comparison (130 → 67; 1 → 0 CRITICAL), scan-triage.md plus image-high-triage.csv, risk-register.md (8 scored risks), RBAC/NetworkPolicy captures and docs/qa-report-final.md. Show C-14 (PR scanner skipped) and C-15 (six HIGH manifest instances) as Fail. Ask the TA to review the source/live hardening mismatch, proposed residual-risk treatment and the CI host-network gap. Record the actual date, attendees, decisions and agreed cuts only after interaction; none is verified here.
