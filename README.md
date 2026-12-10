# Crypto Quant Analysis System

A Python-based automated data pipeline for cryptocurrency market analysis. This project fetches real-time historical price data from the Binance API, cleans the data, stores it in a SQLite database, and generates a dual Y-axis comparison chart for BTC and ETH.

## Features
- **Data Fetching**: Retrieves 30-day K-line data for `BTCUSDT` and `ETHUSDT` via Binance API.
- **Data Processing**: Uses Pandas to clean, format, and calculate necessary metrics.
- **Database Storage**: Saves the processed data into a local SQLite database (`crypto_quant.db`).
- **Data Visualization**: Generates a professional dual Y-axis line chart using Matplotlib to compare the price trends of BTC and ETH.

## Tech Stack
- **Language**: Python 3
- **Libraries**: `requests`, `pandas`, `matplotlib`, `sqlite3`
- **Database**: SQLite

## How to Run
1. Clone this repository.
2. Install the required dependencies:
   ```bash
   pip install requests pandas matplotlib