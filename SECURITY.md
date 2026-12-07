# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

Only the current 0.1.x release line is supported with security fixes. Older
versions, if any are ever released, will not receive security updates.

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

If you find a security vulnerability in `reel-beatsync`, report it privately using
either of these routes:

1. **GitHub Security Advisories (preferred):** on the repository page, go to
   **Security → Report a vulnerability** to open a private advisory.
2. **Email:** namankumarchotia@gmail.com — include "SECURITY" and the
   repository name (`reel-beatsync`) in the subject line.

Please include as much detail as you can: what the issue is, where it is
( file and line, or steps to reproduce), what versions are affected, and the
impact you think it has. A minimal reproduction is very helpful.

## Response

This project is maintained by a single maintainer on a best-effort basis.
There is no guaranteed response time or SLA. Reports are reviewed as quickly
as possible; you can expect an acknowledgement once the report has been
seen, and updates as a fix is investigated. If a report is not acknowledged
within a reasonable time, a polite follow-up email is welcome.

## Disclosure

We follow coordinated disclosure: once a vulnerability is confirmed, a fix
is prepared and released, and the issue is disclosed publicly (via a GitHub
Security Advisory and the release notes) after the fix is available. Please
do not disclose the vulnerability publicly until a fix has been released,
or until we have agreed a disclosure date with you.

## Scope

In scope: vulnerabilities in this package's own code, and vulnerabilities in
its declared dependencies that are reachable through this package's use of
them. Out of scope: issues that require a modified local environment the
user already controls, social engineering, and reports without a plausible
impact on users of the package.
