"""
Fills tools/blender/quality.json with per-model settings for nh_quality.py, from species.json:
every animal longer than MIN_CM gets LODs and a baked detail normal map, in a style picked from
its group; animals of HERO_CM and more also get a 1024 px map and a close-up (_Hero) model.

Entries already in quality.json are kept (hand-tuned ones win); re-run after adding species.
Also writes tools/blender/quality_targets.json: [{id, model, script}] for batch_quality.py.

Usage: python3 tools/blender/assign_quality.py
"""

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MIN_CM = 10
HERO_CM = 300

# Same exclusions as World/SpeciesDetail.Eligible: their meshes are rebuilt or swapped at runtime
CEPHALOPODS = ("cephalopod", "Ammonite", "ammonite", "Belemnite", "Bactritid", "Vampyropod",
               "Squid", "Octopus", "Cuttlefish", "Nautil")

SHELL = r"trilobite|eurypterid|arthropod|horseshoe|king crab|lobster|prawn|scorpion|myriapod|" \
        r"sea spider|phyllocarid|radiodont|griffinfly|lacewing|mayfly|megasecopteran|" \
        r"palaeodictyopteran|insect|abalone|bivalve|clam|scallop|rudist|snail|brachiopod|coral|" \
        r"crinoid|cystoid|echinoderm|brittle star|sea star|placoderm|jawless|glyptodont|" \
        r"armadillo|pangolin|mollusc|bryozoan|sponge|anthozoan"
SCALES = r"dinosaur|reptile|crocodil|crocodyl|snake|boa|viper|squamate|lizard|chameleon|" \
         r"mosasaur|aetosaur|archosaur|phytosaur|rauisuchian|thalattosuchian|choristodere|" \
         r"rhynchosaur|rhynchocephalian|pareiasaur|procolophonid|placodont|nothosaur|" \
         r"sauropterygian|thalattosaur|mesosaur|drepanosaur|lagerpetid|shuvosaurid|ankylosaur|" \
         r"stegosaur|ceratopsian|pachycephalosaur|ornithopod|sauropod|thyreophoran|theropod|" \
         r"ornithischian|turtle|tortoise|bony fish|gar$|coelacanth|lobe-finned|lungfish|" \
         r"teleost|reef fish|flying fish|knifefish|pachycormid|acanthodian"


def style(group):
    g = (group or "").lower()
    if re.search(SHELL, g):
        return "shell"
    if re.search(SCALES, g):
        return "scales"
    return "skin"  # mammals, birds, amphibians, sharks, whales, synapsids, soft-bodied animals


def script_for(species_id, model, scripts):
    if (HERE / f"{species_id}.py").exists():
        return f"{species_id}.py"
    pattern = re.compile(r'["\']' + re.escape(model) + r'["\']')
    for path, text in scripts.items():
        if pattern.search(text):
            return path
    return None


def main():
    data = json.loads((REPO / "Assets/Resources/Data/species.json").read_text(encoding="utf-8"))
    species = data if isinstance(data, list) else data["species"]
    conf_path = HERE / "quality.json"
    conf = json.loads(conf_path.read_text(encoding="utf-8"))
    models = conf.setdefault("models", {})
    scripts = {p.name: p.read_text(encoding="utf-8") for p in HERE.glob("*.py")}

    targets, added, missing = [], 0, []
    for s in species:
        size = s.get("sizeCm") or 0
        if size <= MIN_CM or not s.get("model") or s.get("kingdom") == "Protista":
            continue
        if any(c in (s.get("group") or "") for c in CEPHALOPODS) or s.get("flightModel"):
            continue
        model = s["model"].split("/")[-1]
        if model not in models:
            entry = {"detail": style(s.get("group"))}
            if size >= HERO_CM:
                entry.update(mapSize=1024, hero=True)
            models[model] = entry
            added += 1
        script = script_for(s["id"], model, scripts)
        if script is None:
            missing.append(s["id"])
            continue
        targets.append({"id": s["id"], "model": model, "script": script, "sizeCm": size})

    conf["models"] = dict(sorted(models.items()))
    conf_path.write_text(json.dumps(conf, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (HERE / "quality_targets.json").write_text(json.dumps(targets, indent=1) + "\n", encoding="utf-8")
    styles = {}
    for t in targets:
        st = models[t["model"]]["detail"]
        styles[st] = styles.get(st, 0) + 1
    print(f"{len(targets)} targets ({added} new settings), styles {styles}, "
          f"heroes {sum(1 for t in targets if models[t['model']].get('hero'))}")
    if missing:
        print("no script found for:", ", ".join(missing))


if __name__ == "__main__":
    main()
