import requests
import pandas as pd
import sqlite3
import urllib3
from concurrent.futures import ThreadPoolExecutor, as_completed

urllib3.disable_warnings()

def get_all_okx_usdt_swaps():
    """
    Fetch all live USDT-margined perpetual swaps from OKX.
    Includes small-cap altcoins.
    """
    url = "https://www.okx.com/api/v5/public/instruments?instType=SWAP"
    try:
        response = requests.get(url, verify=False, timeout=15)
        data = response.json()
        if data.get("code") != "0":
            print(f"Failed to fetch instruments: {data.get('msg')}")
            return []

        swaps = []
        for item in data.get("data", []):
            # Keep linear USDT perpetual swaps only
            if item.get("settleCcy") == "USDT" and item.get("ctType") == "linear" and item.get("state") == "live":
                swaps.append(item["instId"])
        print(f"✅ Found {len(swaps)} USDT perpetual swaps on OKX.")
        return swaps
    except Exception as e:
        print(f"Error fetching instruments: {e}")
        return []

def fetch_single_funding(inst_id):
    """
    Fetch funding rate for one instrument.
    """
    url = f"https://www.okx.com/api/v5/public/funding-rate?instId={inst_id}"
    try:
        response = requests.get(url, verify=False, timeout=15)
        data = response.json()
        if data.get("code") != "0" or not data.get("data"):
            return None
        return inst_id, data["data"][0]
    except Exception:
        return None

def analyze_all_funding_rates(max_workers=12):
    """
    Fetch funding rates for all OKX USDT perpetual swaps concurrently.
    """
    print("🚀 Scanning all OKX USDT perpetual funding rates (including small caps)...")
    instruments = get_all_okx_usdt_swaps()
    if not instruments:
        return

    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(fetch_single_funding, inst) for inst in instruments]
        for future in as_completed(futures):
            res = future.result()
            if res is not None:
                results.append(res)

    rows = []
    for inst_id, item in results:
        try:
            funding_rate = float(item.get("fundingRate", 0) or 0)
            next_funding_rate = float(item.get("nextFundingRate", 0) or 0)
            funding_time = int(item.get("fundingTime", 0) or 0)
            next_funding_time = int(item.get("nextFundingTime", 0) or 0)

            if next_funding_time > funding_time > 0:
                interval_hours = (next_funding_time - funding_time) / 3600000
            else:
                interval_hours = 8.0

            periods_per_day = 24.0 / interval_hours
            annualized_pct = funding_rate * periods_per_day * 365 * 100
            next_annualized_pct = next_funding_rate * periods_per_day * 365 * 100

            if annualized_pct >= 20:
                signal = "SHORT PERP + LONG SPOT"
            elif annualized_pct <= -20:
                signal = "LONG PERP + SHORT SPOT"
            else:
                signal = "NORMAL"

            rows.append({
                "Instrument": inst_id,
                "Funding_Rate_%": round(funding_rate * 100, 5),
                "Next_Funding_%": round(next_funding_rate * 100, 5),
                "Annualized_%": round(annualized_pct, 2),
                "Next_Annualized_%": round(next_annualized_pct, 2),
                "Interval_h": interval_hours,
                "Signal": signal
            })
        except Exception:
            continue

    if not rows:
        print("No funding rate data fetched.")
        return

    df = pd.DataFrame(rows)
    df["Abs_Annualized"] = df["Annualized_%"].abs()
    df = df.sort_values(by="Abs_Annualized", ascending=False).drop(columns=["Abs_Annualized"])

    print(f"\n✅ Fetched funding rates for {len(df)} contracts.")
    print("\n--- Top 20 Highest Absolute Annualized Yields (All Coins) ---")
    print(df.head(20).to_string(index=False))

    # Show some extreme small-cap opportunities specifically
    extreme = df[df["Signal"] != "NORMAL"]
    if not extreme.empty:
        print("\n--- Extreme Arbitrage Opportunities (|Annualized| >= 20%) ---")
        print(extreme.to_string(index=False))
    else:
        print("\nNo extreme arbitrage opportunities (|Annualized| >= 20%) right now.")

    try:
        conn = sqlite3.connect("crypto_quant.db")
        df.to_sql("funding_rates_okx_all", conn, if_exists="replace", index=False)
        conn.close()
        print("\n✅ Full market funding rate table saved to crypto_quant.db (table: funding_rates_okx_all)")
    except Exception as e:
        print(f"Database save failed: {e}")

if __name__ == "__main__":
    analyze_all_funding_rates()
