#!/usr/bin/env python3
"""Whether every tree card's text fits, in every language, worked out from font metrics: nothing is
drawn. Reads tree_cards.json (TreeTheoryExport.cs: each card's name, how to get it and what it
gives, per language) and wraps each block in the card's text column (UI/TreePanel, .trait-node in
GameMenusStyle.uss: 350 px card - 6 + 8 padding - 84 picture - 10 gap = 242 px) at its font size
(name 17, how to get it 13, what it gives 12 bold), with Arial's advance widths: the game's default
UI font, Liberation Sans, is metric-compatible with Arial. CJK, kana and Hangul are taken from
Arial Unicode, and break between any two characters; other scripts break at spaces.

    python3 -I textfit.py tree_cards.json OUT.md [--json OUT.json]

Too long: a block over MAX_LINES lines, or the three together taller than the card (124 - 12).
"""
import json, struct, sys
from pathlib import Path

WIDTH, ROOM, MAX_LINES, LINE = 242.0, 112.0, 3, 1.2
BLOCKS = [("name", 17, False), ("needs", 13, False), ("gives", 12, True)]
FONTS = ["/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial Unicode.ttf"]
BOLD = 1.06  # bold runs about this much wider


def load(path):
    data = Path(path).read_bytes()
    n = struct.unpack(">H", data[4:6])[0]
    tables = {data[12 + 16 * i:16 + 16 * i].decode("latin1"): struct.unpack(">II", data[20 + 16 * i:28 + 16 * i]) for i in range(n)}
    head = tables["head"][0]
    upem = struct.unpack(">H", data[head + 18:head + 20])[0]
    hhea = tables["hhea"][0]
    nmetrics = struct.unpack(">H", data[hhea + 34:hhea + 36])[0]
    hmtx = tables["hmtx"][0]
    adv = [struct.unpack(">H", data[hmtx + 4 * i:hmtx + 4 * i + 2])[0] for i in range(nmetrics)]
    cmap = tables["cmap"][0]
    cmap_map = {}
    for i in range(struct.unpack(">H", data[cmap + 2:cmap + 4])[0]):
        pid, eid, off = struct.unpack(">HHI", data[cmap + 4 + 8 * i:cmap + 12 + 8 * i])
        sub = cmap + off
        if struct.unpack(">H", data[sub:sub + 2])[0] != 4 or (pid, eid) not in ((3, 1), (0, 3), (0, 4)):
            continue
        segx2 = struct.unpack(">H", data[sub + 6:sub + 8])[0]
        ends = sub + 14
        starts = ends + segx2 + 2
        deltas = starts + segx2
        ranges = deltas + segx2
        for s in range(segx2 // 2):
            end, start = (struct.unpack(">H", data[p + 2 * s:p + 2 * s + 2])[0] for p in (ends, starts))
            delta = struct.unpack(">h", data[deltas + 2 * s:deltas + 2 * s + 2])[0]
            ro = struct.unpack(">H", data[ranges + 2 * s:ranges + 2 * s + 2])[0]
            for c in range(start, min(end, 0xFFFE) + 1):
                if ro == 0:
                    g = (c + delta) & 0xFFFF
                else:
                    p = ranges + 2 * s + ro + 2 * (c - start)
                    g = struct.unpack(">H", data[p:p + 2])[0]
                    g = (g + delta) & 0xFFFF if g else 0
                if g:
                    cmap_map[c] = adv[min(g, nmetrics - 1)] / upem
        break
    return cmap_map


WIDTHS = [load(f) for f in FONTS]


def em(ch):
    for w in WIDTHS:
        if ord(ch) in w:
            return w[ord(ch)]
    return 1.0 if ord(ch) > 0x2E80 else 0.55


def cjk(ch):
    o = ord(ch)
    return 0x2E80 <= o <= 0x9FFF or 0xAC00 <= o <= 0xD7AF or 0xF900 <= o <= 0xFAFF or 0xFF00 <= o <= 0xFFEF or 0x3000 <= o <= 0x30FF


def units(text):
    """Pieces a line may break after: CJK characters one by one, other text by words (with the space after)."""
    out, cur = [], ""
    for ch in text:
        if cjk(ch):
            if cur:
                out.append(cur)
                cur = ""
            out.append(ch)
        else:
            cur += ch
            if ch == " ":
                out.append(cur)
                cur = ""
    if cur:
        out.append(cur)
    return out


def lines(text, px, bold):
    if not text:
        return 0
    k = px * (BOLD if bold else 1.0)
    n, x = 1, 0.0
    for u in units(text):
        w = sum(em(c) for c in u) * k
        trail = em(" ") * k if u.endswith(" ") else 0.0
        if x > 0 and x + w - trail > WIDTH:
            n += 1
            x = 0.0
        while w - trail > WIDTH:  # a word longer than the line breaks anywhere
            n += 1
            w -= WIDTH
        x += w
    return n


def main(src, out, json_out=None):
    cards = json.load(open(src, encoding="utf-8"))
    bad = {}
    for lang, items in cards.items():
        for key, texts in items.items():
            ls = [lines(t, px, bold) for t, (_, px, bold) in zip(texts, BLOCKS)]
            height = sum(n * px * LINE for n, (_, px, _) in zip(ls, BLOCKS))
            if max(ls) > MAX_LINES or height > ROOM:
                bad.setdefault(key, []).append((lang, ls, height, texts))
    L = ["# Tree cards: text fit\n", f"Text column {WIDTH:.0f} px, at most {MAX_LINES} lines a block, {ROOM:.0f} px in all.\n",
         f"\n## Too long ({len(bad)} cards)\n"]
    for key in sorted(bad):
        L.append(f"### {key}")
        for lang, ls, h, texts in bad[key]:
            over = [f"{name} {n} lines" for n, (name, _, _) in zip(ls, BLOCKS) if n > MAX_LINES]
            L.append(f"- **{lang}** lines {ls}, {h:.0f} px{' — ' + ', '.join(over) if over else ''}")
            for (name, _, _), t, n in zip(BLOCKS, texts, ls):
                if n > 1:
                    L.append(f"  - {name}: {t}")
    Path(out).write_text("\n".join(L) + "\n", encoding="utf-8")
    if json_out:
        Path(json_out).write_text(json.dumps({k: [{"lang": l, "lines": ls, "height": round(h)} for l, ls, h, _ in v] for k, v in bad.items()},
                                             ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(bad)} cards too long in some language -> {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    j = a[a.index("--json") + 1] if "--json" in a else None
    main(a[0], a[1], j)
