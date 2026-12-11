#!/usr/bin/env python3
"""Write hand-set combat stats into species.json, keeping the file's own layout.

    python3 tools/balance-sim/apply_stats.py FILE.json [--dry]

FILE.json is the same as the balance snapshots' --try file:
    {"species_id": {"attack": 6, "defense": 4, "hp": 9, "moves": 2}, ...}
Raw values, before the era factor (CombatStats): attack and defense 1..10, hp 3..15, moves 1..4.
A key that is left out keeps its current value; a species without hand-set stats gets all four
(the missing ones from the formula, as the simulator's NH.raw(def).formula prints them, so give
all four for those). Only the four stat lines of the named species change. Re-export data.js
afterwards: python3 tools/balance-sim/export_data.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPECIES = os.path.normpath(os.path.join(HERE, "..", "..", "Assets", "Resources", "Data", "species.json"))
KEYS = ("attack", "defense", "hp", "moves")
RANGE = {"attack": (1, 10), "defense": (1, 10), "hp": (3, 15), "moves": (1, 4)}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    edits = {}
    for fn in args:
        with open(fn, encoding="utf-8") as f:
            edits.update(json.load(f))
    with open(SPECIES, encoding="utf-8") as f:
        text = f.read()
    known = {s["id"]: s for s in json.loads(text)["species"]}
    bad = False
    for sid, e in edits.items():
        if sid not in known:
            print(f"unknown species {sid}"); bad = True; continue
        for k, v in e.items():
            if k not in KEYS:
                print(f"{sid}: unknown key {k}"); bad = True
            elif not (isinstance(v, int) and RANGE[k][0] <= v <= RANGE[k][1]):
                print(f"{sid}: {k} {v} outside {RANGE[k]}"); bad = True
        if not all(known[sid].get(k) for k in KEYS) and not all(k in e for k in KEYS):
            print(f"{sid} has no hand-set stats yet: give all four"); bad = True
    if bad:
        sys.exit(1)

    starts = [m.start() for m in re.finditer(r'\n      "id": "', text)]
    out = [text[:starts[0]]]
    for i, a in enumerate(starts):
        b = starts[i + 1] if i + 1 < len(starts) else len(text)
        block = text[a:b]
        sid = re.match(r'\n      "id": "([^"]+)"', block).group(1)
        if sid in edits:
            cur = {k: known[sid].get(k) for k in KEYS}
            new = {k: edits[sid].get(k, cur[k]) for k in KEYS}
            print(f"{sid}: {'/'.join(str(cur[k] or '-') for k in KEYS)} -> {'/'.join(str(new[k]) for k in KEYS)}")
            lines = "".join(f'\n      "{k}": {new[k]},' for k in KEYS)
            old = re.search(r'(\n      "(attack|defense|hp|moves)": \d+,)+', block)
            if old:
                block = block[:old.start()] + lines + block[old.end():]
            else:  # before the genes, or before the last field
                g = re.search(r'\n      "genes": ', block) or re.search(r'\n      "description": ', block)
                block = block[:g.start()] + lines + block[g.start():]
        out.append(block)
    text = "".join(out)
    data = json.loads(text)  # still valid
    for sid, e in edits.items():
        s = next(x for x in data["species"] if x["id"] == sid)
        assert all(s[k] == e.get(k, known[sid].get(k)) for k in KEYS), sid
    if dry:
        print("(dry run, nothing written)")
        return
    with open(SPECIES, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {len(edits)} species")


if __name__ == "__main__":
    main()
