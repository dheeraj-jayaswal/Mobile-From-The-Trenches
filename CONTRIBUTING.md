# Contributing

These are personal field notes, but corrections and additions from other practitioners are
genuinely welcome — mobile security moves fast and no one tracks every platform change alone.

## What's especially useful

- **Corrections** — a wrong MASVS/MASTG/MASWE ID, an outdated tool flag, a technique that a
  recent iOS/Android release changed or killed, a mis-cited CVE or ATT&CK ID.
- **Platform currency** — "this stopped working on iOS N / Android N", new OS defaults, new
  hardening that changes an attack.
- **Real-world incidents** — public, documented mobile breaches/CVEs that illustrate a surface.
- **Lab setups** — reproducible, legal practice targets.

## Ground rules

- **Authorized / legal only.** No content derived from unauthorized access to third-party
  production apps. No real client data, credentials, or identifying details.
- **Respect the fact discipline.** Label claims **Verified / Likely / Unverified** and grade
  finding evidence **VERIFIED / STRONG SIGNAL / WEAK SIGNAL / THEORETICAL** — keep the two
  scales separate. Don't assert a CVE/CVSS/ATT&CK/MASVS ID you haven't checked against a
  primary source.
- **Cite primary sources** — OWASP MAS (MASVS/MASTG/MASWE), MITRE ATT&CK for Mobile, Apple/
  Android security docs, vendor advisories — with version/date.
- **Match the page template** — At a glance → Start Here → taxonomy → Phase 1–3 → real-world →
  tooling → CVSS v4.0 (reasoned) → remediation → detection → platform notes → build-a-lab →
  checklist → FACT summary → references.

## How

Open an issue to discuss, or send a PR. Keep commands version-aware and flag anything that
should be validated in a lab before use on an engagement.
