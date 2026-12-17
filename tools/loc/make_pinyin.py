#!/usr/bin/env python3
"""The word list of the game's own pinyin input (UI/PinyinInput.cs), used in its text boxes because
the Mac player gets no keys from the system's Chinese input methods.

Writes Assets/Resources/Data/pinyin.txt, one candidate a line: "<syllables>\t<text>\t<weight>", e.g.
"san ye chong\t三叶虫\t1012". The words are the short Chinese names in the game's translation
(species, plants, Functions, places …), weighted up so they come first; the single characters are the
common ones (GB2312 level 1) and every other character in the translation, weighted by how often the
translation uses them, each with all its readings. ü is written v, as typed.

Needs pypinyin (pip install pypinyin). Run from the repo: python3 tools/loc/make_pinyin.py
"""
import collections, json, re
from pypinyin import Style, lazy_pinyin, pinyin

ZH = "Assets/Resources/Localization/zh.json"
OUT = "Assets/Resources/Data/pinyin.txt"
HAN = re.compile(r"^[一-鿿]{2,10}$")

values = [e["v"] for e in json.load(open(ZH, encoding="utf-8"))["entries"] if isinstance(e.get("v"), str)]
counts = collections.Counter(c for v in values for c in v if "一" <= c <= "鿿")

lines = {}
def add(syllables, text, weight):
    key = (" ".join(syllables), text)
    lines[key] = max(lines.get(key, 0), weight)

# the names: short values that are a name and nothing else ("三叶虫", "棘螈（幼体）", "华美·昆明鱼"),
# whole and in the parts round a middle dot or brackets; not pieces of sentences
names = collections.Counter()
for v in values:
    if len(v) > 16 or re.search(r"[，。、：；！？,.;:!?{}0-9]", v): continue
    for part in [re.sub(r"[·・（）()\s]", "", v)] + re.split(r"[·・（）()\s]", v):
        if HAN.match(part): names[part] += 1
for word, n in names.items():
    syl = lazy_pinyin(word, style=Style.NORMAL, errors="ignore")
    if len(syl) == len(word) and all(s.isalpha() for s in syl): add(syl, word, 1000 + min(n, 50))

common = set()
for b1 in range(0xB0, 0xD8):
    for b2 in range(0xA1, 0xFF):
        try: common.add(bytes([b1, b2]).decode("gb2312"))
        except UnicodeDecodeError: pass
for c in common | set(counts):
    for reading in pinyin(c, style=Style.NORMAL, heteronym=True, errors="ignore")[0] if pinyin(c, style=Style.NORMAL, errors="ignore") else []:
        if reading.isalpha(): add([reading], c, counts[c] + (5 if c in common else 0))

with open(OUT, "w", encoding="utf-8") as f:
    for (syl, text), w in sorted(lines.items(), key=lambda kv: (kv[0][0], -kv[1])):
        f.write(f"{syl}\t{text}\t{w}\n")
print(f"{OUT}: {len(lines)} candidates ({sum(1 for k in lines if len(k[1]) > 1)} words)")
