import streamlit as st
from nfl_data import get_nfl_team_summary, get_available_nfl_seasons
import math
import pandas as pd
from datetime import date

st.set_page_config(page_title="The Sports Lab", page_icon="🎯", layout="wide")

st.title("🎯 The Sports Lab")
st.caption("NFL + NBA prediction lab · Early model build · No live picks")

st.info(
    "This version creates transparent baseline projections from ratings you enter. "
    "It does not fetch live statistics, injuries, schedules, or FanDuel odds. "
    "Treat outputs as research estimates until validated against historical results."
)

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def logistic(x):
    return 1 / (1 + math.exp(-x))

def american_to_decimal(odds):
    if odds == 0:
        return None
    return 1 + (odds / 100 if odds > 0 else 100 / abs(odds))

def implied_prob(odds):
    if odds == 0:
        return None
    return (100 / (odds + 100)) if odds > 0 else (abs(odds) / (abs(odds) + 100))

def ev_per_unit(prob, odds):
    dec = american_to_decimal(odds)
    return prob * (dec - 1) - (1 - prob)

sport = st.sidebar.selectbox("Sport", ["NFL", "NBA"])
st.sidebar.markdown("---")
st.sidebar.caption("Model inputs are user-supplied ratings, not verified live data.")

if sport == "NFL":
    st.subheader("NFL matchup projection")
    st.write("Enter each team's estimated strength on a 0–100 scale. Use comparable ratings for both teams.")
    c1, c2 = st.columns(2)
    with c1:
        home = st.text_input("Home team", "Home Team")
        home_off = st.slider("Home offense rating", 0, 100, 70)
        home_def = st.slider("Home defense rating", 0, 100, 70)
    with c2:
        away = st.text_input("Away team", "Away Team")
        away_off = st.slider("Away offense rating", 0, 100, 68)
        away_def = st.slider("Away defense rating", 0, 100, 68)
    home_adv = st.slider("Home-field advantage (points)", 0.0, 4.0, 1.5, 0.5)
    margin_scale = 13.0
    # Transparent baseline: compare offense to opponent defense around neutral 50.
    home_points = 21 + (home_off - 50) * 0.22 - (away_def - 50) * 0.12 + home_adv
    away_points = 21 + (away_off - 50) * 0.22 - (home_def - 50) * 0.12
    home_points = clamp(home_points, 3, 50)
    away_points = clamp(away_points, 3, 50)
    total = home_points + away_points
    margin = home_points - away_points
    win_p = logistic(margin / margin_scale)
else:
    st.subheader("NBA matchup projection")
    st.write("Enter each team's estimated strength on a 0–100 scale. Use comparable ratings for both teams.")
    c1, c2 = st.columns(2)
    with c1:
        home = st.text_input("Home team", "Home Team")
        home_off = st.slider("Home offense rating", 0, 100, 72)
        home_def = st.slider("Home defense rating", 0, 100, 70)
        home_pace = st.slider("Home pace rating", 0, 100, 50)
    with c2:
        away = st.text_input("Away team", "Away Team")
        away_off = st.slider("Away offense rating", 0, 100, 70)
        away_def = st.slider("Away defense rating", 0, 100, 72)
        away_pace = st.slider("Away pace rating", 0, 100, 50)
    home_adv = st.slider("Home-court advantage (points)", 0.0, 5.0, 2.0, 0.5)
    pace_factor = ((home_pace + away_pace) / 2 - 50) * 0.18
    home_points = 110 + (home_off - 50) * 0.42 - (away_def - 50) * 0.24 + home_adv + pace_factor
    away_points = 110 + (away_off - 50) * 0.42 - (home_def - 50) * 0.24 + pace_factor
    home_points = clamp(home_points, 70, 150)
    away_points = clamp(away_points, 70, 150)
    total = home_points + away_points
    margin = home_points - away_points
    win_p = logistic(margin / 11.5)

st.markdown("---")
st.subheader("Model projection")
m1, m2, m3, m4 = st.columns(4)
m1.metric(f"{home} projected", f"{home_points:.1f}")
m2.metric(f"{away} projected", f"{away_points:.1f}")
m3.metric("Projected total", f"{total:.1f}")
m4.metric(f"{home} win probability", f"{win_p:.1%}")

st.caption(f"Projected margin: {home} by {margin:.1f} points" if margin >= 0 else f"Projected margin: {away} by {abs(margin):.1f} points")

st.markdown("---")
st.subheader("Compare with sportsbook odds")
st.write("Enter American odds as displayed by the sportsbook. For spreads and totals, enter your estimated probability of the selected side.")
market = st.selectbox("Market", ["Home moneyline", "Away moneyline", "Spread / handicap", "Game total"])
if market == "Home moneyline":
    odds = st.number_input("Home moneyline (American odds)", value=-110, step=5)
    p_model = win_p
elif market == "Away moneyline":
    odds = st.number_input("Away moneyline (American odds)", value=100, step=5)
    p_model = 1 - win_p
else:
    odds = st.number_input("Selected side odds (American odds)", value=-110, step=5)
    p_model = st.slider("Your model probability for this selected side (%)", 1, 99, 55) / 100

if odds != 0:
    market_p = implied_prob(odds)
    ev = ev_per_unit(p_model, odds)
    a, b, c = st.columns(3)
    a.metric("Model probability", f"{p_model:.1%}")
    b.metric("Raw implied probability", f"{market_p:.1%}")
    c.metric("Expected value per $1", f"{ev:+.3f} units", f"{ev*100:+.1f}%")
    if ev >= 0.05:
        st.success("Model flag: Strong candidate for further review")
    elif ev > 0:
        st.info("Model flag: Potential value — verify assumptions")
    else:
        st.warning("Model flag: No positive expected value at these inputs")
else:
    st.error("American odds cannot be zero.")

st.markdown("---")
st.subheader("How to improve the model")
st.markdown("""
1. Replace rough ratings with sourced team statistics.
2. Add injuries, quarterback/player availability, rest, travel, and weather.
3. Backtest predictions against past games before trusting the probabilities.
4. Track closing-line value and settled results, not just theoretical expected value.
""")
st.warning("Important: The displayed probabilities use simple baseline formulas, not a trained or historically calibrated model. Do not use them as betting advice.")


st.divider()
st.header("🏈 Automatic NFL Team Statistics")

try:
    seasons = get_available_nfl_seasons()

    selected_season = st.selectbox(
        "NFL Season",
        seasons
    )

    team_stats = get_nfl_team_summary(
        selected_season
    )

    st.success("NFL statistics loaded successfully!")
    st.dataframe(
        team_stats,
        use_container_width=True
    )

except Exception as error:
    st.error(f"NFL data unavailable: {error}")
