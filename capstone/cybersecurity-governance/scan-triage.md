# Remaining scan findings — Week 12 triage

Reviewed 2026-12-08 from saved scan JSON; no new scan or vulnerability validation was performed on this workstation. Finding IDs, severity and fixes below are scanner-reported evidence, not independently verified advisories. Scan counts are finding instances, not unique CVEs.

## Image

The Dec 3 baseline has 1 CRITICAL + 129 HIGH (130 total). The Dec 8 final scan at 16:36:41 -06:00 has 0 CRITICAL + 67 HIGH (67 total), a reduction of 63/130 = 48.46%. All severities were counted directly from the saved JSON. The after image is `week-2-flask:team3-remediated-v2`, image ID `sha256:b22dca126e55bcb3e18c9f09ee508426e32b3ac4cbcd3564f24f03f327c69026`.

`image-high-triage.csv` inventories every remaining HIGH occurrence, including package, installed version, reported fixed version, treatment and risk mapping. There are 16 fixable instances (14 OS and 2 Python) and 51 with no fixed version reported. No remaining CRITICAL exists in this saved image scan. This does not establish that every image or the current host is free of critical issues.

Fixable OS instances: apt/libapt-pkg7.0, libpcre2-8-0, libssl3t64/openssl/openssl-provider-legacy, libzstd1 and zlib1g. Python instances: jaraco.context and wheel. Treat as open mitigation work; assess exposure and compatibility before updates. No-fix findings remain open for monitoring and cast-owner disposition; absence of a fixed version is not an acceptance decision. See R-02–R-04.

`trivy-image-attempt1.json` records 60 HIGH and zero CRITICAL but is an intermediate attempt, not the deployed final result. Retain it without substituting it for the final 67-HIGH scan. Package sets and vulnerability data can differ between builds; the saved evidence alone does not establish the reason for that difference.

## Manifest configuration

`trivy-config-before.json` contains six HIGH and zero CRITICAL misconfiguration instances. `trivy-config-high-findings.txt` preserves their details:

| File | ID | Location | Treatment | Risk |
|---|---|---|---|---|
| flask-deployment.yaml | KSV-0014 | container line 24 | Open: reconcile source with live read-only control | R-05 |
| flask-deployment.yaml | KSV-0118 | container line 24 | Open: explicitly preserve live security context in future rebuild source | R-05 |
| flask-deployment.yaml | KSV-0118 | deployment line 22 | Open: reconcile source/live non-root control | R-05 |
| nginx-deployment.yaml | KSV-0014 | container line 26 | Open: evaluate writable paths before read-only change | R-06 |
| nginx-deployment.yaml | KSV-0118 | container line 26 | Open: evaluate explicit security context | R-06 |
| nginx-deployment.yaml | KSV-0118 | deployment line 24 | Open: evaluate non-root compatibility | R-06 |

The Dec 3 live Flask evidence records readOnlyRootFilesystem=true, runAsNonRoot=true, runAsUser=1000, allowPrivilegeEscalation=false and capabilities.drop=ALL. That evidence supports the live controls, but does not clear the findings in scanned repository manifests or demonstrate a clean rebuild. C-15 remains Fail. No after-config scan is claimed; no manifests were changed.
