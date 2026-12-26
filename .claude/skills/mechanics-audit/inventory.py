#!/usr/bin/env python3
"""Read-only inventory of the game's rule formulas, for the mechanics-audit skill.

Scans the gameplay C# files (meshes, shapes, effects and UI drawing are left out), finds every
method that computes something, and scores how much is going on in it: numeric literals, Mathf
calls, clamps/caps, special-case branches on names or groups, random draws. It also lists the
named constants, the same literal values repeated across files, and the numeric fields of the
data JSON files. It changes nothing; it only writes the two output files.

    python3 -I .claude/skills/mechanics-audit/inventory.py <repo> <out.md> [--json out.json]

The domain map below says which file belongs to which mechanic. A gameplay-looking file that no
domain names is listed under "Unassigned", so a new system is not missed: add it to DOMAINS.
"""
import json, os, re, sys
from collections import defaultdict

DOMAINS = {
    "Combat 战斗": ["World/Combat.cs", "World/CombatStats.cs", "World/ColonyGroup.Combat.cs",
                    "World/ColonyGroup.Jaw.cs", "UI/AttackPreview.cs"],
    "Stats & traits 数值与特质加成": ["World/ColonyGroup.Stats.cs", "World/TraitBonuses.cs",
                    "Biology/GeneMap.cs", "Biology/BioRealm.cs"],
    "Abilities 能力": ["World/Abilities.cs", "World/RealmAbilities.cs"],
    "Actions & bioworks 行动与建造": ["World/AnimalActions.cs", "World/ColonyGroup.Actions.cs",
                    "World/Ink.cs", "World/Bioworks.cs"],
    "Food & niches 食物与生态位": ["World/Diets.cs", "World/Niches.cs", "World/FoodWeb.cs"],
    "Movement & terrain 移动与地形压力": ["World/MoveRange.cs", "World/MoveOrders.cs",
                    "World/TerrainStress.cs", "World/ColonyGroup.Flight.cs", "World/TerrainType.cs"],
    "Population & births 种群与野生繁殖": ["World/ColonyGroup.cs", "World/WildBirths.cs",
                    "World/ColonyGroup.Microbes.cs", "World/ColonyGroup.Niche.cs"],
    "Evolution & species 进化与物种": ["Evolution/EvolutionManager.cs", "Evolution/EvolutionData.cs",
                    "Evolution/Taxonomy.cs", "Biology/SpeciesManager.cs", "Biology/Species.cs",
                    "Evolution/TreeGroups.cs"],
    "EP & progression 进化点与进度": ["Progression/EpCosts.cs", "Progression/ProgressionManager.cs",
                    "Progression/ProgressionTree.cs", "Progression/Discoveries.cs",
                    "Progression/DiscoveryGrounds.cs", "Progression/TreeTasks.cs",
                    "Progression/Upkeep.cs", "Progression/Victory.cs"],
    "Territory 领地": ["Territory/TerritoryManager.cs", "Territory/HabitatCenter.cs"],
    "Wonders 奇观奖励": ["World/WonderRewards.cs"],
    "Climate & events 气候与事件": ["Climate/ClimateSystem.cs", "Climate/EarthHistory.cs",
                    "World/HexGrid.Climate.cs", "World/Phenomena/NaturalEvents.cs",
                    "World/Phenomena/EventEffects.cs", "World/Phenomena/DisasterEffects.cs"],
    "Ages, turns, players 时代、回合、玩家": ["Core/AgeManager.cs", "Core/TurnManager.cs",
                    "Core/GameOptions.cs", "Players/PlayerManager.cs", "Players/Player.cs",
                    "Players/StarterChoices.cs"],
    "Map size & presence 地图尺寸与显示数量": ["World/SpeciesColonies.cs", "World/ColonyGroup.Lod.cs"],
    "Vision 视野": ["World/FogOfWar.cs"],
    "World generation 世界生成": ["World/WorldGenerator.cs", "World/HexGrid.cs", "World/HexCell.cs"],
}

