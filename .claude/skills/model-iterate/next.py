#!/usr/bin/env python3
"""Picks what the model-iterate loop should work on next, and records results in the ledger.

    python3 -I .claude/skills/model-iterate/next.py [--kind animal|plant] [--age Permian] [--group Lizard] [--n 10]
    python3 -I .claude/skills/model-iterate/next.py --record <id> <verdict> "<one-line note>" [--rounds N]
    python3 -I .claude/skills/model-iterate/next.py --status

The ledger, tools/dossiers/ledger.json, has one entry per species or plant id that has been
through the loop: {kind, model, verdict (good | improved | needs-work | blocked), rounds, date,
note, dossier}. Without --record, lists ids that are not yet "good", never-reviewed first, then
"needs-work"; animals by size (the big ones are seen first on the map), plants canopy first.
"""
import datetime, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATA = os.path.join(ROOT, "Assets", "Resources", "Data")
LEDGER = os.path.join(ROOT, "tools", "dossiers", "ledger.json")
VERDICTS = ("good", "improved", "needs-work", "blocked")


def opt(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default


def load_ledger():
    if not os.path.exists(LEDGER):
        return {}
    with open(LEDGER, encoding="utf-8") as f:
        return json.load(f)


def catalogue():
    out = {}
    for s in json.load(open(os.path.join(DATA, "species.json"), encoding="utf-8"))["species"]:
        out[s["id"]] = dict(kind="animal", model=(s.get("model") or "").split("/")[-1], name=s.get("commonName"),
                            group=s.get("group"), age=s.get("age") or s.get("firstAge"), size=s.get("sizeCm") or 0)
    for p in json.load(open(os.path.join(DATA, "plants.json"), encoding="utf-8"))["plants"]:
        out[p["id"]] = dict(kind="plant", model=p.get("form") + "/" + (p.get("shape") or ""), name=p.get("commonName"),
                            group=p.get("group"), age=p.get("firstAge"), layer=p.get("layer"), size=p.get("size") or 0)
    return out


def main():
    ledger = load_ledger()
    if "--status" in sys.argv:
        counts = {}
        for e in ledger.values():
            counts[(e["kind"], e["verdict"])] = counts.get((e["kind"], e["verdict"]), 0) + 1
        for (k, v), n in sorted(counts.items()):
            print(f"{k:7} {v:11} {n}")
        return
    if "--record" in sys.argv:
        i = sys.argv.index("--record")
        sid, verdict, note = sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3]
        if verdict not in VERDICTS:
            sys.exit(f"verdict must be one of {VERDICTS}")
        cat = catalogue()
        if sid not in cat:
            sys.exit(f"unknown id {sid}")
        old = ledger.get(sid, {})
        kind = cat[sid]["kind"]
        ledger[sid] = dict(kind=kind, model=cat[sid]["model"], verdict=verdict,
                           rounds=int(opt("--rounds", 0)) + old.get("rounds", 0),
                           date=datetime.date.today().isoformat(), note=note,
                           dossier=f"tools/dossiers/{kind}s/{sid}.md")
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(ledger.items())), f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(f"recorded {sid}: {verdict}")
        return
    kind, age, group, n = opt("--kind"), opt("--age"), opt("--group"), int(opt("--n", 10))
    rows = []
    for sid, c in catalogue().items():
        e = ledger.get(sid)
        if e and e["verdict"] == "good":
            continue
        if kind and c["kind"] != kind or age and c["age"] != age or group and c["group"] != group:
            continue
        rank = 0 if not e else 1 if e["verdict"] == "needs-work" else 2
        layer = {"canopy": 0, "ground": 1, "climber": 2, "under": 3}.get(c.get("layer"), 0)
        rows.append((rank, c["kind"] != "animal", layer, -float(c["size"]), sid, c, e))
    rows.sort(key=lambda r: r[:5])
    for r in rows[:n]:
        sid, c, e = r[4], r[5], r[6]
        print(f"{sid:34} {c['kind']:6} {c['model']:28} {c['group'] or '':24} {c['age'] or '':13} "
              f"{'new' if not e else e['verdict'] + ': ' + e['note']}")
    print(f"({len(rows)} not yet good)")


if __name__ == "__main__":
    main()
