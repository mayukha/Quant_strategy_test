"""
Optimization #1: "Let Winners Run"
====================================
Changes from original:
- REMOVED: 8% take-profit cap
- ADDED: 15% trailing stop
- WIDENED: Stop-loss from 3% to 7%
- KEPT: 10/20 MA crossover with volume confirmation

Expected: +300-400% over 10 years vs +50% original
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import yfinance as yf
from datetime import datetime, timedelta

# Set style
sns.set_style("darkgrid")
plt.rcParams['figure.figsize'] = (16, 10)

def download_data(ticker, start_date, end_date):
    """Download stock data from Yahoo Finance"""
    print(f"Downloading {ticker} data from {start_date} to {end_date}...")
    df = yf.download(ticker, start=start_date, end=end_date, progress=False)
    
    # Fix MultiIndex columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    print(f"Downloaded {len(df)} trading days\n")
    return df

def calculate_indicators(df):
    """Calculate technical indicators"""
    df = df.copy()
    
    # Moving averages
    df['MA_10'] = df['Close'].rolling(window=10).mean()
    df['MA_20'] = df['Close'].rolling(window=20).mean()
    
    # Volume confirmation
    df['Volume_MA_5'] = df['Volume'].rolling(window=5).mean()
    
    # MA crossover signals
    df['MA_Cross'] = np.where(df['MA_10'] > df['MA_20'], 1, 0)
    df['Signal'] = df['MA_Cross'].diff()
    
    return df

def run_optimized_backtest(df, initial_capital=10000):
    """
    Run optimized backtest with:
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
    
    trades = []
    portfolio_values = []
    
    for i in range(len(df)):
        date = df.index[i]
        price = df['Close'].iloc[i]
        ma_10 = df['MA_10'].iloc[i]
        ma_20 = df['MA_20'].iloc[i]
        signal = df['Signal'].iloc[i]
        volume = df['Volume'].iloc[i]
        volume_ma = df['Volume_MA_5'].iloc[i]
        
        # Calculate portfolio value
        portfolio_value = capital + (shares * price if shares > 0 else 0)
        portfolio_values.append({
            'Date': date,
            'Portfolio_Value': portfolio_value,
            'Position': 'Long' if shares > 0 else 'Cash'
        })
        
        # Skip if we don't have enough data for indicators
        if pd.isna(ma_10) or pd.isna(ma_20) or pd.isna(volume_ma):
            continue
        
        # ENTRY SIGNAL
        if position == 0 and signal == 1:
            # Volume confirmation - FIXED: Now comparing scalar values
            if volume > volume_ma:
                shares = capital / price
                entry_price = price
                highest_price = price
                stop_loss = entry_price * (1 - initial_stop_pct)  # 7% stop-loss
                position = 1
                
                trades.append({
                    'Entry_Date': date,
                    'Entry_Price': entry_price,
                    'Shares': shares,
                    'Type': 'ENTRY'
                })
                
                print(f"📈 ENTRY: {date.strftime('%Y-%m-%d')} | Price: ${price:.2f} | Shares: {shares:.2f}")
        
        # UPDATE TRAILING STOP
        elif position == 1:
            # Update highest price seen
            if price > highest_price:
                highest_price = price
                # Update trailing stop (15% below highest)
                trailing_stop = highest_price * (1 - trailing_stop_pct)
                # Only move stop up, never down
                stop_loss = max(stop_loss, trailing_stop)
            
            exit_reason = None
            
            # EXIT SIGNAL 1: MA Cross (10 crosses below 20)
            if signal == -1:
                exit_reason = 'MA_Cross'
            
            # EXIT SIGNAL 2: Stop-loss hit (initial or trailing)
            elif price <= stop_loss:
                exit_reason = 'Stop_Loss'
            
            # Execute exit if triggered
            if exit_reason:
                exit_price = price
                exit_value = shares * exit_price
                pnl = exit_value - capital
                pnl_pct = (exit_value / capital - 1) * 100
                
                trades[-1].update({
                    'Exit_Date': date,
                    'Exit_Price': exit_price,
                    'Exit_Value': exit_value,
                    'PnL': pnl,
                    'PnL_Pct': pnl_pct,
                    'Exit_Reason': exit_reason,
                    'Highest_Price': highest_price,
                    'Days_Held': (date - trades[-1]['Entry_Date']).days
                })
                
                capital = exit_value
                position = 0
                shares = 0
                entry_price = 0
                highest_price = 0
                
                print(f"📉 EXIT ({exit_reason}): {date.strftime('%Y-%m-%d')} | Price: ${exit_price:.2f} | P&L: ${pnl:,.0f} ({pnl_pct:+.1f}%)")
    
    # Close any open position at end
    if position == 1:
        final_price = df['Close'].iloc[-1]
        final_value = shares * final_price
        pnl = final_value - capital
        pnl_pct = (final_value / capital - 1) * 100
        
        trades[-1].update({
            'Exit_Date': df.index[-1],
            'Exit_Price': final_price,
            'Exit_Value': final_value,
            'PnL': pnl,
            'PnL_Pct': pnl_pct,
            'Exit_Reason': 'End_of_Period',
            'Highest_Price': highest_price,
            'Days_Held': (df.index[-1] - trades[-1]['Entry_Date']).days
        })
        capital = final_value
    
    return pd.DataFrame(trades), pd.DataFrame(portfolio_values), capital

