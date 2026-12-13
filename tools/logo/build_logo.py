"""Builds the Natural History logo SVGs with every letter as an outline (no fonts needed to show them).

Usage: python3 tools/logo/build_logo.py steam/logo   (needs fonttools: pip install fonttools)
Then render_png.sh turns them into transparent PNGs. Fonts: steam/logo/fonts (SIL OFL).
Design canvas: https://claude.ai/artifact/R8VhphcxanJrMvjNzwvKw5
"""
import math, os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

S = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(S, '..', '..', 'steam', 'logo', 'fonts')
OUT = sys.argv[1]

def load(path, wght):
    f = TTFont(path)
    return instantiateVariableFont(f, {'wght': wght}) if 'fvar' in f else f

CINZEL = load(os.path.join(FD, 'Cinzel.ttf'), 600)
CORM = load(os.path.join(FD, 'CormorantGaramond-Italic.ttf'), 500)

def kern_pairs(font):
    """Pair kerning from GPOS PairPos format 1 and 2 (good enough for caps)."""
    pairs = {}
    if 'GPOS' not in font: return pairs
    gpos = font['GPOS'].table
    for li in gpos.LookupList.Lookup:
        subs = li.SubTable
        for st in subs:
            if li.LookupType == 9: st = st.ExtSubTable
            if getattr(st, 'LookupType', 2) != 2 and li.LookupType not in (2, 9): continue
            if not hasattr(st, 'Format') or not hasattr(st, 'Coverage'): continue
            cov = st.Coverage.glyphs
            if st.Format == 1:
                for i, g1 in enumerate(cov):
                    for pvr in st.PairSet[i].PairValueRecord:
                        v = pvr.Value1.XAdvance if pvr.Value1 and hasattr(pvr.Value1, 'XAdvance') else 0
                        if v: pairs.setdefault((g1, pvr.SecondGlyph), v)
            elif st.Format == 2:
                c1 = st.ClassDef1.classDefs; c2 = st.ClassDef2.classDefs
                for g1 in cov:
                    k1 = c1.get(g1, 0)
                    rec = st.Class1Record[k1]
                    for g2, k2 in list(c2.items()):
                        v = rec.Class2Record[k2].Value1
                        v = getattr(v, 'XAdvance', 0) if v else 0
                        if v: pairs.setdefault((g1, g2), v)
    return pairs

KERN = {id(CINZEL): kern_pairs(CINZEL), id(CORM): kern_pairs(CORM)}

def text(font, s, size, tracking=0.0):
    """Outline path of s, baseline at y=0, starting at x=0; returns (d, width). tracking in em."""
    upm = font['head'].unitsPerEm
    cmap = font.getBestCmap(); gs = font.getGlyphSet(); hmtx = font['hmtx']
    k = size / upm
    pen = SVGPathPen(gs)
    x = 0.0; prev = None
    names = [cmap.get(ord(ch)) for ch in s]
    for i, g in enumerate(names):
        if g is None: raise SystemExit(f'missing glyph for {s[i]!r}')
        if prev: x += KERN.setdefault(id(font), kern_pairs(font)).get((prev, g), 0) * k
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, 0)))
        x += hmtx[g][0] * k
        if i < len(names) - 1: x += tracking * size
        prev = g
    return pen.getCommands(), x

def cap_height(font, size):
    return font['OS/2'].sCapHeight * size / font['head'].unitsPerEm

