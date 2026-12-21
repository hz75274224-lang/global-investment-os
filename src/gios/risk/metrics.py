"""Portfolio and strategy risk metrics.

All returns are decimal fractions (0.01 means 1%). Functions validate inputs
instead of silently producing misleading numbers.
"""
from __future__ import annotations

import math
import statistics
from collections.abc import Iterable, Mapping, Sequence


def _clean(values: Iterable[float], name: str) -> list[float]:
    out = [float(v) for v in values]
    if not out:
        raise ValueError(f"{name} must not be empty")
    if any(not math.isfinite(v) for v in out):
        raise ValueError(f"{name} must contain only finite values")
    return out


def simple_returns(prices: Sequence[float]) -> list[float]:
    """Convert a positive price/equity series to simple period returns."""
    p = _clean(prices, "prices")
    if len(p) < 2:
        raise ValueError("at least two prices are required")
    if any(v <= 0 for v in p):
        raise ValueError("prices must be positive")
    return [p[i] / p[i - 1] - 1.0 for i in range(1, len(p))]


def cumulative_return(returns: Sequence[float]) -> float:
    r = _clean(returns, "returns")
    wealth = 1.0
    for value in r:
        if value <= -1:
            raise ValueError("a return of -100% or worse ends the series")
        wealth *= 1.0 + value
    return wealth - 1.0


def max_drawdown(equity: Sequence[float]) -> float:
    """Return the worst peak-to-trough decline as a negative fraction."""
    e = _clean(equity, "equity")
    if any(v <= 0 for v in e):
        raise ValueError("equity values must be positive")
    peak = e[0]
    worst = 0.0
    for value in e:
        peak = max(peak, value)
        worst = min(worst, value / peak - 1.0)
    return worst


def annualized_volatility(returns: Sequence[float], periods_per_year: int = 252) -> float:
    r = _clean(returns, "returns")
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be positive")
    if len(r) < 2:
        return 0.0
    return statistics.stdev(r) * math.sqrt(periods_per_year)


def cagr(equity: Sequence[float], periods_per_year: int = 252) -> float:
    e = _clean(equity, "equity")
    if len(e) < 2 or any(v <= 0 for v in e):
        raise ValueError("equity needs at least two positive values")
    years = (len(e) - 1) / periods_per_year
    return (e[-1] / e[0]) ** (1.0 / years) - 1.0


def sharpe_ratio(
    returns: Sequence[float],
    risk_free_rate_annual: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    r = _clean(returns, "returns")
    excess = [v - risk_free_rate_annual / periods_per_year for v in r]
    if len(excess) < 2:
        raise ValueError("at least two returns are required")
    sd = statistics.stdev(excess)
    if sd == 0:
        raise ValueError("Sharpe ratio is undefined for zero volatility")
    return statistics.mean(excess) / sd * math.sqrt(periods_per_year)


def sortino_ratio(
    returns: Sequence[float],
    target_return_annual: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    r = _clean(returns, "returns")
    target = target_return_annual / periods_per_year
    downside = [min(0.0, v - target) ** 2 for v in r]
    downside_dev = math.sqrt(statistics.mean(downside))
    if downside_dev == 0:
        raise ValueError("Sortino ratio is undefined without downside returns")
    return (statistics.mean(r) - target) / downside_dev * math.sqrt(periods_per_year)


def calmar_ratio(equity: Sequence[float], periods_per_year: int = 252) -> float:
    drawdown = abs(max_drawdown(equity))
    if drawdown == 0:
        raise ValueError("Calmar ratio is undefined without a drawdown")
    return cagr(equity, periods_per_year) / drawdown


def concentration(weights: Mapping[str, float]) -> dict[str, float]:
    """Herfindahl index, effective positions, and largest weight."""
    if not weights:
        raise ValueError("weights must not be empty")
    values = _clean(weights.values(), "weights")
    if any(v < 0 for v in values):
        raise ValueError("long-only concentration requires non-negative weights")
    total = sum(values)
    if total <= 0:
        raise ValueError("weights must sum to a positive value")
    normalized = [v / total for v in values]
    hhi = sum(v * v for v in normalized)
    return {
        "hhi": hhi,
        "effective_positions": 1.0 / hhi,
        "largest_weight": max(normalized),
    }


def stress_test(values: Mapping[str, float], shocks: Mapping[str, float]) -> dict[str, float]:
    """Apply fractional shocks to position values.

    Missing shocks are treated as 0 and reported through ``unshocked_value`` so
    an incomplete scenario cannot masquerade as a full-portfolio test.
    """
    if not values:
        raise ValueError("values must not be empty")
    total = sum(float(v) for v in values.values())
    if total == 0:
        raise ValueError("total value must not be zero")
    pnl = 0.0
    unshocked = 0.0
    for name, value in values.items():
        if name in shocks:
            pnl += float(value) * float(shocks[name])
        else:
            unshocked += float(value)
    return {
        "starting_value": total,
        "pnl": pnl,
        "ending_value": total + pnl,
        "loss_fraction": pnl / total,
        "unshocked_value": unshocked,
    }
