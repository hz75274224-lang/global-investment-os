# Global Investment OS

Global Investment OS is a planned, modular research and portfolio-risk workbench. It aims to connect market-data adapters, reproducible research, backtesting, and risk controls without copying or bundling third-party projects.

> **Status:** documentation-first prototype. No production trading system or validated investment strategy is included. This project is for research and educational purposes, not investment advice. Do not connect real brokerage credentials or use it for unattended live trading.

## Goals

- Keep data acquisition, research, simulation, and risk review as separate components.
- Make data provenance, assumptions, and experiment results reproducible.
- Use mature open-source tools through reviewed dependencies and documented adapters.
- Keep personal, account, and licensed market data out of the public repository.

## Planned architecture

```text
External data providers
        |
        v
Data adapters -> validation / normalization -> local research datasets
                                               |
                                               v
Research notebooks / signals -> backtest engine -> risk checks / reports
                                                       |
                                                       v
                                         human review (no live orders)
```

See [docs/architecture.md](docs/architecture.md) for boundaries and data flow, [docs/roadmap.md](docs/roadmap.md) for planned milestones, and [docs/opensource-review.md](docs/opensource-review.md) for candidate dependencies and license checks.

## Repository status

The initial repository contains design and safety documentation only. Integration candidates include AKShare, Qlib, VectorBT, Backtrader, and options-analysis libraries; no third-party source code is vendored. Candidates must pass license, maintenance, data-source, and security review before adoption.

## Safe handling

- Never commit API keys, `.env` files, broker credentials, account statements, personal holdings, or private trade history.
- Treat market-data terms and redistribution rights separately from software licenses.
- Use synthetic or explicitly redistributable sample data in issues, tests, and documentation.
- Review [SECURITY.md](SECURITY.md) and [.gitignore](.gitignore) before adding data or configuration.

## Disclaimer

This software is provided “as is” for research and educational use. It does not provide financial, legal, or tax advice, and it makes no representation that data, analyses, or simulated results are accurate or predictive. Backtests can be affected by look-ahead bias, survivorship bias, fees, liquidity, slippage, and data-quality problems. Users are responsible for independent validation and compliance with applicable laws and provider terms.
