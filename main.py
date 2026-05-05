from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from database import init_db, insert_market_data, load_market_history, insert_calculation, insert_signal, insert_alert
from calculations import calculate_from_history
from signals import build_signal, alert_message
from config import MIN_SCORE_SIGNAL
from spreads_config import SPREAD_MAP

app = FastAPI(title="Octogonex Spread API", version="1.0.0")

class TradingViewPayload(BaseModel):
    spread_id: str
    sector: Optional[str] = None
    asset_a: str
    asset_b: str
    price_a: float
    price_b: float
    high_a: Optional[float] = None
    low_a: Optional[float] = None
    close_a: Optional[float] = None
    high_b: Optional[float] = None
    low_b: Optional[float] = None
    close_b: Optional[float] = None
    timeframe: str = "5"
    timestamp: str

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return {"status": "ok", "app": "Octogonex Spread API"}

@app.post("/webhook/tradingview")
def tradingview_webhook(payload: TradingViewPayload):
    data = payload.dict()
    if data["spread_id"] not in SPREAD_MAP:
        raise HTTPException(status_code=400, detail=f"Spread inconnu: {data['spread_id']}")

    cfg = SPREAD_MAP[data["spread_id"]]
    data["sector"] = data.get("sector") or cfg["sector"]
    data["asset_a"] = data.get("asset_a") or cfg["asset_a"]
    data["asset_b"] = data.get("asset_b") or cfg["asset_b"]

    price_a = float(data["price_a"])
    price_b = float(data["price_b"])
    ratio = price_a / price_b if price_b else None
    spread_raw = price_a - price_b
    # First insert uses raw adjustment. Recalculated after history is loaded.
    insert_market_data(data, ratio, spread_raw, spread_raw)

    df = load_market_history(data["spread_id"], limit=300)
    calc = calculate_from_history(df, data["asset_a"], data["asset_b"])
    if not calc:
        return {"status": "received", "message": "Données reçues, historique insuffisant"}

    calc_row = {"spread_id": data["spread_id"], "timestamp": data["timestamp"], **calc}
    insert_calculation(calc_row)

    sig = build_signal(data, calc)
    signal_id = insert_signal(sig)

    should_alert = sig["status"] in ["À FAIRE", "Signal premium", "Signal fort"] and sig["score"] >= MIN_SCORE_SIGNAL
    if should_alert:
        msg = alert_message(sig)
        insert_alert(signal_id, data["spread_id"], data["timestamp"], msg)

    return {
        "status": "ok",
        "calculation": calc_row,
        "signal": sig,
        "alert": should_alert
    }