# ---------- emblem (same geometry as the canvas) ----------
def emblem(cx, cy, d, color):
    """The ammonite ringed by 13 period marks, centred at cx,cy, d across."""
    b = math.log(1.9) / (2 * math.pi); th_end = 3.4 * 2 * math.pi; R = 78
    a = R / math.exp(b * th_end)
    def pt(t):
        r = a * math.exp(b * t)
        return r * math.cos(t - math.pi / 2), r * math.sin(t - math.pi / 2)
    sp = 'M' + ' L'.join('%.2f,%.2f' % pt(i / 200 * th_end) for i in range(201))
    ribs = []
    for i in range(26):
        t = th_end - 2 * math.pi * i / 26
        x1, y1 = pt(t); x0, y0 = pt(t - 2 * math.pi)
        mx, my = (x1 + x0) / 2, (y1 + y0) / 2
        nx, ny = -(y1 - y0) * 0.18, (x1 - x0) * 0.18
        ribs.append('M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f' % (x0, y0, mx + nx, my + ny, x1, y1))
    marks = ''.join('<circle cx="%.2f" cy="%.2f" r="%s"/>' % (96 * math.cos(-math.pi / 2 + i * 2 * math.pi / 13),
                     96 * math.sin(-math.pi / 2 + i * 2 * math.pi / 13), '4.5' if i == 0 else '3.2') for i in range(13))
    s = d / 220
    return (f'<g transform="translate({cx:.2f} {cy:.2f}) scale({s:.5f})" stroke="{color}" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle r="105" stroke-width="3"/><circle r="87" stroke-width="1.2"/>'
            f'<g fill="{color}" stroke="none">{marks}</g>'
            f'<path d="{sp}" stroke-width="3.4"/><path d="{" ".join(ribs)}" stroke-width="1.3" opacity="0.85"/></g>')

def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">'
            f'<title>{title}</title>{body}</svg>\n')

def diamond(cx, cy, r, color):
    return f'<path d="M{cx:.2f},{cy-r:.2f} L{cx+r:.2f},{cy:.2f} L{cx:.2f},{cy+r:.2f} L{cx-r:.2f},{cy:.2f} Z" fill="{color}"/>'

GOLD, PARCH, RULE, INK, BRONZE = '#D4B06A', '#E9DFC8', '#8C7442', '#1B2A2F', '#8A6A2E'
TAG = 'WRITE THE HISTORY OF LIFE'

def primary(with_tag, gold=GOLD, tag_color=PARCH, rule=RULE):
    """Stacked: emblem over the one-line wordmark, the tagline between rules under it."""
    W = 1600
    wd, ww = text(CINZEL, 'NATURAL HISTORY', 100, 0.1)
    E = 280; y = 30
    body = emblem(W / 2, y + E / 2, E, gold); y += E + 44
    ch = cap_height(CINZEL, 100)
    body += f'<path transform="translate({(W-ww)/2:.2f} {y+ch:.2f})" d="{wd}" fill="{gold}"/>'; y += ch
    if with_tag:
        y += 46
        td, tw = text(CORM, TAG, 30, 0.32)
        tch = cap_height(CORM, 30)
        rowW = tw + 2 * (160 + 22 + 12 + 22)
        x0 = (W - rowW) / 2; mid = y + tch / 2
        body += f'<rect x="{x0:.2f}" y="{mid-0.75:.2f}" width="160" height="1.5" fill="{rule}"/>'
        body += diamond(x0 + 160 + 22 + 6, mid, 7, gold)
        tx = x0 + 160 + 22 + 12 + 22
        body += f'<path transform="translate({tx:.2f} {y+tch:.2f})" d="{td}" fill="{tag_color}"/>'
        body += diamond(tx + tw + 22 + 6, mid, 7, gold)
        body += f'<rect x="{tx+tw+22+12+22:.2f}" y="{mid-0.75:.2f}" width="160" height="1.5" fill="{rule}"/>'
        y += tch
    return svg(W, y + 30, body, 'Natural History')

