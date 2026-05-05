import random
import time
from datetime import datetime, timezone, timedelta
from database import init_db, insert_market_data, load_market_history, insert_calculation, insert_signal, insert_alert
from calculations import calculate_from_history
from signals import build_signal, alert_message
from spreads_config import SPREADS

BASE_PRICES = {
    "NQ": 20500, "ES": 5120, "YM": 39000, "RTY": 2100,
    "GC": 2350, "SI": 28, "HG": 4.6,
    "CL": 78, "RB": 2.5, "HO": 2.45, "NG": 2.6,
    "ZW": 650, "ZC": 455, "ZS": 1180, "ZM": 355, "ZL": 48,
    "ZN": 110, "ZB": 120, "ZT": 102, "ZF": 106, "UB": 130,
    "6E": 1.08, "6B": 1.26, "6A": 0.66, "6C": 0.73,
}

def now_paris():
    return datetime.now(timezone(timedelta(hours=2))).isoformat()

def insert_payload(payload):
    price_a, price_b = payload["price_a"], payload["price_b"]
    ratio = price_a / price_b if price_b else None
    spread_raw = price_a - price_b
    insert_market_data(payload, ratio, spread_raw, spread_raw)
    df = load_market_history(payload["spread_id"], 300)
    calc = calculate_from_history(df, payload["asset_a"], payload["asset_b"])
    if calc:
        insert_calculation({"spread_id": payload["spread_id"], "timestamp": payload["timestamp"], **calc})
        sig = build_signal(payload, calc)
        signal_id = insert_signal(sig)
        if sig["status"] in ["À FAIRE", "Signal premium", "Signal fort"]:
            insert_alert(signal_id, payload["spread_id"], payload["timestamp"], alert_message(sig))

if __name__ == "__main__":
    init_db()
    print("Génération données démo...")
    for i in range(160):
        for s in SPREADS:
            a, b = s["asset_a"], s["asset_b"]
            shock = 1.0
            if s["spread_id"] == "NQ_ES" and i > 130:
                shock = 0.985  # crée un écart artificiel
            pa = BASE_PRICES[a] * shock * (1 + random.gauss(0, 0.0015))
            pb = BASE_PRICES[b] * (1 + random.gauss(0, 0.0012))
            payload = {
                "spread_id": s["spread_id"], "sector": s["sector"],
                "asset_a": a, "asset_b": b,
                "price_a": pa, "price_b": pb,
                "high_a": pa * 1.001, "low_a": pa * 0.999, "close_a": pa,
                "high_b": pb * 1.001, "low_b": pb * 0.999, "close_b": pb,
                "timeframe": "5", "timestamp": now_paris()
            }
            insert_payload(payload)
    print("Données démo terminées. Lance: streamlit run streamlit_app.py")
