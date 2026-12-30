#!/usr/bin/env python3
"""Translation check: which English texts the game shows have no Chinese (or other) translation.

The game looks every on-screen text up by its English (Core/Loc.cs); a text missing from
Resources/Localization/<lang>.json is shown in English. This lists, per language:
  data     display fields of Resources/Data/*.json (names, descriptions, groups...) not translated
  code     string literals passed to Loc.T / Loc.F in Assets/Scripts not translated
  same     translations identical to the English (left untranslated); in fr/de/es/it/pt a
           taxon's Latin name and a one-word genus or place name may stay as they are
  latin    Chinese/Japanese/Korean translations that still hold an English phrase (scientific
           names in brackets are fine: only runs with English words like "the", "of" count)

What the static scan can't see (text built at run time, text that never goes through Loc) is
caught in play by Core/LocAudit.cs (editor and development builds), which writes
loc-audit-<lang>.txt to the game's persistentDataPath; --audit prints it.

Usage: python3 tools/loc/check.py [--lang zh] [--show N] [--json out.json] [--audit]
"""
import argparse, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, 'Assets', 'Resources')
SCRIPTS = os.path.join(ROOT, 'Assets', 'Scripts')

# fields the code passes through Loc.T (grep "Loc.T(x.field)")
FIELDS = {'commonName', 'name', 'displayName', 'description', 'group', 'era', 'firstAge', 'lastAge',
          'vegetation', 'title', 'seaLevel', 'oxygenLevel', 'landCoverage', 'globalTemp', 'diet',
          'category', 'age', 'text', 'label', 'note', 'summary', 'flavor', 'effect', 'tip'}
ID = re.compile(r'^[a-z0-9_]+$|^[A-Z][A-Za-z0-9]*$')  # ids and enum-like single words are checked only if translated elsewhere
LATIN_RUN = re.compile(r"[A-Za-z][A-Za-z'\-]*(?:[\s,]+[A-Za-z][A-Za-z'\-]*){2,}")
ENGLISH = re.compile(r"\b(the|of|and|is|are|with|from|in|to|its|was|for|on|by|an)\b", re.I)
# data files the game loads but never shows through Loc (realms.json: the realms players pick are
# factions.json; intro_subtitles.json holds its own text per language, UI/IntroVideo.cs)
# not shown through Loc: period_narration.json carries its own ten languages; the plant notes
# and defense descriptions are evidence for the tools
HIDDEN = {'realms.json', 'intro_subtitles.json', 'period_narration.json', 'plant_defenses.json', 'plant_toxins.json'}


def load_table(lang):
    d = json.load(open(os.path.join(RES, 'Localization', lang + '.json'), encoding='utf-8'))
    return {e['k']: e['v'] for e in d['entries']}


LATIN_SCRIPT = {'fr', 'de', 'es', 'it', 'pt'}


def taxon_names():
    return {t['name'] for t in json.load(open(os.path.join(RES, 'Data', 'taxonomy.json'), encoding='utf-8'))['taxa']}


def data_texts():
    out = {}
    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, str) and k in FIELDS and v.strip() and '/' not in v and not ID.match(v):
                    out.setdefault(v, path + '.' + k)
                elif isinstance(v, str) and k in FIELDS and v.strip() and ID.match(v) and not re.match(r'^[a-z0-9_]+$', v):
                    out.setdefault(v, path + '.' + k)  # single capitalised word (e.g. a group name)
                else:
                    walk(v, path + '.' + k if not isinstance(v, (dict, list)) else path + '.' + k)
        elif isinstance(x, list):
            for i in x:
                walk(i, path)
    for f in sorted(glob.glob(os.path.join(RES, 'Data', '*.json'))):
        if os.path.basename(f) in HIDDEN: continue
        walk(json.load(open(f, encoding='utf-8')), os.path.basename(f))
    return out


LIT = re.compile(r'Loc\.[TF]\(\s*"((?:[^"\\]|\\.)*)"')
VERBATIM = re.compile(r'Loc\.[TF]\(\s*@"((?:[^"]|"")*)"')


def code_texts():
    out = {}
    for f in glob.glob(os.path.join(SCRIPTS, '**', '*.cs'), recursive=True):
        src = open(f, encoding='utf-8').read()
        for m in LIT.finditer(src):
            s = bytes(m.group(1), 'utf-8').decode('unicode_escape').encode('latin-1').decode('utf-8') if '\\' in m.group(1) else m.group(1)
            line = src.count('\n', 0, m.start()) + 1
            out.setdefault(s, f'{os.path.relpath(f, ROOT)}:{line}')
        for m in VERBATIM.finditer(src):
            line = src.count('\n', 0, m.start()) + 1
            out.setdefault(m.group(1).replace('""', '"'), f'{os.path.relpath(f, ROOT)}:{line}')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lang', default='zh')
    ap.add_argument('--show', type=int, default=30)
    ap.add_argument('--json')
    ap.add_argument('--audit', action='store_true', help='print what LocAudit noted in play')
    a = ap.parse_args()
    if a.audit:
        path = os.path.expanduser(f'~/Library/Application Support/DefaultCompany/Natural History/loc-audit-{a.lang}.txt')
        if not os.path.exists(path):
            print(f'no audit yet: play in the editor or a development build in {a.lang} first ({path})')
            return 1
        print(open(path, encoding='utf-8').read())
        return 0
    table = load_table(a.lang)
    cjk = a.lang in ('zh', 'ja', 'ko', 'zh-TW')
    report = {}
    keep = taxon_names() if a.lang in LATIN_SCRIPT else set()
    report['data'] = {k: w for k, w in data_texts().items() if k not in table and k not in keep}
    report['code'] = {k: w for k, w in code_texts().items() if k not in table and re.search('[A-Za-z]{2}', k)}
    report['same'] = {k: '' for k, v in table.items() if v == k and re.search('[A-Za-z]{3}', k) and k not in keep
                      and not (a.lang in LATIN_SCRIPT and re.fullmatch(r"[A-Z][\w'\-]*", k))}  # a genus or place name reads the same
    if cjk:
        report['latin'] = {k: v for k, v in table.items() if v != k and any(ENGLISH.search(r) for r in LATIN_RUN.findall(v))}
    for kind, items in report.items():
        print(f'== {a.lang} {kind}: {len(items)}')
        for k, w in list(items.items())[:a.show]:
            print(f'   {k[:90]!r}  <- {str(w)[:80]}')
    if a.json:
        json.dump(report, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 1 if any(report.values()) else 0


if __name__ == '__main__':
    sys.exit(main())
