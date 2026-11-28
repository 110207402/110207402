"""Fit weights on one period and evaluate the frozen allocation on the next."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

TICKERS = sorted("""2330.TW 2454.TW 2379.TW 3711.TW 3034.TW 3259.TWO
6223.TWO 3443.TW 5274.TWO 3035.TW 1216.TW 5508.TWO 2412.TW 1326.TW 1303.TW""".split())
TRAIN = ("2021-11-20", "2023-05-19")
TEST = ("2023-05-20", "2024-11-19")
TRADING_DAYS = 252
RISK_FREE = 0.015


def period_returns(prices, window):
    # Slice before computing returns, exactly as in the original project.
    start, end = window
    period = prices.loc[(prices.index >= start) & (prices.index < end), TICKERS]
    return period.ffill().pct_change(fill_method=None).dropna()


def fit_weights(training):
    means = training.mean().to_numpy() * TRADING_DAYS
    cov = training.cov().to_numpy() * TRADING_DAYS
    initial = np.full(len(means), 1 / len(means))

    def negative_sharpe(weights):
        return -(weights @ means - RISK_FREE) / np.sqrt(weights @ cov @ weights)

    fit = minimize(negative_sharpe, initial, method="SLSQP",
                   constraints={"type": "eq", "fun": lambda w: w.sum() - 1})
    if not fit.success:
        raise RuntimeError(f"Weight optimization failed: {fit.message}")
    return pd.Series(fit.x, index=training.columns)


def sharpe(returns, axis=0):
    vol = np.std(returns, axis=axis, ddof=1) * np.sqrt(TRADING_DAYS)
    if np.any(vol == 0):
        raise ValueError("Sharpe is undefined for constant returns.")
    return (np.mean(returns, axis=axis) * TRADING_DAYS - RISK_FREE) / vol


def paired_interval(optimized, equal, block_size=10, draws=10000, seed=42):
    """Paired circular block bootstrap of the difference in annualized Sharpe."""
    optimized = np.asarray(optimized)
    equal = np.asarray(equal)
    days = len(optimized)
    if len(equal) != days or not 1 <= block_size <= days or draws < 1:
        raise ValueError("Provide aligned return series, a valid block length and positive draws.")
    rng = np.random.default_rng(seed)
    blocks_per_draw = (days + block_size - 1) // block_size
    gaps = []
    for offset in range(0, draws, 250):
        size = min(250, draws - offset)
        starts = rng.integers(days, size=(size, blocks_per_draw, 1))
        indices = ((starts + np.arange(block_size)) % days).reshape(size, -1)[:, :days]
        gaps.extend(sharpe(optimized[indices], axis=1) - sharpe(equal[indices], axis=1))
    return np.percentile(gaps, [2.5, 97.5])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prices", type=Path, help="Adjusted closes CSV, with Date and ticker columns.")
    parser.add_argument("--download", action="store_true", help="Download fresh adjusted closes to a new CSV.")
    parser.add_argument("--block", type=int, default=10, help="Bootstrap block length in trading days.")
    args = parser.parse_args()

    if args.download:
        if args.prices.exists():
            parser.error("Choose a new filename to preserve your existing snapshot.")
        import yfinance as yf
        data = yf.download(TICKERS, start=TRAIN[0], end=TEST[1], auto_adjust=False, progress=False)
        prices = data["Adj Close"].reindex(columns=TICKERS)
        if prices.empty or prices.isna().all().any():
            parser.error("The provider returned incomplete price histories. No snapshot was saved.")
        prices.rename_axis("Date").to_csv(args.prices)

    prices = pd.read_csv(args.prices, index_col="Date", parse_dates=True)
    if prices.index.has_duplicates or not prices.index.is_monotonic_increasing:
        parser.error("Dates must be unique and sorted.")
    missing = sorted(set(TICKERS) - set(prices.columns))
    if missing:
        parser.error(f"Missing adjusted-close columns: {', '.join(missing)}")
    training = period_returns(prices, TRAIN)
    held_out = period_returns(prices, TEST)
    if len(training) <= len(TICKERS) or len(held_out) < 2:
        parser.error("There are too few complete observations in the training or test window.")
    weights = fit_weights(training)
    optimized = held_out @ weights
    equal = held_out.mean(axis=1)
    low, high = paired_interval(optimized, equal, args.block)
    print(f"Price snapshot SHA-256: {hashlib.sha256(args.prices.read_bytes()).hexdigest()}")
    print(f"Test: {len(held_out)} trading days ({held_out.index[0].date()} to {held_out.index[-1].date()})")
    print(f"Gross exposure: {weights.abs().sum():.2f}x")
    print(f"Annualized Sharpe before costs: fitted {sharpe(optimized):.2f} | equal weight {sharpe(equal):.2f}")
    print(f"Sharpe difference: {sharpe(optimized)-sharpe(equal):+.2f} | paired 95% interval [{low:+.2f}, {high:+.2f}]")


if __name__ == "__main__":
    main()
