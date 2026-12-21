"""Black-Scholes pricing, Greeks, and expiry payoff analysis.

European options, continuous dividend yield. Theta is reported per calendar
day and vega/rho per one-percentage-point change, matching common desk usage.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def _validate(spot: float, strike: float, years: float, volatility: float, option_type: str) -> str:
    kind = option_type.lower()
    if kind not in {"call", "put"}:
        raise ValueError("option_type must be 'call' or 'put'")
    if spot <= 0 or strike <= 0:
        raise ValueError("spot and strike must be positive")
    if years < 0 or volatility < 0:
        raise ValueError("years and volatility must be non-negative")
    return kind


def intrinsic_value(spot: float, strike: float, option_type: str) -> float:
    kind = _validate(spot, strike, 0.0, 0.0, option_type)
    return max(spot - strike, 0.0) if kind == "call" else max(strike - spot, 0.0)


def black_scholes_price(
    spot: float,
    strike: float,
    years: float,
    risk_free_rate: float,
    volatility: float,
    option_type: str = "call",
    dividend_yield: float = 0.0,
) -> float:
    kind = _validate(spot, strike, years, volatility, option_type)
    if years == 0:
        return intrinsic_value(spot, strike, kind)
    if volatility == 0:
        forward_intrinsic = (
            spot * math.exp(-dividend_yield * years)
            - strike * math.exp(-risk_free_rate * years)
        )
        return max(forward_intrinsic, 0.0) if kind == "call" else max(-forward_intrinsic, 0.0)
    d1 = (
        math.log(spot / strike)
        + (risk_free_rate - dividend_yield + 0.5 * volatility**2) * years
    ) / (volatility * math.sqrt(years))
    d2 = d1 - volatility * math.sqrt(years)
    discounted_spot = spot * math.exp(-dividend_yield * years)
    discounted_strike = strike * math.exp(-risk_free_rate * years)
    if kind == "call":
        return discounted_spot * _norm_cdf(d1) - discounted_strike * _norm_cdf(d2)
    return discounted_strike * _norm_cdf(-d2) - discounted_spot * _norm_cdf(-d1)


def greeks(
    spot: float,
    strike: float,
    years: float,
    risk_free_rate: float,
    volatility: float,
    option_type: str = "call",
    dividend_yield: float = 0.0,
) -> dict[str, float]:
    kind = _validate(spot, strike, years, volatility, option_type)
    if years == 0 or volatility == 0:
        raise ValueError("Greeks require positive time and volatility")
    sqrt_t = math.sqrt(years)
    d1 = (
        math.log(spot / strike)
        + (risk_free_rate - dividend_yield + 0.5 * volatility**2) * years
    ) / (volatility * sqrt_t)
    d2 = d1 - volatility * sqrt_t
    disc_q = math.exp(-dividend_yield * years)
    disc_r = math.exp(-risk_free_rate * years)
    pdf = _norm_pdf(d1)
    if kind == "call":
        delta = disc_q * _norm_cdf(d1)
        theta_year = (
            -spot * disc_q * pdf * volatility / (2 * sqrt_t)
            + dividend_yield * spot * disc_q * _norm_cdf(d1)
            - risk_free_rate * strike * disc_r * _norm_cdf(d2)
        )
        rho = strike * years * disc_r * _norm_cdf(d2) / 100.0
    else:
        delta = -disc_q * _norm_cdf(-d1)
        theta_year = (
            -spot * disc_q * pdf * volatility / (2 * sqrt_t)
            - dividend_yield * spot * disc_q * _norm_cdf(-d1)
            + risk_free_rate * strike * disc_r * _norm_cdf(-d2)
        )
        rho = -strike * years * disc_r * _norm_cdf(-d2) / 100.0
    return {
        "delta": delta,
        "gamma": disc_q * pdf / (spot * volatility * sqrt_t),
        "theta_per_day": theta_year / 365.0,
        "vega_per_vol_point": spot * disc_q * pdf * sqrt_t / 100.0,
        "rho_per_rate_point": rho,
    }


@dataclass(frozen=True)
class OptionLeg:
    option_type: str
    strike: float
    quantity: float  # positive = long, negative = short
    premium: float = 0.0  # paid per unit when long; received when short


def expiry_payoff(spot_at_expiry: float, legs: list[OptionLeg]) -> float:
    """Net expiry P&L including premiums, before fees/taxes/assignment effects."""
    if spot_at_expiry < 0:
        raise ValueError("spot_at_expiry must be non-negative")
    total = 0.0
    for leg in legs:
        total += leg.quantity * (
            intrinsic_value(spot_at_expiry, leg.strike, leg.option_type) - leg.premium
        )
    return total


def payoff_table(spots: list[float], legs: list[OptionLeg]) -> list[dict[str, float]]:
    return [{"spot": float(s), "pnl": expiry_payoff(float(s), legs)} for s in spots]
