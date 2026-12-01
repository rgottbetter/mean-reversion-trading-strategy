import yfinance as yf
import pandas as pd
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt

start_date = datetime(2025, 10, 1)
end_date = datetime(2026, 12, 1)
ticker_symbol = 'SPY'

def load_data(ticker_symbol, start_date, end_date):


    if isinstance(ticker_symbol, str):
        tickers = [ticker_symbol]

    data = yf.download(
        tickers=tickers,
        start=start_date,
        end=end_date,
        auto_adjust=False,
        progress=False,
        group_by="column",
    )
    # Flatten MultiIndex columns
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    if data.empty:
        raise ValueError("No data returned from Yahoo Finance. Check tickers/dates.")

    return data
def calculate_indicators(data, lookback=20):

    data = data.copy()

    # Calculate rolling average
    data["Rolling_Mean"] = (
        data["Adj Close"]
        .rolling(window=lookback)
        .mean()
    )

    # Calculate rolling standard deviation
    data["Rolling_Std"] = (
        data["Adj Close"]
        .rolling(window=lookback)
        .std()
    )

    # Calculate Z-score
    data["Z_Score"] = (
        (data["Adj Close"] - data["Rolling_Mean"])
        / data["Rolling_Std"]
    )

    # Remove infinite values
    data["Z_Score"] = data["Z_Score"].replace(
        [float("inf"), float("-inf")],
        pd.NA
    )

    return data

import pandas as pd


def generate_signals(
    data,
    entry_threshold=-2.0,
    exit_threshold=0.0,
    stop_loss=0.05
):

    data = data.copy()

    position = 0
    entry_price = None

    positions = []
    signals = []

    for _, row in data.iterrows():

        price = row["Adj Close"]
        z_score = row["Z_Score"]

        signal = 0

        if pd.isna(z_score) or pd.isna(price):
            positions.append(position)
            signals.append(signal)
            continue

        # Check stop-loss
        if position == 1:

            if price <= entry_price * (1 - stop_loss):

                position = 0
                entry_price = None
                signal = -1
                
                
                positions.append(position)
                signals.append(signal)
                continue

        # Check exit condition
        if position == 1 and z_score >= exit_threshold:

            position = 0
            entry_price = None
            signal = -1

        # Check entry condition
        elif position == 0 and z_score < entry_threshold:

            position = 1
            entry_price = price
            signal = 1

        positions.append(position)
        signals.append(signal)

    data["Position"] = positions
    data["Signal"] = signals

    return data



#assumes a fixed 25% allocation per ETF based on initial portfolio capital. We'll keep this assumption consistent when comparing results.
def run_backtest(
    signal_data,
    initial_capital=100_000,
    position_size=0.25,
    transaction_cost=0.001
):

    returns = signal_data["Adj Close"].pct_change().fillna(0)

    positions = signal_data["Position"]

    # Use previous day's position for current day's returns
    active_positions = positions.shift(1).fillna(0)

    # Calculate portfolio returns
    portfolio_returns = (
        active_positions * returns * position_size
    )

    # Calculate transaction costs
    turnover = positions.diff().abs()
    turnover.iloc[0] = abs(positions.iloc[0])

    trading_costs = (
        turnover * position_size * transaction_cost
    )

    # Deduct transaction costs
    portfolio_returns = portfolio_returns - trading_costs

    # Calculate portfolio equity
    equity = initial_capital * (
        1 + portfolio_returns
    ).cumprod()

    results = pd.DataFrame(index=signal_data.index)

    results["Portfolio_Return"] = portfolio_returns
    results["Portfolio_Value"] = equity
    results["Daily_Costs"] = trading_costs
    results["Active_Positions"] = active_positions

    return results


#measure whether the strategy actually added value
def calculate_performance(results, initial_capital=100_000):
    returns = results["Portfolio_Return"].dropna()

    final_value = results["Portfolio_Value"].iloc[-1]

    # Total return
    total_return = (
        final_value / initial_capital
    ) - 1

    # Annualized return
    years = len(returns) / 252

    cagr = (
        (final_value / initial_capital) ** (1 / years) - 1
        if years > 0 else np.nan
    )

    # Annualized volatility
    volatility = returns.std() * np.sqrt(252)

    # Sharpe ratio (assuming zero risk-free rate initially)
    sharpe = (
        returns.mean() / returns.std() * np.sqrt(252)
        if returns.std() > 0 else np.nan
    )

    # Maximum drawdown
    drawdown = (
        results["Portfolio_Value"]
        / results["Portfolio_Value"].cummax()
    ) - 1

    max_drawdown = drawdown.min()

    metrics = {
        "Initial Capital": initial_capital,
        "Final Portfolio Value": final_value,
        "Total Return": total_return,
        "CAGR": cagr,
        "Annualized Volatility": volatility,
        "Sharpe Ratio": sharpe,
        "Maximum Drawdown": max_drawdown
    }

    return pd.Series(metrics)

    
