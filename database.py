import sqlite3
from contextlib import contextmanager
from typing import Dict, Any
from config import DB_PATH
from spreads_config import SPREADS

@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS spreads (
            spread_id TEXT PRIMARY KEY,
            sector TEXT,
            spread_name TEXT,
            asset_a TEXT,
            asset_b TEXT,
            active INTEGER DEFAULT 1
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS market_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            spread_id TEXT,
            timestamp TEXT,
            timeframe TEXT,
            asset_a TEXT,
            asset_b TEXT,
            price_a REAL,
            price_b REAL,
            high_a REAL,
            low_a REAL,
            close_a REAL,
            high_b REAL,
            low_b REAL,
            close_b REAL,
            ratio REAL,
            spread_raw REAL,
            spread_adjusted REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            spread_id TEXT,
            timestamp TEXT,
            hedge_ratio REAL,
            zscore_20 REAL,
            zscore_60 REAL,
            zscore_120 REAL,
            correlation_60 REAL,
            adf_pvalue REAL,
            cointegration_pvalue REAL,
            half_life REAL,
            momentum REAL,
            atr_spread REAL,
            poly_residual REAL,
            poly_residual_zscore REAL,
            score REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            spread_id TEXT,
            sector TEXT,
            timestamp TEXT,
            signal TEXT,
            buy_asset TEXT,
            buy_quantity INTEGER,
            sell_asset TEXT,
            sell_quantity INTEGER,
            score REAL,
            zscore REAL,
            poly_residual_zscore REAL,
            potential_points REAL,
            potential_dollars REAL,
            risk_points REAL,
            risk_dollars REAL,
            risk_reward_ratio REAL,
            duration_min_low REAL,
            duration_min_mid REAL,
            duration_min_high REAL,
            status TEXT,
            rejection_reason TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            signal_id INTEGER,
            spread_id TEXT,
            timestamp TEXT,
            message TEXT,
            sound_played INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        for s in SPREADS:
            cur.execute("""
            INSERT OR REPLACE INTO spreads(spread_id, sector, spread_name, asset_a, asset_b, active)
            VALUES (?, ?, ?, ?, ?, 1)
            """, (s["spread_id"], s["sector"], s["name"], s["asset_a"], s["asset_b"]))

def insert_market_data(payload: Dict[str, Any], ratio: float, spread_raw: float, spread_adjusted: float):
    with get_conn() as conn:
        conn.execute("""
        INSERT INTO market_data (
            spread_id, timestamp, timeframe, asset_a, asset_b, price_a, price_b,
            high_a, low_a, close_a, high_b, low_b, close_b,
            ratio, spread_raw, spread_adjusted
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            payload["spread_id"], payload["timestamp"], str(payload.get("timeframe", "")),
            payload["asset_a"], payload["asset_b"],
            float(payload["price_a"]), float(payload["price_b"]),
            float(payload.get("high_a", payload["price_a"])),
            float(payload.get("low_a", payload["price_a"])),
            float(payload.get("close_a", payload["price_a"])),
            float(payload.get("high_b", payload["price_b"])),
            float(payload.get("low_b", payload["price_b"])),
            float(payload.get("close_b", payload["price_b"])),
            ratio, spread_raw, spread_adjusted
        ))

def insert_calculation(row: Dict[str, Any]):
    with get_conn() as conn:
        conn.execute("""
        INSERT INTO calculations (
            spread_id, timestamp, hedge_ratio, zscore_20, zscore_60, zscore_120,
            correlation_60, adf_pvalue, cointegration_pvalue, half_life,
            momentum, atr_spread, poly_residual, poly_residual_zscore, score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            row.get("spread_id"), row.get("timestamp"), row.get("hedge_ratio"),
            row.get("zscore_20"), row.get("zscore_60"), row.get("zscore_120"),
            row.get("correlation_60"), row.get("adf_pvalue"), row.get("cointegration_pvalue"),
            row.get("half_life"), row.get("momentum"), row.get("atr_spread"),
            row.get("poly_residual"), row.get("poly_residual_zscore"), row.get("score")
        ))

def insert_signal(row: Dict[str, Any]) -> int:
    with get_conn() as conn:
        cur = conn.execute("""
        INSERT INTO signals (
            spread_id, sector, timestamp, signal, buy_asset, buy_quantity, sell_asset, sell_quantity,
            score, zscore, poly_residual_zscore, potential_points, potential_dollars,
            risk_points, risk_dollars, risk_reward_ratio,
            duration_min_low, duration_min_mid, duration_min_high,
            status, rejection_reason
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            row.get("spread_id"), row.get("sector"), row.get("timestamp"), row.get("signal"),
            row.get("buy_asset"), row.get("buy_quantity"), row.get("sell_asset"), row.get("sell_quantity"),
            row.get("score"), row.get("zscore"), row.get("poly_residual_zscore"),
            row.get("potential_points"), row.get("potential_dollars"),
            row.get("risk_points"), row.get("risk_dollars"), row.get("risk_reward_ratio"),
            row.get("duration_min_low"), row.get("duration_min_mid"), row.get("duration_min_high"),
            row.get("status"), row.get("rejection_reason")
        ))
        return cur.lastrowid

def insert_alert(signal_id: int, spread_id: str, timestamp: str, message: str):
    with get_conn() as conn:
        conn.execute("""
        INSERT INTO alerts(signal_id, spread_id, timestamp, message, sound_played)
        VALUES (?, ?, ?, ?, 0)
        """, (signal_id, spread_id, timestamp, message))

def read_latest_signals():
    with get_conn() as conn:
        return conn.execute("""
        SELECT s1.*
        FROM signals s1
        INNER JOIN (
            SELECT spread_id, MAX(id) AS max_id
            FROM signals
            GROUP BY spread_id
        ) x ON s1.spread_id = x.spread_id AND s1.id = x.max_id
        ORDER BY
            CASE WHEN s1.status IN ('À FAIRE', 'Signal premium', 'Signal fort') THEN 0
                 WHEN s1.status = 'Pré-signal' THEN 1
                 WHEN s1.status = 'Surveillance' THEN 2
                 ELSE 3 END,
            s1.score DESC
        """).fetchall()

def read_recent_alerts(limit=20):
    with get_conn() as conn:
        return conn.execute("""
        SELECT * FROM alerts ORDER BY id DESC LIMIT ?
        """, (limit,)).fetchall()

def load_market_history(spread_id: str, limit: int = 300):
    import pandas as pd
    with get_conn() as conn:
        rows = conn.execute("""
        SELECT * FROM market_data
        WHERE spread_id=?
        ORDER BY id DESC
        LIMIT ?
        """, (spread_id, limit)).fetchall()
    df = pd.DataFrame([dict(r) for r in rows])
    if df.empty:
        return df
    return df.sort_values("id").reset_index(drop=True)
