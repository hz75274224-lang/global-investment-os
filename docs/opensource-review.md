# Open-source project and license review

This is a screening checklist, not legal advice or approval to use a dependency. The license identifiers below are the values currently reported by GitHub repository metadata; re-check the exact release/tag, license files, bundled components, and transitive dependencies before adoption.

| Candidate | Upstream | GitHub license metadata | Review status |
|---|---|---|---|
| AKShare | [akfamily/akshare](https://github.com/akfamily/akshare) | MIT | Candidate; verify release license, data-provider terms, redistribution limits, and source reliability |
| Qlib | [microsoft/qlib](https://github.com/microsoft/qlib) | MIT | Candidate; verify release and dependency licenses, datasets, and operational requirements |
| VectorBT | [polakowo/vectorbt](https://github.com/polakowo/vectorbt) | No SPDX license identified by GitHub API | **Blocked pending license verification**; review repository files and any applicable commercial/proprietary terms |
| Backtrader | [mementum/backtrader](https://github.com/mementum/backtrader) | GPL-3.0 | Candidate only; assess GPL obligations and distribution model before integrating |
| Options-analysis libraries | To be selected | Not reviewed | **Not selected**; compare candidates, licenses, data requirements, and suitability before use |

## Before adoption

- Pin the exact upstream repository, release/tag, and commit; record the date reviewed.
- Read the license at that exact revision and check notices, trademarks, model/data licenses, and transitive dependencies.
- Decide whether the integration is an optional dependency, separate process, or copied/modified code; have counsel review obligations where needed.
- Check maintenance activity, security advisories, supported runtimes, and reproducibility.
- Verify market-data terms independently of software licensing, including storage, derived-data, and redistribution restrictions.
- Record the decision and required notices in the dependency manifest and documentation.

## Review record

No candidate in this table is approved for integration yet. Update this record with the exact version, license evidence, reviewer/date, integration method, and decision before adding it as a dependency.
