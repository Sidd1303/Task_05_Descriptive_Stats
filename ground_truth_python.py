"""
ground_truth_python.py
======================
Pure Python (no pandas/polars) descriptive statistics for the
SU Women's Lacrosse 2024 season datasets.

Usage:
    python scripts/ground_truth_python.py

Output: prints a full answer-key summary to stdout and writes
        logs/ground_truth_answers.txt
"""

import csv
import math
import json
from pathlib import Path

# ──────────────────────────────────────────────────────────────
# Utility helpers
# ──────────────────────────────────────────────────────────────

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def col_floats(rows, col):
    """Return list of floats for a column, skipping blanks."""
    out = []
    for r in rows:
        v = r.get(col, "").strip()
        if v != "":
            out.append(float(v))
    return out

def col_ints(rows, col):
    return [int(x) for x in col_floats(rows, col)]

def mean(vals):
    if not vals:
        return None
    return sum(vals) / len(vals)

def median(vals):
    if not vals:
        return None
    s = sorted(vals)
    n = len(s)
    mid = n // 2
    return s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2

def stdev(vals):
    if len(vals) < 2:
        return None
    m = mean(vals)
    return math.sqrt(sum((x - m) ** 2 for x in vals) / (len(vals) - 1))

def minimum(vals):
    return min(vals) if vals else None

def maximum(vals):
    return max(vals) if vals else None

