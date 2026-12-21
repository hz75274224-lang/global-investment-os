"""Small, auditable backtest core.

Signal weights are shifted by one period by default: a signal formed from
period t information earns period t+1 returns. Transaction cost and slippage
are charged on turnover. This does not by itself eliminate survivorship bias,
look-ahead bias in input data, corporate-action errors, or liquidity limits;
those must be handled in the dataset construction and documented per run.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from gios.risk.metrics import (
    annualized_volatility,
    calmar_ratio,
    cagr,
    cumulative_return,
    max_drawdown,
    sharpe_ratio,
    sortino_ratio,
)


def run_backtest(
    asset_returns: Sequence[Mapping[str, float]],
    signal_weights: Sequence[Mapping[str, float]],
    *,
    transaction_cost_bps: float = 0.0,
    slippage_bps: float = 0.0,
    shift_signals: bool = True,
    initial_equity: float = 1.0,
) -> dict[str, object]:
    if len(asset_returns) != len(signal_weights):
        raise ValueError("asset_returns and signal_weights must have equal length")
    if not asset_returns:
        raise ValueError("at least one period is required")
    if transaction_cost_bps < 0 or slippage_bps < 0:
        raise ValueError("costs must be non-negative")
    if initial_equity <= 0:
        raise ValueError("initial_equity must be positive")

    applied: list[Mapping[str, float]] = []
    for i in range(len(asset_returns)):
        if shift_signals:
            applied.append(signal_weights[i - 1] if i > 0 else {})
        else:
            applied.append(signal_weights[i])

    equity = [initial_equity]
    portfolio_returns: list[float] = []
    turnovers: list[float] = []
    previous: Mapping[str, float] = {}
    cost_rate = (transaction_cost_bps + slippage_bps) / 10_000.0

    for returns, target in zip(asset_returns, applied):
        gross = sum(float(weight) * float(returns.get(symbol, 0.0))
                    for symbol, weight in target.items())
        symbols = set(previous) | set(target)
        turnover = sum(
            abs(float(target.get(s, 0.0)) - float(previous.get(s, 0.0)))
            for s in symbols
        )
        net = gross - turnover * cost_rate
        if net <= -1:
            raise ValueError("portfolio lost 100% or more in one period")
        portfolio_returns.append(net)
        turnovers.append(turnover)
        equity.append(equity[-1] * (1.0 + net))
        previous = target

    return {
        "equity_curve": equity,
        "returns": portfolio_returns,
        "turnover": turnovers,
        "total_turnover": sum(turnovers),
        "cumulative_return": cumulative_return(portfolio_returns),
        "max_drawdown": max_drawdown(equity),
    }


def performance_summary(
    equity: Sequence[float],
    returns: Sequence[float],
    *,
    periods_per_year: int = 252,
    benchmark_returns: Sequence[float] | None = None,
) -> dict[str, float | None]:
    if len(equity) != len(returns) + 1:
        raise ValueError("equity must contain one more point than returns")
    summary: dict[str, float | None] = {
        "cagr": cagr(equity, periods_per_year),
        "annualized_volatility": annualized_volatility(returns, periods_per_year),
        "max_drawdown": max_drawdown(equity),
        "sharpe": None,
        "sortino": None,
        "calmar": None,
        "win_rate": sum(1 for r in returns if r > 0) / len(returns) if returns else None,
        "benchmark_excess_cumulative": None,
    }
    try:
        summary["sharpe"] = sharpe_ratio(returns, periods_per_year=periods_per_year)
    except ValueError:
        pass
    try:
        summary["sortino"] = sortino_ratio(returns, periods_per_year=periods_per_year)
    except ValueError:
        pass
    try:
        summary["calmar"] = calmar_ratio(equity, periods_per_year)
    except ValueError:
        pass
    if benchmark_returns is not None:
        if len(benchmark_returns) != len(returns):
            raise ValueError("benchmark_returns must match returns length")
        summary["benchmark_excess_cumulative"] = cumulative_return(returns) - cumulative_return(
            benchmark_returns
        )
    return summary
