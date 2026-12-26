#!/usr/bin/env python3
"""Theoretical play of the Functions (F:) and Behaviors (B:) trees: for every item and every
playable species that can ever acquire it (from tree_theory.json, which TreeTheoryExport.cs writes
with the game's own rules: who can have it, and the task each species really has after the
fallbacks), estimate how many turns of play the task takes, items before it included, and compare
that with how long the species lives in the game. No game is played and nothing is drawn.

    python3 -I theory.py tree_theory.json OUT.md [--json OUT.json]

The estimate: turns = need / (rate of the moment for this kind of animal x share of its life spent
where the task asks), or the slowest blocking item before it if that is later: a species counts
each moment once for all its items, so every task fills up at the same time. RATE and the shares below are
assumptions about a typical game (a player with two or three groups of the species), not measured:
tune them when real play says otherwise, and judge items by their ranking more than the numbers.

Hard: for most of the species that can have it (median), it takes longer than HARD_TURNS or than
the species' own span in the game. The report says why for each: the moment is rare for these
animals, the place is rare for them, the count is high, or an item before it is slow.
"""
import json, statistics, sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "Assets" / "Resources" / "Data"
HARD_TURNS = 25
UNEVEN = 3  # an item is uneven when its slowest fifth of species take this many times its quickest fifth (and over HARD_TURNS)

AGES = [a["id"] for a in json.load(open(DATA / "ages.json", encoding="utf-8"))["ages"]]
AGE_TURNS = {a["id"]: a["turns"] for a in json.load(open(DATA / "ages.json", encoding="utf-8"))["ages"]}

# moments a turn, for a species a player has two or three groups of
RATE = {
    "attack": 0.35, "kill": 0.06, "eat": 0.6, "subdue": 0.12, "defend": 0.45, "escape": 0.2, "rival": 0.2,
    "close_call": 0.06, "cure": 0.05, "famine": 0.1, "heal": 0.15, "reproduce": 0.7, "build": 0.25,
    "found": 0.12, "action": 0.4, "use": 0.3, "cross": 0.35, "climb": 0.25, "range": 0.15,
}
HUNTER = {"attack": 0.9, "kill": 0.25}          # carnivores and omnivores attack and kill more
FIXED = {"attack": 0.1, "kill": 0.02, "defend": 0.5}  # animals fixed in place
ONCE_TURNS = {"burrow": 2, "kin": 2, "behavior": 3, "light": 6}   # had as soon as it is so (light: dim and bright, a few moves apart)
GROUP_TURNS = 1.5                                      # turns per group for "have n groups at once"
WATER = {"SaltWater", "FreshWater"}


def share(at, sp, what, alive_plants, sizes):
    h = sp["habitats"] or ["SaltWater"]
    frac = lambda s: sum(x in s for x in h) / len(h)
    moves = sp["style"] != "Fixed"
    water = frac(WATER)
    return {
        None: 1.0,
        "water": water,
        "fresh": frac({"FreshWater", "Wetland"}) + (0.1 if water < 1 else 0),
        "land": 1 - water,
        "cold": 0.25 * water + frac({"Tundra", "IceSheet", "Mountain"}),
        "dry": frac({"Desert", "Barren", "Steppe"}),
        "plains": frac({"Plain", "Steppe", "Savanna", "FernPrairie"}),
        "forest": 0.4 * frac({"Plain", "Hill"}) + frac({"Rainforest", "CoalSwamp", "Wetland"}),
        "rough": frac({"Hill", "Mountain"}),
        "home": 0.6, "away": 0.35 if moves else 0.0, "crowd": 0.5, "hungry": 0.12, "wounded": 0.25,
        "bigger": max(0.05, 0.8 * sizes(sp)),
        "plants": 0.35 if alive_plants(sp, what) else 0.0,
        "place": place_share(sp, what),
    }.get(at, 0.3)


WATER_PLACES = {"Reef", "Seabed", "DeepSeabed", "Vents", "Lakebed", "SaltWater", "FreshWater"}
FEATURES = {"Coast": 0.3, "River": 0.3}  # beside many tiles of either kind


def place_share(sp, what):
    """How often the species is on or next to one of the places: the best of them."""
    h = set(sp["habitats"] or [])
    best = 0.0
    for w in what or []:
        if w in h:
            s = 0.5
        elif w in WATER_PLACES:
            s = 0.2 if h & WATER else 0.0
        elif w in FEATURES:
            s = FEATURES[w]
        else:
            s = 0.12 if h - WATER else 0.0
        best = max(best, s)
    return best


