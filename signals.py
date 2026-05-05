from config import (
    ZSCORE_ENTRY, MIN_SCORE_SIGNAL, MIN_SCORE_WATCH, MIN_CORRELATION,
    MAX_INTRADAY_DURATION_MIN, MIN_RISK_REWARD
)
from risk import estimate_potential_and_risk, estimate_duration_minutes
from position_sizing import calculate_quantities

def score_component(value, good_low=None, good_high=None, inverse=False):
    if value is None or value != value:
        return 0
    if good_low is not None and good_high is not None:
        if good_low <= value <= good_high:
            return 100
        return max(0, 100 - min(abs(value - good_low), abs(value - good_high)) * 10)
    return 0

def calculate_score(calc):
    z = abs(calc.get("zscore_60") or 0)
    corr = calc.get("correlation_60")
    adf = calc.get("adf_pvalue")
    coint = calc.get("cointegration_pvalue")
    hl = calc.get("half_life")
    mom = calc.get("momentum")
    rz = calc.get("poly_residual_zscore")
    rr_placeholder = 75

    z_score = min(100, max(0, (z / 3.0) * 100))
    stat_score = 0
    if adf is not None and adf == adf:
        stat_score += 50 if adf < 0.05 else max(0, 50 - adf * 300)
    if coint is not None and coint == coint:
        stat_score += 50 if coint < 0.05 else max(0, 50 - coint * 300)

    hl_score = 100 if hl is not None and hl == hl and 3 <= hl <= 48 else 30
    mom_score = 100 if mom is not None and mom == mom and abs(mom) > 0 else 40
    corr_score = 100 if corr is not None and corr == corr and corr >= 0.8 else (70 if corr is not None and corr == corr and corr >= 0.6 else 20)
    poly_score = min(100, max(0, abs(rz or 0) / 3.0 * 100))

    total = (
        0.20 * z_score +
        0.20 * stat_score +
        0.15 * hl_score +
        0.15 * mom_score +
        0.10 * corr_score +
        0.10 * poly_score +
        0.10 * rr_placeholder
    )
    return round(total, 1)

def build_signal(payload, calc):
    asset_a = payload["asset_a"]
    asset_b = payload["asset_b"]
    price_a = float(payload["price_a"])
    price_b = float(payload["price_b"])
    sector = payload.get("sector")
    spread_id = payload["spread_id"]
    timestamp = payload["timestamp"]

    z = calc.get("zscore_60")
    mom = calc.get("momentum")
    corr = calc.get("correlation_60")
    adf = calc.get("adf_pvalue")
    coint = calc.get("cointegration_pvalue")
    rz = calc.get("poly_residual_zscore")

    score = calculate_score(calc)
    sizing = calculate_quantities(asset_a, asset_b, price_a, price_b, calc.get("hedge_ratio") or 1.0)
    qty_a = sizing["qty_a"]
    qty_b = sizing["qty_b"]

    signal = "NEUTRE"
    buy_asset = None
    sell_asset = None
    buy_qty = None
    sell_qty = None
    rejection_reasons = []

    if z is None or z != z:
        rejection_reasons.append("Historique insuffisant pour z-score")
    elif z < -ZSCORE_ENTRY:
        signal = "LONG SPREAD INTRADAY"
        buy_asset, sell_asset = asset_a, asset_b
        buy_qty, sell_qty = qty_a, qty_b
        if mom is None or mom <= 0:
            rejection_reasons.append("Momentum non confirmé")
        if rz is not None and rz == rz and rz > 0.5:
            rejection_reasons.append("Résidu polynomial contradictoire")
    elif z > ZSCORE_ENTRY:
        signal = "SHORT SPREAD INTRADAY"
        buy_asset, sell_asset = asset_b, asset_a
        buy_qty, sell_qty = qty_b, qty_a
        if mom is None or mom >= 0:
            rejection_reasons.append("Momentum non confirmé")
        if rz is not None and rz == rz and rz < -0.5:
            rejection_reasons.append("Résidu polynomial contradictoire")
    else:
        rejection_reasons.append("Z-score non extrême")

    if corr is None or corr != corr or corr < MIN_CORRELATION:
        rejection_reasons.append("Corrélation trop faible")
    if adf is not None and adf == adf and adf >= 0.05:
        rejection_reasons.append("ADF invalide")
    if coint is not None and coint == coint and coint >= 0.05:
        rejection_reasons.append("Cointegration invalide")

    duration_low, duration_mid, duration_high = estimate_duration_minutes(calc.get("half_life"))
    if duration_high is None:
        rejection_reasons.append("Half-life indisponible")
    elif duration_high > MAX_INTRADAY_DURATION_MIN:
        rejection_reasons.append("Durée trop longue pour intraday")

    risk = estimate_potential_and_risk(
        signal, calc.get("spread_adjusted"), calc.get("spread_mean_60"),
        calc.get("atr_spread"), asset_a, asset_b, qty_a, qty_b
    )

    rr = risk.get("risk_reward_ratio")
    if rr is None or rr < MIN_RISK_REWARD:
        rejection_reasons.append("Ratio gain/risque trop faible")

    if score >= 85 and not rejection_reasons and signal != "NEUTRE":
        status = "Signal premium"
    elif score >= MIN_SCORE_SIGNAL and not rejection_reasons and signal != "NEUTRE":
        status = "À FAIRE"
    elif score >= MIN_SCORE_WATCH:
        status = "Pré-signal"
    elif rejection_reasons and signal != "NEUTRE":
        status = "Rejeté"
    else:
        status = "Neutre"

    if score < MIN_SCORE_SIGNAL and signal != "NEUTRE":
        rejection_reasons.append("Score trop faible")

    return {
        "spread_id": spread_id,
        "sector": sector,
        "timestamp": timestamp,
        "signal": signal,
        "buy_asset": buy_asset,
        "buy_quantity": buy_qty,
        "sell_asset": sell_asset,
        "sell_quantity": sell_qty,
        "score": score,
        "zscore": z,
        "poly_residual_zscore": rz,
        "potential_points": risk["potential_points"],
        "potential_dollars": risk["potential_dollars"],
        "risk_points": risk["risk_points"],
        "risk_dollars": risk["risk_dollars"],
        "risk_reward_ratio": risk["risk_reward_ratio"],
        "duration_min_low": duration_low,
        "duration_min_mid": duration_mid,
        "duration_min_high": duration_high,
        "status": status,
        "rejection_reason": ", ".join(rejection_reasons) if rejection_reasons else None,
    }

def alert_message(signal_row):
    return (
        f"Signal spread détecté. {signal_row['sector']}. {signal_row['spread_id'].replace('_','/')}. "
        f"Acheter {signal_row.get('buy_quantity')} {signal_row.get('buy_asset')}. "
        f"Vendre {signal_row.get('sell_quantity')} {signal_row.get('sell_asset')}. "
        f"Score {signal_row.get('score')}. "
        f"Potentiel estimé {signal_row.get('potential_dollars')} dollars. "
        f"Risque estimé {signal_row.get('risk_dollars')} dollars. "
        f"Durée probable {signal_row.get('duration_min_low')} à {signal_row.get('duration_min_high')} minutes."
    )
