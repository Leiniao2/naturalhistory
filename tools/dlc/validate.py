#!/usr/bin/env python3
"""Checks the base game and its content packs (docs/dlc-plan.md) before a commit or a release.

    python3 tools/dlc/validate.py            # check; exit 1 on errors
    python3 tools/dlc/validate.py --freeze   # write tools/dlc/frozen_ids.json (at release, and after
                                             # a deliberate rename before it)

Base game: Assets/Resources/Data, Localization, Portraits, Models.
A pack:    Assets/StreamingAssets/Packs/<id>/ (pack.json, Data/*.json, Localization/*.json) and its
           art sources in Assets/Packs/<id>/ (Models/Species/..., Portraits/...), from which the
           bundle is built.

Checks, for the base game alone and for each combination of packs:
  - ids frozen at release are all still there (species, Functions, Behaviors, bioworks, genes,
    factions): saves and achievements name them
  - no id is defined twice (a pack can't replace a base record)
  - every evolution link joins two species of that combination; the base game's links name only
    base species; every species can be reached from the three founding protists
  - prey and hosts name a species, a species group or a clade tag of that combination
  - patches name a species of that combination
  - every species has a model and a portrait, and its name and description in all 9 languages
  - species ids appear in C# only in the files allowed to (art variants and the base game's
    fixed starters), so a pack's species need no code
Translation gaps are warnings (they don't block a commit); everything else is an error.
"""
import glob, itertools, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RES = os.path.join(ROOT, 'Assets', 'Resources')
PACKS = os.path.join(ROOT, 'Assets', 'StreamingAssets', 'Packs')
ART = os.path.join(ROOT, 'Assets', 'Packs')
FROZEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frozen_ids.json')
LANGS = ['zh', 'ja', 'ko', 'fr', 'de', 'es', 'it', 'pt', 'ru']
FOUNDERS = ['thecamonas_trahens', 'telonema_subtile', 'malawimonas_jakobiformis']
MODEL_EXT = ('.fbx', '.prefab', '.obj', '.glb', '.asset', '.blend')
# C# files that may name base species: per-species looks of bioworks and fur/animation (a DLC
# species without one gets its group's look), and the base game's fixed starters and landmarks
CODE_ALLOWED = {'BioworkReefs.cs', 'BioworkBanks.cs', 'BioworkDens.cs', 'BioworkNests.cs',
                'TerritoryManager.cs', 'EvolutionData.cs'}

errors, warnings = [], []


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


class Layer:
    """The base game's data, or one pack's"""
    def __init__(self, pid, data_dir, loc_dir, art_dir):
        self.id = pid
        self.art = art_dir
        d = lambda name, key: (load(os.path.join(data_dir, name + '.json'), {}) or {}).get(key) or []
        self.species = d('species', 'species')
        self.links = d('evolution', 'links')
        self.rules = load(os.path.join(data_dir, 'trait_rules.json'), {}) or {}
        self.patches = d('patches', 'species')
        self.morphology = d('morphology', 'nodes')
        self.ethology = d('ethology', 'nodes')
        self.bioworks = d('bioworks', 'bioworks')
        self.genes = d('genes', 'genes')
        self.factions = d('factions', 'factions')
        self.loc = {}
        for lang in LANGS:
            entries = (load(os.path.join(loc_dir, lang + '.json'), {}) or {}).get('entries') or []
            self.loc[lang] = {e.get('k') for e in entries}

    def has_model(self, model):
        return any(os.path.exists(os.path.join(self.art, model + e)) for e in MODEL_EXT)

    def has_portrait(self, sid):
        return any(os.path.exists(os.path.join(self.art, 'Portraits', sid + e)) for e in ('.jpg', '.png'))


def base_layer():
    return Layer('base', os.path.join(RES, 'Data'), os.path.join(RES, 'Localization'), RES)


def pack_layers():
    packs = []
    for info_file in sorted(glob.glob(os.path.join(PACKS, '*', 'pack.json'))):
        folder = os.path.dirname(info_file)
        info = load(info_file, {})
        pid = info.get('id') or os.path.basename(folder)
        if pid == 'base':
            errors.append(f'{info_file}: a pack can\'t be called "base"')
            continue
        layer = Layer(pid, os.path.join(folder, 'Data'), os.path.join(folder, 'Localization'), os.path.join(ART, pid))
        layer.order = info.get('order', 0)
        packs.append(layer)
    packs.sort(key=lambda p: (p.order, p.id))
    return packs


def frozen_ids(base):
    return {
        'species': sorted(s['id'] for s in base.species),
        'functions': sorted(n['id'] for n in base.morphology),
        'behaviors': sorted(n['id'] for n in base.ethology),
        'bioworks': sorted(b['id'] for b in base.bioworks),
        'genes': sorted(g['id'] for g in base.genes),
        'factions': sorted(f['id'] for f in base.factions),
    }


def check_frozen(base):
    frozen = load(FROZEN)
    if frozen is None:
        warnings.append('no tools/dlc/frozen_ids.json yet: run with --freeze')
        return
    now = frozen_ids(base)
    for kind, ids in frozen.items():
        gone = sorted(set(ids) - set(now.get(kind, [])))
        if gone:
            errors.append(f'frozen {kind} ids missing from the base game ({len(gone)}): {", ".join(gone[:12])}'
                          + (' ...' if len(gone) > 12 else '') +
                          ' (saves name them; rename only the display name, or re-run --freeze before release)')


ALL_SPECIES = set()  # in the base game or any pack


