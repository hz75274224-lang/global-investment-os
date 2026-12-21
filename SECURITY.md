# Security and data safety

## Reporting a vulnerability

Please report security vulnerabilities privately through GitHub's **Report a vulnerability** option in the repository's Security tab, if available. Do not include exploit details, credentials, or personal data in public issues. This project is documentation-first and currently has no published security response SLA.

## Public-repository data rules

Never commit or paste into issues, pull requests, or logs:

- API tokens, passwords, private keys, `.env` files, or broker credentials.
- Account statements, identity information, private holdings, or personal trade history.
- Market data or derived datasets unless their terms explicitly permit the intended public use.
- Logs, notebook outputs, or screenshots that reveal any of the above.

Use synthetic or explicitly redistributable data in examples and tests. Store private data outside the repository and restrict local access. `.gitignore` is a safeguard, not a security boundary: inspect staged files and diffs before every push.

If a secret is exposed, revoke or rotate it immediately. Removing it in a later commit does not invalidate copies in repository history, forks, caches, or logs.

## Dependency and execution safety

- Review dependency source, exact version, license, and security advisories before adding it.
- Do not run downloaded strategies or notebooks against real credentials or accounts.
- Treat backtests and research outputs as untrusted until independently validated.
