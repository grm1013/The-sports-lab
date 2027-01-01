# The Sports Lab — Version 2

This version adds transparent NFL and NBA matchup projections and an odds comparison panel.

## Files
- `app.py` — Streamlit app
- `requirements.txt` — dependencies

## Deploy/update
Replace the existing `app.py` in the root of your GitHub repository with this version. Keep the existing `requirements.txt` unless you want to replace it with the included one. Streamlit Cloud should redeploy after the GitHub commit.

## Important limitations
- No live schedules, odds, injuries, player statistics, or team ratings are fetched.
- Ratings are manual inputs and should be sourced consistently.
- Projection formulas are baseline heuristics, not trained models.
- Probabilities are not calibrated until backtesting is added.
- This is for research and software development, not betting advice.
