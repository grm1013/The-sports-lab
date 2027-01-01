from pathlib import Path
import sqlite3
import pandas as pd

DB_PATH = Path("data/edgefinder.sqlite3")
REQUIRED = {
    "event_date", "sport", "event", "market", "selection",
    "odds_american", "model_probability"
}

def american_to_decimal(odds):
    odds = float(odds)
    if odds == 0:
        raise ValueError("American odds cannot be zero.")
    return 1 + (odds / 100 if odds > 0 else 100 / abs(odds))

def implied_probability(odds):
    odds = float(odds)
    if odds == 0:
        raise ValueError("American odds cannot be zero.")
    return 100 / (odds + 100) if odds > 0 else abs(odds) / (abs(odds) + 100)

def no_vig_two_way(odds_a, odds_b):
    """Return normalized two-way market probabilities, removing overround."""
    pa, pb = implied_probability(odds_a), implied_probability(odds_b)
    total = pa + pb
    return pa / total, pb / total

def expected_value_per_unit(model_probability, odds_american):
    p = float(model_probability)
    if not 0 <= p <= 1:
        raise ValueError("model_probability must be between 0 and 1.")
    dec = american_to_decimal(odds_american)
    return p * (dec - 1) - (1 - p)

def classify_edge(ev):
    if ev < 0:
        return "Reject"
    if ev < 0.02:
        return "Insufficient edge"
    if ev < 0.04:
        return "Watchlist"
    if ev < 0.07:
        return "Potential value"
    return "Strong candidate"

def initialize_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS markets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_date TEXT, sport TEXT, event TEXT, market TEXT,
            selection TEXT, odds_american REAL, model_probability REAL,
            source TEXT, imported_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS bets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            placed_at TEXT, event_date TEXT, sport TEXT, event TEXT,
            market TEXT, selection TEXT, odds_american REAL,
            stake REAL, result TEXT, profit REAL
        )""")

def import_odds_csv(path):
    df = pd.read_csv(path)
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError("CSV missing required columns: " + ", ".join(sorted(missing)))
    df = df.copy()
    df["model_probability"] = pd.to_numeric(df["model_probability"], errors="raise")
    df["odds_american"] = pd.to_numeric(df["odds_american"], errors="raise")
    if not df["model_probability"].between(0, 1).all():
        raise ValueError("model_probability values must be decimals from 0 to 1.")
    if (df["odds_american"] == 0).any():
        raise ValueError("American odds cannot be zero.")
    for col in ["event_date", "sport", "event", "market", "selection"]:
        df[col] = df[col].fillna("").astype(str)
    if "source" not in df:
        df["source"] = "user_csv"
    with sqlite3.connect(DB_PATH) as con:
        df[list(REQUIRED) | {"source"} if False else list(REQUIRED) + ["source"]].to_sql(
            "markets", con, if_exists="append", index=False
        )
    return len(df)

def load_opportunities():
    if not DB_PATH.exists():
        return pd.DataFrame()
    with sqlite3.connect(DB_PATH) as con:
        df = pd.read_sql_query("SELECT * FROM markets ORDER BY event_date DESC, id DESC", con)
    if df.empty:
        return df
    df["implied_probability"] = df["odds_american"].apply(implied_probability)
    df["edge"] = df["model_probability"] - df["implied_probability"]
    df["ev_per_unit"] = df.apply(
        lambda r: expected_value_per_unit(r["model_probability"], r["odds_american"]), axis=1
    )
    df["classification"] = df["ev_per_unit"].apply(classify_edge)
    return df.sort_values("ev_per_unit", ascending=False)

def load_bets():
    if not DB_PATH.exists():
        return pd.DataFrame()
    with sqlite3.connect(DB_PATH) as con:
        return pd.read_sql_query("SELECT * FROM bets ORDER BY id DESC", con)
