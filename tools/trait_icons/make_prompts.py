"""
Prompts for the paintings of the Functions (morphology.json) and Behaviors (ethology.json) items,
shown on their cards in the trees (UI/TreePanel, UI/TraitIcons).

Generated with Google Flow. Functions: the organ in colour inside a grey outline of the body;
Behaviors: an uncoloured realistic line drawing of the action (see STYLES). Writes prompts.json: {"style", "prompts": [{"id", "tree", "item",
"prompt"}]}; ids are "f_<item>" (Functions) and "b_<item>" (Behaviors), the downloaded file names
(batch.py, fetch.js, import.sh).
Usage: python3 tools/trait_icons/make_prompts.py
"""

import json
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
DATA = os.path.join(ROOT, "Assets", "Resources", "Data")
OUT = os.path.join(os.path.dirname(__file__), "prompts.json")

# Two looks (2026-12-08): the card must show the trait, not a species, so the player isn't left
# wondering which animal they are.
#  - Functions: an anatomical plate. The organ in full realistic colour; the rest of the body only
#    as a thin grey contour, no fill, so the organ stands out and no species is "shown".
#  - Behaviors: the action as a realistic, uncoloured line drawing of the animals' outlines.
# Both on the same plain pale paper, no scenery.
PAPER = ("Drawn on a plain, flat, very pale cool grey paper background with nothing else on it: no scenery, no ground, "
         "no plants, no shadows of a setting. ")
# The body must not give away a species: ONE bold, even outer contour, nothing drawn inside it.
OUTLINE = ("drawn ONLY as a single BOLD, THICK, even dark grey outer contour line around the body's silhouette, like a "
           "simple cut-out shape: NOTHING drawn inside that outline - no eye, no mouth, no nostril, no scales, fur, feathers, "
           "wrinkles, muscles, joints, toes, spots or any interior lines, no shading, no hatching, no colour, no fill. "
           "Keep the silhouette generic and simplified, so the exact species cannot be told at a glance. ")
STYLES = {
    "morphology": (
        "Scientific anatomical illustration. ONLY the named organ, body part or body system is painted, in full realistic "
        "colour, texture, shading and detail, large and centred. The animal's body around it is " + OUTLINE +
        "The coloured, detailed organ inside the bold empty outline is the only detailed thing in the picture. " + PAPER +
        "Readable as a small thumbnail. Square image. No text, no letters, no labels, no arrows, no UI, no frame, no logo."
    ),
    "ethology": (
        "Illustration of an animal behaviour as flat solid-colour silhouettes. Every animal is ONE flat, solid, even fill of "
        "a single muted slate-blue-grey colour (#5A6878), the same colour for every animal, like a shape cut from coloured "
        "paper: NO outline drawing inside it, no eye, no mouth, no scales, fur, feathers, muscles, toes or spots, no shading, "
        "no gradient, no highlights, no texture. Where two animals overlap, a thin pale gap separates them. Keep the "
        "silhouettes generic and simplified, so the exact species cannot be told at a glance, but with realistic body "
        "proportions and a realistic, natural pose (not cartoon, not a flat app icon or emoji). The interaction or movement "
        "is the subject and must read clearly from the silhouettes alone. Show only a few animals (one to three, even for social insects), large in the frame, so each shape reads at thumbnail size. Things the behaviour needs (the food, the nest, "
        "a tree, a rock) are flat solid silhouettes too, in a lighter flat grey (#A8B0B8). No other colours. " + PAPER +
        "Centred, filling most of the frame, readable as a small thumbnail. Square image. No text, no letters, no labels, "
        "no arrows, no UI, no frame, no logo."
    ),
}
STYLE = STYLES["morphology"]  # (older tools read a single "style")

KIND = {"morphology": "body part, organ or body system", "ethology": "behaviour"}


def subject(tree, branch, node):
    desc = node["description"].strip()
    # "(honeybees)", "(Anomalocaris)": the description already names who does it
    if tree == "morphology":
        return (f"{node['displayName']}: an anatomical illustration of the {KIND[tree]} \"{node['displayName']}\" "
                f"({branch['displayName']}). {desc} The organ painted in colour inside a bold, plain, empty outline "
                "of a typical animal that has it; the body has no detail at all.")
    return (f"{node['displayName']}: a silhouette illustration of the animal {KIND[tree]} \"{node['displayName']}\" "
            f"({branch['displayName']}). {desc} The animals shown only as flat solid-colour silhouettes, caught in the act.")


def main():
    prompts = []
    for tree, prefix in (("morphology", "f"), ("ethology", "b")):
        data = json.load(open(os.path.join(DATA, f"{tree}.json"), encoding="utf-8"))
        branches = {b["id"]: b for b in data["branches"]}
        for n in data["nodes"]:
            prompts.append({"id": f"{prefix}_{n['id']}", "tree": tree, "item": n["id"],
                            "prompt": subject(tree, branches[n["branch"]], n)})
    json.dump({"style": STYLE, "styles": STYLES, "prompts": prompts}, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(prompts), "prompts ->", OUT)


if __name__ == "__main__":
    main()
