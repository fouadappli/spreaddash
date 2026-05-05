from contract_specs import point_value
from config import MAIN_TIMEFRAME_MINUTES

def estimate_potential_and_risk(signal: str, spread_current, spread_mean, atr_spread, asset_a, asset_b, qty_a, qty_b):
    if spread_current is None or spread_mean is None:
        return {
            "potential_points": None, "potential_dollars": None,
            "risk_points": None, "risk_dollars": None,
            "risk_reward_ratio": None
        }

    if signal == "LONG SPREAD INTRADAY":
        potential_points = spread_mean - spread_current
    elif signal == "SHORT SPREAD INTRADAY":
        potential_points = spread_current - spread_mean
    else:
        potential_points = 0

    potential_points = max(0, float(potential_points))
    # Approximation $ : valeur moyenne pondérée des deux jambes.
    dollar_value = (point_value(asset_a) * max(qty_a, 1) + point_value(asset_b) * max(qty_b, 1)) / 2.0
    potential_dollars = potential_points * dollar_value

    if atr_spread is None or atr_spread != atr_spread:
        risk_points = potential_points / 2 if potential_points else 0
    else:
        risk_points = abs(1.5 * atr_spread)

    risk_dollars = risk_points * dollar_value
    rr = potential_dollars / risk_dollars if risk_dollars and risk_dollars > 0 else None

    return {
        "potential_points": round(potential_points, 4),
        "potential_dollars": round(potential_dollars, 2),
        "risk_points": round(risk_points, 4),
        "risk_dollars": round(risk_dollars, 2),
        "risk_reward_ratio": round(rr, 2) if rr is not None else None
    }

def estimate_duration_minutes(half_life, timeframe_minutes: int = MAIN_TIMEFRAME_MINUTES):
    if half_life is None or half_life != half_life or half_life <= 0:
        return None, None, None
    low = 0.5 * half_life * timeframe_minutes
    mid = half_life * timeframe_minutes
    high = 2.0 * half_life * timeframe_minutes
    return round(low, 1), round(mid, 1), round(high, 1)
