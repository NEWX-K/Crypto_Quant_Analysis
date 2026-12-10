import requests
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import urllib3

urllib3.disable_warnings()

def fetch_crypto_data(symbol, limit=30):
    """
    Fetch historical K-line data from Binance API.
    """
    symbol = symbol.upper()
    print(f"Fetching {symbol} data...")
    
    # 🔥 核心改动：使用币安官方公共数据节点，绕过主域名超时问题
    url = f"https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval=1d&limit={limit}"

    try:
        response = requests.get(url, verify=False, timeout=15)
        data = response.json()
        
        if isinstance(data, dict): 
            print(f"API Rejected: {data}")
            return None
            
        if len(data) == 0:
            print(f"Warning: No data found for {symbol}!")
            return None
            
        columns = ["open_time", "open", "high", "low", "close", "volume", "close_time", "qav", "trades", "tbbav", "tbqav", "ignore"]
        df = pd.DataFrame(data, columns=columns)

        df = df[["open_time", "close"]]
        df["date"] = pd.to_datetime(df["open_time"], unit='ms').dt.strftime('%Y-%m-%d')
        df["close"] = df["close"].astype(float)
        df = df[["date", "close"]]
        df["symbol"] = symbol

        if len(df) > 0:
            print(f"✅ Successfully fetched {len(df)} records for {symbol}!")
            return df
            
    except Exception as e:
        print(f"Data fetching failed: {e}")
        return None

def save_to_sqlite(df):
    try:
        conn = sqlite3.connect("crypto_quant.db")
        df.to_sql("daily_prices", conn, if_exists="replace", index=False)
        conn.close()
        print("✅ Data successfully saved to database crypto_quant.db")
    except Exception as e:
        print(f"Database write failed: {e}")

def plot_dual_axis(btc_df, eth_df):
    if btc_df is None or eth_df is None or btc_df.empty or eth_df.empty:
        print("❌ Chart generation failed: Data is empty.")
        return
        
    plt.rcParams['font.sans-serif'] = ['Arial']
    plt.rcParams['axes.unicode_minus'] = False

    fig, ax1 = plt.subplots(figsize=(10, 6))

    ax1.plot(btc_df["date"], btc_df["close"], color="orange", label="BTC Price")
    ax1.set_xlabel("Date", fontsize=12)
    ax1.set_ylabel("BTC Price (USDT)", color="orange", fontsize=12)
    ax1.tick_params(axis='y', labelcolor="orange")

    ax2 = ax1.twinx()
    ax2.plot(eth_df["date"], eth_df["close"], color="purple", label="ETH Price")
    ax2.set_ylabel("ETH Price (USDT)", color="purple", fontsize=12)
    ax2.tick_params(axis='y', labelcolor="purple")

    plt.title("BTC vs ETH 30-Day Price Comparison", fontsize=14)
    ax1.set_xticks(range(len(btc_df["date"])))
    ax1.set_xticklabels(btc_df["date"], rotation=45)

    plt.tight_layout()
    plt.savefig("dual_axis_chart.png", dpi=300, bbox_inches='tight')
    print("✅ Chart saved as dual_axis_chart.png")
    plt.show()

if __name__ == "__main__":
    print("🚀 Starting Quant System...")
    
    btc_data = fetch_crypto_data("BTCUSDT")
    eth_data = fetch_crypto_data("ETHUSDT")

    if btc_data is not None and eth_data is not None:
        combined_data = pd.concat([btc_data, eth_data], ignore_index=True)
        save_to_sqlite(combined_data)
        plot_dual_axis(btc_data, eth_data)

        conn = sqlite3.connect("crypto_quant.db")
        print("\n--- Fetching latest ETH prices from database via SQL ---")
        query = "SELECT * FROM daily_prices WHERE symbol = 'ETHUSDT' ORDER BY date DESC LIMIT 3"
        result = pd.read_sql_query(query, conn)
        print(result)
        conn.close()