def calculate_metrics(trades_df, portfolio_df, final_capital, initial_capital):
    """Calculate performance metrics"""
    
    # Completed trades only
    completed = trades_df[trades_df['Exit_Date'].notna()].copy()
    
    if len(completed) == 0:
        return {}
    
    # Win rate
    winners = completed[completed['PnL'] > 0]
    losers = completed[completed['PnL'] <= 0]
    
    metrics = {
        'Total Return $': final_capital - initial_capital,
        'Total Return %': ((final_capital / initial_capital) - 1) * 100,
        'Total Trades': len(completed),
        'Winning Trades': len(winners),
        'Losing Trades': len(losers),
        'Win Rate %': (len(winners) / len(completed)) * 100 if len(completed) > 0 else 0,
        'Avg Win $': winners['PnL'].mean() if len(winners) > 0 else 0,
        'Avg Loss $': losers['PnL'].mean() if len(losers) > 0 else 0,
        'Largest Win $': winners['PnL'].max() if len(winners) > 0 else 0,
        'Largest Loss $': losers['PnL'].min() if len(losers) > 0 else 0,
        'Avg Days Held': completed['Days_Held'].mean(),
        'Max Days Held': completed['Days_Held'].max()
    }
    
    # Exit reason breakdown
    exit_reasons = completed['Exit_Reason'].value_counts()
    for reason, count in exit_reasons.items():
        metrics[f'Exits: {reason}'] = count
    
    return metrics

