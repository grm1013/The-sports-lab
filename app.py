import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

from edgefinder import (
    DB_PATH, initialize_db, import_odds_csv, load_opportunities,
    load_bets, american_to_decimal, implied_probability, no_vig_two_way,
)

st.set_page_config(page_title="EdgeFinder", page_icon="🎯", layout="wide")
initialize_db()

st.title("🎯 EdgeFinder")
st.caption("Multi-sport betting research · Foundation build · No live picks")

with st.sidebar:
    st.header("Data")
    st.write("Import a CSV of sportsbook prices and your model probabilities.")
    uploaded = st.file_uploader("Odds / projection CSV", type=["csv"])
    if uploaded is not None:
        try:
            temp_path = Path("data") / "uploaded_odds.csv"
            temp_path.parent.mkdir(exist_ok=True)
            temp_path.write_bytes(uploaded.getvalue())
            count = import_odds_csv(temp_path)
            st.success(f"Imported {count} market rows.")
        except Exception as exc:
            st.error(str(exc))

st.info(
    "This starter version does not scrape FanDuel or claim access to live odds. "
    "It evaluates supplied odds and probabilities. Add a verified data feed later."
)

opps = load_opportunities()
bets = load_bets()

c1, c2, c3 = st.columns(3)
c1.metric("Markets evaluated", len(opps))
c2.metric("Potential positive-EV rows", int((opps["ev_per_unit"] > 0).sum()) if not opps.empty else 0)
c3.metric("Tracked bets", len(bets))

st.subheader("Potential value opportunities")
if opps.empty:
    st.write("No imported market data yet. Use the sample CSV or upload your own.")
else:
    display_cols = [c for c in [
        "event_date", "sport", "event", "market", "selection", "odds_american",
        "model_probability", "implied_probability", "edge", "ev_per_unit",
        "classification"
    ] if c in opps.columns]
    st.dataframe(opps[display_cols], use_container_width=True, hide_index=True)

st.subheader("Tracked results")
if bets.empty:
    st.write("No settled bets recorded yet.")
else:
    st.dataframe(bets, use_container_width=True, hide_index=True)

st.subheader("Odds calculator")
col1, col2 = st.columns(2)
with col1:
    odds = st.number_input("American odds", value=150, step=5)
with col2:
    prob = st.number_input("Your estimated win probability (%)", min_value=0.1, max_value=99.9, value=45.0, step=0.5)
dec = american_to_decimal(odds)
imp = implied_probability(odds)
ev = prob / 100 * (dec - 1) - (1 - prob / 100)
st.write(f"Decimal odds: **{dec:.3f}** · Raw implied probability: **{imp:.2%}**")
st.write(f"Expected profit per $1 stake: **{ev:+.3f} units ({ev:+.1%})**")
