# Checks Assets/Resources/Data/plant_food.json (World/PlantFood.cs): every plant group of plants.json
# is in exactly one kind, every herbivore and omnivore of species.json has 1-5 known kinds, no other
# species is listed, and each one eats some plant that grows in one of its periods.
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/Resources/Data")
AGES = ["Ediacaran","Cambrian","Ordovician","Silurian","Devonian","Carboniferous","Permian","Triassic","Jurassic","Cretaceous","Paleogene","Neogene","Quaternary"]
def entries(path):
    d = json.load(open(os.path.join(R, path)))
    return d if isinstance(d, list) else [x for v in d.values() if isinstance(v, list) for x in v]
food = json.load(open(os.path.join(R, "plant_food.json")))
plants, species = entries("plants.json"), entries("species.json")
errs = []
kind_of = {}
for k in food["kinds"]:
    for g in k["groups"]:
        if g in kind_of: errs.append(f"plant group {g} in two kinds: {kind_of[g]}, {k['kind']}")
        kind_of[g] = k["kind"]
for g in sorted({p["group"] for p in plants} - set(kind_of)): errs.append(f"plant group {g} in no kind")
span = lambda f, l: set(range(AGES.index(f), (AGES.index(l) if l else len(AGES) - 1) + 1))
eaters = {s["id"]: s for s in species if s["diet"] in ("Herbivore", "Omnivore")}
listed = {e["id"]: e["kinds"] for e in food["eats"]}
for i in sorted(set(eaters) - set(listed)): errs.append(f"{i}: a plant eater with no kinds")
for i, ks in listed.items():
    if i not in eaters: errs.append(f"{i}: not a herbivore or omnivore"); continue
    if not 1 <= len(ks) <= 5: errs.append(f"{i}: {len(ks)} kinds")
    for k in ks:
        if k not in set(kind_of.values()): errs.append(f"{i}: unknown kind {k}")
    s = eaters[i]
    if not any(kind_of.get(p["group"]) in ks and span(s["firstAge"], s["lastAge"]) & span(p["firstAge"], p["lastAge"]) for p in plants):
        errs.append(f"{i}: none of its plants grow in its periods")
print("\n".join(errs) if errs else f"OK: {len(kind_of)} plant groups in {len(food['kinds'])} kinds, {len(listed)} plant eaters")
sys.exit(1 if errs else 0)
