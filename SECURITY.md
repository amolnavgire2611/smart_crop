# Security Policy

## Supported Versions

The following versions of Smart Crop currently receive security updates:

| Version | Supported |
|---------|-----------|
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:       |

## Reporting a Vulnerability

We appreciate your efforts to responsibly disclose security findings. Please **do not** open public GitHub issues for security vulnerabilities.

### How to report
1. Email the maintainer at amolnavgire2611@gmail.com with the subject `[SECURITY] Smart Crop - <brief summary>`.
2. Include a clear description of the vulnerability, steps to reproduce, affected endpoints/files, and any suggested remediation.
3. If you have a proof of concept, describe it (do not attach exploit code unless requested).

### What to expect
- We will acknowledge receipt within 3 business days.
- We will investigate and provide status updates as the issue is triaged and resolved.
- We will coordinate disclosure timing with you before publishing any advisory.

## Security Best Practices for Contributors
- Never commit `.env`, API keys, credentials, or secrets. Use `.env.example` as a template.
- Rotate any secret that may have been accidentally committed.
- Keep dependencies up to date (`pip install -r --upgrade requirements.txt`, `npm update`).
- Follow the guidelines in `docs/SECURITY_DOCUMENTATION.md`.

## Disclosure Policy
We follow coordinated vulnerability disclosure. Public credit will be offered to reporters who wish to be acknowledged.