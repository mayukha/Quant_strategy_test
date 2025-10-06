"""
Enhanced Strategy Comparison Tool
==================================
Compare multiple strategies with detailed analytics and visualizations
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import yfinance as yf
from datetime import datetime

sns.set_style("darkgrid")
plt.rcParams['figure.figsize'] = (20, 14)

def download_data(ticker, start_date, end_date):
    """Download stock data"""
    print(f"Downloading {ticker} data...")
    df = yf.download(ticker, start=start_date, end=end_date, progress=False)
    
    # Fix MultiIndex columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    print(f"Downloaded {len(df)} trading days\n")
    return df

def calculate_indicators(df):
    """Calculate technical indicators"""
    df = df.copy()
    df['MA_10'] = df['Close'].rolling(window=10).mean()
    df['MA_20'] = df['Close'].rolling(window=20).mean()
    df['Volume_MA_5'] = df['Volume'].rolling(window=5).mean()
    df['MA_Cross'] = np.where(df['MA_10'] > df['MA_20'], 1, 0)
    df['Signal'] = df['MA_Cross'].diff()
    return df

def run_original_strategy(df, initial_capital=10000):
    """
    Original Strategy:
    - 8% take-profit cap
    - 3% stop-loss
    - 10/20 MA crossover
    """
    capital = initial_capital
    position = 0
    shares = 0
    entry_price = 0
    
    portfolio_values = []
    trades_count = 0
    winning_trades = 0
    losing_trades = 0
    total_pnl = 0
    
    for i in range(len(df)):
        price = df['Close'].iloc[i]
        ma_10 = df['MA_10'].iloc[i]
        ma_20 = df['MA_20'].iloc[i]
        signal = df['Signal'].iloc[i]
        volume = df['Volume'].iloc[i]
        volume_ma = df['Volume_MA_5'].iloc[i]
        
        portfolio_value = capital + (shares * price if shares > 0 else 0)
        portfolio_values.append(portfolio_value)
        
        if pd.isna(ma_10) or pd.isna(ma_20) or pd.isna(volume_ma):
            continue
        
        # Entry
        if position == 0 and signal == 1:
            if volume > volume_ma:
                shares = capital / price
                entry_price = price
                position = 1
                trades_count += 1
        
        # Exit
        elif position == 1:
            gain_pct = (price - entry_price) / entry_price
            
            exit_triggered = False
            # Take profit at 8%
            if gain_pct >= 0.08:
                exit_triggered = True
            # Stop loss at -3%
            elif gain_pct <= -0.03:
                exit_triggered = True
            # MA cross exit
            elif signal == -1:
                exit_triggered = True
            
            if exit_triggered:
                exit_value = shares * price
                pnl = exit_value - capital
                total_pnl += pnl
                
                if pnl > 0:
                    winning_trades += 1
                else:
                    losing_trades += 1
                
                capital = exit_value
                position = 0
                shares = 0
    
    # Close final position
    if position == 1:
        final_value = shares * df['Close'].iloc[-1]
        pnl = final_value - capital
        total_pnl += pnl
        if pnl > 0:
            winning_trades += 1
        else:
            losing_trades += 1
        capital = final_value
    
    return {
        'final_capital': capital,
        'portfolio_values': portfolio_values,
        'trades_count': trades_count,
        'winning_trades': winning_trades,
        'losing_trades': losing_trades,
        'total_pnl': total_pnl
    }

def run_optimized_v1(df, initial_capital=10000):
    """
    Optimized V1: "Let Winners Run"
    - NO take-profit cap
    - 15% trailing stop
    - 7% initial stop-loss
    """
    capital = initial_capital
    position = 0
    shares = 0
    entry_price = 0
    highest_price = 0
    stop_loss = 0
    trailing_stop_pct = 0.15
    initial_stop_pct = 0.07
    
    portfolio_values = []
    trades_count = 0
    winning_trades = 0
    losing_trades = 0
    total_pnl = 0
    
    for i in range(len(df)):
        price = df['Close'].iloc[i]
        ma_10 = df['MA_10'].iloc[i]
        ma_20 = df['MA_20'].iloc[i]
        signal = df['Signal'].iloc[i]
        volume = df['Volume'].iloc[i]
        volume_ma = df['Volume_MA_5'].iloc[i]
        
        portfolio_value = capital + (shares * price if shares > 0 else 0)
        portfolio_values.append(portfolio_value)
        
        if pd.isna(ma_10) or pd.isna(ma_20) or pd.isna(volume_ma):
            continue
        
        # Entry
        if position == 0 and signal == 1:
            if volume > volume_ma:
                shares = capital / price
                entry_price = price
                highest_price = price
                stop_loss = entry_price * (1 - initial_stop_pct)
                position = 1
                trades_count += 1
        
        # Update trailing stop
        elif position == 1:
            if price > highest_price:
                highest_price = price
                trailing_stop = highest_price * (1 - trailing_stop_pct)
                stop_loss = max(stop_loss, trailing_stop)
            
            exit_triggered = False
            # MA cross exit
            if signal == -1:
                exit_triggered = True
            # Stop loss hit
            elif price <= stop_loss:
                exit_triggered = True
            
            if exit_triggered:
                exit_value = shares * price
                pnl = exit_value - capital
                total_pnl += pnl
                
                if pnl > 0:
                    winning_trades += 1
                else:
                    losing_trades += 1
                
                capital = exit_value
                position = 0
                shares = 0
    
    # Close final position
    if position == 1:
        final_value = shares * df['Close'].iloc[-1]
        pnl = final_value - capital
        total_pnl += pnl
        if pnl > 0:
            winning_trades += 1
        else:
            losing_trades += 1
        capital = final_value
    
    return {
        'final_capital': capital,
        'portfolio_values': portfolio_values,
        'trades_count': trades_count,
        'winning_trades': winning_trades,
        'losing_trades': losing_trades,
        'total_pnl': total_pnl
    }

def calculate_buy_hold(df, initial_capital=10000):
    """Calculate buy and hold returns"""
    initial_price = df['Close'].iloc[0]
    shares = initial_capital / initial_price
    portfolio_values = [price * shares for price in df['Close']]
    final_capital = df['Close'].iloc[-1] * shares
    
    return {
        'final_capital': final_capital,
        'portfolio_values': portfolio_values,
        'trades_count': 1,
        'winning_trades': 1 if final_capital > initial_capital else 0,
        'losing_trades': 0 if final_capital > initial_capital else 1,
        'total_pnl': final_capital - initial_capital
    }

def calculate_advanced_metrics(results, df, initial_capital):
    """Calculate advanced performance metrics"""
    portfolio_values = np.array(results['portfolio_values'])
    returns = np.diff(portfolio_values) / portfolio_values[:-1]
    
    # Sharpe Ratio (assuming 252 trading days, 2% risk-free rate)
    excess_returns = returns - (0.02 / 252)
    sharpe = np.sqrt(252) * np.mean(excess_returns) / np.std(returns) if len(returns) > 0 else 0
    
    # Maximum Drawdown
    cummax = np.maximum.accumulate(portfolio_values)
    drawdowns = (portfolio_values - cummax) / cummax
    max_drawdown = np.min(drawdowns) * 100
    
    # Win Rate
    total_trades = results['winning_trades'] + results['losing_trades']
    win_rate = (results['winning_trades'] / total_trades * 100) if total_trades > 0 else 0
    
    # Total Return
    total_return = (results['final_capital'] / initial_capital - 1) * 100
    
    # CAGR (Compound Annual Growth Rate)
    years = len(df) / 252
    cagr = ((results['final_capital'] / initial_capital) ** (1 / years) - 1) * 100 if years > 0 else 0
    
    # Volatility (annualized)
    volatility = np.std(returns) * np.sqrt(252) * 100 if len(returns) > 0 else 0
    
    return {
        'Total Return (%)': total_return,
        'CAGR (%)': cagr,
        'Sharpe Ratio': sharpe,
        'Max Drawdown (%)': max_drawdown,
        'Volatility (%)': volatility,
        'Win Rate (%)': win_rate,
        'Total Trades': total_trades,
        'Final Capital ($)': results['final_capital']
    }

def create_comparison_visualization(df, strategies_data, ticker):
    """Create comprehensive comparison visualization"""
    
    fig = plt.figure(figsize=(24, 16))
    
    # 1. Portfolio Value Comparison (Large)
    ax1 = plt.subplot(3, 3, (1, 2))
    for name, data in strategies_data.items():
        ax1.plot(df.index, data['portfolio_values'], label=name, linewidth=2.5, alpha=0.8)
    ax1.set_title(f'{ticker} - Portfolio Value Comparison', fontsize=16, fontweight='bold')
    ax1.set_ylabel('Portfolio Value ($)', fontsize=12)
    ax1.legend(fontsize=11, loc='upper left')
    ax1.grid(True, alpha=0.3)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
    
    # 2. Cumulative Returns Comparison
    ax2 = plt.subplot(3, 3, 3)
    for name, data in strategies_data.items():
        returns = [(v / 10000 - 1) * 100 for v in data['portfolio_values']]
        ax2.plot(df.index, returns, label=name, linewidth=2.5, alpha=0.8)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax2.set_title('Cumulative Returns (%)', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Return (%)', fontsize=12)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    # 3. Final Capital Comparison (Bar Chart)
    ax3 = plt.subplot(3, 3, 4)
    names = list(strategies_data.keys())
    final_capitals = [strategies_data[name]['final_capital'] for name in names]
    colors = ['#3498db', '#2ecc71', '#f39c12']
    bars = ax3.bar(names, final_capitals, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
    ax3.set_title('Final Capital Comparison', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Final Capital ($)', fontsize=12)
    ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height,
                f'${height:,.0f}',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    ax3.grid(True, alpha=0.3, axis='y')
    
    # 4. Total Return % Comparison
    ax4 = plt.subplot(3, 3, 5)
    returns_pct = [(strategies_data[name]['final_capital'] / 10000 - 1) * 100 for name in names]
    colors_return = ['green' if r > 0 else 'red' for r in returns_pct]
    bars = ax4.bar(names, returns_pct, color=colors_return, alpha=0.7, edgecolor='black', linewidth=1.5)
    ax4.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax4.set_title('Total Return Comparison', fontsize=14, fontweight='bold')
    ax4.set_ylabel('Return (%)', fontsize=12)
    
    # Add value labels
    for bar in bars:
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:+.1f}%',
                ha='center', va='bottom' if height > 0 else 'top', 
                fontsize=11, fontweight='bold')
    ax4.grid(True, alpha=0.3, axis='y')
    
    # 5. Trade Count Comparison
    ax5 = plt.subplot(3, 3, 6)
    trade_counts = [strategies_data[name]['trades_count'] for name in names]
    bars = ax5.bar(names, trade_counts, color='#9b59b6', alpha=0.7, edgecolor='black', linewidth=1.5)
    ax5.set_title('Total Trades', fontsize=14, fontweight='bold')
    ax5.set_ylabel('Number of Trades', fontsize=12)
    
    for bar in bars:
        height = bar.get_height()
        ax5.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    ax5.grid(True, alpha=0.3, axis='y')
    
    # 6. Win Rate Comparison
    ax6 = plt.subplot(3, 3, 7)
    win_rates = []
    for name in names:
        total = strategies_data[name]['winning_trades'] + strategies_data[name]['losing_trades']
        wr = (strategies_data[name]['winning_trades'] / total * 100) if total > 0 else 0
        win_rates.append(wr)
    
    bars = ax6.bar(names, win_rates, color='#1abc9c', alpha=0.7, edgecolor='black', linewidth=1.5)
    ax6.set_title('Win Rate Comparison', fontsize=14, fontweight='bold')
    ax6.set_ylabel('Win Rate (%)', fontsize=12)
    ax6.set_ylim(0, 100)
    
    for bar in bars:
        height = bar.get_height()
        ax6.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}%',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    ax6.grid(True, alpha=0.3, axis='y')
    
    # 7. Drawdown Comparison
    ax7 = plt.subplot(3, 3, 8)
    for name, data in strategies_data.items():
        portfolio_values = np.array(data['portfolio_values'])
        cummax = np.maximum.accumulate(portfolio_values)
        drawdowns = (portfolio_values - cummax) / cummax * 100
        ax7.plot(df.index, drawdowns, label=name, linewidth=2, alpha=0.8)
    
    ax7.fill_between(df.index, 0, ax7.get_ylim()[0], alpha=0.1, color='red')
    ax7.set_title('Drawdown Comparison', fontsize=14, fontweight='bold')
    ax7.set_ylabel('Drawdown (%)', fontsize=12)
    ax7.legend(fontsize=10)
    ax7.grid(True, alpha=0.3)
    
    # 8. Rolling Returns (30-day)
    ax8 = plt.subplot(3, 3, 9)
    window = 30
    for name, data in strategies_data.items():
        pv = pd.Series(data['portfolio_values'], index=df.index)
        rolling_returns = pv.pct_change(window) * 100
        ax8.plot(df.index, rolling_returns, label=name, linewidth=2, alpha=0.8)
    
    ax8.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax8.set_title(f'{window}-Day Rolling Returns', fontsize=14, fontweight='bold')
    ax8.set_ylabel('Return (%)', fontsize=12)
    ax8.legend(fontsize=10)
    ax8.grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig

def print_comparison_table(metrics_dict):
    """Print formatted comparison table"""
    
    print("\n" + "=" * 120)
    print("STRATEGY COMPARISON - PERFORMANCE METRICS")
    print("=" * 120)
    
    # Get all metric names
    metric_names = list(next(iter(metrics_dict.values())).keys())
    
    # Print header
    print(f"\n{'Metric':<30}", end='')
    for strategy_name in metrics_dict.keys():
        print(f"{strategy_name:>25}", end='')
    print()
    print("-" * 120)
    
    # Print each metric
    for metric in metric_names:
        print(f"{metric:<30}", end='')
        for strategy_name in metrics_dict.keys():
            value = metrics_dict[strategy_name][metric]
            
            if 'Return' in metric or 'CAGR' in metric or 'Drawdown' in metric or 'Volatility' in metric or 'Win Rate' in metric:
                print(f"{value:>24.2f}%", end='')
            elif 'Sharpe' in metric:
                print(f"{value:>25.2f}", end='')
            elif 'Capital' in metric:
                print(f"${value:>24,.2f}", end='')
            else:
                print(f"{value:>25.0f}", end='')
        print()
    
    print("-" * 120)
    
    # Print winner analysis
    print("\n" + "=" * 120)
    print("WINNER ANALYSIS")
    print("=" * 120)
    
    winners = {}
    for metric in metric_names:
        values = {name: metrics_dict[name][metric] for name in metrics_dict.keys()}
        
        if 'Drawdown' in metric:  # Lower is better
            winner = min(values, key=values.get)
        else:  # Higher is better
            winner = max(values, key=values.get)
        
        winners[metric] = winner
        print(f"{metric:<30} 🏆 {winner}")
    
    print("=" * 120)

def main():
    # Configuration
    TICKER = 'AAPL'
    START_DATE = '2015-01-01'
    END_DATE = '2025-01-01'
    INITIAL_CAPITAL = 10000
    
    print("=" * 120)
    print("COMPREHENSIVE STRATEGY COMPARISON ANALYSIS")
    print("=" * 120)
    print(f"\nTicker: {TICKER}")
    print(f"Period: {START_DATE} to {END_DATE}")
    print(f"Initial Capital: ${INITIAL_CAPITAL:,}")
    print("=" * 120)
    
    # Download and prepare data
    df = download_data(TICKER, START_DATE, END_DATE)
    df = calculate_indicators(df)
    
    # Run all strategies
    print("\n📊 Running strategies...\n")
    
    print("1️⃣  Running Original Strategy...")
    original_results = run_original_strategy(df, INITIAL_CAPITAL)
    
    print("2️⃣  Running Optimized V1 Strategy...")
    optimized_v1_results = run_optimized_v1(df, INITIAL_CAPITAL)
    
    print("3️⃣  Calculating Buy & Hold...")
    buy_hold_results = calculate_buy_hold(df, INITIAL_CAPITAL)
    
    # Compile results
    strategies_data = {
        'Original Strategy': original_results,
        'Optimized V1': optimized_v1_results,
        'Buy & Hold': buy_hold_results
    }
    
    # Calculate advanced metrics
    print("\n📈 Calculating metrics...\n")
    metrics_dict = {}
    for name, results in strategies_data.items():
        metrics_dict[name] = calculate_advanced_metrics(results, df, INITIAL_CAPITAL)
    
    # Print comparison table
    print_comparison_table(metrics_dict)
    
    # Create visualizations
    print("\n📊 Creating visualizations...")
    fig = create_comparison_visualization(df, strategies_data, TICKER)
    
    # Save results
    filename = f'strategy_comparison_{TICKER}_{datetime.now().strftime("%Y%m%d")}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n✅ Chart saved as '{filename}'")
    
    # Save metrics to CSV
    metrics_df = pd.DataFrame(metrics_dict).T
    csv_filename = f'strategy_metrics_{TICKER}_{datetime.now().strftime("%Y%m%d")}.csv'
    metrics_df.to_csv(csv_filename)
    print(f"✅ Metrics saved as '{csv_filename}'")
    
    plt.show()
    
    return metrics_dict, strategies_data

if __name__ == "__main__":
    metrics, strategies = main()
    