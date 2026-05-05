import numpy as np
import pandas as pd
from config import ROLLING_SHORT, ROLLING_MAIN, ROLLING_CONTEXT, POLY_DEGREE, POLY_WINDOW

try:
    from statsmodels.tsa.stattools import adfuller, coint
except Exception:
    adfuller = None
    coint = None

def safe_float(x, default=None):
    try:
        if x is None or (isinstance(x, float) and np.isnan(x)):
            return default
        return float(x)
    except Exception:
        return default

def rolling_beta(a: pd.Series, b: pd.Series, window: int = ROLLING_MAIN) -> float:
    if len(a) < max(5, window):
        return 1.0
    aa = a.tail(window)
    bb = b.tail(window)
    var_b = np.var(bb)
    if var_b == 0 or np.isnan(var_b):
        return 1.0
    return float(np.cov(aa, bb)[0, 1] / var_b)

def zscore(series: pd.Series, window: int) -> float:
    if len(series) < window:
        return np.nan
    s = series.tail(window)
    std = s.std(ddof=0)
    if std == 0 or np.isnan(std):
        return np.nan
    return float((s.iloc[-1] - s.mean()) / std)

def calc_correlation(a: pd.Series, b: pd.Series, window: int = ROLLING_MAIN) -> float:
    if len(a) < window:
        return np.nan
    return float(a.tail(window).corr(b.tail(window)))

def calc_adf_pvalue(spread: pd.Series) -> float:
    if adfuller is None or len(spread.dropna()) < 30:
        return np.nan
    try:
        return float(adfuller(spread.dropna(), autolag="AIC")[1])
    except Exception:
        return np.nan

def calc_coint_pvalue(a: pd.Series, b: pd.Series) -> float:
    if coint is None or len(a.dropna()) < 30:
        return np.nan
    try:
        return float(coint(a.dropna(), b.dropna())[1])
    except Exception:
        return np.nan

def calc_half_life(spread: pd.Series) -> float:
    s = spread.dropna()
    if len(s) < 30:
        return np.nan
    lagged = s.shift(1).dropna()
    delta = s.diff().dropna()
    lagged = lagged.loc[delta.index]
    try:
        beta = np.polyfit(lagged.values, delta.values, 1)[0]
        if beta >= 0:
            return np.nan
        return float(-np.log(2) / beta)
    except Exception:
        return np.nan

def calc_atr_spread(df: pd.DataFrame, spread_col: str = "spread_adjusted", window: int = 14) -> float:
    if len(df) < window + 1 or spread_col not in df:
        return np.nan
    tr = df[spread_col].diff().abs()
    return float(tr.tail(window).mean())

def calc_momentum(spread: pd.Series, lookback: int = 3) -> float:
    if len(spread) <= lookback:
        return np.nan
    return float(spread.iloc[-1] - spread.iloc[-lookback-1])

def polynomial_residual_zscore(a: pd.Series, b: pd.Series, degree: int = POLY_DEGREE, window: int = POLY_WINDOW):
    if len(a) < max(30, window):
        return np.nan, np.nan
    aa = a.tail(window).astype(float)
    bb = b.tail(window).astype(float)
    try:
        coeffs = np.polyfit(bb.values, aa.values, degree)
        predicted = np.polyval(coeffs, bb.values)
        residuals = aa.values - predicted
        residual = float(residuals[-1])
        std = residuals.std()
        if std == 0 or np.isnan(std):
            return residual, np.nan
        rz = float((residual - residuals.mean()) / std)
        return residual, rz
    except Exception:
        return np.nan, np.nan

def calculate_from_history(df: pd.DataFrame, asset_a: str, asset_b: str):
    if df.empty:
        return None
    a = df["price_a"].astype(float)
    b = df["price_b"].astype(float)
    beta = rolling_beta(a, b, ROLLING_MAIN)
    spread_raw = a - b
    spread_adjusted = a - beta * b

    out = {
        "hedge_ratio": safe_float(beta),
        "spread_raw": safe_float(spread_raw.iloc[-1]),
        "spread_adjusted": safe_float(spread_adjusted.iloc[-1]),
        "zscore_20": safe_float(zscore(spread_adjusted, ROLLING_SHORT)),
        "zscore_60": safe_float(zscore(spread_adjusted, ROLLING_MAIN)),
        "zscore_120": safe_float(zscore(spread_adjusted, ROLLING_CONTEXT)),
        "correlation_60": safe_float(calc_correlation(a, b, ROLLING_MAIN)),
        "adf_pvalue": safe_float(calc_adf_pvalue(spread_adjusted.tail(ROLLING_CONTEXT))),
        "cointegration_pvalue": safe_float(calc_coint_pvalue(a.tail(ROLLING_CONTEXT), b.tail(ROLLING_CONTEXT))),
        "half_life": safe_float(calc_half_life(spread_adjusted.tail(ROLLING_CONTEXT))),
        "momentum": safe_float(calc_momentum(spread_adjusted)),
        "atr_spread": safe_float(calc_atr_spread(df.assign(spread_adjusted=spread_adjusted))),
    }
    residual, rz = polynomial_residual_zscore(a, b)
    out["poly_residual"] = safe_float(residual)
    out["poly_residual_zscore"] = safe_float(rz)
    out["spread_mean_60"] = safe_float(spread_adjusted.tail(ROLLING_MAIN).mean()) if len(spread_adjusted) >= ROLLING_MAIN else None
    return out
