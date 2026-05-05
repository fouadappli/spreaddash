# Octogonex Spread — Scanner Intraday

Application **Streamlit + FastAPI** pour scanner 20 spreads futures en intraday.

L’interface a été construite pour ressembler à la maquette validée :

- thème sombre professionnel ;
- tableau principal sans graphique ;
- filtres par secteur ;
- badges colorés LONG / SHORT / NEUTRE / SURVEILLANCE ;
- cartes de synthèse à droite ;
- historique des alertes ;
- alertes sonores ;
- durée probable en minutes ;
- potentiel, risque et ratio gain/risque ;
- quantités de contrats à acheter/vendre.

## Architecture

```text
TradingView
↓
Webhook JSON
↓
FastAPI
↓
Moteur Python de calcul
↓
SQLite
↓
Streamlit
↓
Scanner intraday sans graphique
```

## Lancer l’application

### 1. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 2. Initialiser la base

```bash
python init_db.py
```

### 3. Lancer FastAPI

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Endpoint TradingView :

```text
POST /webhook/tradingview
```

### 4. Lancer Streamlit

Dans un second terminal :

```bash
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
```

## Tester sans TradingView

```bash
python demo_feed.py
```

L’interface Streamlit contient aussi un **Mode démo visuel** activé automatiquement si aucune donnée live n’est encore reçue. Cela permet de voir immédiatement l’application avec les couleurs et la mise en page validées.

## Format JSON attendu depuis TradingView

```json
{
  "spread_id": "NQ_ES",
  "sector": "Indices",
  "asset_a": "NQ",
  "asset_b": "ES",
  "price_a": 20500.25,
  "price_b": 5120.50,
  "high_a": 20550.00,
  "low_a": 20450.00,
  "close_a": 20500.25,
  "high_b": 5130.00,
  "low_b": 5105.00,
  "close_b": 5120.50,
  "timeframe": "5",
  "timestamp": "2026-05-05T15:45:00+02:00"
}
```

## TradingView

Un exemple Pine Script est fourni dans :

```text
tradingview_pine_template.pine
```

## Important

Les valeurs de point/tick dans `contract_specs.py` sont configurables. Avant trading réel, vérifie chaque spécification contrat chez ton broker/CME et ajuste les paramètres.
