"""
Prompts for the plants' paintings (the Plants tab of the Encyclopedia), in the same style as the
species portraits (make_prompts.py STYLE) but with a plant as the hero subject.
Writes plant_prompts.json: {"style", "prompts": [{"id", "name", "prompt"}]} in plants.json order.
Usage: python3 tools/portraits/make_plant_prompts.py
Then `python3 tools/portraits/batch.py next 8 plants` etc. (raw files go to raw_plants/).
"""

import json
import os

from make_prompts import AGE, STYLE as ANIMAL_STYLE, short

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
PLANTS = os.path.join(ROOT, "Assets", "Resources", "Data", "plants.json")
OUT = os.path.join(os.path.dirname(__file__), "plant_prompts.json")

STYLE = (
    ANIMAL_STYLE
    .replace("The animal (or organism) is the clear hero subject", "The plant (or fungus, alga, lichen or microbial mat) is the clear hero subject")
    .replace("whole body, filling most of the frame, slightly low camera angle, in a proud characteristic pose",
             "the whole organism, filling most of the frame, slightly low camera angle, in its characteristic growth habit")
    .replace("Anatomy scientifically accurate", "Botanically accurate")
    + " No animals, no people."
)

TERRAIN = {
    "Wetland": "a lush green swamp with clear shallow water",
    "Hill": "green rolling hills under a blue sky",
    "FernPrairie": "an open prairie carpeted with ferns under a blue sky",
    "Seabed": "a bright shallow sea floor with vivid turquoise and cobalt blue water",
    "DeepSeabed": "a deeper blue sea floor with soft shafts of light",
    "Plain": "open green plains under a crisp blue sky",
    "Rainforest": "a lush emerald-green rainforest",
    "Mossland": "a damp mossy ground",
    "Rock": "bare rock under a blue sky",
    "Steppe": "a wide grassy steppe under a blue sky",
    "Desert": "a bright desert with blue sky",
    "Lakebed": "a clear freshwater lake bottom with teal water",
    "Tundra": "a bright tundra under a blue sky",
    "CoalSwamp": "a Carboniferous coal-forest swamp with dark clear water",
    "Savanna": "a sunny savanna under a blue sky",
    "Cave": "a cave mouth with soft light",
    "Barren": "bare barren ground under a blue sky",
    "Mountain": "rocky mountains under a crisp blue sky",
}
WATER = {"Seabed", "DeepSeabed", "Lakebed"}
OLD_LAND = {"Ordovician", "Silurian", "Devonian", "Carboniferous", "Permian", "Triassic", "Jurassic"}
LAYER = {
    "canopy": "a tree",
    "ground": "a low plant of open ground",
    "climber": "a climbing liana",
    "under": "",
}


def backdrop(p):
    terrains = p.get("terrains") or []
    t = terrains[0] if terrains else "Hill"
    age = p["firstAge"]
    text = TERRAIN.get(t, "its natural habitat")
    if t in WATER and age in ("Ediacaran", "Cambrian", "Ordovician"):
        text += " (microbial mats and algae only, no fish or land plants)"
    elif t not in WATER and age in OLD_LAND:
        text += " (only ferns, horsetails, clubmosses, cycads and conifers; no grass or flowers)"
    return f"{text}, {AGE.get(age, age)}"


def prompt(p):
    name = p["commonName"]
    sci = p.get("scientificName") or ""
    who = f"{name} ({sci})" if sci and sci.lower() != name.lower() else name
    group = p.get("group", "plant").lower()
    terrains = p.get("terrains") or []
    layer = "" if not terrains or terrains[0] in WATER or p.get("group") in ("Fungus", "Lichen") else LAYER.get(p.get("layer"), "")
    head = f"{who}, {'an' if group[0] in 'aeiou' else 'a'} {group}" + (f", {layer}" if layer else "")
    return f"{head}, set in {backdrop(p)}. Painted as the living organism, not a fossil. Appearance: {short(p.get('description') or '')}"


def main():
    plants = json.load(open(PLANTS, encoding="utf-8"))["plants"]
    out = [{"id": p["id"], "name": p["commonName"], "prompt": prompt(p)} for p in plants]
    json.dump({"style": STYLE, "prompts": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "prompts ->", OUT)


if __name__ == "__main__":
    main()
