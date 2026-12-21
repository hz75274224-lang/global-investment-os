import math
import sys
import unittest
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gios.company.valuation import dcf_value, historical_percentile, valuation_multiples
from gios.data.provenance import ClaimType, SourceRecord
from gios.options.black_scholes import (
    OptionLeg,
    black_scholes_price,
    expiry_payoff,
    greeks,
)
from gios.portfolio.portfolio import Position, check_limits, exposure_by, weights
from gios.quant.backtest import run_backtest
from gios.reporting.decision import is_decision_ready, missing_decision_fields
from gios.risk.metrics import concentration, max_drawdown, simple_returns, stress_test


class RiskTests(unittest.TestCase):
    def test_drawdown_and_returns(self):
        self.assertAlmostEqual(max_drawdown([100, 120, 90, 110]), -0.25)
        self.assertAlmostEqual(simple_returns([100, 110])[0], 0.10)

    def test_concentration_and_stress(self):
        result = concentration({"A": 0.5, "B": 0.5})
        self.assertAlmostEqual(result["effective_positions"], 2.0)
        stress = stress_test({"A": 100.0, "B": 50.0}, {"A": -0.2})
        self.assertAlmostEqual(stress["pnl"], -20.0)
        self.assertAlmostEqual(stress["unshocked_value"], 50.0)


class OptionsTests(unittest.TestCase):
    def test_put_call_parity(self):
        call = black_scholes_price(100, 100, 1, 0.05, 0.2, "call")
        put = black_scholes_price(100, 100, 1, 0.05, 0.2, "put")
        self.assertAlmostEqual(call - put, 100 - 100 * math.exp(-0.05), places=8)

    def test_greeks_and_spread_payoff(self):
        g = greeks(100, 100, 0.5, 0.03, 0.25, "call")
        self.assertTrue(0 < g["delta"] < 1)
        self.assertGreater(g["gamma"], 0)
        legs = [OptionLeg("call", 100, 1, 5), OptionLeg("call", 110, -1, 2)]
        self.assertAlmostEqual(expiry_payoff(90, legs), -3)
        self.assertAlmostEqual(expiry_payoff(120, legs), 7)


class CompanyTests(unittest.TestCase):
    def test_multiples_percentile_dcf(self):
        m = valuation_multiples(
            market_cap=1000, enterprise_value=1100, revenue=500,
            net_income=-10, book_value=400, ebitda=100,
        )
        self.assertIsNone(m["pe"])
        self.assertAlmostEqual(m["ev_ebitda"], 11)
        self.assertAlmostEqual(historical_percentile(15, [10, 15, 20]), 2 / 3)
        self.assertGreater(dcf_value([100, 110], 0.10, 0.03), 0)
        with self.assertRaises(ValueError):
            dcf_value([100], 0.03, 0.03)


class PortfolioTests(unittest.TestCase):
    def test_fx_weights_and_user_limits(self):
        positions = [
            Position("A", "CN_A", "Energy", "CNY", 10, 10, 1),
            Position("B", "US", "Tech", "USD", 10, 10, 7),
        ]
        w = weights(positions, cash_base=200)
        self.assertAlmostEqual(w["B"], 0.7)
        self.assertAlmostEqual(exposure_by(positions, "currency", 200)["USD"], 0.7)
        breaches = check_limits(w, {"B": 0.5})
        self.assertEqual(breaches[0]["name"], "B")


class BacktestTests(unittest.TestCase):
    def test_signal_is_lagged_and_costs_apply(self):
        returns = [{"A": 0.10}, {"A": 0.10}, {"A": -0.10}]
        signals = [{"A": 1.0}, {"A": 1.0}, {"A": 0.0}]
        result = run_backtest(returns, signals, transaction_cost_bps=100)
        # Period 1 earns nothing (no prior signal), then pays 1% turnover cost.
        self.assertAlmostEqual(result["returns"][0], 0.0)
        self.assertAlmostEqual(result["returns"][1], 0.09)
        self.assertAlmostEqual(result["returns"][2], -0.10)


class ProvenanceAndDecisionTests(unittest.TestCase):
    def test_source_validation(self):
        record = SourceRecord(
            title="Release", publisher="Official", url="https://example.com/a",
            published_on=date(2026, 1, 1), data_period="2025-12",
            retrieved_at=datetime(2026, 1, 2), claim_type=ClaimType.FACT,
        )
        record.validate()

    def test_decision_completeness(self):
        record = {"what": "X"}
        self.assertIn("why", missing_decision_fields(record))
        self.assertFalse(is_decision_ready(record))


if __name__ == "__main__":
    unittest.main()
