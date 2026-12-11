#!/usr/bin/env python3
"""Prey lists for hunters (species.json "prey"), the only food a hunter can take (FoodWeb.IsPrey),
and only as big as it can take (FoodWeb.MaxPreySize: by the prey's kind and the hunter's abilities).

A prey token is one of:
  - a species id                       e.g. "triceratops_horridus"
  - a species group (species.json)     e.g. "Ceratopsian", "Bony fish"
  - a clade tag (trait_rules.json)     e.g. "Insect", "Cephalopod", "Ungulate"
Tags broader than an order/class (BROAD) are refused: list what the animal really eats.

Commands:
  python3 tools/foodweb/prey_tool.py context OUT_DIR    # per-period briefs for curating lists
  python3 tools/foodweb/prey_tool.py apply FILE.json... # merge {"species_id": [tokens]} into species.json
  python3 tools/foodweb/prey_tool.py check-file FILE.json  # check only the lists in FILE
  python3 tools/foodweb/prey_tool.py check [--strict]   # every hunter has prey alive in each of its periods
"""
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "Assets", "Resources", "Data")
SPECIES = os.path.join(DATA, "species.json")
AGES = ["Ediacaran", "Cambrian", "Ordovician", "Silurian", "Devonian", "Carboniferous", "Permian",
        "Triassic", "Jurassic", "Cretaceous", "Paleogene", "Neogene", "Quaternary"]
BROAD = {"animal", "bilaterian", "chordate", "vertebrate", "jawed", "ecdysozoan", "deuterostome", "protist", "plant",
         "amniote", "tetrapod", "small animals"}
HUNTERS = ("Carnivore", "Omnivore")
WATER = {"SaltWater", "FreshWater"}


def load_species():
    with open(SPECIES, encoding="utf-8") as f:
        return json.load(f)


def load_tags():
    with open(os.path.join(DATA, "trait_rules.json"), encoding="utf-8") as f:
        return {g["group"].lower(): [t.lower() for t in g["tags"]] for g in json.load(f)["groups"]}


def zh_names():
    with open(os.path.join(ROOT, "Assets", "Resources", "Localization", "zh.json"), encoding="utf-8") as f:
        return {e["k"]: e["v"] for e in json.load(f)["entries"]}


def age(s, k):
    return AGES.index(s[k]) if s.get(k) else len(AGES) - 1  # empty lastAge: still alive


def envs(s):
    h = set(s.get("habitats", []))
    out = set()
    if h & WATER:
        out.add("water")
    if h - WATER:
        out.add("land")
    return out


def matches(token, s, tags):
    t = token.lower()
    return t == s["id"].lower() or t == s["group"].lower() or t in tags.get(s["group"].lower(), [])


def is_animal(s):
    return s.get("kingdom") in ("Animalia", "Protista")


_abilities = None


def abilities_of(s):
    """Abilities.Of: the ability ids a species has (by species, group, tags or gene)"""
    global _abilities
    if _abilities is None:
        with open(os.path.join(DATA, "abilities.json"), encoding="utf-8") as f:
            _abilities = json.load(f)["abilities"]
    genes = {g["gene"]: g["expression"] for g in s.get("genes", [])}
    stags = s.get("tags") or []
    return {a["id"] for a in _abilities
            if s["id"] in a.get("species", []) or s.get("group", "") in a.get("groups", [])
            or any(t in stags for t in a.get("tags", []))
            or (a.get("gene") and genes.get(a["gene"], 0) >= a.get("minGene", 0))}


def prey_share(s, tags):
    """FoodWeb.PreyShare: how big of this kind of prey, as a share of the hunter's length"""
    t = set(tags.get(s["group"].lower(), []))
    if "mammal" in t: return 1.5
    if "tetrapod" in t: return 1.0
    if "vertebrate" in t or "fish" in t: return 0.5
    if "worm" in t or s["group"].lower() == "annelid": return 2.0
    return 1.0


def hunter_reach(h):
    """FoodWeb.HunterReach"""
    ab = abilities_of(h)
    return max([1.0, h.get("preyReach") or 0] + [10.0 for a in ab if a == "swarm"] + [2.0 for a in ab if a in ("pack_hunting", "sticky_web")]
               + [1.5 for a in ab if a in ("venom", "stinging_cells", "constriction")])


