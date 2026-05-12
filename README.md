# 📈 StockPulse — Stock Market Data Analysis & Visualization

A Python CLI tool for **stock market technical analysis** and visualization. Generates realistic stock data, computes technical indicators (SMA, EMA, RSI, Bollinger Bands, MACD), and produces professional-grade charts.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![matplotlib](https://img.shields.io/badge/Charts-Matplotlib-orange)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

- **Technical Indicators** — SMA, EMA, RSI, Bollinger Bands, MACD, Signal Line
- **Analysis Reports** — Trend detection, RSI signals, support/resistance levels
- **Professional Charts** — Dark-themed multi-panel visualizations with price, RSI, and volume
- **CSV Export** — Export full data with indicators for spreadsheet analysis
- **Multiple Stocks** — Pre-configured profiles for AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META
- **Offline Mode** — Uses geometric Brownian motion for realistic data simulation

## 🚀 Getting Started

### Prerequisites
```bash
pip install matplotlib   # Optional: for chart generation
```

### Usage

```bash
# Basic analysis
python stockpulse.py --ticker AAPL

# Custom period (1 year)
python stockpulse.py --ticker MSFT --period 365

# Export chart
python stockpulse.py --ticker TSLA --export tesla_chart.png

# Export data to CSV
python stockpulse.py --ticker GOOGL --csv data.csv

# Skip chart, report only
python stockpulse.py --ticker NVDA --no-chart
```

## 📊 Technical Indicators

| Indicator | Description |
|---|---|
| SMA (20, 50) | Simple Moving Averages for trend identification |
| EMA (12, 26) | Exponential Moving Averages for momentum |
| RSI (14) | Relative Strength Index — overbought/oversold |
| Bollinger Bands | Volatility bands (20-period, 2 std dev) |
| MACD | Moving Average Convergence Divergence |
| Daily Returns | Percentage daily price changes |

## 📁 Project Structure

```
stockpulse-python/
├── stockpulse.py          # Main application
├── requirements.txt       # Python dependencies
└── README.md
```

## 🛠 Tech Stack

- **Language:** Python 3.8+
- **Visualization:** Matplotlib
- **Data Model:** dataclasses
- **Analysis:** Pure Python (no pandas/numpy dependency)

## 📝 License

This project is licensed under the MIT License.

## 👤 Author

**Anmol Upadhyay** — [GitHub](https://github.com/Anmol-777) | [LinkedIn](https://www.linkedin.com/in/anmol-upadhyay-205462217/)
