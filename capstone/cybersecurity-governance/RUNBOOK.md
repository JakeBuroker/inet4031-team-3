# RUNBOOK: Cybersecurity and Governance

How to operate, check, and recover the Team 3 security controls and evidence for the `statustracker` platform.

| Item | Value |
|---|---|
| Server | University Shared RHEL VM (no sudo) |
| Repo path | `~/inet4031-team-3` |
| Cluster | `team3` (kube context `k3d-team3`) |
| Control matrix | `capstone/cybersecurity-governance/controls.csv` |
| Baseline snapshot | `capstone/cybersecurity-governance/controls-baseline.csv` (never edit) |
| Evidence folder | `capstone/cybersecurity-governance/evidence/` |
| Baseline result | 12 Pass / 3 Fail (C-01, C-14, C-15) |

---

## 1. Conventions

Every evidence command in this runbook writes to `$E` and tags the file with `$PHASE`.

```bash
cd ~/inet4031-team-3
kubectl config use-context k3d-team3
E=capstone/cybersecurity-governance/evidence
PHASE=after
mkdir -p "$E"
```

| Variable | Why |
|---|---|
| `kubectl config use-context k3d-team3` | Every `kubectl` command targets the Team 3 cluster, not another team's |
| `E` | One place to change the evidence path |
| `PHASE=after` | Remediation runs write `*-after.*` files. **Never** use `PHASE=before`, because the baseline evidence must not be overwritten |

---

## 2. Tool setup

### 2.1 Python virtualenv (checkov)

checkov is installed in a personal virtualenv because system `pip` is not allowed on the Shared VM.

```bash
python3 -m venv ~/cybersecurity-governance-venv
~/cybersecurity-governance-venv/bin/pip install -r capstone/cybersecurity-governance/requirements.txt
```

After installing or upgrading anything in the venv, record the exact versions:

```bash
~/cybersecurity-governance-venv/bin/pip freeze > capstone/cybersecurity-governance/requirements.txt
```

### 2.2 Verify tool versions

```bash
trivy --version
gitleaks version
kube-score version
~/cybersecurity-governance-venv/bin/checkov --version
kubectl version --client
jq --version
git --version
```

Compare the output against `TOOL-VERSIONS.txt`. If a version changed, update that file in the same PR as the new evidence.

---

## 3. Environment checkpoint

Run this before collecting evidence. If anything here fails, fix it first (see Section 7). Evidence collected from a broken environment is not valid.

```bash
docker compose -f week-2/docker-compose.yml ps
curl -s http://localhost:8083/health
k3d cluster list
kubectl get nodes
kubectl get pods
kubectl get pods -n monitoring
kubectl get networkpolicy
kubectl get serviceaccount flask-app
```

| Check | Expected |
|---|---|
| `curl .../health` | `{"status":"ok"}` |
| `kubectl get nodes` | 3 nodes `Ready` |
| `kubectl get pods` | `flask`, `nginx`, and `db` pods `Running` |
| `kubectl get pods -n monitoring` | Prometheus pods `Running` |
| `kubectl get networkpolicy` | `default-deny-ingress` and the allow policies are listed |

---

## 4. Control checks (C-01 to C-15)

### Image and repository

**C-01: No fixable CRITICAL image vulnerabilities** (Baseline: Fail, remediated in Section 5)

```bash
IMAGE="week-2-flask:team3-remediated-v2"
trivy image --format json --output "$E/trivy-image-${PHASE}.json" "$IMAGE"
```

Expected: zero fixable CRITICAL findings. Evidence: `trivy-image-after.json`

**C-02: No secrets in git history** (Baseline: Pass)

```bash
gitleaks git --redact --report-format json --report-path "$E/gitleaks-${PHASE}.json" .
```

Expected: `[]` (zero findings). `--redact` keeps any real secret value out of the report itself. Evidence: `gitleaks-after.json`