def takes(h, s, tags):
    """FoodWeb.IsPrey's size half: s no bigger than h can take (FoodWeb.MaxPreySize)"""
    if s.get("mapStyle") == "Fixed":  # grazed, not swallowed
        return True
    return s["sizeCm"] <= max(h["sizeCm"], 0.0001) * prey_share(s, tags) * hunter_reach(h)


def prey_alive(h, sp, tags, a, sized=True):
    """Species of h's prey alive in period a (sized: only those small enough for it to take)."""
    out = []
    for s in sp:
        if s["id"] == h["id"] or not is_animal(s):
            continue
        if not (age(s, "firstAge") <= a <= age(s, "lastAge")):
            continue
        if not any(matches(p, s, tags) for p in h.get("prey", [])):
            continue
        if sized and not takes(h, s, tags):
            continue
        out.append(s)
    return out


def check(strict=False, lists=None, only=None):
    """lists: {"species_id": [tokens]} to check in place of species.json's; only: the ids to report on"""
    doc = load_species()
    sp, tags = doc["species"], load_tags()
    if lists:
        for s in sp:
            if s["id"] in lists:
                s["prey"] = lists[s["id"]]
    ids = {s["id"].lower() for s in sp}
    groups = {s["group"].lower() for s in sp}
    tagset = {t for ts in tags.values() for t in ts}
    problems = 0
    for h in sp:
        if only is not None and h["id"] not in only:
            continue
        if h["diet"] == "Parasite":
            hosts = h.get("hosts") or []
            if not hosts:
                print(f"NO HOSTS: {h['id']}"); problems += 1; continue
            for a in range(age(h, "firstAge"), age(h, "lastAge") + 1):
                alive = [s for s in sp if s["id"] != h["id"] and age(s, "firstAge") <= a <= age(s, "lastAge")
                         and any(matches(t, s, tags) for t in hosts)]
                if not alive:
                    print(f"NO HOST ALIVE: {h['id']} in {AGES[a]} (hosts {hosts})"); problems += 1
            continue
        if h["diet"] not in HUNTERS:
            if h.get("prey"):
                print(f"NOT A HUNTER but has prey: {h['id']} ({h['diet']})"); problems += 1
            continue
        prey = h.get("prey") or []
        if not prey:
            print(f"NO PREY: {h['id']} ({h['diet']}, {h['firstAge']})"); problems += 1; continue
        for p in prey:
            t = p.lower()
            if t in BROAD:
                print(f"TOO BROAD: {h['id']}: {p}"); problems += 1
            elif t not in ids and t not in groups and t not in tagset:
                print(f"UNKNOWN TOKEN: {h['id']}: {p}"); problems += 1
        for a in range(age(h, "firstAge"), age(h, "lastAge") + 1):
            alive = prey_alive(h, sp, tags, a)
            shared = [s for s in alive if envs(s) & envs(h) or s.get("mapStyle") in ("Soar", "Swarm") or h.get("mapStyle") in ("Soar", "Swarm")]
            if not shared and (strict or h["diet"] == "Carnivore"):
                big = prey_alive(h, sp, tags, a, sized=False)
                why = f"; listed but too big: {', '.join(s['id'] for s in big[:5])}" if big else ""
                print(f"NO PREY ALIVE: {h['id']} in {AGES[a]} (prey {prey}{why})"); problems += 1
    print(f"{problems} problem(s)")
    return problems


