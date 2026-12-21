"""Company quality and valuation calculations."""
from __future__ import annotations

import math
from collections.abc import Sequence


def _ratio(numerator: float, denominator: float, name: str) -> float:
    if denominator == 0:
        raise ValueError(f"{name} denominator must not be zero")
    return numerator / denominator


def gross_margin(gross_profit: float, revenue: float) -> float:
    return _ratio(gross_profit, revenue, "gross margin")


def net_margin(net_income: float, revenue: float) -> float:
    return _ratio(net_income, revenue, "net margin")


def return_on_equity(net_income: float, average_equity: float) -> float:
    return _ratio(net_income, average_equity, "ROE")


def return_on_invested_capital(nopat: float, average_invested_capital: float) -> float:
    return _ratio(nopat, average_invested_capital, "ROIC")


def free_cash_flow(operating_cash_flow: float, capital_expenditure: float) -> float:
    """FCF with capex supplied as a positive cash outflow."""
    if capital_expenditure < 0:
        raise ValueError("capital_expenditure must be a positive outflow")
    return operating_cash_flow - capital_expenditure


def valuation_multiples(
    *,
    market_cap: float,
    enterprise_value: float,
    revenue: float,
    net_income: float,
    book_value: float,
    ebitda: float,
) -> dict[str, float | None]:
    """Return multiples, using None where a non-positive denominator makes
    the multiple economically meaningless rather than merely negative."""
    def multiple(numerator: float, denominator: float) -> float | None:
        return numerator / denominator if denominator > 0 else None

    return {
        "pe": multiple(market_cap, net_income),
        "pb": multiple(market_cap, book_value),
        "ps": multiple(market_cap, revenue),
        "ev_ebitda": multiple(enterprise_value, ebitda),
    }


def historical_percentile(value: float, history: Sequence[float]) -> float:
    """Share of historical observations at or below ``value`` (0-1)."""
    if not history:
        raise ValueError("history must not be empty")
    return sum(1 for item in history if item <= value) / len(history)


def dcf_value(
    free_cash_flows: Sequence[float],
    discount_rate: float,
    terminal_growth_rate: float,
) -> float:
    """Enterprise value from explicit FCFs plus a Gordon terminal value.

    Cash flows are assumed to arrive at each year-end. The final explicit FCF
    is grown once for the terminal value. This is a scenario tool, not a
    statement of fair value.
    """
    if not free_cash_flows:
        raise ValueError("free_cash_flows must not be empty")
    if discount_rate <= terminal_growth_rate:
        raise ValueError("discount_rate must exceed terminal_growth_rate")
    if discount_rate <= -1:
        raise ValueError("discount_rate must exceed -100%")
    pv = sum(
        cf / (1.0 + discount_rate) ** (i + 1)
        for i, cf in enumerate(free_cash_flows)
    )
    terminal = (
        free_cash_flows[-1]
        * (1.0 + terminal_growth_rate)
        / (discount_rate - terminal_growth_rate)
    )
    return pv + terminal / (1.0 + discount_rate) ** len(free_cash_flows)


def dcf_sensitivity(
    free_cash_flows: Sequence[float],
    discount_rates: Sequence[float],
    terminal_growth_rates: Sequence[float],
) -> dict[tuple[float, float], float | None]:
    out: dict[tuple[float, float], float | None] = {}
    for discount in discount_rates:
        for growth in terminal_growth_rates:
            out[(discount, growth)] = (
                dcf_value(free_cash_flows, discount, growth)
                if discount > growth
                else None
            )
    return out


def margin_of_safety(estimated_value: float, price: float) -> float:
    if estimated_value <= 0 or price < 0:
        raise ValueError("estimated_value must be positive and price non-negative")
    return 1.0 - price / estimated_value
