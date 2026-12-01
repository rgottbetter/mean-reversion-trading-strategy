# mean-reversion-trading-strategy

A Python project that tests a mean-reversion trading strategy using historical SPY data. The goal is to see whether buying when SPY falls below its recent average can produce competitive returns compared with a passive investment strategy.

## What the Project Does

- Pulls historical market data from Yahoo Finance
- Calculates rolling averages, standard deviations, and Z-scores
- Generates buy and sell signals based on preset rules
- Backtests the strategy using historical prices
- Accounts for transaction costs and stop-losses
- Measures returns and portfolio risk
- Compares results against passive SPY investments
- Creates charts to visualize performance and trading activity

## How the Strategy Works

**Asset:** SPY (SPDR S&P 500 ETF)

**Lookback Period:** 20 trading days

The strategy uses a Z-score to measure how far SPY's price has moved from its 20-day average.

### Trading Rules

| Condition | Action |
|---|---|
| Z-score falls below -2.0 | Buy SPY |
| Z-score reaches 0.0 or higher | Sell SPY |
| Price falls 5% below entry price | Trigger stop-loss |

The strategy only takes long positions and otherwise holds cash.

## Backtesting Assumptions

| Parameter | Value |
|---|---:|
| Initial Capital | $100,000 |
| Position Size | 25% |
| Lookback Period | 20 trading days |
| Entry Threshold | -2.0 |
| Exit Threshold | 0.0 |
| Stop-Loss | 5% |
| Transaction Costs | 0.10% per trade |
| Risk-Free Rate | 0% |

The backtest uses the previous day's position to calculate each day's returns, meaning trades are reflected in performance starting the following day. Transaction costs are included when entering or exiting a position.

## Benchmark Comparisons

I compared the strategy against two alternatives:

1. **SPY Buy & Hold:** Invests 100% of the portfolio in SPY.
2. **Passive 25% SPY:** Invests 25% in SPY and keeps the remaining 75% in cash.

Each portfolio starts with $100,000.

## Backtest Results

*Test period: October 2025 – November 2026.*

| Performance Metric | MRTS | SPY Buy & Hold | Passive 25% SPY |
| Initial Capital | $100,000 | $100,000 | $100,000 |
| Final Portfolio Value | $112,314 | $456,308 | $151,067 |
| Total Return | 12.31% | 356.31% | 51.07% |
| CAGR | 1.05% | 14.60% | 3.77% |
| Annualized Volatility | 2.61% | 17.74% | 4.44% |
| Sharpe Ratio | 0.41 | 0.86 | 0.86 |
| Maximum Drawdown | -6.01% | -33.72% | -9.26% |

### What I Found

The strategy had lower volatility and a smaller maximum drawdown than investing entirely in SPY. However, it also produced significantly lower returns.

It also underperformed the passive 25% SPY portfolio, which achieved higher returns with a similar level of volatility.

This suggests that the strategy's lower market exposure helped limit risk, but its trading signals did not generate enough additional return to make up for the difference.

## Visualizations

The project includes charts showing:

- Portfolio performance compared with both benchmarks
- MRTS versus SPY buy-and-hold performance
- Portfolio drawdowns
- SPY buy and sell signals



## Limitations & Next Steps

This is an initial version of the strategy, and there are several areas I would like to improve:

- Test the strategy over a longer historical period.
- Expand testing to other ETFs.
- Add trade-level statistics such as win rate and average holding period.
- Test different entry and exit thresholds.


**Disclaimer:** This project is for educational and research purposes only and is not investment advice.
