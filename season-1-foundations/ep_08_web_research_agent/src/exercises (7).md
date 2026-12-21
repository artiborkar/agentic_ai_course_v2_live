# Ep 08 — Exercises (Project #1)

## Build
1. Make the agent read 2–3 pages and synthesize, not just one.
2. Extract clean text from HTML (e.g. strip tags) before sending to the model to save tokens.
3. Always print a clean "Sources:" list at the end.

## Security (important)
4. Call `is_safe_url` on: `http://localhost`, `http://169.254.169.254/latest/meta-data/`, `ftp://x`, `https://example.com:22`, `https://example.com`. Confirm only the last is allowed.
5. Explain why we resolve the hostname to an IP instead of just string-matching "localhost".
6. Why do we disable redirects (or re-validate after them)?

## Ship
7. Create the GitHub repo with README (description, demo GIF, architecture diagram, **SSRF note**), and push.

## Interview
8. "How do you safely let an agent fetch URLs?" — list scheme/port allow-list, DNS resolution + private-IP block, timeout, size cap, redirect handling.

## Solution hints
- 5: attackers can use DNS names that resolve to private IPs (DNS rebinding); validate the resolved IP, not the string.
- 6: a redirect can send you from a safe URL to an internal one; disable or re-check.
