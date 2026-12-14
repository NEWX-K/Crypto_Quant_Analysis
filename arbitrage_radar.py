import requests
import urllib3

urllib3.disable_warnings()

def get_current_price(symbol):
    """
    Fetch the latest ticker price for a given symbol.
    """
    url = f"https://data-api.binance.vision/api/v3/ticker/price?symbol={symbol}"
    try:
        response = requests.get(url, verify=False, timeout=10)
        return float(response.json()["price"])
    except Exception as e:
        print(f"Error fetching{symbol}:{e}")
        return None

def check_triangular_arbitrage():
    """
    Simulate a triangular arbitrage: USDT -> BTC -> ETH ->USDT"
    """
    print("Scanning Triangular Arbitrage: USDT -> BTC ->ETH -> USDT")

    btc_usdt = get_current_price("BTCUSDT")
    eth_btc = get_current_price("ETHBTC")
    eth_usdt = get_current_price("ETHUSDT")

    if btc_usdt is None or eth_btc is None or eth_usdt is None:
        print("Failed to fetch prices, retrying later.")
        return
    initial_usdt = 1000.0
    fee_rate = 0.0005

    print(f"\nCurrent Prices:")
    print(f"1. BTC/USDT: {btc_usdt}")
    print(f"2. ETH/BTC: {eth_btc}")
    print(f"3. ETH/USDT: {eth_usdt}")

    btc_amount = (initial_usdt * (1 - fee_rate))/btc_usdt
    print(f"\nStep 1: Used {initial_usdt} USDT to buy {btc_amount:.6f} BTC")

    eth_amount = (btc_amount * (1 - fee_rate))/ eth_btc
    print(f"Step 2: Used {btc_amount:.6f} Btc to buy {eth_amount:.6f} ETH")

    final_usdt = (eth_amount * eth_usdt) * (1 - fee_rate)
    print(f"Step 3: Sold {eth_amount:6f} ETH to get {final_usdt:.2f} USDT")

    profit = final_usdt - initial_usdt
    profit_percent = (profit / initial_usdt) * 100

    print("\n--- Arbitrage Result ---")
    if profit > 0:
        print(f" OPPORTUNITY DETECTED! PROFIT: +{profit:.2f} USDT({profit_percent:.4f}%)")
    else:
        print(f" NO ARBITRAGE OPPORTUNITY. Loss after fees: {profit:.2f} USDT({profit_percent:.4f}%)")

    theoretical_eth_usdt = btc_usdt * eth_btc
    print(f"\nTheoretical ETH/USDT price without fees: {theoretical_eth_usdt:.2f}")
    print(f"Actual ETH/USDT price on market: {eth_usdt:.2f}")

if __name__ == "__main__":
    check_triangular_arbitrage()
