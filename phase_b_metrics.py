"""
phase_b_metrics.py
==================
Computes the derived metrics defined for Phase B:
  - Game Changer Score (GCS)
  - Efficiency Rating (ER)
  - Win Contribution Index (WCI)

Also produces validation numbers for the coach advisory question.

Usage:
    python scripts/phase_b_metrics.py
"""

import csv
import math
from pathlib import Path

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    base = Path(__file__).parent.parent
    players = read_csv(base / "data" / "su_wlax_2024_players.csv")
    games   = read_csv(base / "data" / "su_wlax_2024_games.csv")

    WIN_PCT = 16 / 22  # 0.7273

    print("=" * 65)
    print("PHASE B — DERIVED METRICS VALIDATION")
    print("=" * 65)

    # ── Metric 1: Game Changer Score ───────────────────────────
    print("\n── METRIC 1: Game Changer Score (GCS) ─────────────────────")
    print("   Formula: (g + a) / gp  +  (ct + dc) / gp")
    print(f"  {'Player':22s}  {'GCS':>6}  {'off/gp':>7}  {'def/gp':>7}")
    print("  " + "-" * 52)

    gcs_rows = []
    for p in players:
        gp = int(p["gp"])
        if gp == 0:
            continue
        off_per_gp = (int(p["g"]) + int(p["a"])) / gp
        def_per_gp = (int(p["ct"]) + int(p["dc"])) / gp
        gcs = off_per_gp + def_per_gp
        gcs_rows.append((p["player"], gcs, off_per_gp, def_per_gp))

    gcs_rows.sort(key=lambda x: x[1], reverse=True)
    for name, gcs, off, dfn in gcs_rows[:10]:
        print(f"  {name:22s}  {gcs:6.3f}  {off:7.3f}  {dfn:7.3f}")

    # ── Metric 2: Efficiency Rating ────────────────────────────
    print("\n── METRIC 2: Efficiency Rating (ER) ────────────────────────")
    print("   Formula: (g / sh) × (pts / gp)  [players with ≥10 shots]")
    print(f"  {'Player':22s}  {'ER':>6}  {'sh_pct':>7}  {'pts/gp':>7}")
    print("  " + "-" * 52)

    er_rows = []
    for p in players:
        sh = int(p["sh"])
        gp = int(p["gp"])
        if sh < 10 or gp == 0:
            continue
        sh_pct = int(p["g"]) / sh
        pts_per_gp = int(p["pts"]) / gp
        er = sh_pct * pts_per_gp
        er_rows.append((p["player"], er, sh_pct, pts_per_gp))

    er_rows.sort(key=lambda x: x[1], reverse=True)
    for name, er, sh_pct, ppg in er_rows:
        print(f"  {name:22s}  {er:6.3f}  {sh_pct:7.3f}  {ppg:7.3f}")

    # ── Metric 3: Win Contribution Index ───────────────────────
    print("\n── METRIC 3: Win Contribution Index (WCI) ──────────────────")
    print(f"   Formula: gwg×3 + (pts/gp)×win_pct  [win_pct={WIN_PCT:.3f}]")
    print(f"  {'Player':22s}  {'WCI':>6}  {'gwg':>4}  {'pts/gp':>7}")
    print("  " + "-" * 52)

    wci_rows = []
    for p in players:
        gp = int(p["gp"])
        if gp == 0:
            continue
        gwg = int(p["gwg"])
        pts_per_gp = int(p["pts"]) / gp
        wci = gwg * 3 + pts_per_gp * WIN_PCT
        wci_rows.append((p["player"], wci, gwg, pts_per_gp))

    wci_rows.sort(key=lambda x: x[1], reverse=True)
    for name, wci, gwg, ppg in wci_rows[:8]:
        print(f"  {name:22s}  {wci:6.3f}  {gwg:4}  {ppg:7.3f}")

    # ── Coach advisory validation ──────────────────────────────
    print("\n── COACH ADVISORY VALIDATION ───────────────────────────────")
    wins   = [g for g in games if g["result"] == "W"]
    losses = [g for g in games if g["result"] == "L"]

    def avg(rows, col):
        vals = [int(r[col]) for r in rows]
        return sum(vals) / len(vals) if vals else 0

    print(f"  {'Metric':30s}  {'Wins':>7}  {'Losses':>8}")
    print("  " + "-" * 52)
    for col, label in [("su_score","Avg SU goals/game"),
                       ("opp_score","Avg opp goals/game"),
                       ("dc","Avg draw controls"),
                       ("to","Avg turnovers"),
                       ("cto","Avg caused TOs")]:
        print(f"  {label:30s}  {avg(wins,col):7.2f}  {avg(losses,col):8.2f}")

    loss_margins = [int(g["margin"]) for g in losses]
    print(f"\n  Loss margins: {sorted(loss_margins)}")
    flippable = sum(1 for m in loss_margins if m >= -3)
    print(f"  Games lost by ≤3 goals: {flippable} (potential flip games)")

    # ── Smith vs Tyrrell comparison ────────────────────────────
    print("\n── KEY PLAYER COMPARISON: Smith vs Tyrrell ─────────────────")
    for pname in ["Smith Natalie", "Tyrrell Emma"]:
        p = next(x for x in players if x["player"] == pname)
        gp = int(p["gp"])
        sh = int(p["sh"])
        gcs_off = (int(p["g"]) + int(p["a"])) / gp
        gcs_def = (int(p["ct"]) + int(p["dc"])) / gp
        gcs = gcs_off + gcs_def
        er = (int(p["g"]) / sh) * (int(p["pts"]) / gp) if sh >= 10 else None
        wci = int(p["gwg"]) * 3 + (int(p["pts"]) / gp) * WIN_PCT
        print(f"\n  {pname}")
        print(f"    GCS : {gcs:.3f}  (off/gp={gcs_off:.3f}, def/gp={gcs_def:.3f})")
        if er:
            print(f"    ER  : {er:.3f}")
        print(f"    WCI : {wci:.3f}")
        print(f"    FPS : {p['fps']} shots, {p['fpg']} made "
              f"({int(p['fpg'])/int(p['fps']):.3f} conv)" if int(p["fps"]) > 0 else "")

if __name__ == "__main__":
    main()