### Flask workload security context (C-03, C-04, C-09, C-10, C-11)

These all read the live Flask Deployment, so they check what is actually running, not what a YAML file says.

| Control | Expected |
|---|---|
| C-03 Non-root | `runAsNonRoot: true`, non-root UID |
| C-04 Read-only root FS | `readOnlyRootFilesystem: true` |
| C-09 No privilege escalation | `allowPrivilegeEscalation: false` |
| C-10 Capabilities dropped | `drop: ["ALL"]` |
| C-11 Resource limits | CPU and memory limits set |

```bash
kubectl get deployment flask -o json | jq '[.spec.template.spec.containers[] | {name, runAsNonRoot: .securityContext.runAsNonRoot, runAsUser: .securityContext.runAsUser}]' | tee "$E/c03-${PHASE}.json"

kubectl get deployment flask -o json | jq '[.spec.template.spec.containers[] | {name, readOnlyRootFilesystem: .securityContext.readOnlyRootFilesystem}]' | tee "$E/c04-${PHASE}.json"

kubectl get deployment flask -o json | jq '[.spec.template.spec.containers[] | {name, allowPrivilegeEscalation: .securityContext.allowPrivilegeEscalation}]' | tee "$E/c09-${PHASE}.json"

kubectl get deployment flask -o json | jq '[.spec.template.spec.containers[] | {name, capabilities: .securityContext.capabilities}]' | tee "$E/c10-${PHASE}.json"

kubectl get deployment flask -o json | jq '[.spec.template.spec.containers[] | {name, resources}]' | tee "$E/c11-${PHASE}.json"
```

> **Important:** the live Flask hardening comes from `manifests/flask-securitycontext-patch.yaml`, **not** from `manifests/flask-deployment.yaml` alone. That's why the Trivy config scan of the YAML flags Flask while the live checks above pass. If the cluster is rebuilt, apply the patch after the deployment, or these controls will fail.

### RBAC (C-05, C-12, C-13, plus 6 additional checks)

The README requires at least 8 `kubectl auth can-i` checks for `flask-app` and one other identity. Every check below is expected to return `no`.

```bash
{
echo "Date: $(date -Iseconds)"
for check in \
  "get secrets" "list secrets" "create deployments" "delete deployments" "create pods/exec"; do
  echo "flask-app: can-i $check (expected: no)"
  kubectl auth can-i $check --as=system:serviceaccount:default:flask-app
done
for check in "get secrets" "create deployments" "delete pods"; do
  echo "default: can-i $check (expected: no)"
  kubectl auth can-i $check --as=system:serviceaccount:default:default
done
} 2>&1 | tee "$E/rbac-checks-${PHASE}.txt"
```

C-05 is `get secrets` and C-13 is `create deployments` for `flask-app`.

**C-12: No automatic ServiceAccount token mount** (Baseline: Pass)

```bash
{
kubectl get serviceaccount flask-app -o json | jq '{automountServiceAccountToken}'
kubectl get pods -l app=flask -o json | jq '[.items[] | {pod: .metadata.name, tokenMountPaths: [.spec.containers[].volumeMounts[]? | select(.mountPath | startswith("/var/run/secrets/kubernetes.io/serviceaccount"))]}]'
} | tee "$E/c12-${PHASE}.txt"
```

Expected: `automountServiceAccountToken: false` and an empty `tokenMountPaths` for every Flask pod.

### Network (C-06, C-07)

**C-06: Default-deny ingress exists** (Baseline: Pass)

```bash
kubectl get networkpolicy default-deny-ingress -o yaml | tee "$E/c06-${PHASE}.yaml"
```

Expected: empty `podSelector: {}` and `policyTypes: [Ingress]`.

**C-07: Unauthorized pods can't reach the database** (Baseline: Pass)

Write the predictions **before** running the tests. That proves the result was expected and not just observed afterward.

