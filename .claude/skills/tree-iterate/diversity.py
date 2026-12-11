#!/usr/bin/env python3
"""How varied the Functions (F:) and Behaviors (B:) tasks are, branch by branch, straight from
morphology.json / ethology.json (no export needed). Balance alone pushes every task toward the
few moments that happen most (rest a wound off, reproduce, get away); this keeps the trees from
reading as the same task again and again.

    python3 -I diversity.py OUT.md [--changed F:id,B:id,...]

Per branch: how many kinds of moment its items ask for, the commonest and its share, and the
exact moment-with-place pairs used more than MAX_SAME times. Flags:
  - a kind over MAX_SHARE of the branch's items;
  - a kind@at pair used more than MAX_SAME times in the branch;
  - an item asking the same kind@at as an item before it (both fill from one count, so they come
    together: the later one is no step of its own).
--changed limits the item flags to the items you touched (the branch numbers are always shown).
"""
import json, sys
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "Assets" / "Resources" / "Data"
MAX_SHARE, MAX_SAME = 1 / 3, 2


def key(t):
    return f"{t.get('kind')}@{t.get('at') or '-'}" + (f"[{','.join(t['what'][:2])}]" if t.get("what") else "")


def main(out, changed=None):
    L = ["# Tree tasks: diversity\n",
         f"Flags: a kind over {MAX_SHARE:.0%} of a branch, a kind@at used over {MAX_SAME} times in a branch, "
         "an item with the same kind@at as an item before it.\n"]
    flags = 0
    for tag, f in (("F", "morphology.json"), ("B", "ethology.json")):
        nodes = json.load(open(DATA / f, encoding="utf-8"))["nodes"]
        by_id = {n["id"]: n for n in nodes}
        L.append(f"\n## {'Functions' if tag == 'F' else 'Behaviors'}\n")
        L.append("| branch | items | kinds | commonest | share | repeated kind@at | flags |")
        L.append("|---|---|---|---|---|---|---|")
        notes = []
        for b in dict.fromkeys(n["branch"] for n in nodes):
            items = [n for n in nodes if n["branch"] == b and n.get("task")]
            kinds = Counter(n["task"]["kind"] for n in items)
            pairs = Counter(key(n["task"]) for n in items)
            top, k = kinds.most_common(1)[0]
            share = k / len(items)
            rep = [f"{p}×{c}" for p, c in pairs.items() if c > MAX_SAME]
            fl = []
            if share > MAX_SHARE:
                fl.append(f"{top} {share:.0%}")
            fl += rep
            for n in items:
                for p in n["prerequisites"]:
                    q = by_id.get(p)
                    if q and q.get("task") and key(q["task"]) == key(n["task"]):
                        mine = changed is None or f"{tag}:{n['id']}" in changed or f"{tag}:{p}" in changed
                        if mine:
                            notes.append(f"- {tag}:{n['id']} asks the same as {tag}:{p} before it: {key(n['task'])}")
            flags += len(fl)
            L.append(f"| {b} | {len(items)} | {len(kinds)} | {top} | {share:.0%} | {', '.join(f'{p}×{c}' for p, c in pairs.most_common(3) if c > 1)} | {'; '.join(fl)} |")
        if notes:
            L.append("\nSame moment as the item before it:\n")
            L += notes
            flags += len(notes)
    if changed:
        L.append("\n## The items changed\n")
        for tag, f in (("F", "morphology.json"), ("B", "ethology.json")):
            for n in json.load(open(DATA / f, encoding="utf-8"))["nodes"]:
                if f"{tag}:{n['id']}" in changed and n.get("task"):
                    L.append(f"- {tag}:{n['id']} ({n['branch']}): {key(n['task'])}")
    Path(out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{flags} diversity flags -> {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    ch = set(a[a.index("--changed") + 1].split(",")) if "--changed" in a else None
    main(a[0], ch)
