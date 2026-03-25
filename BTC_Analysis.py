import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pycoingecko import CoinGeckoAPI

# ── 1. Fetch data ────────────────────────────────────────────────────────────
cg = CoinGeckoAPI()
bitcoin_data = cg.get_coin_market_chart_by_id(id='bitcoin', vs_currency='usd', days=30)

# ── 2. Build DataFrames ──────────────────────────────────────────────────────
prices_df = pd.DataFrame(bitcoin_data['prices'], columns=['timestamp', 'price'])
volumes_df = pd.DataFrame(bitcoin_data['total_volumes'], columns=['timestamp', 'volume'])
market_cap_df = pd.DataFrame(bitcoin_data['market_caps'], columns=['timestamp', 'market_cap'])

df = prices_df.copy()
df['date'] = pd.to_datetime(df['timestamp'], unit='ms')
df['volume'] = volumes_df['volume']
df['market_cap'] = market_cap_df['market_cap']
df = df[['date', 'price', 'volume', 'market_cap']]

# ── 3. Derived metrics ───────────────────────────────────────────────────────
df['daily_return'] = df['price'].pct_change() * 100          # % change
df['7d_ma']        = df['price'].rolling(7).mean()            # 7-day moving avg
df['14d_ma']       = df['price'].rolling(14).mean()           # 14-day moving avg
df['volatility']   = df['daily_return'].rolling(7).std()      # 7-day rolling vol
df['cum_return']   = (df['price'] / df['price'].iloc[0] - 1) * 100  # cumulative %

# ── 4. Summary stats ─────────────────────────────────────────────────────────
print("=" * 55)
print("       BITCOIN 30-DAY ANALYSIS SUMMARY (USD)")
print("=" * 55)
print(f"  Period         : {df['date'].iloc[0].date()}  →  {df['date'].iloc[-1].date()}")
print(f"  Start price    : ${df['price'].iloc[0]:,.2f}")
print(f"  End price      : ${df['price'].iloc[-1]:,.2f}")
print(f"  Highest price  : ${df['price'].max():,.2f}  ({df.loc[df['price'].idxmax(), 'date'].date()})")
print(f"  Lowest price   : ${df['price'].min():,.2f}  ({df.loc[df['price'].idxmin(), 'date'].date()})")
print(f"  Total return   : {df['cum_return'].iloc[-1]:+.2f}%")
print(f"  Avg daily chg  : {df['daily_return'].mean():+.2f}%")
print(f"  Max daily gain : {df['daily_return'].max():+.2f}%")
print(f"  Max daily loss : {df['daily_return'].min():+.2f}%")
print(f"  Avg volatility : {df['volatility'].mean():.2f}%  (7-day rolling std)")
print(f"  Avg volume     : ${df['volume'].mean():,.0f}")
print("=" * 55)

# ── 5. Plot ──────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(4, 1, figsize=(13, 16), facecolor='#0d1117')
fig.suptitle('Bitcoin 30-Day Analysis', fontsize=18, fontweight='bold',
             color='white', y=0.98)

plot_cfg = dict(color='white', labelsize=9)

def style_ax(ax, title):
    ax.set_facecolor('#161b22')
    ax.set_title(title, color='#e6edf3', fontsize=11, pad=8)
    ax.tick_params(colors='#8b949e', labelsize=9)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
    for spine in ax.spines.values():
        spine.set_edgecolor('#30363d')
    ax.grid(axis='y', color='#21262d', linewidth=0.6)

# — Panel 1: Price + Moving Averages
ax1 = axes[0]
ax1.plot(df['date'], df['price'], color='#58a6ff', linewidth=1.8, label='Price')
ax1.plot(df['date'], df['7d_ma'],  color='#f0883e', linewidth=1.2, linestyle='--', label='7-day MA')
ax1.plot(df['date'], df['14d_ma'], color='#3fb950', linewidth=1.2, linestyle='--', label='14-day MA')
ax1.fill_between(df['date'], df['price'], df['price'].min(), alpha=0.08, color='#58a6ff')
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))
ax1.legend(facecolor='#161b22', edgecolor='#30363d', labelcolor='#e6edf3', fontsize=9)
style_ax(ax1, 'Price (USD) + Moving Averages')

# — Panel 2: Daily Return %
ax2 = axes[1]
colors = ['#3fb950' if r >= 0 else '#f85149' for r in df['daily_return'].fillna(0)]
ax2.bar(df['date'], df['daily_return'].fillna(0), color=colors, width=0.6, alpha=0.85)
ax2.axhline(0, color='#8b949e', linewidth=0.8, linestyle='--')
ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:+.1f}%'))
style_ax(ax2, 'Daily Return %')

# — Panel 3: Volume
ax3 = axes[2]
ax3.bar(df['date'], df['volume'] / 1e9, color='#8b949e', width=0.6, alpha=0.75)
ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:.1f}B'))
style_ax(ax3, 'Trading Volume (USD Billion)')

# — Panel 4: Cumulative Return
ax4 = axes[3]
cum_color = '#3fb950' if df['cum_return'].iloc[-1] >= 0 else '#f85149'
ax4.plot(df['date'], df['cum_return'], color=cum_color, linewidth=2)
ax4.fill_between(df['date'], df['cum_return'], 0,
                 where=df['cum_return'] >= 0, alpha=0.15, color='#3fb950')
ax4.fill_between(df['date'], df['cum_return'], 0,
                 where=df['cum_return'] < 0,  alpha=0.15, color='#f85149')
ax4.axhline(0, color='#8b949e', linewidth=0.8, linestyle='--')
ax4.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:+.1f}%'))
style_ax(ax4, 'Cumulative Return %')

plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig('/Users/syedabuzarhashmi/Desktop/AI/bitcoin_analysis.png', dpi=150,
            bbox_inches='tight', facecolor='#0d1117')
print("\n Chart saved → bitcoin_analysis.png")
plt.show()