def quartiles(vals):
    """Returns (Q1, Q2/median, Q3) using inclusive method."""
    if not vals:
        return None, None, None
    s = sorted(vals)
    n = len(s)
    q2 = median(s)
    lower = s[:n // 2]
    upper = s[(n + 1) // 2:]
    return median(lower), q2, median(upper)

def describe(vals, label):
    q1, q2, q3 = quartiles(vals)
    return {
        "label": label,
        "count": len(vals),
        "mean": round(mean(vals), 4) if mean(vals) is not None else None,
        "median": round(q2, 4) if q2 is not None else None,
        "stdev": round(stdev(vals), 4) if stdev(vals) is not None else None,
        "min": minimum(vals),
        "max": maximum(vals),
        "Q1": round(q1, 4) if q1 is not None else None,
        "Q3": round(q3, 4) if q3 is not None else None,
    }

# ──────────────────────────────────────────────────────────────
# Main analysis
# ──────────────────────────────────────────────────────────────

def main():
    base = Path(__file__).parent.parent
    players = read_csv(base / "data" / "su_wlax_2024_players.csv")
    games   = read_csv(base / "data" / "su_wlax_2024_games.csv")

    lines = []
    def emit(s=""):
        lines.append(s)
        print(s)

    emit("=" * 65)
    emit("SU WOMEN'S LACROSSE 2024 — GROUND TRUTH (Pure Python)")
    emit("=" * 65)

    # ── Season record ──────────────────────────────────────────
    emit("\n── SEASON RECORD ──────────────────────────────────────────")
    wins   = [g for g in games if g["result"] == "W"]
    losses = [g for g in games if g["result"] == "L"]
    emit(f"  Games played : {len(games)}")
    emit(f"  Wins         : {len(wins)}")
    emit(f"  Losses       : {len(losses)}")

    # ── Team scoring ───────────────────────────────────────────
    emit("\n── TEAM SCORING (game-by-game) ────────────────────────────")
    su_scores  = col_ints(games, "su_score")
    opp_scores = col_ints(games, "opp_score")
    margins    = col_ints(games, "margin")

    for label, vals in [("SU goals/game", su_scores),
                        ("Opp goals/game", opp_scores),
                        ("Score margin", margins)]:
        d = describe(vals, label)
        emit(f"  {label:20s}  mean={d['mean']:6.2f}  median={d['median']:5.1f}"
             f"  sd={d['stdev']:5.2f}  min={d['min']:4}  max={d['max']:4}")

    # ── Win/loss scoring breakdown ─────────────────────────────
    emit("\n── SCORING BREAKDOWN BY RESULT ────────────────────────────")
    win_scores  = [int(g["su_score"]) for g in wins]
    loss_scores = [int(g["su_score"]) for g in losses]
    win_margins  = [int(g["margin"]) for g in wins]
    emit(f"  Avg SU score in wins   : {mean(win_scores):.2f}")
    emit(f"  Avg SU score in losses : {mean(loss_scores):.2f}")
    emit(f"  Avg margin of victory  : {mean(win_margins):.2f}")

    # ── High/low scoring games ─────────────────────────────────
    emit("\n── NOTABLE GAMES ──────────────────────────────────────────")
    max_su  = max(games, key=lambda g: int(g["su_score"]))
    min_su  = min(games, key=lambda g: int(g["su_score"]))
    combined = [(g, int(g["su_score"]) + int(g["opp_score"])) for g in games]
    max_comb = max(combined, key=lambda x: x[1])
    min_comb = min(combined, key=lambda x: x[1])
    emit(f"  Most SU goals   : {max_su['su_score']} vs {max_su['opponent']} ({max_su['date']})")
    emit(f"  Fewest SU goals : {min_su['su_score']} vs {min_su['opponent']} ({min_su['date']})")
    emit(f"  Highest combined: {max_comb[1]} ({max_comb[0]['opponent']}, {max_comb[0]['date']})")
    emit(f"  Lowest combined : {min_comb[1]} ({min_comb[0]['opponent']}, {min_comb[0]['date']})")

    # ── Player scoring leaders ─────────────────────────────────
    emit("\n── PLAYER LEADERS ─────────────────────────────────────────")
    scorers = [p for p in players if int(p["g"]) > 0]
    top_goals = sorted(scorers, key=lambda p: int(p["g"]), reverse=True)
    top_pts   = sorted(players, key=lambda p: int(p["pts"]), reverse=True)
    top_ast   = sorted(players, key=lambda p: int(p["a"]), reverse=True)

    emit(f"  Most goals   : {top_goals[0]['player']} ({top_goals[0]['g']})")
    emit(f"  Most assists : {top_ast[0]['player']} ({top_ast[0]['a']})")
    emit(f"  Most points  : {top_pts[0]['player']} ({top_pts[0]['pts']})")

    emit("\n  Top-5 scorers (goals):")
    for i, p in enumerate(top_goals[:5], 1):
        gp = int(p["gp"])
        gpg = round(int(p["g"]) / gp, 3) if gp else 0
        emit(f"    {i}. {p['player']:20s}  {p['g']:3} G  {gpg:.3f} G/gp")

    # ── Shot efficiency ────────────────────────────────────────
    emit("\n── SHOT EFFICIENCY (players with ≥10 shots) ───────────────")
    shooters = [p for p in players if int(p["sh"]) >= 10]
    shooters.sort(key=lambda p: float(p["sh_pct"]), reverse=True)
    emit(f"  {'Player':20s}  {'SH':>4}  {'SH%':>6}  {'SOG%':>6}")
    for p in shooters[:8]:
        emit(f"  {p['player']:20s}  {p['sh']:>4}  {p['sh_pct']:>6}  {p['sog_pct']:>6}")

    # ── Descriptive stats for key numeric columns (players) ────
    emit("\n── DESCRIPTIVE STATS — KEY PLAYER COLUMNS ─────────────────")
    for col in ["g", "a", "pts", "sh", "sog", "gb", "to", "ct", "dc"]:
        vals = col_floats(players, col)
        d = describe(vals, col)
        emit(f"  {col:4s}  n={d['count']:2}  mean={d['mean']:7.2f}  "
             f"med={d['median']:6.1f}  sd={d['stdev']:6.2f}  "
             f"min={d['min']:4.0f}  max={d['max']:4.0f}")

    # ── Draw controls dominance ────────────────────────────────
    emit("\n── DRAW CONTROLS ──────────────────────────────────────────")
    total_dc_su  = sum(col_ints(games, "dc"))
    # Opponent dc = total - su (from team stats page: 384 SU, 234 Opp)
    emit(f"  SU total draw controls  : {total_dc_su}")
    emit(f"  Top DC player: {sorted(players, key=lambda p: int(p['dc']), reverse=True)[0]['player']}"
         f"  ({sorted(players, key=lambda p: int(p['dc']), reverse=True)[0]['dc']} DC)")

    # ── Save summary ───────────────────────────────────────────
    out_path = base / "logs" / "ground_truth_answers.txt"
    out_path.parent.mkdir(exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    emit(f"\n✓ Saved to {out_path}")

if __name__ == "__main__":
    main()
