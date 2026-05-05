# Valeurs approximatives par point.
# À vérifier et ajuster selon ton broker/CME avant trading réel.
CONTRACT_SPECS = {
    "NQ": {"point_value": 20.0, "min_contracts": 1, "max_contracts": 20},
    "ES": {"point_value": 50.0, "min_contracts": 1, "max_contracts": 20},
    "YM": {"point_value": 5.0, "min_contracts": 1, "max_contracts": 50},
    "RTY": {"point_value": 50.0, "min_contracts": 1, "max_contracts": 20},

    "GC": {"point_value": 100.0, "min_contracts": 1, "max_contracts": 10},
    "SI": {"point_value": 5000.0, "min_contracts": 1, "max_contracts": 10},
    "HG": {"point_value": 25000.0, "min_contracts": 1, "max_contracts": 10},

    "CL": {"point_value": 1000.0, "min_contracts": 1, "max_contracts": 10},
    "RB": {"point_value": 42000.0, "min_contracts": 1, "max_contracts": 10},
    "HO": {"point_value": 42000.0, "min_contracts": 1, "max_contracts": 10},
    "NG": {"point_value": 10000.0, "min_contracts": 1, "max_contracts": 10},

    "ZW": {"point_value": 50.0, "min_contracts": 1, "max_contracts": 20},
    "ZC": {"point_value": 50.0, "min_contracts": 1, "max_contracts": 20},
    "ZS": {"point_value": 50.0, "min_contracts": 1, "max_contracts": 20},
    "ZM": {"point_value": 100.0, "min_contracts": 1, "max_contracts": 20},
    "ZL": {"point_value": 600.0, "min_contracts": 1, "max_contracts": 20},

    "ZN": {"point_value": 1000.0, "min_contracts": 1, "max_contracts": 20},
    "ZB": {"point_value": 1000.0, "min_contracts": 1, "max_contracts": 20},
    "ZT": {"point_value": 2000.0, "min_contracts": 1, "max_contracts": 20},
    "ZF": {"point_value": 1000.0, "min_contracts": 1, "max_contracts": 20},
    "UB": {"point_value": 1000.0, "min_contracts": 1, "max_contracts": 20},

    "6E": {"point_value": 125000.0, "min_contracts": 1, "max_contracts": 10},
    "6B": {"point_value": 62500.0, "min_contracts": 1, "max_contracts": 10},
    "6A": {"point_value": 100000.0, "min_contracts": 1, "max_contracts": 10},
    "6C": {"point_value": 100000.0, "min_contracts": 1, "max_contracts": 10},
}

def point_value(symbol: str) -> float:
    return CONTRACT_SPECS.get(symbol, {"point_value": 1.0})["point_value"]
