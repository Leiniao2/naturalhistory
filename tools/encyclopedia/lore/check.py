import json, sys, glob, os
H = os.path.dirname(os.path.abspath(__file__))
part = sys.argv[1]
want = {x['id']: x for x in json.load(open(f'{H}/input/{part}.json'))}
LANGS = ['en','zh','ja','ko','de','fr','es','it','pt','ru']
got, bad = {}, []
for f in sorted(glob.glob(f'{H}/out/{part}_*.json')):
    try: items = json.load(open(f))['items']
    except Exception as e: bad.append(f'{f}: not valid JSON: {e}'); continue
    for it in items:
        i = it.get('id')
        if i not in want: bad.append(f'{f}: unknown id {i}'); continue
        if i in got: bad.append(f'{f}: duplicate id {i}')
        got[i] = it
        for l in LANGS:
            t = it.get(l) or ''
            if not t.strip(): bad.append(f'{i}: missing {l}')
            elif '\n' in t: bad.append(f'{i}: line break in {l}')
        en = it.get('en') or ''
        lo = {'function':250,'behavior':250,'realm':400,'biowork':380,'species':350}.get(want[i]['kind'],250)
        if en and len(en) < lo: bad.append(f'{i}: en only {len(en)} chars (want >= {lo})')
        if en and en.strip() == want[i]['description'].strip(): bad.append(f'{i}: en same as the old description')
missing = [i for i in want if i not in got]
if missing: bad.append(f'missing items ({len(missing)}): {missing}')
print('\n'.join(bad) if bad else f'OK: {len(got)} items')
