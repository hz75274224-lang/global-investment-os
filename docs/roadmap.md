# Roadmap

This roadmap is directional. A milestone is complete only when its code, tests, and documentation are present in the repository.

## V1 — Safe foundation

- [x] Publish project purpose, proposed architecture, roadmap, and data-safety guidance.
- [x] Add conservative ignore rules for local configuration, datasets, and generated outputs.
- [ ] Choose supported Python versions and establish packaging, formatting, and test conventions.
- [ ] Define data provenance and normalized market-data schemas using synthetic fixtures.

## V1.1 — Research data

- [ ] Implement a small provider-adapter interface and explicit validation errors.
- [ ] Select an initial data provider after reviewing API terms, reliability, and rate limits.
- [ ] Add tests for timestamps, missing values, corporate actions, and reproducible transformations.

## V1.2 — Research and simulation

- [ ] Compare Qlib, VectorBT, and Backtrader for a narrow, documented use case.
- [ ] Approve exact dependency versions and licenses before integration.
- [ ] Add reproducible simulations with fees, slippage, and bias checks.

## V1.3 — Risk reporting

- [ ] Implement transparent portfolio exposure and drawdown reports.
- [ ] Add configurable research guardrails and tests using synthetic portfolios.
- [ ] Document limitations; require human review of results.

## Later / not in initial scope

- Options-analysis integrations, after candidate and data-license review.
- Any broker connectivity or order execution requires a separate explicit design and safety review; it is not part of the current roadmap.