def horizontal(color, emblem_color, tag=None, tag_color=None):
    """Emblem left, a rule, the two-line wordmark right (and the tagline under it)."""
    l1, w1 = text(CINZEL, 'NATURAL', 120, 0.06)
    l2, w2 = text(CINZEL, 'HISTORY', 120, 0.06)
    ch = cap_height(CINZEL, 120); lead = 32
    blockH = ch * 2 + lead
    tagH = 0
    if tag:
        td, tw = text(CORM, tag, 40, 0.02); tch = cap_height(CORM, 40) * 1.35; tagH = 30 + tch
    textH = blockH + tagH
    E = max(textH + 40, 300)
    pad = 20; x = pad
    H = E + 2 * pad
    body = emblem(x + E / 2, H / 2, E, emblem_color); x += E + 50
    body += f'<rect x="{x:.2f}" y="{(H-E*0.9)/2:.2f}" width="3" height="{E*0.9:.2f}" fill="{emblem_color}"/>'; x += 3 + 50
    ty = (H - textH) / 2
    body += f'<path transform="translate({x:.2f} {ty+ch:.2f})" d="{l1}" fill="{color}"/>'
    body += f'<path transform="translate({x:.2f} {ty+2*ch+lead:.2f})" d="{l2}" fill="{color}"/>'
    w = max(w1, w2)
    if tag:
        body += f'<path transform="translate({x+4:.2f} {ty+blockH+30+cap_height(CORM,40):.2f})" d="{td}" fill="{tag_color}"/>'
        w = max(w, tw + 4)
    return svg(x + w + pad, H, body, 'Natural History')

# ---------- the title screen's logo in each language (Loc.Languages) ----------
FORUM = load(os.path.join(FD, 'Forum-Regular.ttf'), 400)  # Cinzel-like Roman capitals with Cyrillic
def cjk(name): return load(os.path.join(FD, f'NotoSerif{name}-Title.ttf'), 600)  # subset to the title's characters
TITLES = {  # the wordmark's lines and its font, size and tracking, and a stroke to embolden a light font (en is logo_horizontal_notag)
    'de': (['NATURGESCHICHTE'], CINZEL, 120, 0.06),
    'es': (['HISTORIA', 'NATURAL'], CINZEL, 120, 0.06),
    'fr': (['HISTOIRE', 'NATURELLE'], CINZEL, 120, 0.06),
    'it': (['STORIA', 'NATURALE'], CINZEL, 120, 0.06),
    'pt': (['HISTÓRIA', 'NATURAL'], CINZEL, 120, 0.06),
    'ru': (['ЕСТЕСТВЕННАЯ', 'ИСТОРИЯ'], FORUM, 132, 0.07, 4.5),  # Forum has one weight, lighter than Cinzel 600
    'zh': (['自然史'], cjk('SC'), 200, 0.18),
    'ja': (['自然史'], cjk('JP'), 200, 0.18),
    'ko': (['자연사'], cjk('KR'), 200, 0.18),
}

def ink_bounds(font, s, size, tracking):
    """Top and bottom (y down, baseline 0) of what text() draws for s."""
    upm = font['head'].unitsPerEm; k = size / upm
    cmap = font.getBestCmap(); gs = font.getGlyphSet(); hmtx = font['hmtx']
    pen = BoundsPen(gs); x = 0.0
    for ch in s:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, 0)))
        x += hmtx[g][0] * k + tracking * size
    return pen.bounds[1], pen.bounds[3]

def title(lines, font, size, tracking, stroke=0.0, color=GOLD):
    """As horizontal(GOLD, GOLD) with no tagline, the wordmark in another language: one or two lines."""
    lead = 32
    rows = []
    for line in lines:
        d, w = text(font, line, size, tracking)
        top, bottom = ink_bounds(font, line, size, tracking)
        rows.append((d, w, top, bottom))
    textH = sum(b - t for _, _, t, b in rows) + lead * (len(rows) - 1)
    E = max(textH + 40, 300)
    pad = 20; x = pad
    H = E + 2 * pad
    body = emblem(x + E / 2, H / 2, E, color); x += E + 50
    body += f'<rect x="{x:.2f}" y="{(H-E*0.9)/2:.2f}" width="3" height="{E*0.9:.2f}" fill="{color}"/>'; x += 3 + 50
    y = (H - textH) / 2
    for d, w, top, bottom in rows:
        outline = f' stroke="{color}" stroke-width="{stroke}" stroke-linejoin="round"' if stroke else ''
        body += f'<path transform="translate({x:.2f} {y-top:.2f})" d="{d}" fill="{color}"{outline}/>'
        y += bottom - top + lead
    return svg(x + max(w for _, w, _, _ in rows) + pad, H, body, 'Natural History')

