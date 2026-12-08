#!/usr/bin/env python3
"""Broadens the hunters' prey lists and the parasites' host lists in species.json (FoodWeb.IsPrey,
FoodWeb.IsHost), which were mostly single groups (a land leech feeding only on deer, pigs and
primates; a lion on three hoofed families).

Prey: every group or species on a list also brings in the nearest clade tag of that prey (RANK,
the most specific first): a hunter of deer and bovids takes any ungulate, one of frogs any
amphibian, one of crabs any crustacean. Never a tag in prey_tool.BROAD, and never Mammal,
Reptile or Fish (too broad for a predator; size limits still apply in the game). "Small animals"
tokens, which match nothing, are replaced by what they stand for in the rest of the list.
Hosts: each parasite gets the host classes it really can live on (HOSTS), written by hand.

python3 tools/foodweb/broaden.py [--dry]
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prey_tool as pt  # noqa: E402

RANK = ["Bird", "Cetacean", "Rodent", "Primate", "Proboscidean", "Ungulate", "Carnivoran", "Xenarthran", "Marsupial",
        "Monotreme", "Bat", "Sauropod", "Ornithischian", "Theropod", "Pterosaur", "Marine reptile", "Squamate",
        "Turtle", "Crocodilian", "Cynodont", "Amphibian", "Bony fish", "Cartilaginous", "Social insect",
        "Insect", "Myriapod", "Chelicerate", "Crustacean", "Marine arthropod", "Cephalopod", "Gastropod",
        "Bivalve", "Echinoderm", "Cnidarian", "Brachiopod", "Bryozoan", "Sponge", "Worm"]

# Parasites: what they live on, by host class (the game's clade tags and groups)
HOSTS = {
    "selenidium_pendula": ["Worm", "Mollusc", "Early bilaterian", "Tubular animal"],
    "entamoeba_histolytica": ["Mammal"],
    "trypanosoma_brucei": ["Mammal"],
    "giardia_duodenalis": ["Mammal", "Bird"],
    "trichomonas_gallinae": ["Bird"],
    "plasmodium_falciparum": ["Primate"],
    "mosquito": ["Mammal", "Bird", "Reptile", "Amphibian"],
    "desmodus_rotundus": ["Mammal", "Bird"],
    "hirudo_nipponia": ["Mammal", "Bird", "Amphibian", "Reptile", "Fish"],
    "ozobranchus_margoi": ["Turtle"],
    "haemadipsa_japonica": ["Mammal", "Bird"],
    "ixodes_scapularis": ["Mammal", "Bird", "Reptile"],
    "amblyomma_americanum": ["Mammal", "Bird", "Reptile"],
    "haemaphysalis_longicornis": ["Mammal", "Bird"],
    "demodex_folliculorum": ["Mammal"],
    "otodectes_cynotis": ["Mammal"],
    "ornithonyssus_bacoti": ["Mammal", "Bird"],
    "leptotrombidium_deliense": ["Mammal", "Bird", "Reptile"],
    "taenia_solium": ["Mammal"],
    "taenia_saginata": ["Mammal"],
    "echinococcus_granulosus": ["Mammal"],
    "spirometra_mansoni": ["Mammal", "Amphibian", "Reptile", "Bird"],
    "xenopsylla_cheopis": ["Mammal"],
    "ctenocephalides_felis": ["Mammal", "Bird"],
    "ctenocephalides_canis": ["Mammal"],
    "pseudopulex_jurassicus": ["Dinosaur", "Pterosaur", "Synapsid"],
    "platyceras_dumosum": ["Echinoderm"],
    "glossina_oligocena": ["Mammal", "Reptile"],
    "gyrodactylus_salaris": ["Fish"],
    "leucochloridium_paradoxum": ["Gastropod", "Bird"],
    "fasciola_hepatica": ["Mammal", "Gastropod"],
    "schistosoma_mansoni": ["Mammal", "Gastropod"],
    "spinochordodes_tellinii": ["Insect", "Terrestrial arthropod"],
    "trichinella_spiralis": ["Mammal", "Bird", "Reptile"],
    "ascaris_lumbricoides": ["Mammal"],
    "necator_americanus": ["Mammal"],
    "loa_loa": ["Mammal", "Fly"],
}

# Omnivores and hunters with nothing (alive) to hunt
EXTRA_PREY = {
    "strudiella_devonica": ["Worm", "Myriapod"],
    "tshekardocoleus_magnus": ["Insect", "Worm"],
    "archidermapteron_martynovi": ["Insect", "Worm"],
    "manipulator_modificaputis": ["Insect"],
    "bipalium_kewense": ["Gastropod", "Insect"],
    "mesosaurus_tenuidens": ["Bony fish"],
    "thoracopterus_magnificus": ["Bony fish", "Worm"],
    "pleurotomaria_anglica": ["Bryozoan", "Cnidarian"],
}


def nearest_tag(token, sp_by_id, groups, tags):
    group = sp_by_id[token]["group"] if token in sp_by_id else token if token in groups else None
    if group is None:
        return None
    have = set(tags.get(group.lower(), []))
    return next((t for t in RANK if t.lower() in have), None)


def main():
    data = pt.load_species()
    sp = data["species"]
    tags = pt.load_tags()
    sp_by_id = {s["id"]: s for s in sp}
    groups = {s["group"] for s in sp}
    changes = {}
    for s in sp:
        if s["id"] in HOSTS and s.get("hosts") != HOSTS[s["id"]]:
            changes[(s["id"], "hosts")] = HOSTS[s["id"]]
        prey = s.get("prey")
        if not prey and s["id"] not in EXTRA_PREY:
            continue
        new = [p for p in (prey or []) if p != "Small animals"] + EXTRA_PREY.get(s["id"], [])
        for p in list(new):
            t = nearest_tag(p, sp_by_id, groups, tags)
            if t and t not in new:
                new.append(t)
        new = list(dict.fromkeys(new))
        if new != prey:
            changes[(s["id"], "prey")] = new

    def count(h, key, lst):
        return sum(1 for o in sp if o["id"] != h["id"] and pt.is_animal(o) and any(pt.matches(p, o, tags) for p in lst))
    before = after = 0
    for (sid, key), lst in changes.items():
        h = sp_by_id[sid]
        before += count(h, key, h.get(key) or [])
        after += count(h, key, lst)
    print(f"{len(changes)} lists changed; species they match: {before} -> {after}")
    if "--dry" in sys.argv:
        for (sid, key), lst in list(changes.items())[:25]:
            print(f"  {sid} {key}: {sp_by_id[sid].get(key)} -> {lst}")
        return

    # rewritten in place, line by line, keeping the file's own layout
    text = open(pt.SPECIES, encoding="utf-8").read()
    for (sid, key), lst in changes.items():
        start = text.index(f'"id": "{sid}"')
        end = text.index("\n    }", start)
        block = text[start:end]
        line = f'"{key}": ' + json.dumps(lst, ensure_ascii=False)
        m = re.search(rf'"{key}": \[[^\]]*\]', block)
        if m:
            block = block[:m.start()] + line + block[m.end():]
        else:  # no list yet: after the diet
            m = re.search(r'"diet": "[^"]*",', block)
            block = block[:m.end()] + "\n      " + line + "," + block[m.end():]
        text = text[:start] + block + text[end:]
    json.loads(text)
    open(pt.SPECIES, "w", encoding="utf-8").write(text)
    print("written")


if __name__ == "__main__":
    main()
