# Rebuild Gap Log

Rebuild date: 2026-12-09
VM: Practice rebuild on Mohamed's own RHEL VM (sudo allowed), before the Shared VM queue slot
Started from commit: `81dec01` (recorded in `evidence/2026-12-09-222426-k36h6sco/git-commit.log`)

We followed only the README, the [RUNBOOK](RUNBOOK.md), and the scripts in the repo. Each time the rebuild stopped or needed a step the docs did not mention, we logged it below.

| # | Step in README / RUNBOOK | What happened | Root cause | Fix (PR link) |
|---|---|---|---|---|
| 1 | Start of RUNBOOK | Ran the environment checks first. Every check failed (`couldn't find env file`, `Connection refused` on 8083 and 8093, kubectl `localhost:8080 refused`) | The RUNBOOK did not say where to start on an empty VM. The checks only work after the environment is built | Added "Empty or new VM? Start at Step 1" to *Before You Start* in the RUNBOOK (this PR) |
| 2 | Step 1: verify tools / Docker | `docker ps` failed: `permission denied ... /var/run/docker.sock` | Our user was not in the `docker` group on the new VM | `sudo usermod -aG docker $USER`, then log out and back in. Added to RUNBOOK *Troubleshooting* (this PR). Not needed on the Shared VM, where tools and access are pre-configured |
| 3 | Step 5: create cluster | `kubectl wait` and `kubectl get nodes` failed with `TLS handshake timeout`. The cluster containers were up and healthy, and the API answered from inside the Docker network (`401 Unauthorized`) | Tailscale was installed on the VM. Its firewall rule drops `100.64.0.0/10` traffic that does not arrive on `tailscale0` (528 packets counted). Our cluster subnet `100.97.3.0/24` is inside that range, so the cluster's replies to the host were dropped | Connected through the VM's local address instead of Tailscale, uninstalled Tailscale, restarted Docker, and recreated the cluster. Nodes came up `Ready` on `100.97.3.0/24`. Added to RUNBOOK *Troubleshooting* (this PR) |
| 4 | Step 5: after the Docker restart | `k3d cluster start team3` failed: `Address already in use` | Restarting Docker left the old cluster's network in a broken state | Deleted and recreated the cluster with Step 5's command |
| 5 | Step 4: Docker Compose | Port 8083 refused connections after the fix in #3 | `systemctl restart docker` stopped the Compose stack, and it did not restart on its own | Re-ran Step 4's `docker compose ... up -d`. Added to RUNBOOK *Troubleshooting* (this PR) |
| 6 | Step 5: import image | `k3d image import` failed: `Image '' is not a file` | We reconnected over SSH in a new session, so the Step 1 variables (`IMAGE`, `CAP`, `E`) were empty | Re-ran the Step 1 variables. Added a "new terminal = re-run variables" note to *Before You Start* and to *Troubleshooting* (this PR) |
| 7 | Step 10: evidence collector | `python3 "$CAP/collect-evidence.py"` did not work | We were on an older branch that did not have the latest `main`, so `collect-evidence.py` was missing | Switched to `main` and ran `git pull`. Step 1 now includes `git switch main` and `git pull` (this PR) |
| 8 | Step 11: repository secrets (C-02) | Gitleaks reported more findings than `gitleaks-triage.md` covered (6 reviewed, 8–10 found) | New Trivy reports committed on Dec 8 and Dec 9 contain the same public Python 3.11 `GPG_KEY` fingerprint, so Gitleaks flags each new report | Reviewed the new matches: all are the same public signing-key fingerprint, so they are false positives. Updated `gitleaks-triage.md` with a December 9 rerun section |

## Gap details

### Gap 3: Tailscale blocked the cluster

kubectl could not reach the cluster's API:

```
Unable to connect to the server: net/http: TLS handshake timeout
```

The cluster itself was healthy. From inside the Docker network, the API answered:

```
$ docker run --rm --network k3d-team3 curlimages/curl -sk https://k3d-team3-server-0:6443/version
{ "kind": "Status", "status": "Failure", "message": "Unauthorized", "code": 401 }
```

Tailscale was running on the VM:

```
3: tailscale0: <POINTOPOINT,MULTICAST,NOARP,UP,LOWER_UP> mtu 1280
    inet 100.94.2.121/32 scope global tailscale0
```

Its firewall rule dropped the cluster's replies, because `100.97.3.0/24` is inside `100.64.0.0/10`:

```
ip saddr 100.64.0.0/10 iifname != "tailscale0" counter packets 528 bytes 31360 drop
```

After removing Tailscale and recreating the cluster:

```
NAME                 STATUS   ROLES           AGE   VERSION
k3d-team3-agent-0    Ready    <none>          11s   v1.35.5+k3s1
k3d-team3-agent-1    Ready    <none>          9s    v1.35.5+k3s1
k3d-team3-server-0   Ready    control-plane   19s   v1.35.5+k3s1
```

### Gap 5: Compose went down after the Docker restart

Every Kubernetes check passed, but the Compose app was down:

```
$ curl -fsS http://localhost:8083/health
curl: (7) Failed to connect to localhost port 8083: Connection refused
$ curl -fsS http://localhost:8093/health
{"status":"ok"}
```

Re-running Step 4's `docker compose ... up -d` brought port 8083 back to `{"status":"ok"}`.

### Gap 7: Evidence collector missing on an old branch

We ran Step 10 from a branch created before `collect-evidence.py` was merged into `main` (PR #76), so the script was not in our working copy. The fix:

```bash
git switch main
git pull
ls "$CAP/collect-evidence.py"
python3 "$CAP/collect-evidence.py"
```

The rerun created `evidence/2026-12-09-222426-k36h6sco/` in 8.65 seconds with `Collection incomplete: False`.

### Gap 8: Gitleaks found more than the triage covered

```
$ jq 'length' "$LATEST/gitleaks-report.json"
8
$ cat "$E/gitleaks-triage.md"
- Total findings: 6
- False positives: 6
- Unresolved findings: 0
```

The extra findings flagged the same public Python 3.11 `GPG_KEY` fingerprint in newly committed Trivy reports. We reviewed them and added a December 9 rerun section to `gitleaks-triage.md`.

## Proof of life (Cybersecurity and Governance)

| Check | Result |
|---|---|
| Evidence script produces a new timestamped folder | ✅ `evidence/2026-12-09-222426-k36h6sco/`, in 8.65 seconds, `Collection incomplete: False` |
| Image scan (C-01) | ✅ 0 CRITICAL, 62 HIGH (down from 67 in the earlier after-scan, since the vulnerability database changed) |
| Environment checks (RUNBOOK Step 9) | ✅ 3 nodes `Ready`, 2 Flask pods, db, nginx, Prometheus running, 5 NetworkPolicies, `flask-app` ServiceAccount, both `/health` endpoints `{"status":"ok"}` |
| `controls.csv` statuses match the new evidence | 13 Pass / 2 Fail (C-14, C-15) unchanged |

## What we would do differently

We would check the VM for anything that claims the `100.64.0.0/10` range, like Tailscale, before creating the cluster, and keep the RUNBOOK's start-here note and variable reminders at the top from the beginning. We would also start every rebuild with `git switch main` and `git pull`, so we never test from an outdated branch. Most of our gaps came from the environment around the app, not from the app itself, so the troubleshooting section is now as important as the build steps.
