**#ADR-001: Security Audit and Rebuild Plan#**
**Team:** INET 4031 Team 3 Consulting
**Client:** Harborlight Logistics
**Project:** StatusTracker Security Audit
**Specialization:** Cybersecurity and Governance
**Status:** Proposed

**##Specialization focus##**
Cybersecurity and Governance: assess the existing StatusTracker platform, remediate findings, verify controls and deliver repeatable audit evidence. Recovery is an additional demonstration of reproducibility.

**##Context##**
Harborlight's customer contract renewal is six weeks away, and an external auditor needs evidence that StatusTracker meets baseline CIS-style controls. Our team will build on the semester's incident-tracking application, Kubernetes configurations, CI/CD, monitoring and security hardening. The primary gap is repeatable security evidence, not a new application. No new paid services are allowed. Elena (Compliance Officer) needs audit evidence, Sam (Platform Lead) reviews technical controls, and Marcus (CTO) manages the budget. Assess only our own images, repository and cluster.

**##Decision##**
Our team will move from the Shared VM to locally managed Red Hat Enterprise Linux (RHEL) 9.8 VMs for development, security testing and the final demonstration. We will reuse Team 3's existing Flask, Nginx and PostgreSQL platform and deployment configurations wherever possible. We will confirm the Kubernetes distribution, deployment method and available RHEL entitlement during the environment checkpoint, without adding paid services. The team will confirm the applicable course rebuild and presentation requirements with the instructor.

Use a scanner-first approach: establish baseline reports with Trivy, Gitleaks, Checkov and kube-score, remediate findings, rescan, and test RBAC and NetworkPolicy behavior. Map results to controls and risks. Build a separate evidence collection script and a reproducible recovery procedure using existing infrastructure automation where practical.

During the demonstration, show the healthy application, intentionally remove selected application resources only in the isolated VM, run recovery automation, and retest functionality and controls. The exact teardown boundary will be confirmed after testing. Preserve backups and the original environment. Persistent data restoration is not claimed unless separately tested.

**##Alternatives considered##**
Assessment approach	Trade-off
Framework-first alone	Strong control coverage, but requires mapping requirements before baseline findings are known.
Scanner-first alone	Fast baseline, but findings alone do not prove compliance.
Evidence-pipeline alone	Repeatable reporting, but automation without validated controls may produce misleading evidence.
Choose a scanner-first baseline, map findings to controls, then automate validated evidence collection.

**##Deployment alternatives:##**

Alternative	Reason not selected
Continue using the Shared VM	Less control over configuration, testing and recovery.
Manual recovery	More configuration drift and less reproducible evidence.
Replace the platform with a new implementation	Adds migration effort and discards existing lab work.
Rationale
Reusing our existing platform limits scope and preserves the semester's work. Locally managed RHEL 9.8 VMs give us more control over testing and recovery and reduce dependence on shared resources. Automated scanning, documented tests and version-controlled recovery provide evidence the client can reproduce after the engagement.

**##Consequences and mitigation##**
Benefit	Trade-off and mitigation
Isolated development and testing	Local setup and configuration differences; standardize prerequisites and test on a fresh RHEL 9.8 VM.
Repeatable deployment	Automation may fail; rehearse and record rebuild gaps.
Improved audit visibility	Scanners miss issues or produce false positives; manually review and test controls.
No new paid services	Verify the RHEL entitlement and available resources; a single-server deployment is not high availability.
Infrastructure recovery	Persistent data could be lost; protect backups and verify restoration separately if included.
**##Mandatory acceptance criteria##**
At least 15 CIS-style controls in controls.csv, covering image, repository, workloads, RBAC, network and process. Each row must have an ID, description, Pass/Fail/Accepted Risk status and evidence path. Draft at least eight in Week 11.
Save image and manifest scan reports before and after remediation; reduce HIGH/CRITICAL image findings by at least one or explain why none can be fixed. Record remaining CRITICAL findings in the risk register.
Scan full Git history with Gitleaks; zero unresolved findings: rotate/remove genuine secrets and document false positives. Never publish secret values.
Save at least eight kubectl auth can-i checks across the application identity and another identity, and at least two tests demonstrating default-deny blocks unauthorized traffic, with matching predicted and actual outcomes. Use flask-app and another identity for the existing team stack; confirm the identities and default-deny policy after migration.
Record at least eight risks with likelihood and impact (1–5), score, named Harborlight owner and treatment; deliver three one-page policies and an evidence collection script that runs all required scans, saves results in a timestamped directory and completes in under five minutes. Save the measured execution time.
Save the environment checkpoint and tool versions (TOOL-VERSIONS.txt and requirements.txt for Python packages), draft QA tests, and track the five criteria as assigned project board issues. Complete RUNBOOK.md, ARCHITECTURE.md with a diagram and changes explained, the top-level README setup instructions, docs/qa-report-final.md and the team retrospective. Rebuild on a clean RHEL 9.8 VM using the repository instructions, record gaps in REBUILD-GAPS.md, fix them through pull requests and rerun the evidence collector to verify control statuses.
**##Additional demonstration (proposed)##**
In the final client presentation, run the evidence collector live, walk through one control and its evidence, compare before-and-after scans and explain one accepted risk. In addition, demonstrate application recovery and revalidate controls; record actual recovery time. The five-minute target applies only to the evidence collector. This demonstration complements rather than replaces mandatory track criteria.

**##References##**
[Team 3 Repository](https://github.com/JakeBuroker/inet4031-team-3)
[Cybersecurity and Governance track](https://github.com/INET4031-Labs/inet4031-track-cybersecurity-governance)
[Local VM reference (individual Ubuntu setup; adapt where applicable)](https://github.com/INET4031-Labs/inet4031-capstone-guide/blob/main/LOCAL-VM.md)