def plot_results(df, portfolio_df, trades_df, ticker):
    """Create comprehensive visualization"""
    
    fig = plt.figure(figsize=(20, 12))
    
    # 1. Price with MA and trades
    ax1 = plt.subplot(3, 2, 1)
    ax1.plot(df.index, df['Close'], label='Price', linewidth=1.5, alpha=0.7)
    ax1.plot(df.index, df['MA_10'], label='MA 10', linewidth=1.5, alpha=0.8)
    ax1.plot(df.index, df['MA_20'], label='MA 20', linewidth=1.5, alpha=0.8)
    
    # Mark trades
    completed = trades_df[trades_df['Exit_Date'].notna()]
    for _, trade in completed.iterrows():
        color = 'green' if trade['PnL'] > 0 else 'red'
        ax1.scatter(trade['Entry_Date'], trade['Entry_Price'], color='blue', s=100, marker='^', zorder=5)
        ax1.scatter(trade['Exit_Date'], trade['Exit_Price'], color=color, s=100, marker='v', zorder=5)
        
        # Draw trade line
        ax1.plot([trade['Entry_Date'], trade['Exit_Date']], 
                [trade['Entry_Price'], trade['Exit_Price']], 
                color=color, linewidth=2, alpha=0.5)
    
    ax1.set_title(f'{ticker} - Price Action & Trades', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Price ($)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Portfolio value comparison
    ax2 = plt.subplot(3, 2, 2)
    
    # Strategy portfolio
    ax2.plot(portfolio_df['Date'], portfolio_df['Portfolio_Value'], 
             label='Optimized Strategy V1', linewidth=2.5, color='blue')
    
    # Buy & Hold comparison
    initial_shares = 10000 / df['Close'].iloc[0]
    buy_hold = df['Close'] * initial_shares
    ax2.plot(df.index, buy_hold, label='Buy & Hold', linewidth=2.5, color='orange', alpha=0.7)
    
    ax2.set_title('Portfolio Value: Strategy vs Buy & Hold', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Portfolio Value ($)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. Trade P&L distribution
    ax3 = plt.subplot(3, 2, 3)
    completed = trades_df[trades_df['Exit_Date'].notna()]
    if len(completed) > 0:
        colors = ['green' if x > 0 else 'red' for x in completed['PnL_Pct']]
        ax3.bar(range(len(completed)), completed['PnL_Pct'], color=colors, alpha=0.7)
        ax3.axhline(y=0, color='black', linestyle='-', linewidth=1)
        ax3.set_title('Trade Returns (%)', fontsize=14, fontweight='bold')
        ax3.set_xlabel('Trade Number')
        ax3.set_ylabel('Return (%)')
        ax3.grid(True, alpha=0.3, axis='y')
    
    # 4. Exit reasons pie chart
    ax4 = plt.subplot(3, 2, 4)
    if len(completed) > 0:
        exit_counts = completed['Exit_Reason'].value_counts()
        colors_map = {
            'MA_Cross': '#3498db',
            'Stop_Loss': '#e74c3c',
            'End_of_Period': '#95a5a6'
        }
        colors = [colors_map.get(reason, '#7f8c8d') for reason in exit_counts.index]
        ax4.pie(exit_counts.values, labels=exit_counts.index, autopct='%1.1f%%', 
                colors=colors, startangle=90)
        ax4.set_title('Exit Reasons', fontsize=14, fontweight='bold')
    
    # 5. Days held distribution
    ax5 = plt.subplot(3, 2, 5)
    if len(completed) > 0:
        ax5.hist(completed['Days_Held'], bins=20, color='skyblue', edgecolor='black', alpha=0.7)
        ax5.axvline(completed['Days_Held'].mean(), color='red', linestyle='--', 
                   linewidth=2, label=f'Mean: {completed["Days_Held"].mean():.0f} days')
        ax5.set_title('Trade Duration Distribution', fontsize=14, fontweight='bold')
        ax5.set_xlabel('Days Held')
        ax5.set_ylabel('Frequency')
        ax5.legend()
        ax5.grid(True, alpha=0.3, axis='y')
    
    # 6. Cumulative returns comparison
    ax6 = plt.subplot(3, 2, 6)
    portfolio_df['Strategy_Return'] = (portfolio_df['Portfolio_Value'] / 10000 - 1) * 100
    buy_hold_return = (buy_hold / 10000 - 1) * 100
    
    ax6.plot(portfolio_df['Date'], portfolio_df['Strategy_Return'], 
             label='Optimized Strategy V1', linewidth=2.5, color='blue')
    ax6.plot(df.index, buy_hold_return, 
             label='Buy & Hold', linewidth=2.5, color='orange', alpha=0.7)
    ax6.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax6.set_title('Cumulative Returns (%)', fontsize=14, fontweight='bold')
    ax6.set_ylabel('Return (%)')
    ax6.legend()
    ax6.grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig

def main():
    # Configuration
    TICKER = 'AAPL'
    START_DATE = '2015-01-01'
    END_DATE = '2025-01-01'
    INITIAL_CAPITAL = 10000
    
    print("=" * 80)
    print("OPTIMIZATION #1: LET WINNERS RUN")
    print("=" * 80)
    print("\nStrategy Changes:")
    print("  ❌ REMOVED: 8% take-profit cap")
    print("  ✅ ADDED: 15% trailing stop")
    print("  ✅ WIDENED: Stop-loss from 3% to 7%")
    print("  ✅ KEPT: 10/20 MA crossover\n")
    print("=" * 80)
    
    # Download data
    df = download_data(TICKER, START_DATE, END_DATE)
    
    # Calculate indicators
    df = calculate_indicators(df)
    
    # Run backtest
    print("\n" + "=" * 80)
    print("EXECUTING TRADES")
    print("=" * 80 + "\n")
    
    trades_df, portfolio_df, final_capital = run_optimized_backtest(df, INITIAL_CAPITAL)
    
    # Calculate metrics
    metrics = calculate_metrics(trades_df, portfolio_df, final_capital, INITIAL_CAPITAL)
    
    # Calculate buy & hold for comparison
    buy_hold_final = (df['Close'].iloc[-1] / df['Close'].iloc[0]) * INITIAL_CAPITAL
    buy_hold_return = ((buy_hold_final / INITIAL_CAPITAL) - 1) * 100
    
    # Print results
    print("\n" + "=" * 80)
    print("FINAL RESULTS")
    print("=" * 80)
    print(f"\n{'Metric':<30} {'Value':>20}")
    print("-" * 80)
    
    print(f"\n{'RETURNS':^50}")
    print("-" * 80)
    print(f"{'Initial Capital':<30} ${INITIAL_CAPITAL:>19,}")
    print(f"{'Final Capital (Strategy)':<30} ${final_capital:>19,.2f}")
    print(f"{'Total Return (Strategy)':<30} {metrics['Total Return %']:>19.2f}%")
    print(f"{'Final Capital (Buy & Hold)':<30} ${buy_hold_final:>19,.2f}")
    print(f"{'Total Return (Buy & Hold)':<30} {buy_hold_return:>19.2f}%")
    print(f"{'Difference':<30} ${final_capital - buy_hold_final:>19,.2f}")
    
    print(f"\n{'TRADE STATISTICS':^50}")
    print("-" * 80)
    print(f"{'Total Trades':<30} {metrics['Total Trades']:>20}")
    print(f"{'Winning Trades':<30} {metrics['Winning Trades']:>20}")
    print(f"{'Losing Trades':<30} {metrics['Losing Trades']:>20}")
    print(f"{'Win Rate':<30} {metrics['Win Rate %']:>19.1f}%")
    
    print(f"\n{'PROFIT/LOSS':^50}")
    print("-" * 80)
    print(f"{'Average Win':<30} ${metrics['Avg Win $']:>19,.2f}")
    print(f"{'Average Loss':<30} ${metrics['Avg Loss $']:>19,.2f}")
    print(f"{'Largest Win':<30} ${metrics['Largest Win $']:>19,.2f}")
    print(f"{'Largest Loss':<30} ${metrics['Largest Loss $']:>19,.2f}")
    
    print(f"\n{'TRADE DURATION':^50}")
    print("-" * 80)
    print(f"{'Average Days Held':<30} {metrics['Avg Days Held']:>19.1f}")
    print(f"{'Max Days Held':<30} {metrics['Max Days Held']:>20}")
    
    print(f"\n{'EXIT BREAKDOWN':^50}")
    print("-" * 80)
    for key, value in metrics.items():
        if key.startswith('Exits:'):
            print(f"{key:<30} {value:>20}")
    
    print("\n" + "=" * 80)
    
    # Create visualization
    fig = plot_results(df, portfolio_df, trades_df, TICKER)
    plt.savefig('optimization_v1_results.png', dpi=300, bbox_inches='tight')
    print("\n✅ Chart saved as 'optimization_v1_results.png'")
    plt.show()
    
    # Save detailed trades
    completed_trades = trades_df[trades_df['Exit_Date'].notna()]
    completed_trades.to_csv('optimization_v1_trades.csv', index=False)
    print("✅ Trades saved as 'optimization_v1_trades.csv'")
    
    return metrics, final_capital, buy_hold_final

if __name__ == "__main__":
    metrics, strategy_final, buy_hold_final = main()