# Files that only draw (meshes, plant shapes, effects, cameras, UI layout): not rules.
VISUAL = re.compile(r"(Meshes|Shapes|Flora|Fx|Fur|Looks|Nests|Reefs|Banks|Dens|Camera|Sky|Volcano|"
                    r"Karst|Plant|Herb|Climber|Trees|Weather|Wind|Smoke|Steam|Burnt|Ambient|Shake|"
                    r"Craters|Traces|Currents|Perlin|HexMesh|Selector|FocusRing|HealthBars|PathView|"
                    r"Culling|Detail|Limb|Flagella|Fungi|Grove|Specimens|Catalog|Planner|Flowers|"
                    r"HexGrid\.(Barren|Desert|HighMountains|IceMargin|Plateau|Rivers|Seabed|Under)|"
                    r"Under(Layer|Flora)|PlayerMarker|Emblems|Borders|HexCoordinates|UserSettings|Music|"
                    r"FrameRate|Loc\.cs|LocAudit|IntroVideo|PortraitS|BioworkLandParts|BioworkSeaParts|MapLens|"
                    r"MeshCluster|PlayerBall|StatusIcons|HabitatNames)")
# Methods that animate or lay out rather than decide: listed last, marked "show".
SHOW = re.compile(r"Pose|Timing|Jaw|Update$|^Create|^Build|^Place$|^Fill$|Draw|Mesh|Color|Label|"
                  r"Badge|Ring|Anim|Wiggle|Sway|Bob|Ink$|Fx|Visual|Show")
SKIP_DIRS = ("UI/", "Save/", "Steam/", "Data/")  # UI only counts where named in DOMAINS

SIG = re.compile(r"^\s*(?:\[[^\]]*\]\s*)*(?:(?:public|private|internal|protected|static|override|virtual|"
                 r"readonly|sealed|unsafe|async|new|partial)\s+)+[\w<>\[\],.?() ]+?\s+(\w+)\s*\(")
NUM = re.compile(r"(?<![\w.])(\d+\.\d+|\d+)(f|d|m)?(?![\w.])")
CONST = re.compile(r"\bconst\s+(?:float|int|double|long)\s+(\w+)\s*=\s*([^;]+);")
SRO = re.compile(r"static\s+readonly\s+(?:float|int|double)\s+(\w+)\s*=\s*([^;]+);")
CLAMP = re.compile(r"Mathf\.(Clamp01|Clamp|Min|Max)\b|SoftCap|\bCap\(")
MATH = re.compile(r"Mathf\.\w+")
RAND = re.compile(r"Random\.|\.Next\(|R\(|Rand\w*\(")
SPECIAL = re.compile(r'==\s*"[^"]+"|Contains\("[^"]+"|\bcase\s+"[^"]+"|HasTag\(|group\s*==|Groups\.Contains')
TRIVIAL = {"0", "1", "2", "0.5", "0f", "1f", "2f", "0.5f", "100", "10"}


def strip(line):
    line = re.sub(r'"(?:\\.|[^"\\])*"', '""', line)
    return line.split("//", 1)[0]


def methods(path):
    lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    out, i = [], 0
    while i < len(lines):
        m = SIG.match(lines[i])
        if not m or lines[i].rstrip().endswith(";") and "=>" not in lines[i]:
            i += 1
            continue
        name, start, depth, body, seen = m.group(1), i, 0, [], False
        j = i
        while j < len(lines):
            s = strip(lines[j])
            body.append(lines[j])
            depth += s.count("{") - s.count("}")
            seen |= "{" in s
            if (seen and depth <= 0) or (not seen and s.rstrip().endswith(";")):
                break
            j += 1
        out.append((name, start + 1, j + 1, body))
        i = j + 1
    return out


def score(body):
    code = [strip(l) for l in body]
    text = "\n".join(code)
    nums = [n for n, _ in NUM.findall(text)]
    lits = [n for n in nums if n not in TRIVIAL and n.rstrip("f") not in TRIVIAL]
    r = dict(literals=len(lits), math=len(MATH.findall(text)), clamps=len(CLAMP.findall(text)),
             special=len(SPECIAL.findall(text)), random=len(RAND.findall(text)),
             branches=len(re.findall(r"\bif\b|\?|\bcase\b|\bswitch\b", text)),
             mults=len(re.findall(r"[^*/]\*[^*/=]", text)), values=sorted(set(lits)))
    r["score"] = r["literals"] + r["math"] + 2 * r["clamps"] + 3 * r["special"] + r["random"] + r["mults"] // 2
    return r