# TreeTasks.PlantKinds: a task naming two or more groups of a broad kind counts the whole kind
PLANT_KINDS = [
    ["Green alga", "Red alga", "Brown alga", "Alga", "Charophyte", "Calcimicrobe", "Cyanobacteria", "Cyanobacterium",
     "Calcareous alga", "Dasyclad", "Haptophyte alga", "Prasinophyte", "Sulphur bacteria", "Receptaculitid",
     "Conjugating green alga", "Microbial mat", "Microbialite", "Problematicum"],
    ["Early land plant", "Early vascular plant", "Rhyniophyte", "Rhyniophytoid", "Zosterophyll", "Moss", "Liverwort", "Hornwort",
     "Trimerophyte", "Gametophyte", "Horneophyte", "Polysporangiophyte", "Barinophyte", "Euphyllophyte", "Soil crust"],
    ["Lycopsid", "Horsetail", "Fern", "Tree fern", "Fern-like plant", "Cladoxylopsid", "Iridopteridale", "Noeggerathiale", "Progymnosperm"],
    ["Seed fern", "Cordaitale", "Gigantopterid", "Seed-plant precursor", "Seed plant", "Pentoxylale"],
    ["Conifer", "Cycad", "Bennettitale", "Ginkgophyte", "Gnetophyte", "Gymnosperm", "Czekanowskiale", "Cycadophyte"],
]


def widen(what):
    w = list(what or [])
    for groups in PLANT_KINDS:
        if sum(g in (what or []) for g in groups) >= 2:
            w += [g for g in groups if g not in w]
    return w


def span(sp, item_age):
    a = AGES.index(sp["first"]) if sp["first"] in AGES else 0
    b = AGES.index(sp["last"]) if sp.get("last") in AGES else len(AGES) - 1
    a = max(a, AGES.index(item_age) if item_age in AGES else 0)
    return sum(AGE_TURNS[AGES[i]] for i in range(a, b + 1)) if a <= b else 0