```bash
{
echo "Date: $(date -Iseconds)"
echo "PREDICTIONS: nginx->db BLOCKED, db->flask BLOCKED, nginx->flask ALLOWED"
echo "--- Nginx -> PostgreSQL (expect BLOCKED)"
kubectl exec deployment/nginx -- nc -zvw3 db 5432
echo "Exit: $?"
echo "--- PostgreSQL -> Flask (expect BLOCKED)"
kubectl exec deployment/db -- nc -zvw3 flask 5000
echo "Exit: $?"
echo "--- Nginx -> Flask (expect ALLOWED)"
kubectl exec deployment/nginx -- nc -zvw3 flask 5000
echo "Exit: $?"
} 2>&1 | tee "$E/c07-${PHASE}.txt"
```

Check that the blocked results are **timeouts**, not DNS errors (`bad address`) or a missing `nc` command. Those fail too, but they don't prove the NetworkPolicy is working. The allowed test is the control group: if it also fails, the problem is the test, not the policy.

### Process (C-08, C-14)

**C-08: Changes to `main` require PRs and passing CI** (Baseline: Pass)

Capture the settings from the GitHub API so the evidence can be regenerated, instead of relying on a screenshot.

```bash
gh auth status
gh api repos/JakeBuroker/inet4031-team-3/rules/branches/main | tee "$E/c08-${PHASE}.json"
```

If the repo uses classic branch protection instead of rulesets, a repo admin runs:

```bash
gh api repos/JakeBuroker/inet4031-team-3/branches/main/protection | tee "$E/c08-${PHASE}.json"
```

Expected: a pull request is required, and the required status checks include `build-and-push`.

**C-14: Trivy runs on pull requests** (Baseline: Fail)

```bash
cp .github/workflows/ci.yml "$E/ci-${PHASE}.yml"
```

Pass requires all three: the workflow has a `pull_request` trigger, the Trivy job is **not** skipped on PRs (baseline `ci.yml` has `if: github.event_name != 'pull_request'` on `security-scan`), and a real PR run shows the scan executing. Save that run with `gh pr checks <number> | tee "$E/c14-pr-run.txt"`.

### Manifests (C-15)

**C-15: No unresolved HIGH/CRITICAL manifest misconfigurations** (Baseline: Fail)

```bash
trivy config --format json --output "$E/trivy-config-${PHASE}.json" manifests/
kube-score score manifests/*.yaml | tee "$E/kube-score-${PHASE}.txt"
~/cybersecurity-governance-venv/bin/checkov -d manifests --framework kubernetes -o json > "$E/checkov-${PHASE}.json"
```

kube-score and checkov exit non-zero when they find problems. That's expected. The report is the evidence. Any HIGH or CRITICAL finding that isn't fixed must have an entry in `risk-register.md`.

---

## 5. Remediation: C-01 image rebuild

The original Flask image had a CRITICAL vulnerability in `libbrotli1`. The Dockerfile in `week-2/app/` was changed to install the patched package and set readable file modes:

```dockerfile
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl libbrotli1 \
 && rm -rf /var/lib/apt/lists/*
COPY --chmod=644 app.py seed.py ./
```

`--chmod=644` is required because the Shared VM uses `umask 077`, which makes edited files mode 600. The non-root container user (UID 1000) couldn't read them, and the first deployment failed because of it.

### 5.1 Build

```bash
IMAGE="week-2-flask:team3-remediated-v2"
docker build --network=host -t "$IMAGE" week-2/app
```

`--network=host` is needed on the Shared VM because the default build network can't reach the package repositories.

### 5.2 Test before deploying

```bash
docker run --rm --read-only --user 1000 --entrypoint sh "$IMAGE" -c 'id && ls -l /app && test -r /app/app.py && test -r /app/seed.py && echo PASS'
```

Expected: `PASS`. This runs the image the same way the cluster does (read-only, UID 1000), so permission problems show up here, not in production.

