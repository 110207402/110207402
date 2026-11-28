import unittest

import numpy as np
import pandas as pd

from backtest import TICKERS, TEST, fit_weights, paired_interval, period_returns


class PortfolioTests(unittest.TestCase):
    def test_comparison_uses_the_same_days_in_each_bootstrap_sample(self):
        series = np.random.default_rng(2).normal(0.001, 0.02, 50)
        np.testing.assert_array_equal(paired_interval(series, series, draws=500), [0, 0])

    def test_test_window_does_not_reuse_an_out_of_window_price(self):
        dates = pd.to_datetime(["2023-05-19", "2023-05-22", "2023-05-23"])
        frame = pd.DataFrame({ticker: [2, 100, 110] for ticker in TICKERS}, index=dates)
        result = period_returns(frame, TEST)
        self.assertEqual(result.index.tolist(), [dates[-1]])
        np.testing.assert_allclose(result.iloc[0], 0.1)

    def test_weights_stay_attached_to_input_tickers(self):
        gen = np.random.default_rng(123)
        r = pd.DataFrame(gen.normal(0.001, 0.02, (120, 3)), columns=["C", "A", "B"])
        w = fit_weights(r)
        self.assertEqual(w.index.tolist(), ["C", "A", "B"])
        self.assertAlmostEqual(w.sum(), 1.0)
        np.testing.assert_allclose(r @ w, r[["A", "B", "C"]] @ w)


if __name__ == "__main__":
    unittest.main()