def json_numbers(path):
    """Numeric field names in a data file, with how many records carry each and the value range."""
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception:
        return {}
    acc = defaultdict(list)

    def walk(x, key=""):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, k)
        elif isinstance(x, list):
            for v in x:
                walk(v, key)
        elif isinstance(x, (int, float)) and not isinstance(x, bool) and key:
            acc[key].append(x)
    walk(data)
    return {k: (len(v), min(v), max(v), len(set(v))) for k, v in acc.items()}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    repo, out = sys.argv[1], sys.argv[2]
    jout = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    root = os.path.join(repo, "Assets/Scripts")
    named = {f for fs in DOMAINS.values() for f in fs}
    files = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(".cs"):
                rel = os.path.relpath(os.path.join(d, f), root)
                files[rel] = os.path.join(d, f)
    unassigned = sorted(r for r in files if r not in named and not VISUAL.search(r)
                        and not r.startswith(SKIP_DIRS) and not r.startswith("Players/Ai"))
    domains = dict(DOMAINS)
    domains["Unassigned 未归类"] = unassigned

    report, consts, by_value = {}, [], defaultdict(set)
    for dom, rels in domains.items():
        rows = []
        for rel in rels:
            if rel not in files:
                rows.append(dict(file=rel, missing=True))
                continue
            src = open(files[rel], encoding="utf-8", errors="replace").read()
            for m in CONST.finditer(src):
                consts.append((rel, m.group(1), m.group(2).strip()))
            for m in SRO.finditer(src):
                consts.append((rel, m.group(1), m.group(2).strip()))
            for name, a, b, body in methods(files[rel]):
                s = score(body)
                if s["score"] == 0:
                    continue
                for v in s["values"]:
                    by_value[v.rstrip("f")].add(rel)
                rows.append(dict(file=rel, method=name, lines=f"{a}-{b}", show=bool(SHOW.search(name)), **s))
        report[dom] = sorted(rows, key=lambda r: (r.get("show", False), -r.get("score", -1)))

    data_dir = os.path.join(repo, "Assets/Resources/Data")
    data = {f: json_numbers(os.path.join(data_dir, f)) for f in sorted(os.listdir(data_dir))
            if f.endswith(".json") and f not in ("model_visibility.json", "species_regions.json",
                                                   "climate_history.json", "habitat_names.json")}
    repeated = {v: sorted(fs) for v, fs in by_value.items() if len(fs) >= 3}

    md = ["# Mechanics inventory (machine-made, read-only)", "",
          "score = literals + Mathf calls + 2×clamps + 3×special cases + random draws + ½×multiplications. "
          "A ranking aid, not a verdict.", ""]
    for dom, rows in report.items():
        live = [r for r in rows if not r.get("missing") and not r["show"]]
        shown = [r for r in rows if not r.get("missing") and r["show"]]
        md += [f"## {dom}", "", f"{len(live)} rule methods, score {sum(r['score'] for r in live)}"
               + (f"; {len(shown)} animation/layout methods left out ({', '.join(r['method'] for r in shown[:6])})" if shown else ""), ""]
        miss = [r["file"] for r in rows if r.get("missing")]
        if miss:
            md += [f"Not found (map is stale?): {', '.join(miss)}", ""]
        if live:
            md += ["| score | method | where | lit | clamp | special | rand | values |", "|---|---|---|---|---|---|---|---|"]
            for r in live[:25]:
                md.append(f"| {r['score']} | {r['method']} | {r['file']}:{r['lines']} | {r['literals']} | "
                          f"{r['clamps']} | {r['special']} | {r['random']} | {' '.join(r['values'][:8])} |")
            if len(live) > 25:
                md.append(f"| … | {len(live) - 25} more | | | | | | |")
        md.append("")
    md += ["## Named constants", "", "| file | name | value |", "|---|---|---|"]
    md += [f"| {f} | {n} | `{v}` |" for f, n, v in consts]
    md += ["", "## Same literal in 3+ files (same idea, or coincidence?)", ""]
    md += [f"- `{v}`: {', '.join(fs)}" for v, fs in sorted(repeated.items(), key=lambda x: -len(x[1]))]
    md += ["", "## Numeric fields of the data files", "", "| file | field | records | min | max | distinct |", "|---|---|---|---|---|---|"]
    for f, fields in data.items():
        for k, (n, lo, hi, dist) in sorted(fields.items(), key=lambda x: -x[1][0])[:30]:
            md.append(f"| {f} | {k} | {n} | {lo} | {hi} | {dist} |")
    open(out, "w", encoding="utf-8").write("\n".join(md) + "\n")
    if jout:
        json.dump(dict(domains=report, constants=consts, repeated=repeated, data=data),
                  open(jout, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{sum(len(r) for r in report.values())} rows, {len(consts)} constants, "
          f"{len(unassigned)} unassigned files -> {out}")


if __name__ == "__main__":
    main()
