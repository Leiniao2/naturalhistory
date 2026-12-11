#!/usr/bin/env python3
"""Export the game's data for the offline balance simulator (tools/balance-sim/index.html).

Reads Assets/Resources/Data (species, abilities, evolution, trait_rules) and the Chinese
localization, and writes data.js (a plain <script>, so the page also works from file://).
Run it again whenever species.json, abilities.json or evolution.json change:

    python3 tools/balance-sim/export_data.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "Assets", "Resources", "Data")
LOC = os.path.join(ROOT, "Assets", "Resources", "Localization", "zh.json")

AGES = ["Ediacaran", "Cambrian", "Ordovician", "Silurian", "Devonian", "Carboniferous", "Permian",
        "Triassic", "Jurassic", "Cretaceous", "Paleogene", "Neogene", "Quaternary"]

# Terrain kinds (TerrainType.cs) with their asset colours (Resources/Terrains/*.asset)
TERRAINS = [
    ("SaltWater", True, (0.10, 0.28, 0.65), "Ocean"),
    ("FreshWater", True, (0.20, 0.50, 0.80), "Shallow water"),
    ("Plain", False, (0.35, 0.62, 0.22), "Plain"),
    ("Hill", False, (0.52, 0.52, 0.20), "Hill"),
    ("Mountain", False, (0.48, 0.46, 0.44), "Mountain"),
    ("Desert", False, (0.82, 0.72, 0.35), "Desert"),
    ("Wetland", False, (0.18, 0.48, 0.38), "Wetland"),
    ("Tundra", False, (0.68, 0.78, 0.76), "Tundra"),
    ("IceSheet", False, (0.88, 0.93, 0.98), "Ice sheet"),
    ("Savanna", False, (0.78, 0.68, 0.30), "Savanna"),
    ("Rainforest", False, (0.12, 0.40, 0.16), "Rainforest"),
    ("Steppe", False, (0.62, 0.64, 0.40), "Steppe"),
    ("Barren", False, (0.58, 0.50, 0.44), "Barren"),
    ("MicrobialMat", False, (0.50, 0.44, 0.36), "Microbial mat"),
    ("Mossland", False, (0.36, 0.52, 0.24), "Mossland"),
    ("FernPrairie", False, (0.20, 0.50, 0.30), "Fern prairie"),
    ("CoalSwamp", False, (0.16, 0.26, 0.16), "Coal swamp"),
]


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def main():
    zh = {e["k"]: e["v"] for e in json.load(open(LOC, encoding="utf-8"))["entries"]}
    t = lambda s: zh.get(s, s) if s else s

    species = load("species.json")["species"]
    abilities = load("abilities.json")["abilities"]
    links = load("evolution.json")["links"]
    group_tags = {g["group"]: g["tags"] for g in load("trait_rules.json")["groups"]}

    out_species = []
    missing = 0
    for s in species:
        if s["commonName"] not in zh:
            missing += 1
        tags = group_tags.get(s.get("group"), ["Animal"])
        d = {
            "id": s["id"],
            "en": s["commonName"],
            "zh": t(s["commonName"]),
            "sci": s.get("scientificName", ""),
            "kingdom": s.get("kingdom", "Animalia"),
            "group": s.get("group", ""),
            "groupZh": t(s.get("group", "")),
            "age": AGES.index(s["firstAge"]) if s.get("firstAge") in AGES else 0,
            "lastAge": AGES.index(s["lastAge"]) if s.get("lastAge") in AGES else 12,
            "habitats": s.get("habitats", []),
            "diet": s.get("diet", ""),
            "mainDiet": s.get("mainDiet", ""),
            "sizeCm": s.get("sizeCm", 1),
            "preyReach": s.get("preyReach", 0),
            "style": s.get("mapStyle") or "",
            "genes": {g["gene"]: g["expression"] for g in s.get("genes", [])},
            "tags": s.get("tags", []),
            "tetrapod": "Tetrapod" in tags,
            "clades": [x.lower() for x in tags],
            "prey": s.get("prey", []),
            "hosts": s.get("hosts", []),
            "playable": s.get("playable", True),
            "desc": t(s.get("description", "")),
        }
        for k in ("attack", "defense", "hp", "moves"):
            if s.get(k):
                d[k] = s[k]
        out_species.append(d)

    out_abilities = []
    for a in abilities:
        out_abilities.append({
            "id": a["id"],
            "name": t(a["name"]),
            "desc": t(a["description"]),
            "groups": a.get("groups", []),
            "species": a.get("species", []),
            "tags": a.get("tags", []),
            "gene": a.get("gene") or "",
            "minGene": a.get("minGene", 0),
            "unlock": bool(a.get("unlockFunctions") or a.get("unlockBehaviors")),
        })

    terrains = [{"kind": k, "water": w, "color": "#%02x%02x%02x" % tuple(round(c * 255) for c in rgb), "zh": t(name)}
                for k, w, rgb, name in TERRAINS]

    words = ["Carnivore", "Herbivore", "Omnivore", "Scavenger", "Parasite", "Filter feeder", "Detritivore",
             "Photosynthetic"] + AGES
    words += sorted({p for s in species for p in s.get("prey", [])})  # prey tokens (species groups, clade tags)
    glossary = {w: t(w) for w in words}

    payload = {
        "ages": AGES,
        "species": out_species,
        "abilities": out_abilities,
        "links": [[l["from"], l["to"]] for l in links],
        "terrains": terrains,
        "zh": glossary,
    }
    path = os.path.join(HERE, "data.js")
    with open(path, "w", encoding="utf-8") as f:
        f.write("// Generated by export_data.py from Assets/Resources/Data — do not edit by hand.\n")
        f.write("window.NH_DATA = ")
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print(f"wrote {path}: {len(out_species)} species ({missing} without a Chinese name), "
          f"{len(out_abilities)} abilities, {len(links)} evolution links")


if __name__ == "__main__":
    main()
