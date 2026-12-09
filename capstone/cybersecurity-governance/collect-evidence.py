#!/usr/bin/env python3
"""Read-only Team 3 evidence collection using Python's standard library.

Run from the team repository: python3 capstone/cybersecurity-governance/collect-evidence.py
Exit 0 = collection completed (security findings may remain), 1 = incomplete or
prediction mismatch, 2 = prerequisite/setup error. Never edits controls.csv.
"""
import csv
import datetime as dt
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter

CONTEXT = "k3d-team3"
NAMESPACE = "default"
BUDGET_SECONDS = 280
RBAC_CASES = [
    ("flask-app", "get", "secrets"),
    ("flask-app", "create", "deployments"),
    ("flask-app", "list", "secrets"),
    ("flask-app", "delete", "deployments"),
    ("flask-app", "create", "pods/exec"),
    ("default", "get", "secrets"),
    ("default", "create", "deployments"),
    ("default", "delete", "pods"),
]


def timestamp():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def flask_settings(data):
    spec = data["spec"]
    pod = spec["template"]["spec"]
    return {"replicas": spec.get("replicas"),
            "serviceAccount": pod.get("serviceAccountName"),
            "automount": pod.get("automountServiceAccountToken"),
            "podSecurityContext": pod.get("securityContext", {}),
            "containers": [{k: c.get(k) for k in
                            ("name", "image", "securityContext", "resources")}
                           for c in pod["containers"]]}


def token_mounts(data):
    return [{"pod": p["metadata"]["name"],
             "tokenMounts": [m for c in p["spec"]["containers"]
                             for m in c.get("volumeMounts", [])
                             if m.get("mountPath", "").startswith(
                                 "/var/run/secrets/kubernetes.io/serviceaccount")]}
            for p in data["items"]]


class Collector:
    def __init__(self, root, out, budget=BUDGET_SECONDS):
        self.root, self.out = root, out
        self.deadline = time.monotonic() + budget
        self.started = time.monotonic()
        self.incomplete = False
        self.rows = []

    def record(self, name, code, status):
        self.rows.append((name, code, status))

    def run(self, name, command, limit=10, kind="normal", expected=None,
            transform=None):
        """Log prediction before execution. JSON transforms omit sensitive fields."""
        path = self.out / (name + ".log")
        with path.open("w") as log:
            log.write(timestamp() + "\nCommand: " + shlex.join(command) + "\n")
            if expected:
                log.write("Expected: " + expected + "\n")
            log.flush()
            remaining = self.deadline - time.monotonic()
            if remaining <= 0:
                self.record(name, 124, "NOT RUN: collection time budget exhausted")
                self.incomplete = True
                return None
            try:
                # No shell; on the RHEL host kill the process group on timeout.
                with subprocess.Popen(command, cwd=str(self.root),
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                      text=True, start_new_session=True) as proc:
                    try:
                        stdout, stderr = proc.communicate(timeout=min(limit, remaining))
                        code = proc.returncode
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        stdout, stderr = proc.communicate()
                        code = 124
                if transform:
                    # Never write the original deployment/pod JSON to disk.
                    if code == 0:
                        stdout = json.dumps(transform(json.loads(stdout)), indent=2)
                        (self.out / (name + ".json")).write_text(stdout + "\n")
                    else:
                        stdout = "Selected-field capture unavailable.\n"
                log.write("Actual:\n" + stdout + "\nStderr:\n" + stderr)
                log.write("\nExit code: " + str(code) + "\n")
                status = "command completed; review evidence"
                failed = False
                if kind == "deny":
                    failed = not (code == 1 and stdout.strip() == "no")
                    status = "matches predicted no" if not failed else "RBAC mismatch/error"
                elif kind == "blocked":
                    failed = code != 1
                    status = ("connection failed; inspect stderr/policy to establish cause"
                              if not failed else "blocked prediction mismatch/error")
                elif code == 1 and kind == "finding":
                    status = "scanner findings; review report"
                elif code != 0:
                    failed, status = True, "ERROR or timeout"
                if kind == "health" and code == 0:
                    failed = json.loads(stdout).get("status") != "ok"
                    status = "matches status ok" if not failed else "health mismatch"
                self.incomplete |= failed
                self.record(name, code, status)
                return stdout if code == 0 else None
            except (OSError, ValueError, KeyError, TypeError) as error:
                log.write("\nCapture error: " + str(error) + "\n")
                self.record(name, "ERROR", "capture/parse failed")
                self.incomplete = True
                return None

    def report_json(self, filename):
        try:
            return json.loads((self.out / filename).read_text())
        except (OSError, ValueError) as error:
            self.record(filename, "ERROR", "missing/invalid report: " + str(error))
            self.incomplete = True
            return None

    def finish(self):
        with (self.out / "collection-status.tsv").open("w", newline="") as file:
            writer = csv.writer(file, delimiter="\t")
            writer.writerow(["check", "exit_code", "classification"])
            writer.writerows(self.rows)
        elapsed = time.monotonic() - self.started
        summary = ("Elapsed seconds: %.2f\nCollection incomplete: %s\n" %
                   (elapsed, self.incomplete))
        summary += ("Review reports and predictions before updating controls.csv.\n"
                    "Collection success does not mean all controls pass or risks are accepted.\n"
                    "GitHub protection/workflow runs require separate review; ci-at-run.yml "
                    "records configuration only.\n")
        (self.out / "run-summary.txt").write_text(summary)
        print(summary + "Evidence folder: " + str(self.out))
        return int(self.incomplete)


