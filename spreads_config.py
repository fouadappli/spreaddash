SPREADS = [
    {"spread_id": "ZW_ZC", "sector": "Agriculture", "asset_a": "ZW", "asset_b": "ZC", "name": "Wheat / Corn"},
    {"spread_id": "ZS_ZC", "sector": "Agriculture", "asset_a": "ZS", "asset_b": "ZC", "name": "Soybeans / Corn"},
    {"spread_id": "ZW_ZS", "sector": "Agriculture", "asset_a": "ZW", "asset_b": "ZS", "name": "Wheat / Soybeans"},
    {"spread_id": "ZM_ZL", "sector": "Agriculture", "asset_a": "ZM", "asset_b": "ZL", "name": "Soybean Meal / Soybean Oil"},

    {"spread_id": "NQ_ES", "sector": "Indices", "asset_a": "NQ", "asset_b": "ES", "name": "Nasdaq 100 / S&P 500"},
    {"spread_id": "NQ_YM", "sector": "Indices", "asset_a": "NQ", "asset_b": "YM", "name": "Nasdaq 100 / Dow Jones"},
    {"spread_id": "RTY_ES", "sector": "Indices", "asset_a": "RTY", "asset_b": "ES", "name": "Russell 2000 / S&P 500"},

    {"spread_id": "GC_SI", "sector": "Métaux", "asset_a": "GC", "asset_b": "SI", "name": "Gold / Silver"},
    {"spread_id": "HG_GC", "sector": "Métaux", "asset_a": "HG", "asset_b": "GC", "name": "Copper / Gold"},
    {"spread_id": "HG_SI", "sector": "Métaux", "asset_a": "HG", "asset_b": "SI", "name": "Copper / Silver"},

    {"spread_id": "CL_RB", "sector": "Énergie", "asset_a": "CL", "asset_b": "RB", "name": "Crude Oil / RBOB Gasoline"},
    {"spread_id": "CL_HO", "sector": "Énergie", "asset_a": "CL", "asset_b": "HO", "name": "Crude Oil / Heating Oil"},
    {"spread_id": "RB_HO", "sector": "Énergie", "asset_a": "RB", "asset_b": "HO", "name": "RBOB Gasoline / Heating Oil"},
    {"spread_id": "CL_NG", "sector": "Énergie", "asset_a": "CL", "asset_b": "NG", "name": "Crude Oil / Natural Gas"},

    {"spread_id": "ZN_ZB", "sector": "Taux", "asset_a": "ZN", "asset_b": "ZB", "name": "10Y T-Note / 30Y T-Bond"},
    {"spread_id": "ZT_ZN", "sector": "Taux", "asset_a": "ZT", "asset_b": "ZN", "name": "2Y T-Note / 10Y T-Note"},
    {"spread_id": "ZF_ZN", "sector": "Taux", "asset_a": "ZF", "asset_b": "ZN", "name": "5Y T-Note / 10Y T-Note"},
    {"spread_id": "UB_ZB", "sector": "Taux", "asset_a": "UB", "asset_b": "ZB", "name": "Ultra Bond / 30Y T-Bond"},

    {"spread_id": "6E_6B", "sector": "Devises", "asset_a": "6E", "asset_b": "6B", "name": "Euro FX / British Pound"},
    {"spread_id": "6A_6C", "sector": "Devises", "asset_a": "6A", "asset_b": "6C", "name": "Australian Dollar / Canadian Dollar"},
]

SPREAD_MAP = {s["spread_id"]: s for s in SPREADS}
