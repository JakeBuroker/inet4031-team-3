# Access Control Policy

**Organization:** Harborlight Logistics  
**Application:** StatusTracker

## Purpose

This policy is intended to prevent unauthorized access to StatusTracker. Users and application components should only have access to the resources they need to perform their tasks.

## Scope

This policy applies to the Platform Team, Kubernetes workloads, ServiceAccounts, and network communication within the StatusTracker environment.

## Policy Statements

- Users and ServiceAccounts must follow the principle of least privilege.
- The Flask ServiceAccount must not have permission to read Secrets or create Deployments.
- Application pods must have automatic ServiceAccount token mounting disabled unless it is needed.
- NetworkPolicies must restrict unauthorized incoming traffic to application pods.
- Only authorized workloads must be allowed to access the PostgreSQL database.
- Changes to access permissions must go through a pull request and pass the required CI checks.

## Roles and Responsibilities

- Elena Brandt (Compliance Officer) is responsible for reviewing access control evidence.
- Sam Whitfield (Platform Team Lead) is responsible for maintaining access permissions and network restrictions. The Platform Team is responsible for following these rules.
- Marcus Reyes (CTO) reviews significant risks related to access control.

## Compliance Verification

The following controls in `controls.csv` are used to check compliance:

- C-05: ServiceAccount access to Secrets
- C-06: Default-deny ingress policy
- C-07: Unauthorized database access
- C-08: Pull request and CI requirements
- C-12: ServiceAccount token mounting
- C-13: ServiceAccount permission to create Deployments

Compliance is checked through RBAC tests, NetworkPolicy tests, configuration reviews, and GitHub branch protection settings.

## Exceptions

Any exception must be brought to Sam Whitfield for review with Elena Brandt. Approved exceptions must be recorded in `risk-register.md` along with the reason, risk score, owner, and treatment plan.