def check_combination(layers):
    name = ' + '.join(l.id for l in layers)
    species, owner = {}, {}
    for l in layers:
        for s in l.species:
            sid = s.get('id')
            if sid in species:
                errors.append(f'[{name}] species {sid} defined in both {owner[sid]} and {l.id}')
                continue
            species[sid], owner[sid] = s, l
    for kind in ('morphology', 'ethology', 'bioworks', 'genes', 'factions'):
        seen = {}
        for l in layers:
            for r in getattr(l, kind):
                if r.get('id') in seen:
                    errors.append(f'[{name}] {kind} id {r["id"]} defined in both {seen[r["id"]]} and {l.id}')
                seen.setdefault(r.get('id'), l.id)

    base_ids = {s['id'] for s in layers[0].species}
    adj = {}
    for l in layers:
        for link in l.links:
            a, b = link.get('from'), link.get('to')
            if a not in species or b not in species:
                errors.append(f'[{name}] {l.id} link {a} -> {b} names a species not in this game')
                continue
            if l.id == 'base' and (a not in base_ids or b not in base_ids):
                errors.append(f'base link {a} -> {b} names a pack species')
            adj.setdefault(a, []).append(b)
    reached, stack = set(), [f for f in FOUNDERS if f in species]
    while stack:
        x = stack.pop()
        if x in reached:
            continue
        reached.add(x)
        stack.extend(adj.get(x, []))
    lost = sorted(set(species) - reached)
    if lost:
        errors.append(f'[{name}] {len(lost)} species can\'t be reached from the founding protists: {", ".join(lost[:12])}')

    groups = {s.get('group') for s in species.values()}
    tags = set()
    for l in layers:
        for g in l.rules.get('groups') or []:
            groups.add(g.get('group'))
            tags.update(g.get('tags') or [])
    for l in layers:
        for p in l.patches:
            if p.get('id') not in species:
                # fine when it's another pack's species (applied only with both); else a typo
                (warnings if p.get('id') in ALL_SPECIES else errors).append(f'[{name}] {l.id} patch for {p.get("id")}, which isn\'t in this game')
            elif l.id != 'base' and owner[p['id']] is l:
                errors.append(f'[{name}] {l.id} patches its own species {p["id"]}: put it in its species.json')
    prey_of = {sid: list(s.get('prey') or []) + list(s.get('hosts') or []) for sid, s in species.items()}
    for l in layers:
        for p in l.patches:
            if p.get('id') in prey_of:
                prey_of[p['id']] += (p.get('addPrey') or []) + (p.get('addHosts') or [])
    for sid, refs in prey_of.items():
        for r in refs:
            if r not in species and r not in groups and r not in tags:
                errors.append(f'[{name}] {sid} eats or lives on {r}: no such species, group or clade tag')


def check_assets(layers):
    loc = {lang: set().union(*(l.loc[lang] for l in layers)) for lang in LANGS}
    gaps = {}
    for l in layers:
        for s in l.species:
            sid = s['id']
            if not s.get('model') or not l.has_model(s['model']):
                errors.append(f'{l.id}: {sid} has no model ({s.get("model")})')
            for f in s.get('forms') or []:  # castes and life stages (SpeciesForm)
                if not f.get('model') or not l.has_model(f['model']):
                    errors.append(f'{l.id}: {sid} form {f.get("label")} has no model ({f.get("model")})')
                if not 0 < f.get('share', 0) < 1:
                    errors.append(f'{l.id}: {sid} form {f.get("label")} share {f.get("share")} not between 0 and 1')
            if sum(f.get('share', 0) for f in s.get('forms') or []) >= 1:
                errors.append(f'{l.id}: {sid} forms take every member (shares add up to 1 or more)')
            if not l.has_portrait(sid):
                errors.append(f'{l.id}: {sid} has no portrait')
            for lang in LANGS:
                for field in ('commonName', 'description'):
                    if s.get(field) and s[field] not in loc[lang]:
                        gaps.setdefault((l.id, lang, field), []).append(sid)
    for (pid, lang, field), ids in sorted(gaps.items()):
        warnings.append(f'{pid}: {len(ids)} species without a {lang} {field}: {", ".join(ids[:5])}' + (' ...' if len(ids) > 5 else ''))


def check_code(all_species):
    pattern = re.compile(r'"([a-z][a-z0-9]*(?:_[a-z0-9]+)+)"')
    for path in glob.glob(os.path.join(ROOT, 'Assets', 'Scripts', '**', '*.cs'), recursive=True):
        if os.path.basename(path) in CODE_ALLOWED:
            continue
        with open(path, encoding='utf-8') as f:
            for n, line in enumerate(f, 1):
                for sid in pattern.findall(line):
                    if sid in all_species:
                        errors.append(f'{os.path.relpath(path, ROOT)}:{n} names species {sid}: put it in species.json (a field or tag) instead')


def main():
    base = base_layer()
    if '--freeze' in sys.argv:
        with open(FROZEN, 'w', encoding='utf-8') as f:
            json.dump(frozen_ids(base), f, indent=1)
            f.write('\n')
        print(f'wrote {os.path.relpath(FROZEN, ROOT)}')
        return 0
    packs = pack_layers()
    ALL_SPECIES.update(s['id'] for l in [base] + packs for s in l.species)
    check_frozen(base)
    combos = [[]] + [list(c) for k in range(1, len(packs) + 1) for c in itertools.combinations(packs, k)]
    if len(combos) > 64:  # many packs: each alone, and all together
        combos = [[]] + [[p] for p in packs] + [packs]
    for c in combos:
        check_combination([base] + c)
    check_assets([base] + packs)
    check_code({s['id'] for l in [base] + packs for s in l.species})
    for w in warnings:
        print('warning:', w)
    for e in errors:
        print('ERROR:', e)
    print(f'{len(packs)} pack(s), {len(combos)} combination(s): {len(errors)} error(s), {len(warnings)} warning(s)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
