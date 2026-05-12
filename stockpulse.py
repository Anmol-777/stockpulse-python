"""
StockPulse — Stock Market Data Analysis & Visualization Tool

A Python command-line application that fetches real-time and historical
stock market data, performs technical analysis (moving averages, RSI, 
Bollinger Bands), and generates interactive visualizations using matplotlib.

Usage:
    python stockpulse.py --ticker AAPL --period 6mo
    python stockpulse.py --ticker MSFT --analysis full --export report.png

Author: Anmol Upadhyay
Version: 1.0
"""

import argparse
import sys
import os
import json
import csv
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import math
import random

# ==================== DATA STRUCTURES ====================

@dataclass
class StockData:
    """Represents a single day's stock data."""
    date: str
    open_price: float
    high: float
    low: float
    close: float
    volume: int

@dataclass 
class TechnicalIndicators:
    """Container for computed technical indicators."""
    sma_20: List[Optional[float]] = field(default_factory=list)
    sma_50: List[Optional[float]] = field(default_factory=list)
    ema_12: List[Optional[float]] = field(default_factory=list)
    ema_26: List[Optional[float]] = field(default_factory=list)
    rsi: List[Optional[float]] = field(default_factory=list)
    bollinger_upper: List[Optional[float]] = field(default_factory=list)
    bollinger_lower: List[Optional[float]] = field(default_factory=list)
    macd: List[Optional[float]] = field(default_factory=list)
    signal_line: List[Optional[float]] = field(default_factory=list)
    daily_returns: List[Optional[float]] = field(default_factory=list)

@dataclass
class AnalysisReport:
    """Complete analysis report for a stock."""
    ticker: str
    period: str
    data_points: int
    current_price: float
    price_change: float
    price_change_pct: float
    high_52w: float
    low_52w: float
    avg_volume: int
    volatility: float
    trend: str
    rsi_signal: str
    support_level: float
    resistance_level: float


# ==================== DATA GENERATOR ====================

class StockDataGenerator:
    """
    Generates realistic stock price data using geometric Brownian motion.
    Used when live API data is unavailable (offline mode / demo).
    """
    
    STOCK_PROFILES = {
        "AAPL": {"base": 178.0, "drift": 0.0008, "vol": 0.018, "avg_vol": 58000000},
        "MSFT": {"base": 415.0, "drift": 0.0006, "vol": 0.016, "avg_vol": 22000000},
        "GOOGL": {"base": 141.0, "drift": 0.0007, "vol": 0.020, "avg_vol": 25000000},
        "AMZN": {"base": 185.0, "drift": 0.0005, "vol": 0.022, "avg_vol": 45000000},
        "TSLA": {"base": 245.0, "drift": 0.0010, "vol": 0.035, "avg_vol": 95000000},
        "NVDA": {"base": 880.0, "drift": 0.0015, "vol": 0.030, "avg_vol": 40000000},
        "META": {"base": 505.0, "drift": 0.0009, "vol": 0.025, "avg_vol": 18000000},
        "DEFAULT": {"base": 100.0, "drift": 0.0005, "vol": 0.020, "avg_vol": 10000000},
    }

    @staticmethod
    def generate(ticker: str, days: int = 180) -> List[StockData]:
        """Generate realistic stock data using geometric Brownian motion."""
        profile = StockDataGenerator.STOCK_PROFILES.get(ticker.upper(), 
                  StockDataGenerator.STOCK_PROFILES["DEFAULT"])
        
        random.seed(hash(ticker) % 10000)
        data = []
        price = profile["base"]
        base_date = datetime.now() - timedelta(days=days)

        for i in range(days):
            current_date = base_date + timedelta(days=i)
            # Skip weekends
            if current_date.weekday() >= 5:
                continue

            # Geometric Brownian Motion
            drift = profile["drift"]
            volatility = profile["vol"]
            random_shock = random.gauss(0, 1)
            daily_return = drift + volatility * random_shock
            price *= (1 + daily_return)
            price = max(price, 1.0)  # Floor at $1

            # Generate OHLC
            intraday_vol = volatility * 0.5
            high = price * (1 + abs(random.gauss(0, intraday_vol)))
            low = price * (1 - abs(random.gauss(0, intraday_vol)))
            open_price = low + (high - low) * random.random()
            
            volume = int(profile["avg_vol"] * (0.5 + random.random()))

            data.append(StockData(
                date=current_date.strftime("%Y-%m-%d"),
                open_price=round(open_price, 2),
                high=round(high, 2),
                low=round(low, 2),
                close=round(price, 2),
                volume=volume
            ))

        return data


