# Security & Responsible Use

This repository contains **educational offensive-security notes** on mobile application
security. It exists to help authorized testers and defenders understand how mobile apps are
attacked and how to defend them.

## Responsible use

- Everything here assumes an **authorized engagement with defined scope**, or apps and devices
  you **own**.
- Reverse engineering, runtime instrumentation, certificate-pinning bypass, and extraction of
  data from an app may breach the app's terms of service, platform policy, or local law when
  done against software you do not own or are not contracted to test.
- Build your own test apps, or use intentionally vulnerable targets (see each page's
  *Build-a-Lab* section), rather than practising on production apps that are out of scope.

## No live secrets, no real targets

- No real credentials, API keys, tokens, customer data, or client-identifying information
  appears in this repository. Any keys, package names, or endpoints shown are **placeholders**.
- If you believe something here inadvertently exposes sensitive or client-identifying
  information, please report it (see below) so it can be removed.

## Reporting an issue with this repository

If you find a factual error, an unsafe instruction, or accidentally-published sensitive
content in these notes, open an issue or contact the maintainer directly. Please do **not**
include live exploit details against third-party production apps in a public issue.

## Accuracy

These notes follow a strict fact-labelling discipline (**Verified / Likely / Unverified**) and
separate factual confidence from finding-evidence grading (**VERIFIED / STRONG SIGNAL /
WEAK SIGNAL / THEORETICAL**). Standards versions and technique IDs change — always confirm
against the primary source (OWASP MAS, MITRE ATT&CK, vendor docs) before using a citation in a
client deliverable.
