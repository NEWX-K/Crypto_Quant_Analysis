import requests
import os
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import urllib3
urllib3.disable_warnings()

# 强制清除代理
for key in ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY']:
    os.environ.pop(key, None)

def fetch_crypto_data(symbol, limit= 30):
    # 防呆设计：强制把传入的 symbol 变成大写
    symbol = symbol.upper()
    
    print(f"pulling {symbol} data...")
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=1d&limit={limit}"

    try:
        response = requests.get(url, proxies={"http": None, "https": None}, verify=False)
        data = response.json()
        
        if isinstance(data, dict): 
            print(f"❌ 接口拒绝: {data}")
            return None
            
        if len(data) == 0:
            print(f"❌ 警告：{symbol} 拉取到的数据是空的！")
            return None
            
        columns = ["open_time", "open", "high", "low", "close", "volume", "close_time", "qav", "trades", "tbbav", "tbqav", "ignore"]
        df = pd.DataFrame(data, columns = columns)

        df = df[["open_time", "close"]]
        df["date"] = pd.to_datetime(df["open_time"], unit = 'ms').dt.strftime('%Y-%m-%d')
        df["close"] = df["close"].astype(float)
        df = df[["date", "close"]]
        df["symbol"] = symbol

        if len(df) > 0:
            print(f"✅ {symbol} 成功拉取了 {len(df)} 条数据！")
            return df
            
    except Exception as e :
        print(f"data pulling is failed: {e}")
        return None

def save_to_sqlite(df):
    try:
        conn = sqlite3.connect("crypto_quant.db")
        df.to_sql("daily_prices", conn, if_exists="replace", index=False)
        conn.close()
        print("✅ 数据已成功保存到数据库 crypto_quant.db")
    except Exception as e:
        print(f"数据库写入失败: {e}")

def plot_dual_axis(btc_df, eth_df):
    if btc_df is None or eth_df is None or btc_df.empty or eth_df.empty:
        print("❌ 图表生成失败：数据为空，请检查网络！")
        return
        
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False

    fig, ax1 = plt.subplots(figsize = (10, 6))

    ax1.plot(btc_df["date"], btc_df["close"], color = "orange", label = "BTC Price")
    ax1.set_ylabel("BTC Price (USDT)", color = "orange")
    ax1.tick_params(axis = 'y', labelcolor = "orange")

    ax2 = ax1.twinx()
    ax2.plot(eth_df["date"], eth_df["close"], color = "purple", label = "ETH Price")
    ax2.set_ylabel("ETH Price (USDT)", color = "purple")
    ax2.tick_params(axis = 'y', labelcolor = "purple")

    plt.title("BTC vs ETH 30 Day Price Comparison")
    ax1.set_xticks(range(len(btc_df["date"])))
    ax1.set_xticklabels(btc_df["date"], rotation = 45)

    plt.savefig("dual_axis_chart.png", dpi = 300, bbox_inches = 'tight')
    print("✅ 图表已保存为 dual_axis_chart.png")
    plt.show()

if __name__ == "__main__":
    print("🚀 量化系统启动...")
    # 这里大小写其实都可以了，因为函数内部做了强制转换
    btc_data = fetch_crypto_data("BTCUSDT")
    eth_data = fetch_crypto_data("ETHUSDT")

    if btc_data is not None and eth_data is not None:
        combined_data = pd.concat([btc_data, eth_data], ignore_index = True)
        save_to_sqlite(combined_data)
        plot_dual_axis(btc_data, eth_data)

        conn = sqlite3.connect("crypto_quant.db")
        print("\n--- 用 SQL 查数据库最新 ETH 价格 ---")
        query = "SELECT * FROM daily_prices WHERE symbol = 'ETHUSDT' ORDER BY date DESC LIMIT 3"
        result = pd.read_sql_query(query, conn)
        print(result)
        conn.close()