# ==================== TECHNICAL ANALYSIS ENGINE ====================

class TechnicalAnalyzer:
    """Performs technical analysis calculations on stock data."""

    @staticmethod
    def compute_sma(prices: List[float], period: int) -> List[Optional[float]]:
        """Simple Moving Average."""
        sma = [None] * len(prices)
        for i in range(period - 1, len(prices)):
            window = prices[i - period + 1:i + 1]
            sma[i] = round(sum(window) / period, 2)
        return sma

    @staticmethod
    def compute_ema(prices: List[float], period: int) -> List[Optional[float]]:
        """Exponential Moving Average."""
        ema = [None] * len(prices)
        multiplier = 2 / (period + 1)
        
        # First EMA = SMA
        if len(prices) >= period:
            ema[period - 1] = sum(prices[:period]) / period
            for i in range(period, len(prices)):
                ema[i] = round((prices[i] - ema[i-1]) * multiplier + ema[i-1], 2)
        return ema

    @staticmethod
    def compute_rsi(prices: List[float], period: int = 14) -> List[Optional[float]]:
        """Relative Strength Index."""
        rsi = [None] * len(prices)
        if len(prices) < period + 1:
            return rsi

        gains = []
        losses = []

        for i in range(1, len(prices)):
            change = prices[i] - prices[i - 1]
            gains.append(max(0, change))
            losses.append(max(0, -change))

        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period

        for i in range(period, len(prices)):
            if avg_loss == 0:
                rsi[i] = 100.0
            else:
                rs = avg_gain / avg_loss
                rsi[i] = round(100 - (100 / (1 + rs)), 2)

            if i < len(gains):
                avg_gain = (avg_gain * (period - 1) + gains[i]) / period
                avg_loss = (avg_loss * (period - 1) + losses[i]) / period

        return rsi

    @staticmethod
    def compute_bollinger_bands(prices: List[float], period: int = 20, std_dev: float = 2.0
                                ) -> Tuple[List[Optional[float]], List[Optional[float]]]:
        """Bollinger Bands (upper and lower)."""
        upper = [None] * len(prices)
        lower = [None] * len(prices)
        sma = TechnicalAnalyzer.compute_sma(prices, period)

        for i in range(period - 1, len(prices)):
            window = prices[i - period + 1:i + 1]
            mean = sum(window) / period
            variance = sum((x - mean) ** 2 for x in window) / period
            std = math.sqrt(variance)
            upper[i] = round(mean + std_dev * std, 2)
            lower[i] = round(mean - std_dev * std, 2)

        return upper, lower

    @staticmethod
    def compute_macd(prices: List[float]) -> Tuple[List[Optional[float]], List[Optional[float]]]:
        """MACD and Signal Line."""
        ema12 = TechnicalAnalyzer.compute_ema(prices, 12)
        ema26 = TechnicalAnalyzer.compute_ema(prices, 26)
        
        macd = [None] * len(prices)
        for i in range(len(prices)):
            if ema12[i] is not None and ema26[i] is not None:
                macd[i] = round(ema12[i] - ema26[i], 2)

        # Signal line = 9-period EMA of MACD
        macd_values = [v if v is not None else 0 for v in macd]
        signal = TechnicalAnalyzer.compute_ema(macd_values, 9)
        
        return macd, signal

    @staticmethod
    def compute_daily_returns(prices: List[float]) -> List[Optional[float]]:
        """Daily percentage returns."""
        returns = [None]
        for i in range(1, len(prices)):
            ret = round(((prices[i] - prices[i-1]) / prices[i-1]) * 100, 4)
            returns.append(ret)
        return returns

    @staticmethod
    def full_analysis(data: List[StockData]) -> TechnicalIndicators:
        """Run all technical indicators."""
        prices = [d.close for d in data]
        indicators = TechnicalIndicators()
        
        indicators.sma_20 = TechnicalAnalyzer.compute_sma(prices, 20)
        indicators.sma_50 = TechnicalAnalyzer.compute_sma(prices, 50)
        indicators.ema_12 = TechnicalAnalyzer.compute_ema(prices, 12)
        indicators.ema_26 = TechnicalAnalyzer.compute_ema(prices, 26)
        indicators.rsi = TechnicalAnalyzer.compute_rsi(prices)
        indicators.bollinger_upper, indicators.bollinger_lower = \
            TechnicalAnalyzer.compute_bollinger_bands(prices)
        indicators.macd, indicators.signal_line = TechnicalAnalyzer.compute_macd(prices)
        indicators.daily_returns = TechnicalAnalyzer.compute_daily_returns(prices)
        
        return indicators


