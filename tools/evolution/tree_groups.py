"""
Check Assets/Resources/Data/tree_groups.json, the Evolution Tree's All species tiles. Each tile
is every species of a group of taxonomy.json, less any `exclude` groups (Protozoa: Eukaryota
less Metazoa), and may cover another (Synapsida covers Mammalia). The check: every tile's taxon
is a group of taxonomy.json, each face is in its group, no two tiles start at the same species,
and each first species can be brought back (playable, with a model: EvolutionData makes them key
species); species on no tile are counted.
Prints each tile's whole and own size, the tile covering it, its face and its first species,
as Evolution/TreeGroups.cs picks it over the whole
group: of the species with no ancestor in the group whose branch in it is at least half the
largest such branch, the earliest; the larger branch on a tie.

Usage:
  python3 tools/evolution/tree_groups.py [taxon]   # with a tile's taxon, also lists all its species
"""

import collections
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "Assets", "Resources", "Data")
AGES = ["Ediacaran", "Cambrian", "Ordovician", "Silurian", "Devonian", "Carboniferous", "Permian",
        "Triassic", "Jurassic", "Cretaceous", "Paleogene", "Neogene", "Quaternary"]


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def main():
    taxonomy = load("taxonomy.json")
    taxa = {t["name"]: t for t in taxonomy["taxa"]}
    deepest = {s["id"]: s["taxon"] for s in taxonomy["species"]}
    species = {s["id"]: s for s in load("species.json")["species"]}
    links = load("evolution.json")["links"]
    groups = load("tree_groups.json")["groups"]
    tiles = [g["taxon"] for g in groups]
    excluded = {g["taxon"]: g.get("exclude", []) for g in groups}

    def lineage(sid):  # root first
        name, path = deepest.get(sid), []
        while name and name in taxa and name not in path:
            path.append(name)
            name = taxa[name].get("parent")
        return path[::-1]

    def age(sid):
        a = species[sid].get("firstAge", "")
        return AGES.index(a) if a in AGES else 0

    problems = 0
    for t in tiles:
        if t not in taxa:
            print(f"!! {t} is not a group of taxonomy.json")
            problems += 1

    whole, own, over, loose = collections.defaultdict(set), collections.Counter(), {}, collections.Counter()
    for sid in species:
        path = lineage(sid)
        on = [t for t in path if t in tiles and not any(x in path for x in excluded[t])]  # outermost first
        for t in on:
            whole[t].add(sid)
        if on:
            own[on[-1]] += 1
        else:
            ranked = [t for t in path if taxa[t].get("rank") in ("phylum", "class")]
            loose[ranked[-1] if ranked else path[-1] if path else "-"] += 1

    parents, children = collections.defaultdict(list), collections.defaultdict(list)
    for l in links:
        parents[l["to"]].append(l["from"])
        children[l["from"]].append(l["to"])

    for t in tiles:  # the tile covering each: the smallest holding all its species
        holders = [u for u in tiles if u != t and len(whole[u]) > len(whole[t]) and whole[t] <= whole[u]]
        if holders:
            over[t] = min(holders, key=lambda u: len(whole[u]))

    starts = {}
    for t in tiles:
        members = whole[t]

        def branch(root):
            seen, todo = set(), [root]
            while todo:
                s = todo.pop()
                if s in seen or s not in members:
                    continue
                seen.add(s)
                todo += children[s]
            return len(seen)

        roots = [s for s in members if not any(p in members for p in parents[s])]
        biggest = max((branch(r) for r in roots), default=0)
        big = [r for r in roots if branch(r) * 2 >= biggest]  # not a lone early dead end
        start = min(big, key=lambda r: (age(r), -branch(r), r)) if big else None
        face = next(g.get("face") for g in groups if g["taxon"] == t)
        if face not in members:
            print(f"!! {t}: face {face} is not in the group")
            problems += 1
        if start in starts:
            print(f"!! {t} starts at {start}, as {starts[start]} does: each tile's tree should start apart")
            problems += 1
        starts[start] = t
        if start and not (species[start].get("playable") and species[start].get("model")):
            print(f"!! {t} starts at {start}, which can't be brought back (not playable or no model)")
            problems += 1
        print(f"{len(members):5} {own[t]:4} own  {t:16} in {over.get(t, '-'):16} face {face:24} "
              f"starts at {start} ({AGES[age(start)] if start else '-'})")
    counts = [own[t] for t in tiles]
    on_tile = sum(1 for s in species if any(s in whole[t] for t in tiles))
    print(f"{len(species)} species, {on_tile} on a tile; {len(tiles)} tiles, "
          f"{min(counts)} to {max(counts)} own species each")
    if loose:
        print("on no tile (still in the tree), by class or phylum:", dict(loose.most_common()))
    if len(sys.argv) > 1:
        for s in sorted(whole[sys.argv[1]], key=age):
            print(f"   {s:36} {species[s]['commonName']:36} {species[s].get('firstAge')}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