def compare_portfolios(signal_data, backtest_data, initial_capital=100_000):

    # SPY daily returns
    spy_returns = signal_data["Adj Close"].pct_change().fillna(0)

    # MRTS strategy returns
    mrts_returns = backtest_data["Portfolio_Return"]

    # 100% SPY buy and hold
    buy_hold_returns = spy_returns

    # 25% SPY + 75% cash
    passive_returns = spy_returns * 0.25

    # Create benchmark results DataFrames
    spy_results = pd.DataFrame({
        "Portfolio_Return": buy_hold_returns
    })
    spy_results["Portfolio_Value"] = (
        initial_capital * (1 + spy_results["Portfolio_Return"]).cumprod()
    )

    passive_results = pd.DataFrame({
        "Portfolio_Return": passive_returns
    })
    passive_results["Portfolio_Value"] = (
        initial_capital * (1 + passive_results["Portfolio_Return"]).cumprod()
    )

    # Calculate performance for each portfolio
    comparison = pd.DataFrame({
        "MRTS": calculate_performance(backtest_data, initial_capital),
        "SPY Buy & Hold": calculate_performance(spy_results, initial_capital),
        "Passive 25% SPY": calculate_performance(passive_results, initial_capital)
    })

    return comparison


#visualization

def plot_portfolio_comparison(signal_data, backtest_data, initial_capital=100_000):

    # Daily SPY returns
    spy_returns = signal_data["Adj Close"].pct_change().fillna(0)

    # MRTS equity
    mrts_equity = backtest_data["Portfolio_Value"]

    # 100% SPY buy and hold
    spy_equity = initial_capital * (1 + spy_returns).cumprod()

    # 25% SPY + 75% cash
    passive_equity = initial_capital * (1 + spy_returns * 0.25).cumprod()

    # Plot all three portfolios
    plt.figure(figsize=(12, 6))

    plt.plot(
        mrts_equity.index,
        mrts_equity,
        label="MRTS Strategy"
    )

    plt.plot(
        spy_equity.index,
        spy_equity,
        label="SPY Buy & Hold",
        alpha=0.8
    )

    plt.plot(
        passive_equity.index,
        passive_equity,
        label="Passive 25% SPY",
        alpha=0.8
    )

    plt.title("Portfolio Performance Comparison")
    plt.xlabel("Date")
    plt.ylabel("Portfolio Value ($)")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.show()

def plot_equity_curve(
    results,
    signal_data,
    benchmark,
    initial_capital=100_000
):

    # Calculate benchmark buy-and-hold performance
    benchmark_prices = signal_data["Adj Close"]

    benchmark_returns = benchmark_prices.pct_change().fillna(0)

    benchmark_equity = (
        initial_capital * (1 + benchmark_returns).cumprod()
    )

    # Align benchmark with strategy dates
    benchmark_equity = benchmark_equity.reindex(
        results.index
    ).ffill()

    # Plot equity curves
    plt.figure(figsize=(12, 6))

    plt.plot(
        results.index,
        results["Portfolio_Value"],
        label="MRTS Strategy"
    )

    plt.plot(
        benchmark_equity.index,
        benchmark_equity,
        label=f"{benchmark} Buy & Hold",
        alpha=0.8
    )

    plt.title("MRTS vs. Buy-and-Hold Performance")
    plt.xlabel("Date")
    plt.ylabel("Portfolio Value ($)")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.show()


def plot_drawdown(results):

    equity = results["Portfolio_Value"]

    drawdown = equity / equity.cummax() - 1

    plt.figure(figsize=(12, 5))

    plt.plot(
        drawdown.index,
        drawdown * 100,
        label="Portfolio Drawdown"
    )

    plt.title("MRTS Portfolio Drawdown")
    plt.xlabel("Date")
    plt.ylabel("Drawdown (%)")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.show()


def plot_trading_signals(signal_data, ticker):

    df = signal_data

    plt.figure(figsize=(12, 6))

    plt.plot(
        df.index,
        df["Adj Close"],
        label="Adjusted Close"
    )

    plt.plot(
        df.index,
        df["Rolling_Mean"],
        label="20-Day Rolling Mean",
        alpha=0.8
    )

    # Entry points
    entries = df[df["Signal"] == 1]

    # Exit points
    exits = df[df["Signal"] == -1]

    plt.scatter(
        entries.index,
        entries["Adj Close"],
        marker="^",
        label="Buy",
        s=80
    )

    plt.scatter(
        exits.index,
        exits["Adj Close"],
        marker="v",
        label="Sell",
        s=80
    )

    plt.title(f"{ticker} Mean-Reversion Trading Signals")
    plt.xlabel("Date")
    plt.ylabel("Adjusted Price ($)")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.show()

def main():

    data = load_data(ticker_symbol, start_date, end_date)

    market_data = calculate_indicators(data, lookback=20)

    signal_data = generate_signals(
        market_data,
        entry_threshold=-2.0,
        exit_threshold=0.0,
        stop_loss=0.05
    )

    backtest_data = run_backtest(
        signal_data,
        initial_capital=100_000,
        position_size=0.25,
        transaction_cost=0.001
    )

    # Individual MRTS performance
    performance_data = calculate_performance(backtest_data)

    # Portfolio comparison
    comparison = compare_portfolios(signal_data, backtest_data)


    # VISUALIZATIONS

    equitycurve = plot_equity_curve(
        backtest_data,
        signal_data,
        benchmark=ticker_symbol,
        initial_capital=100_000
    )

    drawdown = plot_drawdown(backtest_data)

    trading_signal = plot_trading_signals(
        signal_data,
        ticker_symbol
    )

    portfolio_comparison = plot_portfolio_comparison(
        signal_data,
        backtest_data,
        initial_capital=100_000
    )
    plt.show()
    # Print results
    print("\nMRTS PERFORMANCE")
    print(performance_data)

    print("\nPORTFOLIO PERFORMANCE COMPARISON")
    print(comparison.round(4))
    


if __name__ == "__main__":
    main()
