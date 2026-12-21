# Architecture (planned)

This document describes intended boundaries; it is not a claim that the components have been implemented.

## Layers

1. **Data adapters** — provider-specific ingestion (initial candidates include AKShare). Keep provider APIs and credentials out of strategy code.
2. **Validation and normalization** — validate schemas, timestamps, units, missing values, corporate actions, and provenance before data is used.
3. **Research** — isolated experiments and signal definitions. Record parameters, code revision, data range, and assumptions.
4. **Simulation** — backtest integrations (candidates include Qlib, VectorBT, and Backtrader) behind narrow interfaces so that engine-specific behavior is explicit.
5. **Risk and reporting** — calculate exposure, drawdown, concentration, and scenario metrics; surface assumptions and warnings in reports.
6. **Human review** — reports are informational. The initial system will not submit broker orders or execute live strategies.

## Data flow and boundaries

```text
Provider -> adapter -> validated dataset -> experiment -> simulator
                                                   -> risk report -> human
```

- Store raw and derived datasets outside version control by default. Track source, retrieval time, license/terms, adjustments, and transformations in metadata.
- Do not silently substitute stale, missing, or invalid data. Fail the affected run with an actionable error.
- Separate reproducible code and synthetic fixtures from licensed or personally identifying data.
- Keep any future options-analysis component independent until its data requirements, assumptions, and licensing are reviewed.

## Proposed repository layout

```text
src/global_investment_os/
  data/          # provider adapters and validation
  research/      # reusable experiment interfaces
  backtesting/   # engine adapters and simulation orchestration
  risk/          # metrics, limits, and reporting
tests/
docs/
```

The layout is a proposal, not an implemented package structure. New modules should have focused interfaces, tests with synthetic data, and documented data/licensing assumptions.

## Non-goals for the initial version

- Brokerage connectivity, order execution, or unattended live trading.
- Bundling copied third-party repositories.
- Publishing private portfolios, credentials, or non-redistributable market data.
- Presenting simulated performance as a prediction or recommendation.
