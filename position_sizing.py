import math
from contract_specs import point_value, CONTRACT_SPECS

def clamp_qty(symbol: str, qty: int) -> int:
    spec = CONTRACT_SPECS.get(symbol, {"min_contracts": 1, "max_contracts": 20})
    return max(spec["min_contracts"], min(int(qty), spec["max_contracts"]))

def best_integer_ratio(target_ratio: float, max_a: int = 10, max_b: int = 20):
    if target_ratio <= 0 or math.isnan(target_ratio):
        return 1, 1
    best = (1, max(1, round(target_ratio)))
    best_err = abs(best[1] / best[0] - target_ratio)
    for a in range(1, max_a + 1):
        for b in range(1, max_b + 1):
            err = abs((b / a) - target_ratio)
            if err < best_err:
                best = (a, b)
                best_err = err
    return best

def calculate_quantities(asset_a: str, asset_b: str, price_a: float, price_b: float, hedge_ratio: float = 1.0, atr_a: float = None, atr_b: float = None):
    pv_a = point_value(asset_a)
    pv_b = point_value(asset_b)

    notional_a = price_a * pv_a
    notional_b = price_b * pv_b if price_b else 0

    if notional_b <= 0:
        target_b_per_a = 1.0
    else:
        notional_ratio = notional_a / notional_b
        # Combine notional and statistical beta. Keep it conservative.
        target_b_per_a = max(0.1, notional_ratio * max(0.25, min(abs(hedge_ratio or 1.0), 4.0)))

    qty_a, qty_b = best_integer_ratio(target_b_per_a, max_a=10, max_b=25)
    qty_a = clamp_qty(asset_a, qty_a)
    qty_b = clamp_qty(asset_b, qty_b)

    return {
        "qty_a": qty_a,
        "qty_b": qty_b,
        "notional_a": notional_a * qty_a,
        "notional_b": notional_b * qty_b,
        "hedge_method": "beta60 + notional + integer_rounding",
    }
