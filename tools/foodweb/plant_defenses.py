# Checks Assets/Resources/Data/plant_defenses.json (plant tags beside plant_toxins.json): every kind
# names a defense or attack type of damage_types.json, every entry is a plants.json id with a known
# kind, listed once per kind and in plants.json order, with a note and a basis (inferred only for
# extinct plants). Prints counts by kind and group.
import json, os, sys
from collections import Counter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/Resources/Data")
load = lambda n: json.load(open(os.path.join(ROOT, n), encoding="utf-8"))
plants = {p["id"]: p for p in load("plants.json")["plants"]}
order = {i: n for n, i in enumerate(plants)}
dt = load("damage_types.json")
defs, atts = {d["id"] for d in dt["defenses"]}, {a["id"] for a in dt["attacks"]}
f = load("plant_defenses.json")
errs, kinds = [], {}
if not f.get("notes"): errs.append("notes missing")
for k in f["kinds"]:
    kinds[k["kind"]] = k
    if not k.get("description"): errs.append(f"kind {k['kind']}: no description")
    if (k.get("defense") in defs) == (k.get("attack") in atts): errs.append(f"kind {k['kind']}: needs exactly one of a valid defense / attack")
seen, last = set(), -1
for e in f["plants"]:
    i, k = e.get("id"), e.get("kind")
    if (i, k) in seen: errs.append(f"{i}/{k}: listed twice"); continue
    seen.add((i, k))
    p = plants.get(i)
    if not p: errs.append(f"{i}: not in plants.json"); continue
    if k not in kinds: errs.append(f"{i}: unknown kind {k!r}")
    if order[i] < last: errs.append(f"{i}: out of plants.json order")
    last = max(last, order[i])
    if not (e.get("note") or "").strip(): errs.append(f"{i}/{k}: empty note")
    if e.get("basis") not in ("known", "inferred"): errs.append(f"{i}/{k}: basis {e.get('basis')!r}")
    if e.get("basis") == "inferred" and not p.get("lastAge"): errs.append(f"{i}/{k}: inferred but living")
if errs:
    print("\n".join(errs)); sys.exit(1)
L = f["plants"]
print(f"OK: {len(L)} tags on {len({e['id'] for e in L})} plants")
for k, n in Counter(e["kind"] for e in L).most_common(): print(f"  {n:3} {k}")
print("by group:"); [print(f"  {n:3} {g}") for g, n in Counter(plants[e["id"]]["group"] for e in L).most_common()]
