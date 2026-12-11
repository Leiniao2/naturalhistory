#!/usr/bin/env python3
"""Small edits to the 9 localization files (Assets/Resources/Localization/<lang>.json), kept in
their own format: {"entries":[{"k","v"}]}, json.dumps(ensure_ascii=False, indent=1), ending as
each file did (newline or not), entry order kept, new keys added at the end.

    from loc import Loc
    loc = Loc()
    loc.set("fr", "To get it: {0}", "Requis : {0}")         # add or change a translation
    loc.rename("Old English text", "New English text")       # an English key changed in code: every file
    loc.save()
"""
import json
from pathlib import Path

DIR = Path(__file__).resolve().parents[3] / "Assets" / "Resources" / "Localization"
LANGS = ["de", "es", "fr", "it", "ja", "ko", "pt", "ru", "zh"]


class Loc:
    def __init__(self):
        self.files, self.ends = {}, {}
        for l in LANGS:
            text = (DIR / f"{l}.json").read_text(encoding="utf-8")
            self.files[l] = json.loads(text)
            self.ends[l] = "\n" if text.endswith("\n") else ""

    def get(self, lang, key):
        return next((e["v"] for e in self.files[lang]["entries"] if e["k"] == key), None)

    def set(self, lang, key, value):
        for e in self.files[lang]["entries"]:
            if e["k"] == key:
                e["v"] = value
                return
        self.files[lang]["entries"].append({"k": key, "v": value})

    def rename(self, old, new):
        for lang in LANGS:
            for e in self.files[lang]["entries"]:
                if e["k"] == old:
                    e["k"] = new

    def save(self):
        for l, d in self.files.items():
            (DIR / f"{l}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + self.ends[l], encoding="utf-8")
