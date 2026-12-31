import os
import sys
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import backtester


class PandasCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.dates = pd.date_range("2024-01-01", periods=3, tz="UTC", name="date")

    def test_zero_portfolio_branch_clears_shares(self):
        allocations = pd.DataFrame({"A": [1.0]}, index=self.dates[:1])
        prices = pd.DataFrame({"A": [10.0, 0.0, 20.0]}, index=self.dates)

        with patch("builtins.print"):
            values, _ = backtester.scenario(allocations, prices, 100.0, "test")

        # The rebound must not restore shares cleared on the zero-price day.
        self.assertEqual(values.tolist(), [100.0, 100.0, 100.0])

    def test_ordinary_scenario_preserves_results_and_inputs(self):
        allocations = pd.DataFrame({"A": [1.0]}, index=self.dates[:1])
        prices = pd.DataFrame({"A": [10.0, 11.0, 12.0]}, index=self.dates)
        original_allocations = allocations.copy()
        original_prices = prices.copy()

        with patch("builtins.print"):
            values, _ = backtester.scenario(allocations, prices, 100.0, "test")

        self.assertEqual(values.tolist(), [100.0, 110.0, 120.0])
        pd.testing.assert_frame_equal(allocations, original_allocations)
        pd.testing.assert_frame_equal(prices, original_prices)

    def test_price_screening(self):
        # (name, prices, expected): everything before a jump of more than 20x is unknown.
        cases = [
            ("gap_spike", [1.0, np.nan, 25.0], [np.nan, np.nan, 25.0]),
            ("no_gap_spike", [1.0, 25.0, 25.0], [np.nan, 25.0, 25.0]),
            ("ordinary_gap", [10.0, np.nan, 12.0], [10.0, 10.0, 12.0]),
            ("ordinary_prices", [10.0, 11.0, 12.0], [10.0, 11.0, 12.0]),
        ]
        for name, values, expected in cases:
            with self.subTest(case=name):
                prices = pd.DataFrame(
                    {"^GSPC": 1.0, "GAP": values, "STEADY": [10.0, 11.0, 12.0]}, index=self.dates
                )
                screened = backtester.clean_prices(prices).daily
                np.testing.assert_array_equal(screened["GAP"], expected)
                self.assertEqual(screened["STEADY"].tolist(), [10.0, 11.0, 12.0])


if __name__ == "__main__":
    unittest.main()
