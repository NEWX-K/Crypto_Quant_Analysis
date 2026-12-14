# Crypto Quant Analysis System

A Python-based quantitative analysis and arbitrage monitoring toolkit for cryptocurrency markets. The project fetches real-time market data from public exchange APIs, processes and stores data with Pandas and SQLite, visualizes price trends, and scans for triangular and funding-rate arbitrage opportunities.

## Features

### 1. Dual-Asset Price Comparison (`main.py`)
- Fetches 30-day K-line data for BTCUSDT and ETHUSDT from the Binance public API.
- Cleans timestamps and price data with Pandas.
- Stores processed data in a local SQLite database (`crypto_quant.db`).
- Generates a dual Y-axis comparison chart saved as `dual_axis_chart.png`.

### 2. Triangular Arbitrage Scanner (`arbitrage_radar.py`)
- Simulates the arbitrage path: `USDT -> BTC -> ETH -> USDT`.
- Fetches real-time ticker prices for `BTCUSDT`, `ETHBTC`, and `ETHUSDT`.
- Calculates step-by-step balances including trading fees.
- Compares the theoretical cross-rate with the actual market rate to detect mispricing.
- Outputs net profit/loss after fees and a clear arbitrage signal.

### 3. Perpetual Funding Rate Monitor (`funding_rate_monitor.py`)
- Queries public funding-rate data for major perpetual swaps via Binance API.
- Calculates annualized funding yields based on settlement intervals.
- Flags high positive/negative funding rates for potential delta-neutral arbitrage.

## Tech Stack
- **Language**: Python 3
- **Libraries**: `requests`, `pandas`, `matplotlib`, `sqlite3`, `urllib3`
- **Database**: SQLite
- **APIs**: Binance Public Data API, Binance Public API

## Project Structure
```text
Crypto_Quant_Analysis/
├── main.py                     # BTC/ETH data pipeline and dual-axis chart
├── arbitrage_radar.py          # Triangular arbitrage scanner
├── funding_rate_monitor.py     # Perpetual funding rate monitor
├── dual_axis_chart.png         # Generated comparison chart
├── crypto_quant.db             # Local SQLite database (ignored by Git)
├── README.md
└── .gitignore
