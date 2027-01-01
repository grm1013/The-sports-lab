"""Run once daily to refresh a CSV report from the local EdgeFinder database."""
from edgefinder import initialize_db, load_opportunities
from pathlib import Path
from datetime import date

def main():
    initialize_db()
    df = load_opportunities()
    Path("reports").mkdir(exist_ok=True)
    out = Path("reports") / f"edgefinder-{date.today().isoformat()}.csv"
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} evaluated rows to {out}")

if __name__ == "__main__":
    main()
