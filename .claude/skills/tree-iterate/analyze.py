#!/usr/bin/env python3
"""Reads the reports of one or more simulated games (Temp/nh_treesim.json, from
Assets/Editor/TreeSimOnRequest.cs) and lists the Functions (F:) and Behaviors (B:) items that were
hard to get: for every item, the species-runs that could work at it (its items before it had or
not blocking: state open or got), how many got it, how soon, and how far the rest came.

    python3 -I analyze.py OUT.md SIM1.json [SIM2.json ...]

Hard: got by under a third of the species-runs that could work at it (at least 2 of them), or by
none. Also lists the items no species in these runs could even work at (run more periods).
"""
import json, statistics, sys
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "Assets" / "Resources" / "Data"


def nodes():
    out = {}
    for tag, f in (("F", "morphology.json"), ("B", "ethology.json")):
        for n in json.load(open(DATA / f, encoding="utf-8"))["nodes"]:
            out[f"{tag}:{n['id']}"] = n
    return out


def task_text(t):
    if not t:
        return "-"
    s = f"{t.get('kind')}×{t.get('count', 1)}"
    if t.get("at"):
        s += f" @{t['at']}"
    if t.get("what"):
        w = t["what"]
        s += " [" + ", ".join(w[:4]) + (" …" if len(w) > 4 else "") + "]"
    if t.get("or"):
        s += f" or {t['or']}"
    return s


def main(out, files):
    defs = nodes()
    runs = []
    for f in files:
        runs.append(json.load(open(f, encoding="utf-8")))
    eligible = defaultdict(list)  # key -> [(species, age, state, turn, have, need, resolved kind)]
    locked = defaultdict(set)
    for r in runs:
        for h in r["held"]:
            for key, i in h["items"].items():
                if i["s"] in ("open", "got"):
                    eligible[key].append((h["species"], h["firstAge"], i["s"], i.get("t"), i.get("h", 0), i.get("n", 0), i.get("k", "")))
                elif i["s"] == "locked":
                    locked[key].add(h["species"])
    hard, easy = [], []
    for key, rows in eligible.items():
        got = [r for r in rows if r[2] == "got"]
        rate = len(got) / len(rows)
        open_ = [r for r in rows if r[2] == "open"]
        prog = statistics.mean(min(1, r[4] / r[5]) if r[5] else 0 for r in open_) if open_ else 1
        row = (key, len(rows), len(got), rate, statistics.median([r[3] for r in got]) if got else None, prog, open_)
        (hard if (rate < 1 / 3 and len(rows) >= 2) or not got else easy).append(row)
    hard.sort(key=lambda x: (x[3], x[5]))
    ages = ", ".join(sorted({r["age"] for r in runs}))
    L = [f"# Tree items: simulated play\n", f"Runs: {len(runs)} ({ages}); species-runs: {sum(len(r['held']) for r in runs)}\n",
         f"\n## Hard to get ({len(hard)})\n",
         "| item | name | period | task | could | got | mean progress of the rest | stuck on (species: resolved task have/need) |",
         "|---|---|---|---|---|---|---|---|"]
    for key, n, g, rate, med, prog, open_ in hard:
        d = defs.get(key, {})
        stuck = "; ".join(sorted({f"{s} ({a}): {k} {h}/{nn}" for s, a, _, _, h, nn, k in open_})[:5])
        L.append(f"| {key} | {d.get('displayName', '?')} | {d.get('age', '?')} | {task_text(d.get('task'))} | {n} | {g} | {prog:.0%} | {stuck} |")
    L += [f"\n## Got easily enough ({len(easy)})\n", "| item | could | got | median turns |", "|---|---|---|---|"]
    for key, n, g, rate, med, prog, _ in sorted(easy, key=lambda x: -x[3]):
        L.append(f"| {key} | {n} | {g} | {med} |")
    never = [k for k, d in defs.items() if d.get("task") and k not in eligible]
    L += [f"\n## No species in these runs could work at ({len(never)})\n",
          "Items before it missing (locked for some species) or no species of these periods can have it: simulate other periods before judging.\n"]
    for k in sorted(never, key=lambda k: defs[k].get("age", "")):
        d = defs[k]
        L.append(f"- {k} {d['displayName']} ({d.get('age')}): {task_text(d.get('task'))}" + (f" — locked for {len(locked[k])} species" if locked[k] else ""))
    Path(out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(hard)} hard, {len(easy)} fine, {len(never)} not reached -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
