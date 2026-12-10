StatusTracker Security Audit — Architecture
Team: INET 4031 Team 3
Client: Harborlight Logistics
Track: Cybersecurity and Governance
Status: Draft — local VM implementation pending verification

1. Overview
Harborlight Logistics needs to provide security evidence for an upcoming contract renewal. StatusTracker already has security controls, but the client needs a way to test those controls and document the results for an auditor.

Our capstone builds on the existing StatusTracker application. We are adding security assessments, control testing, evidence collection, and a repeatable rebuild process using our own repository and environment.

2. System architecture
The diagram shows the existing Team 3 application design and the proposed capstone additions on an isolated local VM. The final Kubernetes distribution, deployment method, and component names must match the demo team's implementation.


<img width="950" height="1042" alt="image" src="https://github.com/user-attachments/assets/ecfc4798-b7eb-457a-af90-2b077052a347" />



3. Infrastructure and application
Component	Purpose
Local Ubuntu VM	Isolated environment for the proposed demonstration and rebuild.
Kubernetes	Runs and manages application workloads. Confirm the actual distribution and deployment configuration.
Nginx	Reverse proxy in the existing team design.
Flask	Runs the StatusTracker web application.
PostgreSQL	Stores application data.
Prometheus	Monitors application and cluster health through configured metrics targets.
GitHub	Stores source code, configuration, automation and documentation.
4. Security and governance additions
The following tools and tests are planned for the capstone. Confirm installation, scan targets and results with the demo team before changing this document to final status.

Tool or control	Purpose
Trivy	Assess container image vulnerabilities and configuration findings.
Checkov	Check infrastructure and deployment configurations.
Gitleaks	Check repository history for exposed secrets.
kube-score	Evaluate Kubernetes workload configuration.
RBAC	Limit Kubernetes API permissions and verify the application identity's access.
NetworkPolicy	Restrict workload traffic; test the rules actually deployed.
Evidence collection script	Save repeatable, timestamped scan and test reports.
Scan and test outputs support controls.csv and risk-register.md. The policies describe the security rules that the control matrix checks. Only verified findings and redacted evidence should be included.

5. CI/CD and rebuild
GitHub holds the application source, infrastructure configuration and deployment scripts. GitHub Actions provides CI checks. The demo team must confirm which build, test and security checks run automatically, which checks block changes, and how deployment is triggered on the local VM. The diagram therefore shows CI and deployment separately rather than claiming an automated deployment that has not been verified.

The rebuild will use the repository and documented setup instructions to recreate the demonstration environment. After rebuilding, we will repeat the environment checkpoint, application health checks and security tests, and collect new evidence. Setup and recovery steps belong in RUNBOOK.md and the repository README. Rebuild issues belong in REBUILD-GAPS.md.

6. Limitations and final checks
The proposed single-VM setup is not a high-availability environment. Scans do not establish that every vulnerability has been found. Recreating workloads does not by itself prove database backup restoration.

Before final submission, verify:

Local VM OS, Kubernetes distribution, application components and deployment commands.
Actual service accounts, network policies and monitoring targets. The course's individual local VM setup differs from the original team stack.
Installed security tools, evidence collector paths and actual CI/CD workflow.
Instructor-approved teardown scope and successful rebuild evidence.
References
Team 3 repository
Cybersecurity and Governance track
Local VM guide