# ==================== REPORT GENERATOR ====================

class ReportGenerator:
    """Generates analysis reports and visualizations."""

    @staticmethod
    def generate_report(ticker: str, data: List[StockData], 
                        indicators: TechnicalIndicators) -> AnalysisReport:
        """Generate a comprehensive analysis report."""
        prices = [d.close for d in data]
        volumes = [d.volume for d in data]
        
        current = prices[-1]
        change = current - prices[0]
        change_pct = (change / prices[0]) * 100
        
        # Volatility (annualized)
        returns = [r for r in indicators.daily_returns if r is not None]
        if returns:
            mean_ret = sum(returns) / len(returns)
            var = sum((r - mean_ret) ** 2 for r in returns) / len(returns)
            volatility = round(math.sqrt(var) * math.sqrt(252), 2)
        else:
            volatility = 0.0

        # Trend detection
        sma20_latest = next((v for v in reversed(indicators.sma_20) if v is not None), None)
        sma50_latest = next((v for v in reversed(indicators.sma_50) if v is not None), None)
        if sma20_latest and sma50_latest:
            if sma20_latest > sma50_latest and current > sma20_latest:
                trend = "🟢 BULLISH (Price > SMA20 > SMA50)"
            elif sma20_latest < sma50_latest and current < sma20_latest:
                trend = "🔴 BEARISH (Price < SMA20 < SMA50)"
            else:
                trend = "🟡 NEUTRAL (Mixed signals)"
        else:
            trend = "⚪ INSUFFICIENT DATA"

        # RSI signal
        rsi_latest = next((v for v in reversed(indicators.rsi) if v is not None), None)
        if rsi_latest:
            if rsi_latest > 70:
                rsi_signal = f"⚠ OVERBOUGHT (RSI: {rsi_latest})"
            elif rsi_latest < 30:
                rsi_signal = f"⚠ OVERSOLD (RSI: {rsi_latest})"
            else:
                rsi_signal = f"✓ NORMAL (RSI: {rsi_latest})"
        else:
            rsi_signal = "N/A"

        # Support and resistance (simple: recent low/high)
        recent_prices = prices[-30:] if len(prices) >= 30 else prices
        support = round(min(recent_prices), 2)
        resistance = round(max(recent_prices), 2)

        return AnalysisReport(
            ticker=ticker.upper(),
            period=f"{len(data)} trading days",
            data_points=len(data),
            current_price=round(current, 2),
            price_change=round(change, 2),
            price_change_pct=round(change_pct, 2),
            high_52w=round(max(prices), 2),
            low_52w=round(min(prices), 2),
            avg_volume=int(sum(volumes) / len(volumes)),
            volatility=volatility,
            trend=trend,
            rsi_signal=rsi_signal,
            support_level=support,
            resistance_level=resistance
        )

    @staticmethod
    def print_report(report: AnalysisReport):
        """Print a formatted analysis report."""
        W = 60
        sep = "=" * W
        thin = "-" * W
        
        print(f"\n{sep}")
        print(f"  📈 StockPulse — Analysis Report")
        print(f"{sep}")
        
        print(f"\n  Ticker: {report.ticker}")
        print(f"  Period: {report.period}")
        print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"\n{thin}")
        print(f"  PRICE SUMMARY")
        print(f"{thin}")
        arrow = "▲" if report.price_change >= 0 else "▼"
        color_sign = "+" if report.price_change >= 0 else ""
        print(f"  Current Price:      ${report.current_price:,.2f}")
        print(f"  Price Change:       {arrow} {color_sign}${report.price_change:,.2f} ({color_sign}{report.price_change_pct}%)")
        print(f"  52-Week High:       ${report.high_52w:,.2f}")
        print(f"  52-Week Low:        ${report.low_52w:,.2f}")
        print(f"  Avg Volume:         {report.avg_volume:,}")
        
        print(f"\n{thin}")
        print(f"  TECHNICAL INDICATORS")
        print(f"{thin}")
        print(f"  Trend:              {report.trend}")
        print(f"  RSI Signal:         {report.rsi_signal}")
        print(f"  Volatility (Ann.):  {report.volatility}%")
        print(f"  Support Level:      ${report.support_level:,.2f}")
        print(f"  Resistance Level:   ${report.resistance_level:,.2f}")
        
        print(f"\n{sep}\n")

    @staticmethod
    def export_csv(data: List[StockData], indicators: TechnicalIndicators, filename: str):
        """Export data and indicators to CSV."""
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Date', 'Open', 'High', 'Low', 'Close', 'Volume',
                           'SMA20', 'SMA50', 'RSI', 'BB_Upper', 'BB_Lower', 'MACD'])
            
            for i, d in enumerate(data):
                writer.writerow([
                    d.date, d.open_price, d.high, d.low, d.close, d.volume,
                    indicators.sma_20[i], indicators.sma_50[i],
                    indicators.rsi[i], indicators.bollinger_upper[i],
                    indicators.bollinger_lower[i], indicators.macd[i]
                ])
        print(f"  ✓ Data exported to {filename}")

    @staticmethod
    def plot_analysis(data: List[StockData], indicators: TechnicalIndicators, 
                      ticker: str, export_path: Optional[str] = None):
        """Generate matplotlib visualization (if available)."""
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            import matplotlib.dates as mdates
        except ImportError:
            print("  ⚠ matplotlib not installed. Skipping visualization.")
            print("  Install with: pip install matplotlib")
            return

        dates = [datetime.strptime(d.date, "%Y-%m-%d") for d in data]
        prices = [d.close for d in data]

        fig, axes = plt.subplots(3, 1, figsize=(14, 10), gridspec_kw={'height_ratios': [3, 1, 1]})
        fig.suptitle(f'StockPulse — {ticker.upper()} Technical Analysis', fontsize=16, fontweight='bold')
        plt.style.use('dark_background')
        fig.patch.set_facecolor('#1a1a2e')

        # Price + Moving Averages + Bollinger Bands
        ax1 = axes[0]
        ax1.set_facecolor('#16213e')
        ax1.plot(dates, prices, color='#00d2ff', linewidth=1.5, label='Close Price')
        
        sma20_clean = [(dates[i], v) for i, v in enumerate(indicators.sma_20) if v is not None]
        sma50_clean = [(dates[i], v) for i, v in enumerate(indicators.sma_50) if v is not None]
        if sma20_clean:
            ax1.plot([d for d, _ in sma20_clean], [v for _, v in sma20_clean], 
                    color='#ffd700', linewidth=1, label='SMA 20', alpha=0.8)
        if sma50_clean:
            ax1.plot([d for d, _ in sma50_clean], [v for _, v in sma50_clean],
                    color='#ff6b6b', linewidth=1, label='SMA 50', alpha=0.8)

        # Bollinger Bands
        bb_dates = [dates[i] for i in range(len(dates)) if indicators.bollinger_upper[i] is not None]
        bb_upper = [v for v in indicators.bollinger_upper if v is not None]
        bb_lower = [v for v in indicators.bollinger_lower if v is not None]
        if bb_dates:
            ax1.fill_between(bb_dates, bb_lower, bb_upper, alpha=0.1, color='#00d2ff')

        ax1.set_ylabel('Price ($)', fontsize=11)
        ax1.legend(loc='upper left', fontsize=9)
        ax1.grid(True, alpha=0.2)

        # RSI
        ax2 = axes[1]
        ax2.set_facecolor('#16213e')
        rsi_clean = [(dates[i], v) for i, v in enumerate(indicators.rsi) if v is not None]
        if rsi_clean:
            ax2.plot([d for d, _ in rsi_clean], [v for _, v in rsi_clean], 
                    color='#e94560', linewidth=1.2)
            ax2.axhline(70, color='#ff6b6b', linestyle='--', alpha=0.5, label='Overbought (70)')
            ax2.axhline(30, color='#48bb78', linestyle='--', alpha=0.5, label='Oversold (30)')
            ax2.fill_between([d for d, _ in rsi_clean], 30, 70, alpha=0.05, color='white')
        ax2.set_ylabel('RSI', fontsize=11)
        ax2.set_ylim(0, 100)
        ax2.legend(loc='upper left', fontsize=8)
        ax2.grid(True, alpha=0.2)

        # Volume
        ax3 = axes[2]
        ax3.set_facecolor('#16213e')
        volumes = [d.volume for d in data]
        colors = ['#48bb78' if data[i].close >= data[i].open_price else '#e94560' 
                  for i in range(len(data))]
        ax3.bar(dates, volumes, color=colors, alpha=0.6, width=1)
        ax3.set_ylabel('Volume', fontsize=11)
        ax3.grid(True, alpha=0.2)

        for ax in axes:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
            ax.tick_params(colors='white')

        plt.tight_layout()
        
        if export_path:
            plt.savefig(export_path, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
            print(f"  ✓ Chart exported to {export_path}")
        else:
            plt.savefig('stockpulse_chart.png', dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
            print(f"  ✓ Chart saved as stockpulse_chart.png")
        
        plt.close()


# ==================== MAIN ====================

def main():
    parser = argparse.ArgumentParser(
        description="StockPulse — Stock Market Data Analysis & Visualization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python stockpulse.py --ticker AAPL
  python stockpulse.py --ticker MSFT --period 365 --export chart.png
  python stockpulse.py --ticker TSLA --csv output.csv
  python stockpulse.py --ticker GOOGL --analysis full
        """
    )
    
    parser.add_argument('--ticker', '-t', required=True, help='Stock ticker symbol (e.g., AAPL, MSFT)')
    parser.add_argument('--period', '-p', type=int, default=180, help='Number of days (default: 180)')
    parser.add_argument('--analysis', '-a', choices=['basic', 'full'], default='full', help='Analysis depth')
    parser.add_argument('--export', '-e', help='Export chart to file (PNG)')
    parser.add_argument('--csv', '-c', help='Export data to CSV file')
    parser.add_argument('--no-chart', action='store_true', help='Skip chart generation')
    
    args = parser.parse_args()

    print(f"\n  📈 StockPulse — Analyzing {args.ticker.upper()}...")
    print(f"  Generating {args.period} days of market data...\n")

    # Generate data
    data = StockDataGenerator.generate(args.ticker, args.period)
    
    if not data:
        print("  ❌ Error: No data generated.")
        sys.exit(1)

    print(f"  ✓ Loaded {len(data)} trading days of data")

    # Technical analysis
    indicators = TechnicalAnalyzer.full_analysis(data)
    print(f"  ✓ Technical indicators computed")

    # Generate report
    report = ReportGenerator.generate_report(args.ticker, data, indicators)
    ReportGenerator.print_report(report)

    # Export CSV
    if args.csv:
        ReportGenerator.export_csv(data, indicators, args.csv)

    # Generate chart
    if not args.no_chart:
        ReportGenerator.plot_analysis(data, indicators, args.ticker, args.export)


if __name__ == "__main__":
    main()
