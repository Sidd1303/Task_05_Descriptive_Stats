"""
ground_truth_polars.py
======================
Polars-based descriptive statistics — same answer key, third implementation.

Usage:
    python scripts/ground_truth_polars.py

Install polars first if needed:
    pip install polars
"""

import polars as pl
from pathlib import Path

def main():
    base = Path(__file__).parent.parent
    players = pl.read_csv(base / "data" / "su_wlax_2024_players.csv")
    games   = pl.read_csv(base / "data" / "su_wlax_2024_games.csv")

    print("=" * 65)
    print("SU WOMEN'S LACROSSE 2024 — GROUND TRUTH (Polars)")
    print("=" * 65)

    # Season record
    print("\n── SEASON RECORD ──────────────────────────────────────────")
    print(f"  Games played : {len(games)}")
    print(f"  Wins         : {(games['result'] == 'W').sum()}")
    print(f"  Losses       : {(games['result'] == 'L').sum()}")

    # Scoring
    print("\n── TEAM SCORING ───────────────────────────────────────────")
    for col, label in [("su_score","SU goals/game"), ("opp_score","Opp goals/game"), ("margin","Score margin")]:
        s = games[col]
        print(f"  {label:20s}  mean={s.mean():.2f}  median={s.median():.1f}"
              f"  sd={s.std():.2f}  min={s.min()}  max={s.max()}")

    wins   = games.filter(pl.col("result") == "W")
    losses = games.filter(pl.col("result") == "L")
    print(f"\n  Avg SU score in wins   : {wins['su_score'].mean():.2f}")
    print(f"  Avg SU score in losses : {losses['su_score'].mean():.2f}")
    print(f"  Avg margin of victory  : {wins['margin'].mean():.2f}")

    # Notable games
    print("\n── NOTABLE GAMES ──────────────────────────────────────────")
    games_comb = games.with_columns((pl.col("su_score") + pl.col("opp_score")).alias("combined"))
    for label, col in [("Most SU goals","su_score"), ("Fewest SU goals","su_score"),
                        ("Highest combined","combined"), ("Lowest combined","combined")]:
        if "Most" in label or "Highest" in label:
            row = games_comb.sort(col, descending=True).row(0, named=True)
        else:
            row = games_comb.sort(col, descending=False).row(0, named=True)
        print(f"  {label:20s}: {row[col]} vs {row['opponent']} ({row['date']})")

    # Player leaders
    print("\n── PLAYER LEADERS ─────────────────────────────────────────")
    print(f"  Most goals   : {players.sort('g', descending=True).row(0, named=True)['player']} ({players['g'].max()})")
    print(f"  Most assists : {players.sort('a', descending=True).row(0, named=True)['player']} ({players['a'].max()})")
    print(f"  Most points  : {players.sort('pts', descending=True).row(0, named=True)['player']} ({players['pts'].max()})")

    # Top 5 scorers
    top5 = (players.sort("g", descending=True)
            .head(5)
            .with_columns((pl.col("g") / pl.col("gp")).round(3).alias("g_per_gp"))
            .select(["player","gp","g","pts","g_per_gp"]))
    print("\n  Top-5 scorers:\n", top5)

    # Shot efficiency
    print("\n── SHOT EFFICIENCY (≥10 shots) ─────────────────────────────")
    eff = (players.filter(pl.col("sh") >= 10)
           .sort("sh_pct", descending=True)
           .select(["player","sh","sh_pct","sog_pct"])
           .head(8))
    print(eff)

    # Descriptive stats
    print("\n── DESCRIPTIVE STATS — KEY PLAYER COLUMNS ─────────────────")
    print(players.select(["g","a","pts","sh","sog","gb","to","ct","dc"]).describe())

    # Draw controls
    print("\n── DRAW CONTROLS ──────────────────────────────────────────")
    top_dc = players.sort("dc", descending=True).row(0, named=True)
    print(f"  Top DC player: {top_dc['player']} ({top_dc['dc']} DC)")
    print(f"  Total team DC: {players['dc'].sum()}")

if __name__ == "__main__":
    main()