def main():
    os.umask(0o077)
    missing = [t for t in ("git", "docker", "trivy", "gitleaks", "kubectl")
               if not shutil.which(t)]
    if missing:
        print("Missing prerequisites: " + ", ".join(missing), file=sys.stderr)
        return 2
    try:
        root = Path(subprocess.check_output(
            ["git", "-C", str(Path(__file__).resolve().parent),
             "rev-parse", "--show-toplevel"], text=True, timeout=5).strip())
        base = root / "capstone/cybersecurity-governance"
        out = Path(tempfile.mkdtemp(prefix=dt.datetime.now().astimezone().strftime(
            "%Y-%m-%d-%H%M%S-"), dir=str(base / "evidence")))
        c = Collector(root, out)
        image = os.environ.get("IMAGE", "week-2-flask:team3-remediated-v2")
        (out / "run-info.txt").write_text(
            timestamp() + "\nContext: " + CONTEXT + "\nNamespace: " + NAMESPACE +
            "\nImage: " + image + "\nRead-only capture; no build/deploy or control edits.\n")
        shutil.copyfile(base / "controls.csv", out / "controls-at-start.csv")
        shutil.copyfile(root / ".github/workflows/ci.yml", out / "ci-at-run.yml")
        c.run("git-commit", ["git", "rev-parse", "HEAD"])
        c.run("git-status", ["git", "status", "--short"])
        for name, args in [("trivy", ["--version"]), ("gitleaks", ["version"]),
                           ("kubectl", ["version", "--client"]), ("git", ["--version"])]:
            c.run("tool-" + name, [name] + args)
        c.run("image-identity", ["docker", "image", "inspect", "--format",
                                "{{.Id}} {{json .RepoTags}}", image])
        c.run("image-scan", ["trivy", "image", "--scanners", "vuln", "--timeout", "85s",
                            "--format", "json", "--output", str(out / "trivy-image.json"),
                            image], limit=90, kind="finding")
        c.run("manifest-scan", ["trivy", "config", "--format", "json", "--output",
                               str(out / "trivy-config.json"), "manifests"],
              limit=45, kind="finding")
        c.run("secrets-history", ["gitleaks", "git", "--redact", "--report-format", "json",
                                  "--report-path", str(out / "gitleaks-report.json"), "."],
              limit=60, kind="finding", expected="zero unresolved findings; review any findings")
        k = ["kubectl", "--context", CONTEXT, "-n", NAMESPACE]
        c.run("pods", k + ["get", "pods", "-l", "app in (flask,nginx,db)", "-o", "wide"])
        c.run("flask-settings", k + ["get", "deployment", "flask", "-o", "json"],
              transform=flask_settings)
        c.run("serviceaccount", k + ["get", "serviceaccount", "flask-app", "-o",
              'jsonpath={.automountServiceAccountToken}{"\\n"}'], expected="false")
        c.run("token-mounts", k + ["get", "pods", "-l", "app=flask", "-o", "json"],
              transform=token_mounts, expected="no ServiceAccount token mount paths")
        c.run("networkpolicies", k + ["get", "networkpolicy", "-o", "yaml"],
              expected="default-deny ingress with intended traffic allowed")
        for account, verb, resource in RBAC_CASES:
            c.run("rbac-" + "-".join((account, verb, resource.replace("/", "-"))),
                  k + ["auth", "can-i", verb, resource,
                       "--as=system:serviceaccount:default:" + account],
                  limit=8, kind="deny", expected="no (exit 1)")
        for name, deploy, host, port, kind in [
            ("blocked-nginx-db", "nginx", "db", "5432", "blocked"),
            ("blocked-db-flask", "db", "flask", "5000", "blocked"),
            ("allowed-nginx-flask", "nginx", "flask", "5000", "normal")]:
            c.run(name, k + ["exec", "deployment/" + deploy, "--", "nc", "-zvw3", host, port],
                  limit=8, kind=kind, expected="blocked" if kind == "blocked" else "allowed")
        c.run("allowed-flask-db", k + ["exec", "deployment/flask", "--", "python3", "-c",
              'import socket; s=socket.create_connection(("db",5432),3); s.close(); print("Connected")'],
              limit=8, expected="allowed")
        c.run("health-flask", k + ["exec", "deployment/flask", "--", "curl", "--max-time", "5",
              "-fsS", "http://localhost:5000/health"], limit=8, kind="health", expected='{"status":"ok"}')
        c.run("health-nginx-flask", k + ["exec", "deployment/nginx", "--", "wget", "-T", "5",
              "-qO-", "http://flask:5000/health"], limit=8, kind="health", expected='{"status":"ok"}')
        # Supplementary tools come after core checks so they cannot consume their time budget.
        if shutil.which("kube-score"):
            c.run("tool-kube-score", ["kube-score", "version"])
            c.run("kube-score", ["kube-score", "score"] +
                  [str(p) for p in sorted((root / "manifests").glob("*deployment.yaml"))],
                  limit=15, kind="finding")
        else:
            c.record("kube-score", "NA", "not available; supplementary scan not run")
        venv = Path.home() / "cybersecurity-governance-venv/bin"
        if os.access(str(venv / "checkov"), os.X_OK):
            c.run("tool-checkov", [str(venv / "checkov"), "--version"])
            c.run("checkov", [str(venv / "checkov"), "-d", "manifests", "--framework",
                  "kubernetes", "--quiet", "--compact", "--output", "json"], limit=25, kind="finding")
            c.run("python-packages", [str(venv / "pip"), "freeze"])
        else:
            c.record("checkov", "NA", "venv not available; supplementary scan not run")
        image_report = c.report_json("trivy-image.json")
        config_report = c.report_json("trivy-config.json")
        c.report_json("gitleaks-report.json")
        try:
            if image_report is not None:
                counts = Counter(v["Severity"] for r in image_report["Results"]
                                 for v in r.get("Vulnerabilities", [])
                                 if v["Severity"] in ("HIGH", "CRITICAL"))
                (out / "image-counts.json").write_text(json.dumps(
                    {"HIGH": counts["HIGH"], "CRITICAL": counts["CRITICAL"]}, indent=2) + "\n")
            if config_report is not None:
                findings = [{k: m.get(k) for k in ("ID", "Severity", "Title", "Message")}
                            for r in config_report["Results"] for m in r.get("Misconfigurations", [])
                            if m["Severity"] in ("HIGH", "CRITICAL")]
                (out / "config-high-critical.json").write_text(json.dumps(findings, indent=2) + "\n")
        except (KeyError, TypeError, ValueError) as error:
            c.incomplete = True
            c.record("report-summary", "ERROR", "unexpected report format: " + str(error))
        return c.finish()
    except (OSError, subprocess.SubprocessError) as error:
        print("Setup/collection error: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