def emblem_bold(cx, cy, d, color, ribs=True):
    """The emblem pared down for tiny icons (32-48 px): a heavy ring, the spiral and a few ribs,
    no period marks or inner ring, every line thick enough to survive the size; without ribs (16 px)
    only a heavier spiral filling the tile, with no ring round it (two rings read as a target)."""
    b = math.log(1.9) / (2 * math.pi); th_end = 3.1 * 2 * math.pi; R = 84
    a = R / math.exp(b * th_end)
    def pt(t):
        r = a * math.exp(b * t)
        return r * math.cos(t - math.pi / 2), r * math.sin(t - math.pi / 2)
    sp = 'M' + ' L'.join('%.2f,%.2f' % pt(i / 200 * th_end) for i in range(30, 201))
    lines = []
    for i in range(9 if ribs else 0):
        t = th_end - 2 * math.pi * i / 9
        x1, y1 = pt(t); x0, y0 = pt(t - 2 * math.pi)
        lines.append('M%.2f,%.2f L%.2f,%.2f' % (x0, y0, x1, y1))
    s = d / (220 if ribs else 180)
    rib_paths = f'<path d="{" ".join(lines)}" stroke-width="7"/>' if lines else ''
    return (f'<g transform="translate({cx:.2f} {cy:.2f}) scale({s:.5f})" stroke="{color}" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            + (f'<circle r="102" stroke-width="12"/>' if ribs else '') +
            f'<path d="{sp}" stroke-width="{13 if ribs else 20}"/>{rib_paths}</g>')

def icon(size=1024, square=False, small=False, tiny=False):
    """The app icon: the emblem in gold on a dark tile (rounded; square for the JPEG community
    icon, which has no transparency); small (32-48 px) / tiny (16 px): the bold emblem, filling
    more of the tile."""
    r = 0 if square else size * (0.16 if small or tiny else 0.22)
    tile = f'<rect width="{size}" height="{size}" rx="{r:.0f}" fill="#0D1719"/>'
    mark = (emblem_bold(size / 2, size / 2, size * 0.9, GOLD, ribs=not tiny) if small or tiny
            else emblem(size / 2, size / 2, size * 0.78, GOLD))
    return svg(size, size, tile + mark, 'Natural History')

os.makedirs(OUT, exist_ok=True)
files = {
    'logo_emblem_src.svg': svg(240, 240, emblem(120, 120, 230, GOLD), 'Natural History emblem'),
    'logo_primary_src.svg': primary(True),
    'logo_wordmark_src.svg': primary(False),
    'logo_horizontal_src.svg': horizontal(GOLD, GOLD, 'Write the history of life.', PARCH),
    'logo_horizontal_ink_src.svg': horizontal(INK, BRONZE, 'Write the history of life.', '#5E4A22'),
    'logo_horizontal_notag_src.svg': horizontal(GOLD, GOLD),
    'app_icon_src.svg': icon(),
    'app_icon_square_src.svg': icon(square=True),
    'app_icon_small_src.svg': icon(small=True),
    'app_icon_tiny_src.svg': icon(tiny=True),
}
files.update({f'title_{code}_src.svg': title(*t) for code, t in TITLES.items()})
for n, s in files.items():
    open(os.path.join(OUT, n), 'w').write(s)
    import re
    m = re.search(r'viewBox="0 0 (\S+) (\S+)"', s)
    print(n, m.group(1), m.group(2), len(s))