```bash
trivy image --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 "$IMAGE"
```

Expected: exit code 0. Exit code 1 means a fixable CRITICAL is still present, so **do not deploy**.

### 5.3 Collect evidence

```bash
trivy image --format json --output "$E/trivy-image-after.json" "$IMAGE"
docker run --rm --entrypoint dpkg-query "$IMAGE" -W libbrotli1 | tee "$E/c01-package-after.txt"
```

Expected package version: `1.1.0-2+deb13u1` or later.

```bash
for phase in before after; do
  echo "$phase:"
  jq '[.Results[]?.Vulnerabilities[]? | select(.Severity=="HIGH" or .Severity=="CRITICAL")] | group_by(.Severity) | map({severity: .[0].Severity, count: length})' "$E/trivy-image-$phase.json"
done | tee "$E/trivy-image-comparison.txt"
```

### 5.4 Deploy

Run this only after the cluster, the Flask deployment, and the Week 7 security controls are in place.

```bash
k3d image import "$IMAGE" -c team3
kubectl --context k3d-team3 set image deployment/flask flask="$IMAGE"
kubectl --context k3d-team3 rollout status deployment/flask --timeout=120s
```

`k3d image import` copies the image from Docker into the k3d nodes. The cluster can't pull a locally built image any other way.

### 5.5 Verify

```bash
kubectl --context k3d-team3 get pods -l app=flask -o custom-columns=NAME:.metadata.name,IMAGE:.spec.containers[0].image,READY:.status.containerStatuses[0].ready | tee "$E/c01-deployment-after.txt"
kubectl --context k3d-team3 exec deployment/flask -- curl -fsS http://localhost:5000/health
kubectl --context k3d-team3 exec deployment/nginx -- wget -qO- http://flask:5000/health
```

Expected: every Flask pod shows the new image and `READY true`, and both health checks return `{"status":"ok"}`. Save both health outputs to `$E/c01-health-after.txt`.

---

## 6. Recording results

1. Run the checks in Section 4.
2. Open each new evidence file and confirm it shows the expected result. Don't mark a control Pass because a command ran. Mark it Pass because the output proves it.
3. Update the control's `status` and `evidence` path in `controls.csv`.
4. Never edit `controls-baseline.csv`. It's the "before" record.
5. Any control still Fail needs a matching entry in `risk-register.md`.
6. Commit the evidence and the `controls.csv` change on a branch and open a PR. Never push to `main`.

---

## 7. Recovery and troubleshooting

### Roll back a failed Flask deployment

```bash
kubectl --context k3d-team3 rollout undo deployment/flask
kubectl --context k3d-team3 rollout status deployment/flask --timeout=120s
kubectl --context k3d-team3 logs deployment/flask --previous
```

`rollout undo` returns to the previous ReplicaSet, the last image that worked. Read the logs from the failed container before trying another deploy, so you fix the cause instead of repeating the failure.

### Cluster nodes not `Ready` after a server restart

**Symptom:** the Team 3 server node fails to start, or nodes show `NotReady`.
**Seen on 2026-12-08:** the server node's IP conflicted with agent 0.
**Fix:**

```bash
k3d cluster stop team3
k3d cluster start team3
k3d cluster list
kubectl get nodes
```

Expected: all 3 nodes `Ready`. If they're still not ready, check `docker ps -a --filter name=k3d-team3` for containers that exited, and read their logs with `docker logs <container>`.

### Rebuilding the cluster from scratch

Reference only. Use this during the Week 13 rebuild, not on the running cluster.

```bash
k3d cluster create team3 --agents 2 --port "8083:80@loadbalancer" --k3s-arg "--disable=traefik@server:0" --subnet 100.97.3.0/24
```

The flags come from `ansible/roles/k3d-setup/tasks/main.yml`, which names the cluster `myapp`. The live cluster is `team3`. Before relying on this command, confirm the port and flags against the running cluster.
