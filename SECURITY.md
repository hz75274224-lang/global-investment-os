# Security and data safety

This is a private personal research project.

Never commit API keys, passwords, broker credentials, account statements,
identity documents, real holdings, private trade history, or licensed market
data whose terms do not permit redistribution.

- Keep personal parameters in `config/local.yaml` (ignored by Git).
- Keep raw and processed personal data under ignored data directories.
- Use synthetic or explicitly redistributable data in tests and examples.
- Inspect the staged diff before every push; `.gitignore` is not a security boundary.
- If a secret is exposed, revoke or rotate it immediately. Deleting it in a later
  commit does not remove copies from history, forks, caches, or logs.
- Review every dependency's license, maintenance status, data terms, and security
  advisories before adoption.
- Do not connect brokerage credentials or enable unattended live trading.
