# RUNBOOK: Cybersecurity and Governance (Team 3)

This runbook explains how to delete and rebuild our application from GitHub, apply security controls, collect evidence, and demonstrate the completed capstone.

## Before You Start

- **Empty or new VM?** Start at Step 1. Steps 9–11 only work after the environment is built.
- **Demo?** Follow the [Final Presentation](#final-presentation) section. It tells you which steps to run and in what order.
- Do not use sudo, run Ansible playbooks, or execute OpenTofu plan/apply on the Shared VM.
- Run the steps below in order, in **one terminal**. If you open a new terminal or reconnect over SSH, re-run the variables in Step 1.

---

## Step 0: Delete the Existing Environment (demo VM only)

Use this only on your own demo VM, never on the Shared VM. It deletes every cluster and container on the machine.

Preview what will be deleted:

```bash
sudo bash ~/inet4031-capstone-guide/scripts/reset-lab-vm.sh
```

Delete it:

```bash
sudo bash ~/inet4031-capstone-guide/scripts/reset-lab-vm.sh --yes
```

Confirm the environment is gone:

```bash
k3d cluster list
docker ps -a
```

Expected: both lists are empty.

The reset deletes clusters, containers, volumes, locally built images, the Python venv, and `~/.kube`. It keeps installed tools and repo folders named `~/inet4031-*`.

If the guide repo is missing, clone it first:

```bash
git clone https://github.com/INET4031-Labs/inet4031-capstone-guide.git ~/inet4031-capstone-guide
```

---

## Step 1: Clone the Repository

```bash
git clone https://github.com/JakeBuroker/inet4031-team-3.git
cd inet4031-team-3
```

If `~/inet4031-team-3` already exists, update it instead:

```bash
cd ~/inet4031-team-3
git switch main
git pull
```

Verify the branch:

```bash
git branch --show-current
git rev-parse HEAD
```

Set the variables used throughout this runbook:

```bash
CAP=capstone/cybersecurity-governance
E="$CAP/evidence"
export IMAGE=week-2-flask:team3-remediated-v2
```

- `CAP`: location of our capstone files.
- `E`: location of our security evidence.
- `IMAGE`: our remediated Flask image.

Run the remaining commands from the repository root.

### Verify tools

```bash
docker --version
docker compose version
k3d version
kubectl version --client
helm version --short
python3 --version
trivy --version
gitleaks version
jq --version
git --version
```

Each command should return a version. Record any missing tools in the rebuild gap log.

---

## Step 2: Generate Database Credentials

Create fresh credentials for the rebuilt application:

```bash
umask 077
DB_PASSWORD=$(python3 -c 'import secrets; print(secrets.token_hex(24))')
cat > week-2/.env <<EOF
POSTGRES_DB=statustracker
POSTGRES_USER=statustracker
POSTGRES_PASSWORD=$DB_PASSWORD
HOST_PORT=8083
EOF
unset DB_PASSWORD
```

The `.env` file contains our local database credentials and must never be committed to GitHub.

---

## Step 3: Build the Flask Image

```bash
docker build --network=host -t "$IMAGE" week-2/app
```

Host networking allows Docker to access package repositories on the Shared VM.

Verify that the non-root user can read the application files:

```bash
docker run --rm --read-only --user 1000 --entrypoint sh "$IMAGE" -c 'test -r /app/app.py && test -r /app/seed.py && echo PASS'
```

Expected: `PASS`.

---

## Step 4: Start Docker Compose

Tag the image for Docker Compose:

```bash
docker tag "$IMAGE" team3-compose-flask:latest
```

Start the application:

```bash
docker compose -p team3-compose --env-file week-2/.env -f week-2/docker-compose.yml up -d --no-build --wait --wait-timeout 180
```

Verify the application:

```bash
docker compose -p team3-compose --env-file week-2/.env -f week-2/docker-compose.yml ps
curl -fsS http://localhost:8083/health
```

Expected: all three services are running and the health endpoint returns `{"status":"ok"}`.

---

## Step 5: Create the Kubernetes Cluster

Check that a Team 3 cluster does not already exist:

```bash
k3d cluster list
```

Create the cluster:

```bash
k3d cluster create team3 --agents 2 --port "8093:80@loadbalancer" --k3s-arg "--disable=traefik@server:0" --subnet 100.97.3.0/24
```

Select the cluster:

```bash
kubectl config use-context k3d-team3
kubectl config set-context --current --namespace=default
```

Wait for the nodes:

```bash
kubectl wait --for=condition=Ready nodes --all --timeout=180s
kubectl get nodes
```

Expected: three nodes with `Ready` status.

If this times out with `TLS handshake timeout`, see [Troubleshooting](#kubectl-tls-handshake-timeout).

Import the Flask image into Kubernetes:

```bash
k3d image import "$IMAGE" -c team3
```

---

## Step 6: Deploy the Application

### 6.1 Create Kubernetes Secrets

Use the database credentials generated in Step 2.

```bash
DB_PASSWORD=$(sed -n 's/^POSTGRES_PASSWORD=//p' week-2/.env)
DB_ENV=$(mktemp)
FLASK_ENV=$(mktemp)
grep '^POSTGRES_' week-2/.env > "$DB_ENV"
grep '^POSTGRES_' week-2/.env > "$FLASK_ENV"
printf 'DATABASE_URL=postgresql://statustracker:%s@db:5432/statustracker\n' "$DB_PASSWORD" >> "$FLASK_ENV"
kubectl create secret generic db-credentials --from-env-file="$DB_ENV"
kubectl create secret generic flask-credentials --from-env-file="$FLASK_ENV"
rm -f "$DB_ENV" "$FLASK_ENV"
unset DB_PASSWORD
```

Do not display Secret values or save them in evidence files.

### 6.2 Deploy PostgreSQL

```bash
kubectl apply -f manifests/db-data-persistentvolumeclaim.yaml
kubectl apply -f manifests/db-service.yaml
kubectl apply -f manifests/db-deployment.yaml
kubectl rollout status deployment/db --timeout=180s
```

Verify that PostgreSQL is ready:

```bash
kubectl exec deployment/db -- sh -c 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

Expected: `accepting connections`. Repeat the check if PostgreSQL is still initializing.

### 6.3 Deploy Flask

```bash
kubectl apply -f manifests/flask-service.yaml
kubectl set image --local -f manifests/flask-deployment.yaml flask="$IMAGE" -o yaml | kubectl apply -f -
kubectl rollout status deployment/flask --timeout=180s
```

Flask automatically initializes the database schema when it starts.

### 6.4 Deploy Nginx

```bash
kubectl apply -f manifests/nginx-cm0-configmap.yaml
kubectl apply -f manifests/nginx-service.yaml
kubectl apply -f manifests/nginx-deployment.yaml
kubectl rollout status deployment/nginx --timeout=180s
```

Do not apply the entire manifests directory at once. It contains individual patches and Secret manifests.

---

## Step 7: Apply Security Controls

### 7.1 Apply RBAC

```bash
kubectl apply -f manifests/flask-serviceaccount.yaml
kubectl apply -f manifests/flask-role.yaml
kubectl apply -f manifests/flask-rolebinding.yaml
kubectl set serviceaccount deployment flask flask-app
```

This gives Flask its own restricted ServiceAccount.

### 7.2 Apply SecurityContext

```bash
kubectl patch deployment flask --patch-file manifests/flask-securitycontext-patch.yaml
kubectl scale deployment/flask --replicas=2
kubectl rollout status deployment/flask --timeout=180s
```

This restores our Flask security settings and two replicas.

### 7.3 Apply NetworkPolicies

```bash
kubectl apply -f manifests/default-deny.yaml
kubectl apply -f manifests/allow-nginx-to-flask.yaml
kubectl apply -f manifests/allow-flask-to-postgres.yaml
kubectl apply -f manifests/allow-ingress-to-nginx.yaml
kubectl apply -f manifests/allow-prometheus-to-flask.yaml
```

These policies restrict communication between application components.

---

## Step 8: Restore Prometheus

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install prometheus prometheus-community/prometheus --version 29.35.0 --namespace monitoring --create-namespace -f week-5/prometheus-values.yaml --wait --timeout 5m
```

If the chart download fails, install from the copy saved on the VM instead:

```bash
helm upgrade --install prometheus /opt/inet4031/charts/prometheus-29.35.0.tgz --namespace monitoring --create-namespace -f week-5/prometheus-values.yaml --wait --timeout 5m
```

Verify that the monitoring pods are running:

```bash
kubectl get pods -n monitoring
```

Open a second terminal and run:

```bash
kubectl --context k3d-team3 port-forward -n monitoring svc/prometheus-server 9093:80
```

In the original terminal, run:

```bash
PROM_URL=http://localhost:9093 bash week-5/pq.sh 'up'
```

Expected: Prometheus returns metric results. If no results appear immediately, repeat the query after Prometheus has scraped its targets.

Press Ctrl+C in the second terminal when finished.

---

## Step 9: Verify the Rebuilt Environment

```bash
kubectl get nodes
kubectl get pods
kubectl get pods -n monitoring
kubectl get networkpolicy
kubectl get serviceaccount flask-app
curl -fsS http://localhost:8083/health
curl -fsS http://localhost:8093/health
curl -fsS http://localhost:8093/incidents
```

Expected:

- Three Kubernetes nodes are `Ready`.
- Two Flask pods are running and ready.
- Nginx and PostgreSQL are running.
- Prometheus pods are running.
- Five NetworkPolicies exist.
- The `flask-app` ServiceAccount exists.
- Both health endpoints return `{"status":"ok"}`.
- The incidents endpoint returns valid JSON.

Port 8083 is the Docker Compose application. Port 8093 is the Kubernetes application.

### Save a test incident

```bash
curl -fsS -X POST -H 'Content-Type: application/json' -d '{"title":"Rebuild test","status":"open","description":"Saved after rebuild"}' http://localhost:8093/incidents
curl -fsS http://localhost:8093/incidents
```

Expected: the first command returns the new incident. The second shows it in the list, which proves the app can write to and read from the database.

Do not continue until the environment is healthy.

---

## Step 10: Collect Security Evidence

Download the Trivy vulnerability database on the VM host:

```bash
trivy image --download-db-only
```

Run our evidence collection script:

```bash
python3 "$CAP/collect-evidence.py"
```

The script automatically performs our security scans, RBAC checks, NetworkPolicy tests and application health checks. It saves the results in a new timestamped evidence folder.

Locate the new folder:

```bash
LATEST=$(find "$E" -maxdepth 1 -type d -name '20*' | sort | tail -n 1)
echo "$LATEST"
```

Confirm that this is the folder printed by the script.

Review the results:

```bash
cat "$LATEST/run-summary.txt"
cat "$LATEST/collection-status.tsv"
cat "$LATEST/image-counts.json"
```

Expected:

- Execution time under five minutes.
- `Collection incomplete: False`.
- All eight RBAC predictions match.
- NetworkPolicy results match predictions.
- Application health checks succeed.

Our original execution took 12.52 seconds.

Successful evidence collection does not automatically mean every security control passes.

---

## Step 11: Verify the 15 Security Controls

### Image vulnerabilities (C-01)

```bash
cat "$LATEST/image-counts.json"
jq '[.Results[]?.Vulnerabilities[]? | select(.Severity == "CRITICAL" and ((.FixedVersion // "") != ""))] | length' "$LATEST/trivy-image.json"
```

Expected: zero fixable CRITICAL vulnerabilities.

Our original remediated image contained 67 HIGH and zero CRITICAL findings. New scan counts may differ as vulnerability databases change.

### Repository secrets (C-02)

```bash
jq 'length' "$LATEST/gitleaks-report.json"
cat "$E/gitleaks-triage.md"
```

Expected: zero unresolved findings.

Our previous scan identified six false positives involving public Python signing-key fingerprints. Review any new findings before marking this control Pass.

### Flask container settings (C-03, C-04, C-09, C-10, C-11)

```bash
cat "$LATEST/flask-settings.json"
```

| Control | Expected result |
|---|---|
| C-03 | `runAsNonRoot: true`; `runAsUser: 1000` |
| C-04 | `readOnlyRootFilesystem: true` |
| C-09 | `allowPrivilegeEscalation: false` |
| C-10 | `capabilities.drop: ["ALL"]` |
| C-11 | CPU and memory limits configured |

### Permissions (C-05, C-13)

```bash
grep '^rbac-' "$LATEST/collection-status.tsv"
```

Expected: all eight checks match the predicted `no` response.

### ServiceAccount token mounting (C-12)

```bash
kubectl get serviceaccount flask-app -o jsonpath='{.automountServiceAccountToken}{"\n"}'
cat "$LATEST/token-mounts.json"
```

Expected: `false` and no ServiceAccount token mounts.

### NetworkPolicies (C-06, C-07)

```bash
kubectl get networkpolicy default-deny-ingress -o yaml
cat "$LATEST/blocked-nginx-db.log"
cat "$LATEST/blocked-db-flask.log"
cat "$LATEST/allowed-nginx-flask.log"
cat "$LATEST/allowed-flask-db.log"
```

| Connection | Prediction |
|---|---|
| Nginx to PostgreSQL | Blocked |
| PostgreSQL to Flask | Blocked |
| Nginx to Flask | Allowed |
| Flask to PostgreSQL | Allowed |

The default-deny policy should apply to all pods in the default namespace. Blocked connection failures must not be caused by missing commands or DNS errors.

### GitHub settings (C-08, C-14)

In GitHub, verify that changes to `main` require a pull request and passing required CI checks.

Review the CI configuration:

```bash
cat .github/workflows/ci.yml
```

Check the actual GitHub Actions runs to determine whether Trivy executes on pull requests.

### Manifest scanning (C-15)

```bash
cat "$LATEST/config-high-critical.json"
```

Our original scan contained six HIGH findings and zero CRITICAL findings.

### Review the control matrix

```bash
cat "$CAP/controls.csv"
```

Our historical result is 13 Pass and 2 Fail. C-14 and C-15 remain Fail and are addressed in the risk register.

Compare the new evidence against the control matrix. Update any statuses and evidence references that need changing.

---

## Step 12: Record Rebuild Gaps

Record every missing instruction, failed command or unexpected result in:

```
capstone/cybersecurity-governance/REBUILD-GAPS.md
```

For each gap, use the course template to record:

- The failed step.
- What happened.
- The cause.
- How it was corrected.
- The result after retesting.

Update the README or RUNBOOK with the necessary corrections.

### Preserve the evidence

Review the generated evidence files for sensitive information before committing them.

Create a branch from the latest `main` (use a new branch name each time, so the PR never undoes teammates' newer work):

```bash
git switch main
git pull
git switch -c capstone/rebuild-evidence-$(date +%Y%m%d)
```

Add the reviewed evidence:

```bash
git add -- "$LATEST"
git add -f -- "$LATEST"/rbac-*.log
git add -f -- "$LATEST"/blocked-*.log
git add -f -- "$LATEST"/allowed-*.log
git add -f -- "$LATEST"/secrets-history.log
git add -f -- "$LATEST"/image-scan.log
git add -f -- "$LATEST"/manifest-scan.log
git add -f -- "$LATEST"/image-identity.log
git add -f -- "$LATEST"/serviceaccount.log
git add -f -- "$LATEST"/networkpolicies.log
git add -f -- "$LATEST"/git-commit.log
git add -f -- "$LATEST"/health-*.log
```

The `-f` option is necessary because our `.gitignore` excludes `.log` files.

Add the completed gap log:

```bash
git add "$CAP/REBUILD-GAPS.md"
git status --short
```

Review the staged files. Include any corrected documentation and control matrix updates before committing.

```bash
git commit -m "Document clean rebuild and verification results"
git push -u origin HEAD
```

Open a pull request into `main`. Do not overwrite the original before-and-after security reports.

---

## Troubleshooting

Only use these commands when something fails.

### Variables are empty (`Image ''`, missing paths)

Variables are lost when you open a new terminal or reconnect over SSH. Re-run them:

```bash
cd ~/inet4031-team-3
CAP=capstone/cybersecurity-governance
E="$CAP/evidence"
export IMAGE=week-2-flask:team3-remediated-v2
```

### kubectl: TLS handshake timeout

**Cause:** the cluster subnet `100.97.3.0/24` is inside the `100.64.0.0/10` range that Tailscale uses. If Tailscale is installed, its firewall drops the cluster's replies.

Check:

```bash
ip link show tailscale0
```

If Tailscale is present, either remove it (only from a connection that does **not** go through Tailscale) or recreate the cluster with a different subnet:

```bash
k3d cluster delete team3
k3d cluster create team3 --agents 2 --port "8093:80@loadbalancer" --k3s-arg "--disable=traefik@server:0" --subnet 172.30.3.0/24
```

### Kubernetes nodes are not Ready

```bash
k3d cluster stop team3
k3d cluster start team3
kubectl get nodes
```

This previously resolved a Team 3 node IP conflict.

### Port 8083 refuses connections after a Docker restart

Restarting Docker stops the Compose stack. Start it again:

```bash
docker compose -p team3-compose --env-file week-2/.env -f week-2/docker-compose.yml up -d --no-build --wait --wait-timeout 180
```

### Flask is not running

```bash
kubectl get pods
kubectl describe deployment flask
kubectl logs deployment/flask
```

Check the image, database connection and security settings.

If an update broke a previously working deployment:

```bash
kubectl rollout undo deployment/flask
kubectl rollout status deployment/flask
```

### Docker Compose is not working

```bash
docker compose -p team3-compose --env-file week-2/.env -f week-2/docker-compose.yml ps
docker compose -p team3-compose --env-file week-2/.env -f week-2/docker-compose.yml logs --tail=50
```

Identify the failing service. Do not commit logs containing credentials.

---

## Final Presentation

Target duration: 15–20 minutes. Start with the environment already built and running.

Set the variables first:

```bash
cd ~/inet4031-team-3
CAP=capstone/cybersecurity-governance
E="$CAP/evidence"
export IMAGE=week-2-flask:team3-remediated-v2
kubectl config use-context k3d-team3
```

| Order | Demo step | Runbook step | Time |
|---|---|---|---|
| 1 | Show the environment is healthy | Step 9 | 2 min |
| 2 | Show the solution works: run the evidence collector, walk through C-05, show before/after remediation | Step 10 + talking points below | 3 min |
| 3 | Delete the environment | Step 0 | 1 min |
| 4 | Rebuild from GitHub | Steps 1–8 | 8 min |
| 5 | Show the environment is healthy again | Step 9 | 1 min |
| 6 | Show the solution works again: run the evidence collector | Step 10 | 2 min |
| 7 | Explain an accepted risk and the rebuild gaps (while things run) | Talking points below | 2 min |
| 8 | Delete the environment for the next team | Step 0 | 1 min |

### Talking points

**Architecture.** Explain the three-tier application, the Kubernetes cluster, and the security controls. Show the diagram in `ARCHITECTURE.md`.

**One security control (C-05).**

```bash
grep '^C-05,' "$CAP/controls.csv"
cat "$E/rbac-controls.txt"
kubectl auth can-i get secrets --as=system:serviceaccount:default:flask-app
```

Explain why `no` is a passing result.

**Before-and-after remediation.**

```bash
cat "$E/trivy-image-comparison.txt"
```

| Severity | Before | After |
|---|---|---|
| CRITICAL | 1 | 0 |
| HIGH | 129 | 67 |
| Total | 130 | 67 |

Our recorded remediation reduced HIGH and CRITICAL findings by 48.5%. Explain that we updated the vulnerable `libbrotli1` package and corrected file permissions so Flask could run as a non-root user.

**Accepted risk.**

```bash
grep 'R-04' "$CAP/risk-register.md"
```

Discuss the remaining HIGH vulnerabilities without reported fixes, the existing security controls, and the proposed temporary acceptance. Document the actual risk acceptance decision before presenting it as accepted.

**Rebuild gaps.**

```bash
cat "$CAP/REBUILD-GAPS.md"
```

Explain what failed during the practice rebuild, how it was corrected, and how the correction was verified.
