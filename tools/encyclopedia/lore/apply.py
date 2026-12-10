"""Merge the encyclopedia lore written in tools/encyclopedia/lore/out/ into the game data.

  function / behavior -> morphology.json / ethology.json node "lore"
  realm               -> factions.json "lore"
  biowork             -> bioworks.json "lore"
  species             -> species.json "description" (replaces the old, thin one)
  every text          -> Assets/Resources/Localization/<lang>.json (new keys; replaced species keys removed)

Run again at any time: it only changes what differs.  --root applies to another checkout of the repo.
"""
import argparse, glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
LANGS = ["zh", "ja", "ko", "de", "fr", "es", "it", "pt", "ru"]

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=os.path.abspath(os.path.join(HERE, "../../..")))
root = ap.parse_args().root
DATA = os.path.join(root, "Assets/Resources/Data/")
LOC = os.path.join(root, "Assets/Resources/Localization/{}.json")

items = []
for f in sorted(glob.glob(os.path.join(HERE, "out/*.json"))):
    items += json.load(open(f, encoding="utf-8"))["items"]
by = {}
for it in items:
    by.setdefault(it["kind"], {})[it["id"]] = it

def enc(s): return json.dumps(s, ensure_ascii=False)

def load(name): return json.load(open(DATA + name, encoding="utf-8"))

def save(name, d, newline):
    with open(DATA + name, "w", encoding="utf-8") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=2) + ("\n" if newline else ""))

# traits: these files round-trip through json
for name, kind in (("morphology.json", "function"), ("ethology.json", "behavior")):
    d = load(name)
    for n in d["nodes"]:
        if n["id"] in by.get(kind, {}):
            lore = by[kind][n["id"]]["en"]
            # "lore" right after "description"
            keys = list(n.keys())
            n.pop("lore", None)
            out = {}
            for k in keys:
                if k == "lore": continue
                out[k] = n[k]
                if k == "description": out["lore"] = lore
            n.clear(); n.update(out)
    save(name, d, True)

d = load("factions.json")
for fa in d["factions"]:
    if fa["id"] in by.get("realm", {}):
        lore = by["realm"][fa["id"]]["en"]
        out = {}
        for k, v in fa.items():
            if k == "lore": continue
            out[k] = v
            if k == "description": out["lore"] = lore
        fa.clear(); fa.update(out)
save("factions.json", d, False)

# bioworks.json and species.json are hand-formatted: edit their text
path = DATA + "bioworks.json"
text = open(path, encoding="utf-8").read()
for w in load("bioworks.json")["bioworks"]:
    it = by.get("biowork", {}).get(w["id"])
    if not it or w.get("lore") == it["en"]: continue
    line = f'"description": {enc(w["description"])},'
    assert text.count(line) == 1, w["id"]
    if "lore" in w:
        text = text.replace(f'"lore": {enc(w["lore"])}', f'"lore": {enc(it["en"])}', 1)
    else:
        at = text.index(line)
        indent = text[text.rindex("\n", 0, at) + 1:at]
        text = text.replace(line, line + "\n" + indent + f'"lore": {enc(it["en"])},', 1)
open(path, "w", encoding="utf-8").write(text)

replaced = {}  # old species description -> new
path = DATA + "species.json"
text = open(path, encoding="utf-8").read()
species = load("species.json")["species"]
for s in species:
    it = by.get("species", {}).get(s["id"])
    if not it or s["description"] == it["en"]: continue
    old = f'"description": {enc(s["description"])}'
    assert text.count(old) == 1, s["id"]
    text = text.replace(old, f'"description": {enc(it["en"])}', 1)
    replaced[s["description"]] = it["en"]
open(path, "w", encoding="utf-8").write(text)
still_used = {s["description"] for s in species if s["description"] not in replaced}

# translations
for lang in LANGS:
    p = LOC.format(lang)
    d = json.load(open(p, encoding="utf-8"))
    entries = [e for e in d["entries"] if not (e["k"] in replaced and e["k"] not in still_used)]
    have = {e["k"]: e for e in entries}
    end = next(i for i, e in enumerate(entries) if e["k"] == "Öland Alvar") + 1
    block, tail = entries[:end], entries[end:]
    for it in items:
        k, v = it["en"], it[lang]
        if k in have:
            have[k]["v"] = v
            continue
        at = next((i for i, e in enumerate(block) if e["k"] > k), len(block))
        e = {"k": k, "v": v}
        block.insert(at, e); have[k] = e
    d["entries"] = block + tail
    open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")

print(f"{len(items)} texts merged ({len(replaced)} species descriptions replaced)")
