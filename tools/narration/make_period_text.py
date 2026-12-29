#!/usr/bin/env python3
"""The narrator's lines for each new period, as text for the game: the loading screen shows the
period's line in full while the voice speaks it (UI/LoadingScreen, RunPeriod).

Reads tools/narration/scripts_<lang>.json ("periods": {period id: line}) and writes
  Assets/Resources/Data/period_narration.json  ({"languages": [{lang, lines: [{id, text}]}]})
Run it again whenever the period scripts change (make_voice.py voices the same lines).

  python3 -I tools/narration/make_period_text.py
"""
import glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "Assets", "Resources", "Data", "period_narration.json")
ORDER = ["en", "zh", "ja", "ko", "fr", "it", "es", "pt", "ru", "de"]


def main():
    langs = []
    for path in glob.glob(os.path.join(HERE, "scripts_*.json")):
        lang = os.path.basename(path)[len("scripts_"):-len(".json")]
        periods = json.load(open(path, encoding="utf-8")).get("periods", {})
        langs.append({"lang": lang, "lines": [{"id": k, "text": v} for k, v in periods.items()]})
    langs.sort(key=lambda l: ORDER.index(l["lang"]) if l["lang"] in ORDER else 99)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"languages": langs}, f, ensure_ascii=False, indent=1)
    print(OUT, len(langs), "languages")


if __name__ == "__main__":
    main()
