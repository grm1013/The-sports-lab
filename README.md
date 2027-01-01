# EdgeFinder — starter foundation

EdgeFinder is a research and evaluation scaffold for multi-sport betting markets.
It is **not** a live betting service, does not place wagers, and does not currently
retrieve FanDuel odds automatically.

## What is included
- Streamlit dashboard
- CSV import for sportsbook odds and model probabilities
- American odds conversion and implied probability
- Two-way no-vig probability helper
- Expected value calculation and candidate classification
- SQLite storage for imported market rows
- Daily report script
- Illustrative sample data

## CSV format
Required columns:

`event_date,sport,event,market,selection,odds_american,model_probability`

`model_probability` must be a decimal from 0 to 1 (e.g. `0.54`, not `54`).
American odds must be non-zero. Optional `source` column identifies the source.

The sample file is illustrative only. Its probabilities are not predictions.

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Import `sample_markets.csv` through the sidebar to test the app.

## Daily report
```bash
python daily_report.py
```

To automate on a personal computer, schedule that command with Windows Task Scheduler
or macOS/Linux cron. It evaluates the latest rows already stored in the local database;
it does not fetch new odds or projections. A future hosted workflow can use GitHub Actions,
but secrets and data-source terms must be reviewed first.

## Next engineering milestones
1. Add verified free historical results and statistics sources, with source timestamps.
2. Add odds ingestion using a permitted, reliable feed or manual export.
3. Build sport-specific probability models and train/test them chronologically.
4. Record closing odds and settled outcomes to evaluate calibration and closing-line value.
5. Add market-specific probability distributions for player props and totals.
6. Add uncertainty intervals and minimum sample requirements before labeling any edge actionable.

## Important modeling notes
- Compare like-for-like prices and markets.
- Remove vig from both sides of a two-way market when both prices are available.
- Do not interpret `model_probability - raw_implied_probability` as a true market edge;
  the dashboard currently displays it as a simple raw-price comparison.
- Expected value depends on the model probability being calibrated and the displayed odds
  being genuinely available.
- Parlays require joint probabilities; multiplying leg probabilities is only valid under
  independence, which often does not hold.
- Use chronological out-of-sample tests. Avoid leakage from post-game or later injury data.
- Paper-track first. No model output guarantees profit.