def apply(files):
    """Rewrites only the "prey" lines of species.json (the file's own layout is kept)."""
    import re
    with open(SPECIES, encoding="utf-8") as f:
        text = f.read()
    lists = {}
    for fn in files:
        with open(fn, encoding="utf-8") as f:
            lists.update(json.load(f))
    ids = {s["id"] for s in json.loads(text)["species"]}
    for sid in lists:
        if sid not in ids:
            print(f"unknown species {sid}")
    # split into species blocks at each '"id": ' line of a species
    starts = [m.start() for m in re.finditer(r'\n      "id": "', text)]
    out, n = [text[:starts[0]]], 0
    for k, a in enumerate(starts):
        b = starts[k + 1] if k + 1 < len(starts) else len(text)
        block = text[a:b]
        sid = re.match(r'\n      "id": "([^"]+)"', block).group(1)
        prey_re = re.compile(r'\n      "prey": \[[^\]]*\],?')
        old = prey_re.search(block)
        if sid in lists:
            prey = []
            for p in lists[sid]:
                if p.lower() != "small animals" and p not in prey:
                    prey.append(p)
            n += 1
        elif old:
            prey = [p for p in json.loads(old.group(0).split(":", 1)[1].rstrip(",")) if p.lower() != "small animals"]
        else:
            out.append(block); continue
        line = '\n      "prey": ' + json.dumps(prey, ensure_ascii=False) + ","
        if old:
            if not old.group(0).endswith(","):  # the block's last field: no comma after it
                line = line[:-1]
                if not prey:  # dropping the last field: take the comma off the field before
                    head = block[:old.start()].rstrip(",")
                    block = head + block[old.end():]
                    out.append(block); continue
            block = block[:old.start()] + (line if prey else "") + block[old.end():]
        elif prey:
            d = re.search(r'\n      "diet": "[^"]*",', block)
            block = block[:d.end()] + line + block[d.end():]
        out.append(block)
    text = "".join(out)
    json.loads(text)  # still valid
    with open(SPECIES, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"set prey for {n} species")


def context(out_dir):
    """One brief per period: its hunters (by first period) and every animal alive in each period
    they live through, by group, so lists can be checked against what is really on the map."""
    sp, tags, zh = load_species()["species"], load_tags(), zh_names()
    os.makedirs(out_dir, exist_ok=True)
    for a, name in enumerate(AGES):
        hunters = [s for s in sp if s["diet"] in HUNTERS and age(s, "firstAge") == a]
        if not hunters:
            continue
        last = max(age(s, "lastAge") for s in hunters)
        lines = [f"# Hunters first appearing in the {name}", ""]
        for h in hunters:
            lines.append(f"## {h['id']} — {h['commonName']} ({zh.get(h['commonName'], '')})")
            lines.append(f"group: {h['group']} | tags: {', '.join(tags.get(h['group'].lower(), []))} | diet: {h['diet']}"
                         f"{' (mainly ' + h['mainDiet'] + ')' if h.get('mainDiet') else ''} | size: {h['sizeCm']} cm | "
                         f"style: {h.get('mapStyle')} | habitats: {', '.join(h['habitats'])} | periods: {h['firstAge']}–{h['lastAge']}")
            lines.append(f"current prey: {h.get('prey', [])}")
            lines.append(f"description: {h['description']}")
            lines.append("")
        lines.append(f"# Animals alive {name}–{AGES[last]}, by group (group | clade tags | periods | sizes cm | environments | species ids)")
        lines.append("")
        by = defaultdict(list)
        for s in sp:
            if is_animal(s) and age(s, "firstAge") <= last and age(s, "lastAge") >= a:
                by[s["group"]].append(s)
        for g, members in sorted(by.items()):
            lo = min(age(s, "firstAge") for s in members); hi = max(age(s, "lastAge") for s in members)
            sizes = sorted(s["sizeCm"] for s in members)
            env = set().union(*(envs(s) for s in members))
            lines.append(f"- {g} | {', '.join(t for t in tags.get(g.lower(), []) if t not in BROAD)} | {AGES[lo]}–{AGES[hi]} | "
                         f"{sizes[0]}–{sizes[-1]} | {'/'.join(sorted(env))} | "
                         + ", ".join(f"{s['id']}[{s['firstAge'][:4]}-{s['lastAge'][:4]},{s['sizeCm']}cm]" for s in members))
        with open(os.path.join(out_dir, f"{a:02d}_{name}.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"{name}: {len(hunters)} hunters")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "context":
        context(sys.argv[2])
    elif cmd == "check-file":
        # python3 prey_tool.py check-file FILE.json : checks just the hunters in the file
        with open(sys.argv[2], encoding="utf-8") as f:
            lists = json.load(f)
        sys.exit(1 if check(False, lists, set(lists)) else 0)
    elif cmd == "apply":
        apply(sys.argv[2:])
    else:
        sys.exit(1 if check("--strict" in sys.argv) else 0)
