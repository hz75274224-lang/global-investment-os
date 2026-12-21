"""Multi-currency portfolio aggregation.

Risk limits are always supplied by the user. This module checks limits; it
never invents a position size or executes a trade.
"""
from __future__ import annotations

from dataclasses import dataclass
from collections import defaultdict


@dataclass(frozen=True)
class Position:
    symbol: str
    market: str
    sector: str
    currency: str
    quantity: float
    price: float
    fx_to_base: float = 1.0  # base-currency units per one unit of `currency`

    @property
    def market_value_base(self) -> float:
        if self.price < 0 or self.fx_to_base <= 0:
            raise ValueError("price must be non-negative and fx_to_base positive")
        return self.quantity * self.price * self.fx_to_base


def total_value(positions: list[Position], cash_base: float = 0.0) -> float:
    return cash_base + sum(p.market_value_base for p in positions)


def weights(positions: list[Position], cash_base: float = 0.0) -> dict[str, float]:
    total = total_value(positions, cash_base)
    if total <= 0:
        raise ValueError("total portfolio value must be positive")
    out: dict[str, float] = defaultdict(float)
    for position in positions:
        out[position.symbol] += position.market_value_base / total
    if cash_base:
        out["CASH"] += cash_base / total
    return dict(out)


def exposure_by(
    positions: list[Position],
    field: str,
    cash_base: float = 0.0,
) -> dict[str, float]:
    if field not in {"market", "sector", "currency"}:
        raise ValueError("field must be market, sector, or currency")
    total = total_value(positions, cash_base)
    if total <= 0:
        raise ValueError("total portfolio value must be positive")
    out: dict[str, float] = defaultdict(float)
    for position in positions:
        out[getattr(position, field)] += position.market_value_base / total
    if cash_base:
        out["CASH"] += cash_base / total
    return dict(out)


def check_limits(
    actual_weights: dict[str, float],
    user_limits: dict[str, float],
) -> list[dict[str, float | str]]:
    """Return only breaches of limits the user explicitly configured."""
    breaches: list[dict[str, float | str]] = []
    for name, limit in user_limits.items():
        if not 0 <= limit <= 1:
            raise ValueError(f"limit for {name} must be between 0 and 1")
        actual = actual_weights.get(name, 0.0)
        if actual > limit:
            breaches.append(
                {"name": name, "actual": actual, "limit": limit, "excess": actual - limit}
            )
    return breaches