def main(src, out, json_out=None):
    th = json.load(open(src, encoding="utf-8"))
    nodes = {}
    for tag, f in (("F", "morphology.json"), ("B", "ethology.json")):
        for n in json.load(open(DATA / f, encoding="utf-8"))["nodes"]:
            nodes[f"{tag}:{n['id']}"] = n
    plants = json.load(open(DATA / "plants.json", encoding="utf-8"))["plants"]

    def alive_plants(sp, what):
        what = widen(what)
        a = AGES.index(sp["first"]) if sp["first"] in AGES else 0
        b = AGES.index(sp["last"]) if sp.get("last") in AGES else len(AGES) - 1
        for p in plants:
            if p.get("group") in (what or []):
                pa = AGES.index(p["firstAge"]) if p.get("firstAge") in AGES else 0
                pb = AGES.index(p["lastAge"]) if p.get("lastAge") in AGES else len(AGES) - 1
                if pa <= b and pb >= a:
                    return True
        return False

    species = th["species"]

    def sizes(sp):
        a = AGES.index(sp["first"]) if sp["first"] in AGES else 0
        b = AGES.index(sp["last"]) if sp.get("last") in AGES else len(AGES) - 1
        peers = [o for o in species if (AGES.index(o["first"]) if o["first"] in AGES else 0) <= b
                 and (AGES.index(o["last"]) if o.get("last") in AGES else len(AGES) - 1) >= a]
        return sum(o["size"] > 1.25 * sp["size"] for o in peers) / max(1, len(peers))

    size_cache = {}
    rows = {}  # item -> [(species, turns, own, why, window)]
    for sp in species:
        memo = {}

        def own(key, depth=0):
            t = sp["items"][key]
            k, at, need = t["k"], t["at"], t["n"]
            node = nodes.get(key, {})
            what = (node.get("task") or {}).get("what")
            if k in ONCE_TURNS:
                return ONCE_TURNS[k], "once"
            if k == "groups":
                return need * GROUP_TURNS, "groups"
            if k == "item":
                got = [total("F:" + w, depth + 1) if "F:" + w in sp["items"] else total("B:" + w, depth + 1) if "B:" + w in sp["items"] else None
                       for w in what or []]
                got = [g for g in got if g is not None]
                return (min(got), "via item") if got else (999, "item it can't get")
            rate = RATE.get(k, 0.1)
            if sp["diet"] in ("Carnivore", "Omnivore"):
                rate = HUNTER.get(k, rate)
            if sp["style"] == "Fixed":
                rate = FIXED.get(k, rate)
            if sp["id"] not in size_cache:
                size_cache[sp["id"]] = sizes(sp)
            s = share(at, sp, what, alive_plants, lambda _: size_cache[sp["id"]])
            if s <= 0 or rate <= 0:
                return 999, f"never: {k}@{at}"
            why = f"place rare ({at} {s:.0%})" if s < 0.25 else f"count {need}" if need / rate > 12 else f"moment rare ({k})" if rate < 0.15 else ""
            return need / (rate * s), why

        def total(key, depth=0):
            if key in memo:
                return memo[key]
            if depth > 30 or key not in sp["items"]:
                return 0
            memo[key] = 999  # cycles
            t, _ = own(key, depth)
            pre = [total(p, depth + 1) for p in sp["items"][key]["pre"]]
            memo[key] = min(999, max([t] + pre))  # counts run for every item at once: the slowest of its own and those before it
            return memo[key]

        for key in sp["items"]:
            t_own, why = own(key)
            t_all = total(key)
            if t_all > t_own + 1 and t_all > HARD_TURNS:
                why = "items before it slow"
            rows.setdefault(key, []).append((sp["id"], sp["first"], t_all, t_own, why, span(sp, nodes.get(key, {}).get("age"))))

    report = []
    for key, rs in rows.items():
        live = [r for r in rs if r[5] > 0] or rs
        med = statistics.median(r[2] for r in live)
        late = sum(r[2] > min(HARD_TURNS, r[5]) for r in live) / len(live)
        report.append((key, med, late, len(live), live))
    hard = sorted([r for r in report if r[1] > HARD_TURNS or r[2] > 0.5], key=lambda r: -r[1])

    # Uneven: the item's own task is quick for some of its species and slow for others (a context
    # half of them seldom meet, a moment only hunters live through): judged on the task itself,
    # not the items before it. Fast = the quickest fifth, slow = the slowest fifth.
    def q(xs, f):
        xs = sorted(xs)
        return xs[min(len(xs) - 1, int(f * len(xs)))]
    uneven = []
    for key, med, late, n, live in report:
        if n < 4:
            continue
        own_t = [min(r[3], 999) for r in live]
        lo, hi = q(own_t, 0.2), q(own_t, 0.8)
        if hi > HARD_TURNS and hi >= UNEVEN * max(lo, 1):
            uneven.append((key, lo, hi, live))
    uneven.sort(key=lambda u: -u[2] / max(u[1], 1))
    unreachable = sorted(k for k, n in nodes.items() if n.get("task") and k not in rows)

    def task_text(t):
        s = f"{t.get('kind')}×{t.get('count', 1)}" + (f" @{t['at']}" if t.get("at") else "")
        if t.get("what"):
            s += " [" + ", ".join(t["what"][:3]) + (" …" if len(t["what"]) > 3 else "") + "]"
        return s

    L = ["# Tree items: theoretical play\n",
         f"{len(species)} playable species; an item is hard when, for most species that can have it, its task "
         f"(items before it included) takes over {HARD_TURNS} turns or longer than the species lives in the game.\n",
         f"\n## Hard ({len(hard)})\n",
         "| item | name | period | task | species | median turns | too slow for | why (worst species: turns, own task) |",
         "|---|---|---|---|---|---|---|---|"]
    for key, med, late, n, live in hard:
        node = nodes[key]
        worst = sorted(live, key=lambda r: -r[2])[:3]
        whys = "; ".join(f"{s} ({a}): {t:.0f}t, own {o:.0f}t {w}" for s, a, t, o, w, _ in worst)
        L.append(f"| {key} | {node['displayName']} | {node.get('age')} | {task_text(node.get('task') or {})} | {n} | {min(med, 999):.0f} | {late:.0%} | {whys} |")
    L += [f"\n## Uneven ({len(uneven)}): quick for some species, slow for others\n",
          "| item | name | task | quickest fifth | slowest fifth | slow species (period: own turns, why) | quick species |",
          "|---|---|---|---|---|---|---|"]
    for key, lo, hi, live in uneven:
        node = nodes[key]
        by = sorted(live, key=lambda r: r[3])
        slow = "; ".join(f"{s} ({a}): {min(o, 999):.0f}t {w}" for s, a, _, o, w, _ in by[::-1][:3])
        quick = ", ".join(f"{s} {o:.0f}t" for s, _, _, o, _, _ in by[:3])
        L.append(f"| {key} | {node['displayName']} | {task_text(node.get('task') or {})} | {lo:.0f} | {min(hi, 999):.0f} | {slow} | {quick} |")
    L += [f"\n## No playable species can have it ({len(unreachable)})\n"]
    L += [f"- {k} {nodes[k]['displayName']} ({nodes[k].get('age')}): {task_text(nodes[k]['task'])}" for k in unreachable]
    L += ["\n## All items (median turns)\n", "| item | species | median | too slow for |", "|---|---|---|---|"]
    L += [f"| {k} | {n} | {min(m, 999):.0f} | {l:.0%} |" for k, m, l, n, _ in sorted(report, key=lambda r: -r[1])]
    Path(out).write_text("\n".join(L) + "\n", encoding="utf-8")
    if json_out:
        Path(json_out).write_text(json.dumps({k: {"median": m, "late": l, "species": n, "uneven": k in {u[0] for u in uneven}} for k, m, l, n, _ in report}, indent=1), encoding="utf-8")
    print(f"{len(hard)} hard, {len(uneven)} uneven, {len(unreachable)} no species, {len(report)} items -> {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    j = a[a.index("--json") + 1] if "--json" in a else None
    main(a[0], a[1], j)
