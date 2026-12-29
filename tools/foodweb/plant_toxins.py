# Checks Assets/Resources/Data/plant_toxins.json (toxic plants for the "eat a toxic plant" task):
# every id is a plants.json id listed once and in plants.json order, toxin and note are non-empty,
# basis is known or inferred, inferred only for extinct plants (lastAge set), and every toxin
# string has a translation in all nine localization files. Prints counts by toxin and by group.
import json, os, sys
from collections import Counter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/Resources")
LANGS = ["zh", "ja", "ko", "de", "fr", "es", "it", "pt", "ru"]
load = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
plants = {p["id"]: p for p in load("Data/plants.json")["plants"]}
order = {i: n for n, i in enumerate(plants)}
tox = load("Data/plant_toxins.json")
errs = []
if not tox.get("notes"): errs.append("notes missing")
seen, last = set(), -1
for e in tox["plants"]:
    i = e.get("id")
    if i in seen: errs.append(f"{i}: listed twice"); continue
    seen.add(i)
    p = plants.get(i)
    if not p: errs.append(f"{i}: not in plants.json"); continue
    if order[i] < last: errs.append(f"{i}: out of plants.json order")
    last = max(last, order[i])
    if not (e.get("toxin") or "").strip(): errs.append(f"{i}: empty toxin")
    if not (e.get("note") or "").strip(): errs.append(f"{i}: empty note")
    if e.get("basis") not in ("known", "inferred"): errs.append(f"{i}: basis {e.get('basis')!r}")
    if e.get("basis") == "inferred" and not p.get("lastAge"): errs.append(f"{i}: inferred but living (no lastAge)")
    if e.get("basis") == "known" and p.get("lastAge"): errs.append(f"{i}: known but extinct (lastAge {p['lastAge']})")
toxins = {e["toxin"] for e in tox["plants"] if e.get("toxin")}
for l in LANGS:
    keys = {x["k"]: x["v"] for x in load(f"Localization/{l}.json")["entries"]}
    for t in sorted(toxins):
        if not (keys.get(t) or "").strip(): errs.append(f"{l}.json: no translation for toxin '{t}'")
if errs:
    print("\n".join(errs)); sys.exit(1)
L = tox["plants"]
print(f"OK: {len(L)} toxic plants ({sum(e['basis'] == 'inferred' for e in L)} inferred), {len(toxins)} toxins")
print("by toxin:"); [print(f"  {n:3} {t}") for t, n in Counter(e["toxin"] for e in L).most_common()]
print("by group:"); [print(f"  {n:3} {g}") for g, n in Counter(plants[e["id"]]["group"] for e in L).most_common()]
