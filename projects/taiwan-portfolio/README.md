# Can optimized weights beat equal weighting out of sample?

For a university group project, I wrote the portfolio optimization, simulation and backtesting code for 15 Taiwanese stocks. This public reproduction revisits one decision from that work. If an allocation fitted to maximize the Sharpe ratio still looks better on the next 18 months of data, how much of that apparent advantage could be sampling variation?

## Result on the archived price snapshot

| Held-out result, before costs | Fitted allocation | Equal weight |
| --- | ---: | ---: |
| Annualized Sharpe, 364 trading days | 2.08 | 1.55 |
| Gross exposure, sum of absolute weights | 4.64× | 1.00× |

The estimated Sharpe advantage was **+0.53**. A paired circular block bootstrap gave a **95% interval from −1.63 to +2.52**. The sample is consistent with either portfolio doing better. The fitted strategy also took substantially more gross exposure. Neither result establishes that optimization would have improved an investor's net return.

## How the comparison works

1. Fix the universe of 15 stocks from the project. Fit weights with SLSQP using only training-period returns (November 2021 to May 2023). The weights sum to one. Individual weights can be negative, with no gross-exposure cap.
2. Freeze the target weights and apply them to each test day's returns, from May 23, 2023 to November 18, 2024. This assumes daily rebalancing to those targets. Compute the equal-weight benchmark with the same securities on the same dates.
3. Compute annualized Sharpe using 252 trading days, sample volatility and a 1.5% annual risk-free rate. Resample both portfolios on the same blocks of trading days to preserve their shared market shocks. The interval uses 10-day blocks, 10,000 draws and seed 42. The script accepts a different block length for a sensitivity check.

The universe was chosen for the course project. The time split holds out returns, not the choice of stocks. Trading costs, financing and short-borrow costs are excluded. The bootstrap quantifies variation in this held-out return sample for the two fitted allocations. It does not repeat stock selection or model fitting.

## Reproduce

```sh
python -m pip install -r requirements.txt
python backtest.py adjusted_close.csv
```

Supply a CSV with a `Date` column and daily adjusted closes for the tickers listed in [backtest.py](backtest.py). Extra benchmark columns are ignored. The script maps weights by ticker, computes returns within each window and prints a SHA-256 digest that identifies your input.

To fetch a fresh snapshot instead, install the optional data client and choose a new filename:

```sh
python -m pip install yfinance
python backtest.py --download fresh_prices.csv
python backtest.py fresh_prices.csv --block 20
```

The reported figures were reproduced from a November 2026 download covering the historical 2021–24 dates (CSV digest `8655059fd074c61e8a98df68685ac5a442387a8c4fbefc1ba1b5820169933eb6`). Prices are not redistributed here. The provider can revise adjusted prices, so another snapshot may produce different weights or results.
