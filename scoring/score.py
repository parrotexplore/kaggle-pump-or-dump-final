#!/usr/bin/env python3
"""Recompute the final standings from the published submissions and solutions.

Usage (from the repository root):
    python scoring/score.py                 # all 14 days, compare with standings/
    python scoring/score.py runs/2026-12-01/<participant>/submission.csv data/solution/2026-12-01.csv

Rule: for every test token the notebook writes `tp`.
    tp = 0             -> skip, PnL 0
    3 <= tp <= 100     -> buy one unit; costs are 0.3 of the stake
        max_x >= tp    -> take-profit hit, PnL = tp - 1 - 0.3
        otherwise      -> position closed after one hour, PnL = max(final_x - 1 - 0.3, -1)
The day score is the sum over tokens; the final score is the sum of 14 day scores.
A run that failed or produced an invalid file scores 0 for that day.
"""
import csv, glob, os, sys

COST, TP_MIN, TP_MAX = 0.3, 3.0, 100.0


def load_solution(path):
    with open(path) as f:
        return {r["mint"]: (float(r["max_x"]), float(r["final_x"])) for r in csv.DictReader(f)}


def score(sub_path, sol):
    """Return (pnl, buys) or None when the file is invalid."""
    try:
        with open(sub_path) as f:
            r = csv.DictReader(f)
            if not r.fieldnames or "mint" not in r.fieldnames or "tp" not in r.fieldnames:
                return None
            tps = {}
            for row in r:
                v = float(row["tp"])
                if v != 0 and not (TP_MIN <= v <= TP_MAX):
                    return None
                tps[row["mint"]] = v
    except Exception:
        return None
    if set(tps) != set(sol):
        return None
    pnl = buys = 0
    for mint, (max_x, final_x) in sol.items():
        v = tps[mint]
        if v <= 0:
            continue
        buys += 1
        pnl += (v - 1.0 - COST) if max_x >= v else max(final_x - 1.0 - COST, -1.0)
    return pnl, buys


def main():
    if len(sys.argv) == 3:
        print(score(sys.argv[1], load_solution(sys.argv[2])))
        return
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    total, checked, bad = {}, 0, 0
    for sol_path in sorted(glob.glob(os.path.join(root, "data", "solution", "*.csv"))):
        day = os.path.basename(sol_path)[:-4]
        sol = load_solution(sol_path)
        with open(os.path.join(root, "standings", "daily", day + ".csv")) as f:
            for row in csv.DictReader(f):
                name = row["participant"]
                total.setdefault(name, 0.0)
                if row["status"] != "ok":
                    continue
                s = score(os.path.join(root, "runs", day, name, "submission.csv"), sol)
                checked += 1
                if s is None or abs(s[0] - float(row["pnl"])) > 1e-5:
                    bad += 1
                    print("MISMATCH", day, name, s, row["pnl"])
                else:
                    total[name] += s[0]
    with open(os.path.join(root, "standings", "final.csv")) as f:
        for row in csv.DictReader(f):
            if abs(total.get(row["participant"], 0.0) - float(row["total_pnl"])) > 1e-4:
                bad += 1
                print("TOTAL MISMATCH", row["participant"], total.get(row["participant"]), row["total_pnl"])
    print(f"checked {checked} day results for {len(total)} participants, mismatches: {bad}")


if __name__ == "__main__":
    main()
