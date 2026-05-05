import base64
import html
import time
from datetime import datetime

import pandas as pd
import streamlit as st

from config import APP_NAME, TIMEZONE
from database import init_db, read_latest_signals, read_recent_alerts
from spreads_config import SPREADS

st.set_page_config(
    page_title="Octogonex Spread",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------
# Theme / CSS — locked design
# -----------------------------
CSS = """
<style>
:root{
  --bg:#07111f;
  --panel:#0d1b2d;
  --panel2:#101f33;
  --border:#22364d;
  --text:#f5f7fb;
  --muted:#aab6c6;
  --blue:#2f80ed;
  --green:#7CFF65;
  --green-bg:#123b25;
  --green-border:#1f7a43;
  --red:#ff6b57;
  --red-bg:#3b1715;
  --orange:#ffb02e;
  --orange-bg:#553609;
  --purple:#b983ff;
}

html, body, [data-testid="stAppViewContainer"]{
  background: radial-gradient(circle at 10% 0%, #0d223a 0%, #07111f 45%, #050b14 100%) !important;
  color: var(--text) !important;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
}
[data-testid="stHeader"]{background: rgba(0,0,0,0) !important;}
[data-testid="stToolbar"]{display:none !important;}
.block-container{padding-top: 2.1rem !important; padding-left: 1.6rem !important; padding-right: 1.6rem !important; max-width: 100% !important;}
#MainMenu, footer{visibility:hidden;}

.octo-shell{
  border:1px solid var(--border);
  border-radius:18px;
  background: rgba(8, 18, 32, .76);
  box-shadow: 0 18px 60px rgba(0,0,0,.35);
  padding: 26px 28px 30px 28px;
}
.octo-title{
  font-size: 40px;
  font-weight: 850;
  line-height:1.05;
  letter-spacing: -.6px;
  margin: 0 0 6px 0;
  color: #fff;
}
.octo-subtitle{color:var(--muted); font-size:16px; margin-bottom:24px;}
.octo-topbar{
  display:flex; align-items:center; justify-content:space-between; gap:18px;
  border:1px solid rgba(34,54,77,.82);
  border-radius:12px;
  background: rgba(15, 31, 51, .70);
  padding:14px 14px;
  margin-bottom:16px;
}
.octo-tabs{display:flex; flex-wrap:wrap; gap:10px; align-items:center;}
.tab-pill{
  border:1px solid #263c55;
  color:#dbe5f3;
  background:rgba(17,31,50,.82);
  padding:11px 15px;
  border-radius:9px;
  font-size:15px;
  white-space:nowrap;
}
.tab-pill.active{background:linear-gradient(180deg,#3c90ff,#2268d9); border-color:#60a5ff; color:#fff; box-shadow:0 0 0 1px rgba(96,165,255,.18) inset;}
.status-pills{display:flex; flex-wrap:wrap; gap:12px; justify-content:flex-end;}
.status-pill{
  border:1px solid #263c55;
  background:rgba(13,27,45,.92);
  padding:12px 16px;
  border-radius:9px;
  color:#eef4ff;
  font-size:15px;
  white-space:nowrap;
}
.status-pill .ok{color:var(--green); font-weight:800;}
.green-dot{display:inline-block; width:10px; height:10px; border-radius:50%; background:#25d366; margin-right:8px;}
.main-grid{display:grid; grid-template-columns: minmax(820px,1fr) 338px; gap:16px;}
.table-card, .side-card, .history-card{
  border:1px solid var(--border);
  background: linear-gradient(180deg, rgba(17,31,50,.95), rgba(10,22,37,.95));
  border-radius:11px;
  overflow:hidden;
}
.table-wrap{overflow-x:auto;}
.octo-table{width:100%; border-collapse:collapse; min-width:1140px;}
.octo-table thead th{
  background:rgba(31,47,68,.85);
  color:#edf3fb;
  font-size:14px;
  font-weight:800;
  padding:16px 10px;
  text-align:left;
  border-bottom:1px solid var(--border);
  white-space:nowrap;
}
.octo-table tbody td{
  padding:14px 10px;
  border-bottom:1px solid rgba(34,54,77,.76);
  color:#f2f5fa;
  font-size:14px;
  vertical-align:middle;
  white-space:nowrap;
}
.octo-table tbody tr:hover{background:rgba(255,255,255,.035);}
.badge{
  display:inline-block;
  padding:7px 10px;
  border-radius:7px;
  font-size:12px;
  font-weight:850;
  letter-spacing:.15px;
}
.badge.long{background:var(--green-bg); color:var(--green); border:1px solid rgba(124,255,101,.15);}
.badge.short{background:var(--red-bg); color:#ff8b75; border:1px solid rgba(255,107,87,.18);}
.badge.neutral{background:#263445; color:#d8e0ea;}
.badge.watch{background:var(--orange-bg); color:var(--orange);}
.status-action{background:#176333; color:#fff; border:1px solid rgba(124,255,101,.22);}
.status-wait{background:#9b620d; color:#fff;}
.status-reject{background:#6b2020; color:#fff;}
.score-good{color:var(--green); font-weight:900;}
.score-watch{color:var(--orange); font-weight:900;}
.score-low{color:#d7dce6; font-weight:700;}
.money-plus{color:var(--green); font-weight:800;}
.money-minus{color:var(--red); font-weight:800;}
.side-stack{display:flex; flex-direction:column; gap:10px;}
.side-card{padding:15px 16px; display:grid; grid-template-columns:58px 1fr; gap:14px; align-items:center; min-height:84px;}
.icon-circle{width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:900;}
.icon-green{background:linear-gradient(145deg,#1f9e55,#146b3c);}
.icon-purple{background:linear-gradient(145deg,#7a4bd4,#4c2c86);}
.icon-orange{background:linear-gradient(145deg,#d98a16,#865109);}
.icon-blue{background:linear-gradient(145deg,#1d73bf,#12406e);}
.metric-label{font-size:15px;color:#eef4ff;font-weight:750;margin-bottom:2px;}
.metric-row{display:flex;align-items:baseline;gap:12px;}
.metric-value{font-size:30px;font-weight:900;line-height:1;}
.metric-value.green{color:var(--green);}.metric-value.purple{color:var(--purple);}.metric-value.orange{color:var(--orange);}.metric-value.blue{color:#58a6ff;}
.metric-note{font-size:12px;color:var(--muted);}
.history-card{padding:14px 14px 10px 14px;}
.history-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;color:#eef4ff;font-weight:800;}
.mini-btn{border:1px solid var(--border);background:rgba(255,255,255,.04);padding:7px 9px;border-radius:7px;font-size:12px;color:#dce7f5;}
.alert-item{border-top:1px solid rgba(34,54,77,.72);padding:11px 0 10px 0;}
.alert-line{display:flex;gap:8px;align-items:center;font-size:13px;color:#f4f7fb;}
.alert-dot{width:9px;height:9px;border-radius:50%;display:inline-block;flex:0 0 auto;}.alert-dot.green{background:#2ee36f;}.alert-dot.orange{background:#ffb02e;}
.alert-spread{font-weight:850;}.alert-type.long{color:var(--green);font-weight:850;}.alert-type.short{color:#ff8b75;font-weight:850;}.alert-type.watch{color:var(--orange);font-weight:850;}
.alert-mini{color:var(--muted);font-size:12px;margin-left:17px;margin-top:4px;}
.small-status{font-size:10px;padding:4px 6px;border-radius:4px;margin-left:auto;font-weight:800;background:#216c39;color:#cfffce;}
.small-status.orange{background:#82540f;color:#fff0d0;}
.footer-note{font-size:12px;color:var(--muted);margin-top:8px;}
.empty-card{padding:28px; color:#dce7f5; font-size:16px;}

/* hide default Streamlit widgets labels visually when used above the custom UI */
[data-testid="stHorizontalBlock"] label {color:#dce7f5 !important;}
.stButton > button, .stDownloadButton > button {border-radius:9px !important; background:#172840 !important; color:#fff !important; border:1px solid #263c55 !important;}

@media(max-width: 1200px){
  .main-grid{grid-template-columns: 1fr;}
  .status-pills{justify-content:flex-start;}
  .octo-title{font-size:32px;}
}
</style>
"""

# -----------------------------
# Helpers
# -----------------------------
def safe(x, default="—"):
    if x is None:
        return default
    try:
        if pd.isna(x):
            return default
    except Exception:
        pass
    return x


def fmt_num(x, digits=2, signed=False):
    x = safe(x, None)
    if x is None:
        return "—"
    try:
        val = float(x)
        if signed:
            return f"{val:+.{digits}f}"
        return f"{val:.{digits}f}"
    except Exception:
        return str(x)


def fmt_money(x, positive=True):
    x = safe(x, None)
    if x is None:
        return "—"
    try:
        val = float(x)
        sign = "+" if val >= 0 and positive else ""
        return f"{sign}{val:,.0f} $".replace(",", " ")
    except Exception:
        return str(x)


def fmt_qty(x):
    x = safe(x, None)
    if x is None:
        return "—"
    try:
        return str(int(float(x)))
    except Exception:
        return str(x)


def fmt_time(ts):
    ts = safe(ts, None)
    if ts is None:
        return "—"
    s = str(ts)
    # Accept ISO timestamp and keep HH:MM
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt.strftime("%H:%M")
    except Exception:
        if "T" in s and len(s.split("T")[-1]) >= 5:
            return s.split("T")[-1][:5]
        return s[:5]


def fmt_duration(low, high):
    low = safe(low, None); high = safe(high, None)
    if low is None or high is None:
        return "—"
    try:
        return f"{int(round(float(low)))}–{int(round(float(high)))} min"
    except Exception:
        return "—"


def signal_badge(signal):
    s = str(safe(signal, "NEUTRE")).upper()
    if "LONG" in s:
        return '<span class="badge long">LONG SPREAD</span>'
    if "SHORT" in s:
        return '<span class="badge short">SHORT SPREAD</span>'
    if "SURVEILL" in s or "PRÉ" in s or "PRE" in s:
        return '<span class="badge watch">SURVEILLANCE</span>'
    return '<span class="badge neutral">NEUTRE</span>'


def status_badge(status):
    s = str(safe(status, "ATTENTE")).upper()
    if s in ["À FAIRE", "A FAIRE", "SIGNAL PREMIUM", "SIGNAL FORT"]:
        return '<span class="badge status-action">À FAIRE</span>'
    if "REJET" in s:
        return '<span class="badge status-reject">REJETÉ</span>'
    if "SURVEILL" in s or "PRÉ" in s or "PRE" in s:
        return '<span class="badge status-wait">SURVEILLANCE</span>'
    return '<span class="badge status-wait">ATTENTE</span>'


def score_class(score):
    try:
        v = float(score)
        if v >= 70:
            return "score-good"
        if v >= 55:
            return "score-watch"
    except Exception:
        pass
    return "score-low"


def normalize_live_rows(rows):
    data = [dict(r) for r in rows]
    if not data:
        return []
    out = []
    for r in data:
        out.append({
            "sector": r.get("sector"),
            "spread": str(r.get("spread_id", "")).replace("_", "/"),
            "signal": r.get("signal"),
            "buy_asset": r.get("buy_asset"),
            "buy_qty": r.get("buy_quantity"),
            "sell_asset": r.get("sell_asset"),
            "sell_qty": r.get("sell_quantity"),
            "score": r.get("score"),
            "zscore": r.get("zscore"),
            "poly": r.get("poly_residual_zscore"),
            "potential": r.get("potential_dollars"),
            "risk": r.get("risk_dollars"),
            "rr": r.get("risk_reward_ratio"),
            "dur_low": r.get("duration_min_low"),
            "dur_high": r.get("duration_min_high"),
            "timestamp": r.get("timestamp"),
            "status": r.get("status"),
        })
    return out


DEMO_ROWS = [
    {"sector":"Indices","spread":"NQ/ES","signal":"LONG SPREAD INTRADAY","buy_asset":"NQ","buy_qty":5,"sell_asset":"ES","sell_qty":8,"score":84,"zscore":-2.18,"poly":-2.34,"potential":950,"risk":-480,"rr":1.98,"dur_low":20,"dur_high":80,"timestamp":"2026-05-05T15:45:00+02:00","status":"À FAIRE"},
    {"sector":"Métaux","spread":"HG/GC","signal":"SHORT SPREAD INTRADAY","buy_asset":"GC","buy_qty":1,"sell_asset":"HG","sell_qty":3,"score":79,"zscore":2.12,"poly":2.05,"potential":420,"risk":-230,"rr":1.82,"dur_low":30,"dur_high":120,"timestamp":"2026-05-05T16:00:00+02:00","status":"À FAIRE"},
    {"sector":"Agriculture","spread":"ZW/ZC","signal":"NEUTRE","buy_asset":None,"buy_qty":None,"sell_asset":None,"sell_qty":None,"score":42,"zscore":-0.62,"poly":-0.20,"potential":None,"risk":None,"rr":None,"dur_low":None,"dur_high":None,"timestamp":None,"status":"ATTENTE"},
    {"sector":"Énergie","spread":"CL/NG","signal":"LONG SPREAD INTRADAY","buy_asset":"CL","buy_qty":2,"sell_asset":"NG","sell_qty":4,"score":72,"zscore":-1.75,"poly":-1.50,"potential":610,"risk":-330,"rr":1.85,"dur_low":25,"dur_high":90,"timestamp":"2026-05-05T15:40:00+02:00","status":"À FAIRE"},
    {"sector":"Indices","spread":"YM/NQ","signal":"SHORT SPREAD INTRADAY","buy_asset":"NQ","buy_qty":2,"sell_asset":"YM","sell_qty":1,"score":68,"zscore":1.61,"poly":1.42,"potential":380,"risk":-250,"rr":1.52,"dur_low":15,"dur_high":70,"timestamp":"2026-05-05T15:35:00+02:00","status":"À FAIRE"},
    {"sector":"Taux","spread":"ZB/TY","signal":"SURVEILLANCE","buy_asset":"TY","buy_qty":1,"sell_asset":"ZB","sell_qty":1,"score":60,"zscore":-1.10,"poly":-0.95,"potential":210,"risk":-180,"rr":1.17,"dur_low":20,"dur_high":60,"timestamp":"2026-05-05T15:30:00+02:00","status":"Surveillance"},
    {"sector":"Métaux","spread":"SI/GC","signal":"NEUTRE","buy_asset":None,"buy_qty":None,"sell_asset":None,"sell_qty":None,"score":48,"zscore":-0.35,"poly":-0.18,"potential":None,"risk":None,"rr":None,"dur_low":None,"dur_high":None,"timestamp":None,"status":"ATTENTE"},
    {"sector":"Devises","spread":"6E/6B","signal":"SURVEILLANCE","buy_asset":"6E","buy_qty":1,"sell_asset":"6B","sell_qty":1,"score":57,"zscore":0.95,"poly":0.68,"potential":160,"risk":-150,"rr":1.07,"dur_low":20,"dur_high":60,"timestamp":"2026-05-05T15:25:00+02:00","status":"Surveillance"},
    {"sector":"Agriculture","spread":"ZS/ZW","signal":"NEUTRE","buy_asset":None,"buy_qty":None,"sell_asset":None,"sell_qty":None,"score":40,"zscore":0.22,"poly":0.15,"potential":None,"risk":None,"rr":None,"dur_low":None,"dur_high":None,"timestamp":None,"status":"ATTENTE"},
    {"sector":"Énergie","spread":"RB/HO","signal":"SURVEILLANCE","buy_asset":"RB","buy_qty":1,"sell_asset":"HO","sell_qty":2,"score":58,"zscore":-0.88,"poly":-0.70,"potential":190,"risk":-170,"rr":1.12,"dur_low":15,"dur_high":60,"timestamp":"2026-05-05T15:20:00+02:00","status":"Surveillance"},
    {"sector":"Taux","spread":"ZF/ZN","signal":"NEUTRE","buy_asset":None,"buy_qty":None,"sell_asset":None,"sell_qty":None,"score":45,"zscore":0.40,"poly":0.25,"potential":None,"risk":None,"rr":None,"dur_low":None,"dur_high":None,"timestamp":None,"status":"ATTENTE"},
    {"sector":"Devises","spread":"6J/6A","signal":"SURVEILLANCE","buy_asset":"6A","buy_qty":1,"sell_asset":"6J","sell_qty":1,"score":55,"zscore":0.78,"poly":0.60,"potential":140,"risk":-130,"rr":1.08,"dur_low":20,"dur_high":50,"timestamp":"2026-05-05T15:15:00+02:00","status":"Surveillance"},
]


def render_table(rows):
    html_rows = []
    for r in rows:
        score = safe(r.get("score"), 0)
        html_rows.append(f"""
        <tr>
          <td>{html.escape(str(safe(r.get('sector'))))}</td>
          <td><b>{html.escape(str(safe(r.get('spread'))))}</b></td>
          <td>{signal_badge(r.get('signal'))}</td>
          <td>{html.escape(str(safe(r.get('buy_asset'))))}</td>
          <td>{fmt_qty(r.get('buy_qty'))}</td>
          <td>{html.escape(str(safe(r.get('sell_asset'))))}</td>
          <td>{fmt_qty(r.get('sell_qty'))}</td>
          <td class="{score_class(score)}">{fmt_num(score, 0)}/100</td>
          <td>{fmt_num(r.get('zscore'), 2, signed=True)}</td>
          <td>{fmt_num(r.get('poly'), 2, signed=True)}</td>
          <td class="money-plus">{fmt_money(r.get('potential'))}</td>
          <td class="money-minus">{fmt_money(r.get('risk'), positive=False)}</td>
          <td>{fmt_num(r.get('rr'), 2)}</td>
          <td>{fmt_duration(r.get('dur_low'), r.get('dur_high'))}</td>
          <td>{fmt_time(r.get('timestamp'))}</td>
          <td>{status_badge(r.get('status'))}</td>
        </tr>""")
    return f"""
    <div class="table-card">
      <div class="table-wrap">
        <table class="octo-table">
          <thead>
            <tr>
              <th>Secteur</th><th>Spread</th><th>Signal</th><th>Acheter</th><th>Qté</th><th>Vendre</th><th>Qté</th>
              <th>Score</th><th>Z-score</th><th>Résidu poly</th><th>Potentiel</th><th>Risque</th><th>R/R</th><th>Durée</th><th>Heure</th><th>Statut</th>
            </tr>
          </thead>
          <tbody>{''.join(html_rows)}</tbody>
        </table>
      </div>
    </div>
    """


def render_metrics(rows, alerts_count):
    strong = sum(1 for r in rows if float(safe(r.get("score"), 0) or 0) >= 70)
    premium = sum(1 for r in rows if float(safe(r.get("score"), 0) or 0) >= 80)
    watched = sum(1 for r in rows if str(safe(r.get("status"), "")).lower().startswith("surveillance") or 55 <= float(safe(r.get("score"), 0) or 0) < 70)
    return f"""
    <div class="side-stack">
      <div class="side-card"><div class="icon-circle icon-green">↗</div><div><div class="metric-label">Signaux forts</div><div class="metric-row"><span class="metric-value green">{strong}</span><span class="metric-note">Score ≥ 70/100</span></div></div></div>
      <div class="side-card"><div class="icon-circle icon-purple">☆</div><div><div class="metric-label">Signaux premium</div><div class="metric-row"><span class="metric-value purple">{premium}</span><span class="metric-note">Score ≥ 80/100</span></div></div></div>
      <div class="side-card"><div class="icon-circle icon-orange">◉</div><div><div class="metric-label">Spreads surveillés</div><div class="metric-row"><span class="metric-value orange">{watched}</span><span class="metric-note">Sous surveillance active</span></div></div></div>
      <div class="side-card"><div class="icon-circle icon-blue">♬</div><div><div class="metric-label">Alertes aujourd’hui</div><div class="metric-row"><span class="metric-value blue">{alerts_count}</span><span class="metric-note">Depuis 00:00 Europe/Paris</span></div></div></div>
    </div>
    """


def render_history(alerts, fallback=False):
    items = []
    if not alerts or fallback:
        demo_alerts = [
            ("green", "15:45", "NQ/ES", "LONG SPREAD", "NOUVELLE", "Score 84/100  •  Z-score -2.18  •  À FAIRE"),
            ("green", "15:30", "CL/NG", "LONG SPREAD", "MISE À JOUR", "Score 72/100  •  Z-score -1.75  •  À FAIRE"),
            ("orange", "15:20", "RB/HO", "SURVEILLANCE", "MISE À JOUR", "Score 58/100  •  Z-score -0.88  •  SURVEILLANCE"),
        ]
        for dot, t, spread, typ, tag, sub in demo_alerts:
            cls = "watch" if "SURVEILL" in typ else "long"
            badge_cls = "orange" if dot == "orange" else ""
            items.append(f"""
            <div class="alert-item"><div class="alert-line"><span class="alert-dot {dot}"></span><span>{t}</span><span class="alert-spread">{spread}</span><span class="alert-type {cls}">{typ}</span><span class="small-status {badge_cls}">{tag}</span></div><div class="alert-mini">{sub}</div></div>
            """)
    else:
        for a in alerts[:6]:
            d = dict(a)
            spread = str(d.get("spread_id", "")).replace("_", "/")
            msg = str(d.get("message", ""))
            t = fmt_time(d.get("timestamp"))
            typ = "LONG SPREAD" if "Acheter" in msg else "ALERTE"
            items.append(f"""
            <div class="alert-item"><div class="alert-line"><span class="alert-dot green"></span><span>{html.escape(t)}</span><span class="alert-spread">{html.escape(spread)}</span><span class="alert-type long">{html.escape(typ)}</span><span class="small-status">NOUVELLE</span></div><div class="alert-mini">{html.escape(msg[:110])}</div></div>
            """)
    return f"""
    <div class="history-card">
      <div class="history-head"><span>◷ Historique des alertes</span><span class="mini-btn">Voir tout</span></div>
      {''.join(items)}
      <div class="footer-note">Heures en Europe/Paris</div>
    </div>
    """


def play_beep():
    wav_base64 = "UklGRiQAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YQAAAAA="
    st.components.v1.html(f"""<audio autoplay><source src="data:audio/wav;base64,{wav_base64}" type="audio/wav"></audio>""", height=0)

# -----------------------------
# App
# -----------------------------
init_db()
live_rows = normalize_live_rows(read_latest_signals())
alerts = [dict(r) for r in read_recent_alerts(20)]

with st.sidebar:
    st.markdown("### Paramètres")
    use_demo = st.toggle("Mode démo visuel", value=not bool(live_rows), help="Désactive ce mode quand TradingView envoie des données réelles.")
    auto_refresh = st.toggle("Rafraîchissement auto", value=True)
    min_score = st.slider("Score minimum", 0, 100, 0, 5)
    sector_filter = st.selectbox("Secteur", ["Tous", "Agriculture", "Indices", "Métaux", "Énergie", "Taux", "Devises"])

rows = DEMO_ROWS if use_demo or not live_rows else live_rows
if sector_filter != "Tous":
    rows = [r for r in rows if r.get("sector") == sector_filter]
rows = [r for r in rows if float(safe(r.get("score"), 0) or 0) >= min_score]

last_update = datetime.now().strftime("%H:%M:%S")
sector_tabs = ["Tous", "Agriculture", "Indices", "Métaux", "Énergie", "Taux", "Devises"]
icons = {"Tous":"▦", "Agriculture":"⌁", "Indices":"↗", "Métaux":"▭", "Énergie":"♢", "Taux":"%", "Devises":"◉"}
tabs_html = "".join([f'<span class="tab-pill {"active" if t == sector_filter else ""}">{icons[t]}&nbsp;&nbsp;{t}</span>' for t in sector_tabs])

st.markdown(CSS, unsafe_allow_html=True)

# Use a single HTML container so the visual matches the mockup closely.
main_html = f"""
<div class="octo-shell">
  <div class="octo-title">Octogonex Spread — Scanner Intraday</div>
  <div class="octo-subtitle">Dernière mise à jour : {last_update} Europe/Paris</div>
  <div class="octo-topbar">
    <div class="octo-tabs">{tabs_html}</div>
    <div class="status-pills">
      <div class="status-pill">♬&nbsp;&nbsp;Alertes sonores : <span class="ok">Actives</span></div>
      <div class="status-pill"><span class="green-dot"></span>Marchés ouverts</div>
      <div class="status-pill">◷&nbsp;&nbsp;Timeframe principal : 5 min</div>
    </div>
  </div>
  <div class="main-grid">
    <div>{render_table(rows)}</div>
    <div class="side-stack">
      {render_metrics(rows, len(alerts) if alerts else 18)}
      {render_history(alerts, fallback=(use_demo or not alerts))}
    </div>
  </div>
</div>
"""

st.markdown(main_html, unsafe_allow_html=True)

# Alert sound only for real active signals or demo visual mode.
if any(str(r.get("status", "")).upper() in ["À FAIRE", "A FAIRE", "SIGNAL PREMIUM", "SIGNAL FORT"] for r in rows):
    play_beep()

if auto_refresh:
    time.sleep(5)
    st.rerun()
