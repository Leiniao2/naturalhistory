#!/usr/bin/env python3
"""Puts the encyclopedia's new descriptions (tools/encyclopedia/text/*_out.json, written to
text/BRIEF.md) into the game: the English text where each entry's description lives (plants:
tools/flora/plants.py and plants.json; bioworks.json; ground, landforms and disasters: their C#
tables), and the translations into Assets/Resources/Localization/<lang>.json, keyed by the
English text as everywhere else. The old English line's translations are dropped.

python3 tools/encyclopedia/merge_texts.py [--dry]
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
TEXT = os.path.join(ROOT, "tools", "encyclopedia", "text")
DATA = os.path.join(ROOT, "Assets", "Resources", "Data")
LOC = os.path.join(ROOT, "Assets", "Resources", "Localization")
LANGS = ["zh", "ja", "ko", "de", "fr", "es", "it", "pt", "ru"]
GROUNDS = os.path.join(ROOT, "Assets", "Scripts", "Progression", "DiscoveryGrounds.cs")
EVENTS = os.path.join(ROOT, "Assets", "Scripts", "World", "Phenomena", "NaturalEvents.cs")
PLANTS_PY = os.path.join(ROOT, "tools", "flora", "plants.py")


def q(s):  # a string literal, the same in Python, JSON and C# (no backslashes in the texts)
    return json.dumps(s, ensure_ascii=False)


def clean(s):
    return " ".join(s.replace('"', "’").split())


def main():
    dry = "--dry" in sys.argv
    new = {}
    for f in sorted(glob.glob(os.path.join(TEXT, "*_out.json"))):
        new.update(json.load(open(f, encoding="utf-8")))
    bad = [k for k, v in new.items() if any(not v.get(l) for l in ["en"] + LANGS)]
    if bad:
        sys.exit(f"missing languages: {bad[:10]}")

    replaced = {}  # old English -> new English
    edits = {}     # file -> text

    def text_of(path):
        if path not in edits:
            edits[path] = open(path, encoding="utf-8").read()
        return edits[path]

    def swap(path, old, en, ascii=False):  # plants.json is written by plants.py with \u escapes
        t = text_of(path)
        lit = (lambda s: json.dumps(s)) if ascii else q
        if lit(old) not in t:
            print(f"  not found in {os.path.basename(path)}: {old[:60]}")
            return False
        edits[path] = t.replace(lit(old), lit(en), 1)
        return True

    plants = json.load(open(os.path.join(DATA, "plants.json"), encoding="utf-8"))["plants"]
    works = json.load(open(os.path.join(DATA, "bioworks.json"), encoding="utf-8"))["bioworks"]
    world = {e["id"]: e for e in json.load(open(os.path.join(TEXT, "world_in.json"), encoding="utf-8"))}
    for p in plants:
        if p["id"] in new:
            en = clean(new[p["id"]]["en"])
            if swap(PLANTS_PY, p["description"], en) and swap(os.path.join(DATA, "plants.json"), p["description"], en, ascii=True):
                replaced[p["description"]] = (en, new[p["id"]])
    for w in works:
        key = "biowork:" + w["id"]
        if key in new:
            en = clean(new[key]["en"])
            if swap(os.path.join(DATA, "bioworks.json"), w["description"], en):
                replaced[w["description"]] = (en, new[key])
    for key, e in world.items():
        if key.startswith("biowork:") or key not in new:
            continue
        en = clean(new[key]["en"])
        if swap(EVENTS if key.startswith("disaster:") else GROUNDS, e["description"], en):
            replaced[e["description"]] = (en, new[key])

    for lang in LANGS:
        path = os.path.join(LOC, f"{lang}.json")
        data = json.load(open(path, encoding="utf-8"))
        old = set(replaced)
        entries = [e for e in data["entries"] if e["k"] not in old]
        have = {e["k"] for e in entries}
        for en, texts in replaced.values():
            if en not in have:
                entries.append({"k": en, "v": clean(texts[lang])})
                have.add(en)
        data["entries"] = entries
        edits[path] = json.dumps(data, ensure_ascii=False, indent=1)

    print(f"{len(replaced)} descriptions replaced, {len(new) - len(replaced)} not")
    if dry:
        return
    for path, t in edits.items():
        if path.endswith(".json"):
            json.loads(t)
        open(path, "w", encoding="utf-8").write(t)
    print("written")


if __name__ == "__main__":
    main()
