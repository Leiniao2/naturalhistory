#!/usr/bin/env python3
"""pick.py <keyspecies.tsv> <out.tsv> [per_period=8]

The main species of each period: the tree's key species that first appear in it (from the
editor's Temp/nh_keyspecies.tsv), topped up to `per_period` with the period's biggest newcomers,
one per group (so a sheet isn't eight dinosaurs of one family). Writes rows:
period, id, model, name, scientificName, why (the key species' clade, "landmark", or "largest"),
Chinese name.
"""
import json
import sys
from pathlib import Path

AGES = ["Ediacaran", "Cambrian", "Ordovician", "Silurian", "Devonian", "Carboniferous", "Permian",
        "Triassic", "Jurassic", "Cretaceous", "Paleogene", "Neogene", "Quaternary"]
ROOT = Path(__file__).resolve().parents[3]

keys_tsv, out = sys.argv[1], sys.argv[2]
per = int(sys.argv[3]) if len(sys.argv) > 3 else 8
data = json.loads((ROOT / "Assets/Resources/Data/species.json").read_text())
species = data if isinstance(data, list) else next(v for v in data.values() if isinstance(v, list))
by_id = {s["id"]: s for s in species}
zh = {e["k"]: e["v"] for e in json.loads((ROOT / "Assets/Resources/Localization/zh.json").read_text())["entries"]}

keys = {}
for line in Path(keys_tsv).read_text().splitlines():
    f = line.split("\t")
    if len(f) >= 6 and f[0] in by_id:
        keys[f[0]] = f[5]

rows = []
for age in AGES:
    picked = [(s, keys[s["id"]]) for s in species if s["id"] in keys and s.get("firstAge") == age and s.get("model")]
    groups = {s.get("group") for s, _ in picked}
    for s in sorted((s for s in species if s.get("firstAge") == age and s.get("model") and s["id"] not in keys),
                    key=lambda s: -(s.get("sizeCm") or 0)):
        if len(picked) >= per:
            break
        if s.get("group") in groups:
            continue
        groups.add(s.get("group"))
        picked.append((s, "largest"))
    for s, why in picked[:max(per, len([1 for _, w in picked if w != "largest"]))]:
        name = s.get("commonName") or s.get("scientificName") or s["id"]
        rows.append("\t".join([age, s["id"], s["model"], name, s.get("scientificName") or "-", why, zh.get(name, "-")]))
Path(out).write_text("\n".join(rows) + "\n")
print(f"{len(rows)} species over {len(AGES)} periods -> {out}")
