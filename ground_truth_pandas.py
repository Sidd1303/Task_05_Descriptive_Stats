"""
ground_truth_pandas.py
======================
Pandas-based descriptive statistics — produces the same answer key
as ground_truth_python.py.  Results should match exactly.

Usage:
    python scripts/ground_truth_pandas.py
"""

import pandas as pd
from pathlib import Path

def main():
    base = Path(__file__).parent.parent
    players = pd.read_csv(base / "data" / "su_wlax_2024_players.csv")
    games   = pd.read_csv(base / "data" / "su_wlax_2024_games.csv")

    print("=" * 65)
    print("SU WOMEN'S LACROSSE 2024 — GROUND TRUTH (Pandas)")
    print("=" * 65)

    # Season record
    print("\n── SEASON RECORD ──────────────────────────────────────────")
    print(f"  Games played : {len(games)}")
    print(f"  Wins         : {(games['result']=='W').sum()}")
    print(f"  Losses       : {(games['result']=='L').sum()}")

    # Scoring
    print("\n── TEAM SCORING ───────────────────────────────────────────")
    for col, label in [("su_score","SU goals/game"), ("opp_score","Opp goals/game"), ("margin","Score margin")]:
        s = games[col]
        print(f"  {label:20s}  mean={s.mean():.2f}  median={s.median():.1f}"
              f"  sd={s.std():.2f}  min={s.min()}  max={s.max()}")

    # Wins/losses
    wins   = games[games["result"] == "W"]
    losses = games[games["result"] == "L"]
    print(f"\n  Avg SU score in wins   : {wins['su_score'].mean():.2f}")
    print(f"  Avg SU score in losses : {losses['su_score'].mean():.2f}")
    print(f"  Avg margin of victory  : {wins['margin'].mean():.2f}")

    # Notable games
    print("\n── NOTABLE GAMES ──────────────────────────────────────────")
    games["combined"] = games["su_score"] + games["opp_score"]
    idx_max_su   = games["su_score"].idxmax()
    idx_min_su   = games["su_score"].idxmin()
    idx_max_comb = games["combined"].idxmax()
    idx_min_comb = games["combined"].idxmin()
    for label, idx in [("Most SU goals", idx_max_su), ("Fewest SU goals", idx_min_su),
                       ("Highest combined", idx_max_comb), ("Lowest combined", idx_min_comb)]:
        g = games.loc[idx]
        score_col = "combined" if "combined" in label.lower() else "su_score"
        print(f"  {label:20s}: {g[score_col]} vs {g['opponent']} ({g['date']})")

    # Player leaders
    print("\n── PLAYER LEADERS ─────────────────────────────────────────")
    print(f"  Most goals   : {players.loc[players['g'].idxmax(), 'player']} ({players['g'].max()})")
    print(f"  Most assists : {players.loc[players['a'].idxmax(), 'player']} ({players['a'].max()})")
    print(f"  Most points  : {players.loc[players['pts'].idxmax(), 'player']} ({players['pts'].max()})")

    top5 = players.nlargest(5, "g")[["player","gp","g","pts"]].copy()
    top5["g_per_gp"] = (top5["g"] / top5["gp"]).round(3)
    print("\n  Top-5 scorers:\n" + top5.to_string(index=False))

    # Shot efficiency
    print("\n── SHOT EFFICIENCY (≥10 shots) ─────────────────────────────")
    eff = players[players["sh"] >= 10][["player","sh","sh_pct","sog_pct"]].sort_values("sh_pct", ascending=False)
    print(eff.head(8).to_string(index=False))

    # Descriptive stats
    print("\n── DESCRIPTIVE STATS — KEY PLAYER COLUMNS ─────────────────")
    cols = ["g","a","pts","sh","sog","gb","to","ct","dc"]
    print(players[cols].describe().round(2).to_string())

    # Draw controls
    print("\n── DRAW CONTROLS ──────────────────────────────────────────")
    top_dc = players.loc[players["dc"].idxmax()]
    print(f"  Top DC player: {top_dc['player']} ({top_dc['dc']} DC)")
    print(f"  Total team DC: {players['dc'].sum()}")

if __name__ == "__main__":
    main()
