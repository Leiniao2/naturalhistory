#!/usr/bin/env python3
"""Steam achievements: names, descriptions (10 languages) and icons, for Steamworks.

The ids and what earns them are in Assets/Scripts/Steam/Achievements.cs; this builds the same list
from the same data (ages, factions.json, wonders.json, bioworks.json, GameOptions' sizes and
difficulties), names each one in every language from the game's own translations
(Assets/Resources/Localization) and a template per kind, and draws its icon (256x256 JPEG, a
greyed copy for the locked state) from the game's pictures.

    python3 tools/steam/achievements.py            -> steam/achievements/

Writes:
    steam/achievements/achievements.json   every achievement: id, names and descriptions by Steam language
    steam/achievements/icons/<ID>.jpg, <ID>_locked.jpg
    steam/achievements/README.md           the list as a table (English and Chinese), for review
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "Assets", "Resources")
OUT = os.path.join(ROOT, "steam", "achievements")

AGES = ["Ediacaran", "Cambrian", "Ordovician", "Silurian", "Devonian", "Carboniferous", "Permian",
        "Triassic", "Jurassic", "Cretaceous", "Paleogene", "Neogene", "Quaternary"]
KINDS = [("Wisdom", "Supreme Wisdom"), ("Dominion", "Total Dominion"), ("Wonders", "Living Wonders"), ("Panorama", "Whole Earth")]
SIZES = ["Tiny", "Small", "Medium", "Large", "Huge"]           # GameOptions.MapSizeNames
DIFFS = ["Easy", "Normal", "Hard", "Brutal"]                  # GameOptions.DifficultyNames

# game language code -> Steamworks language name
LANGS = {"en": "english", "zh": "schinese", "ja": "japanese", "ko": "koreana", "de": "german",
         "fr": "french", "es": "spanish", "it": "italian", "pt": "brazilian", "ru": "russian"}

# Per kind: (name, description) templates; {0} is the translated name of the thing
T = {
 "period": {
  "en": ("Survivor: {0}", "Still have animals alive when the {0} ends."),
  "zh": ("幸存者：{0}", "{0}结束时，你仍有动物存活。"),
  "ja": ("生存者：{0}", "{0}の終わりに、まだ動物が生き残っている。"),
  "ko": ("생존자: {0}", "{0}가 끝날 때 동물이 살아남아 있다."),
  "de": ("Überlebt: {0}", "Habe noch lebende Tiere, wenn die Periode {0} endet."),
  "fr": ("Survivant : {0}", "Avoir encore des animaux en vie à la fin de la période : {0}."),
  "es": ("Superviviente: {0}", "Conserva animales vivos al terminar el periodo {0}."),
  "it": ("Sopravvissuto: {0}", "Avere ancora animali vivi alla fine del periodo {0}."),
  "pt": ("Sobrevivente: {0}", "Tenha animais vivos ao final do período {0}."),
  "ru": ("Выживший: {0}", "Сохраните живых животных к концу периода «{0}»."),
 },
 "present": {  # the Quaternary's description: it ends at the present day
  "en": "Reach the present day with animals still alive.",
  "zh": "到达现代时，你仍有动物存活。",
  "ja": "現代に到達したとき、まだ動物が生き残っている。",
  "ko": "현대에 도달했을 때 동물이 살아남아 있다.",
  "de": "Erreiche die Gegenwart mit noch lebenden Tieren.",
  "fr": "Atteindre l'époque actuelle avec des animaux encore en vie.",
  "es": "Llega al presente con animales aún vivos.",
  "it": "Raggiungere il presente con animali ancora vivi.",
  "pt": "Chegue aos dias de hoje com animais ainda vivos.",
  "ru": "Доживите до наших дней, сохранив живых животных.",
 },
 "realm": {
  "en": ("Victory: {0}", "Win a game as the {0}."),
  "zh": ("胜利：{0}", "以{0}赢得一局游戏。"),
  "ja": ("勝利：{0}", "{0}でゲームに勝利する。"),
  "ko": ("승리: {0}", "다음 세력으로 게임에서 승리한다: {0}."),
  "de": ("Sieg: {0}", "Gewinne ein Spiel als {0}."),
  "fr": ("Victoire : {0}", "Gagner une partie avec : {0}."),
  "es": ("Victoria: {0}", "Gana una partida con {0}."),
  "it": ("Vittoria: {0}", "Vinci una partita con {0}."),
  "pt": ("Vitória: {0}", "Vença uma partida com {0}."),
  "ru": ("Победа: {0}", "Победите, играя за: {0}."),
 },
 "win": {
  "en": ("{0}", "Win a game by {0}."),
  "zh": ("{0}", "以{0}赢得一局游戏。"),
  "ja": ("{0}", "{0}でゲームに勝利する。"),
  "ko": ("{0}", "{0} 승리 조건으로 게임에서 이긴다."),
  "de": ("{0}", "Gewinne ein Spiel durch {0}."),
  "fr": ("{0}", "Gagner une partie par {0}."),
  "es": ("{0}", "Gana una partida por {0}."),
  "it": ("{0}", "Vinci una partita per {0}."),
  "pt": ("{0}", "Vença uma partida por {0}."),
  "ru": ("{0}", "Победите по условию «{0}»."),
 },
 "map": {
  "en": ("Victory on a {0} Map", "Win a game on a {0} map."),
  "zh": ("{0}地图胜利", "在{0}地图上赢得一局游戏。"),
  "ja": ("マップ{0}で勝利", "マップサイズ{0}でゲームに勝利する。"),
  "ko": ("{0} 지도 승리", "지도 크기 {0}에서 게임에서 승리한다."),
  "de": ("Sieg auf Karte: {0}", "Gewinne ein Spiel mit Kartengröße {0}."),
  "fr": ("Victoire, carte : {0}", "Gagner une partie avec la taille de carte {0}."),
  "es": ("Victoria en mapa {0}", "Gana una partida con el tamaño de mapa {0}."),
  "it": ("Vittoria su mappa: {0}", "Vinci una partita con dimensione mappa {0}."),
  "pt": ("Vitória em mapa {0}", "Vença uma partida com tamanho de mapa {0}."),
  "ru": ("Победа на карте: {0}", "Победите на карте размера «{0}»."),
 },
 "diff": {
  "en": ("Victory on {0}", "Win a game on {0} difficulty or harder."),
  "zh": ("{0}难度胜利", "在{0}或更高难度下赢得一局游戏。"),
  "ja": ("難易度{0}で勝利", "難易度{0}以上でゲームに勝利する。"),
  "ko": ("{0} 난이도 승리", "{0} 이상의 난이도에서 게임에서 승리한다."),
  "de": ("Sieg auf {0}", "Gewinne ein Spiel auf Schwierigkeit {0} oder höher."),
  "fr": ("Victoire en {0}", "Gagner une partie en difficulté {0} ou supérieure."),
  "es": ("Victoria en {0}", "Gana una partida en dificultad {0} o superior."),
  "it": ("Vittoria a {0}", "Vinci una partita a difficoltà {0} o superiore."),
  "pt": ("Vitória no {0}", "Vença uma partida na dificuldade {0} ou maior."),
  "ru": ("Победа: {0}", "Победите на сложности «{0}» или выше."),
 },
 "wonder": {
  "en": ("{0}", "Bring about the biological wonder {0}."),
  "zh": ("{0}", "达成生物奇观：{0}。"),
  "ja": ("{0}", "生物の奇観を実現する：{0}。"),
  "ko": ("{0}", "생물 경이를 이룬다: {0}."),
  "de": ("{0}", "Erschaffe das biologische Wunder {0}."),
  "fr": ("{0}", "Faire advenir la merveille biologique : {0}."),
  "es": ("{0}", "Haz realidad la maravilla biológica {0}."),
  "it": ("{0}", "Realizza la meraviglia biologica {0}."),
  "pt": ("{0}", "Realize a maravilha biológica {0}."),
  "ru": ("{0}", "Создайте биологическое чудо «{0}»."),
 },
}
# The single ones: (name, description) by language; {n} = how many there are
SINGLE = {
 "WONDER_FIRST": {
  "en": ("First Wonder", "Bring about a biological wonder."),
  "zh": ("第一个奇观", "达成一个生物奇观。"),
  "ja": ("最初の奇観", "生物の奇観を一つ実現する。"),
  "ko": ("첫 번째 경이", "생물 경이 하나를 이룬다."),
  "de": ("Erstes Wunder", "Erschaffe ein biologisches Wunder."),
  "fr": ("Première merveille", "Faire advenir une merveille biologique."),
  "es": ("Primera maravilla", "Haz realidad una maravilla biológica."),
  "it": ("Prima meraviglia", "Realizza una meraviglia biologica."),
  "pt": ("Primeira maravilha", "Realize uma maravilha biológica."),
  "ru": ("Первое чудо", "Создайте биологическое чудо."),
 },
 "WONDER_ALL": {
  "en": ("Every Wonder of Life", "Bring about all {n} biological wonders, over any number of games."),
  "zh": ("生命的全部奇观", "达成全部 {n} 个生物奇观（可分多局完成）。"),
  "ja": ("生命のすべての奇観", "{n}の生物の奇観をすべて実現する（複数のゲームにわたってよい）。"),
  "ko": ("생명의 모든 경이", "생물 경이 {n}개를 모두 이룬다(여러 게임에 걸쳐도 된다)."),
  "de": ("Alle Wunder des Lebens", "Erschaffe alle {n} biologischen Wunder, verteilt auf beliebig viele Spiele."),
  "fr": ("Toutes les merveilles de la vie", "Faire advenir les {n} merveilles biologiques, sur autant de parties que nécessaire."),
  "es": ("Todas las maravillas de la vida", "Haz realidad las {n} maravillas biológicas, en tantas partidas como quieras."),
  "it": ("Tutte le meraviglie della vita", "Realizza tutte le {n} meraviglie biologiche, in quante partite vuoi."),
  "pt": ("Todas as maravilhas da vida", "Realize todas as {n} maravilhas biológicas, em quantas partidas quiser."),
  "ru": ("Все чудеса жизни", "Создайте все {n} биологических чудес — в любом числе партий."),
 },
 "BIOWORK_FIRST": {
  "en": ("Builders", "Build a biowork."),
  "zh": ("建造者", "建造一座生物建筑。"),
  "ja": ("建設者", "生物建造物を一つ建てる。"),
  "ko": ("건축가", "생물 건축물 하나를 짓는다."),
  "de": ("Baumeister", "Errichte einen Biobau."),
  "fr": ("Bâtisseurs", "Construire une bioconstruction."),
  "es": ("Constructores", "Construye una bioconstrucción."),
  "it": ("Costruttori", "Costruisci una biocostruzione."),
  "pt": ("Construtores", "Construa uma bioconstrução."),
  "ru": ("Строители", "Возведите биопостройку."),
 },
 "BIOWORK_ALL": {
  "en": ("Architects of Life", "Build every kind of biowork ({n}), over any number of games."),
  "zh": ("生命的建筑师", "建造全部 {n} 种生物建筑（可分多局完成）。"),
  "ja": ("生命の建築家", "{n}種類の生物建造物をすべて建てる（複数のゲームにわたってよい）。"),
  "ko": ("생명의 건축가", "생물 건축물 {n}종을 모두 짓는다(여러 게임에 걸쳐도 된다)."),
  "de": ("Architekten des Lebens", "Errichte jede Art von Biobau ({n}), verteilt auf beliebig viele Spiele."),
  "fr": ("Architectes du vivant", "Construire chaque type de bioconstruction ({n}), sur autant de parties que nécessaire."),
  "es": ("Arquitectos de la vida", "Construye cada tipo de bioconstrucción ({n}), en tantas partidas como quieras."),
  "it": ("Architetti della vita", "Costruisci ogni tipo di biocostruzione ({n}), in quante partite vuoi."),
  "pt": ("Arquitetos da vida", "Construa todos os tipos de bioconstrução ({n}), em quantas partidas quiser."),
  "ru": ("Зодчие жизни", "Возведите биопостройки всех {n} видов — в любом числе партий."),
 },
 "CONQUER_FIRST": {
  "en": ("Cradle Taken", "Take the cradle of a rival realm."),
  "zh": ("夺取摇篮", "夺取一个对手势力的摇篮。"),
  "ja": ("揺りかごを奪う", "ライバル勢力の揺りかごを奪う。"),
  "ko": ("요람 점령", "경쟁 세력의 요람을 빼앗는다."),
  "de": ("Wiege erobert", "Erobere die Wiege eines rivalisierenden Reichs."),
  "fr": ("Berceau conquis", "Prendre le berceau d'un royaume rival."),
  "es": ("Cuna tomada", "Toma la cuna de un reino rival."),
  "it": ("Culla conquistata", "Conquista la culla di un regno rivale."),
  "pt": ("Berço tomado", "Tome o berço de um reino rival."),
  "ru": ("Колыбель захвачена", "Захватите колыбель соперничающего царства."),
 },
}


def load(name, key):
    with open(os.path.join(RES, "Data", name), encoding="utf-8") as f:
        return json.load(f)[key]


def loc_tables():
    t = {}
    for lang in LANGS:
        if lang == "en":
            continue
        with open(os.path.join(RES, "Localization", f"{lang}.json"), encoding="utf-8") as f:
            t[lang] = {e["k"]: e["v"] for e in json.load(f)["entries"]}
    return t


def ident(prefix, name):
    return prefix + "_" + re.sub(r"[^A-Z0-9]", "_", name.upper())


def build_list():
    L = loc_tables()
    tr = lambda lang, en: en if lang == "en" else L[lang].get(en) or en
    missing = set()

    def named(kind, en_name, extra_desc=None):
        out = {}
        for lang, steam in LANGS.items():
            n, d = T[kind][lang]
            thing = tr(lang, en_name)
            if lang != "en" and thing == en_name:
                missing.add((lang, en_name))
            out[steam] = {"name": n.format(thing), "desc": (extra_desc[lang] if extra_desc else d.format(thing))}
        return out

    def single(key, n=0):
        return {LANGS[lang]: {"name": v[0], "desc": v[1].format(n=n)} for lang, v in SINGLE[key].items()}

    factions = load("factions.json", "factions")
    wonders = load("wonders.json", "wonders")
    works = load("bioworks.json", "bioworks")
    items = []
    for a in AGES:
        items.append({"id": ident("PERIOD", a), "kind": "period", "src": a,
                      "text": named("period", a, T["present"] if a == "Quaternary" else None)})
    for f in factions:
        items.append({"id": ident("REALM", f["id"]), "kind": "realm", "src": f["id"], "color": f["primaryColor"],
                      "text": named("realm", f["displayName"])})
    for k, label in KINDS:
        items.append({"id": ident("WIN", k), "kind": "win", "src": k, "text": named("win", label)})
    for i, s in enumerate(SIZES):
        items.append({"id": ident("MAP", s), "kind": "map", "src": i, "text": named("map", s)})
    for i, d in enumerate(DIFFS):
        items.append({"id": ident("DIFF", d), "kind": "diff", "src": i, "text": named("diff", d)})
    items.append({"id": "WONDER_FIRST", "kind": "wonder_first", "text": single("WONDER_FIRST")})
    for w in wonders:
        items.append({"id": ident("WONDER", w["id"]), "kind": "wonder", "src": w["id"], "text": named("wonder", w["name"])})
    items.append({"id": "WONDER_ALL", "kind": "wonder_all", "text": single("WONDER_ALL", len(wonders))})
    items.append({"id": "BIOWORK_FIRST", "kind": "biowork_first", "text": single("BIOWORK_FIRST")})
    items.append({"id": "BIOWORK_ALL", "kind": "biowork_all", "text": single("BIOWORK_ALL", len(works))})
    items.append({"id": "CONQUER_FIRST", "kind": "conquer", "text": single("CONQUER_FIRST")})
    return items, wonders, works, sorted(missing)


# ---------- Icons ----------

S = 256
NAVY = (22, 30, 44)
GOLD = (201, 168, 92)


def square_crop(im):
    w, h = im.size
    s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))


def framed(im):
    """A gold frame round the square picture."""
    im = im.convert("RGB").resize((S, S), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, S - 1, S - 1], outline=GOLD, width=6)
    d.rectangle([8, 8, S - 9, S - 9], outline=(*GOLD, 128), width=1)
    return im


def on_ground(fg, ground=NAVY, scale=0.84):
    """A round picture (transparent corners) centred on a plain ground."""
    bg = Image.new("RGB", (S, S), ground)
    size = int(S * scale)
    fg = fg.convert("RGBA").resize((size, size), Image.LANCZOS)
    bg.paste(fg, ((S - size) // 2, (S - size) // 2), fg)
    return bg


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def darker(c, k=0.45):
    return tuple(int(v * k) for v in c)


def pips(im, n, total, color=GOLD):
    d = ImageDraw.Draw(im)
    r, gap = 9, 26
    x0 = S // 2 - (total - 1) * gap // 2
    for i in range(total):
        x, y = x0 + i * gap, S - 34
        if i < n:
            d.ellipse([x - r, y - r, x + r, y + r], fill=color)
        else:
            d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=2)
    return im


def collage(paths):
    im = Image.new("RGB", (S, S))
    h = S // 2
    for i, p in enumerate(paths[:4]):
        tile = square_crop(Image.open(p).convert("RGB")).resize((h, h), Image.LANCZOS)
        im.paste(tile, ((i % 2) * h, (i // 2) * h))
    return im


EMBLEM = os.path.join(ROOT, "steam", "logo", "logo_emblem.png")
# the victories: the Font-de-Gaume cave paintings, a fight, a wonder not used elsewhere, the whole world
WIN_PICTURES = {"Wisdom": "UI/MainMenu/font_de_gaume.jpg", "Dominion": "UI/MainMenu/triceratops_tyrannosaurus.jpg",
                "Wonders": "UI/Wonders/great_migration.jpg", "Panorama": "UI/Realms/modern.png"}


def icon(item, wonders, works):
    k, src = item["kind"], item.get("src")
    if k == "period":
        return on_ground(Image.open(os.path.join(RES, "UI", "Periods", f"{src.lower()}.png")), scale=0.9)
    if k == "realm":
        c = hex_rgb(item["color"])
        return on_ground(Image.open(os.path.join(RES, "Emblems", f"{src}.png")), ground=darker(c, 0.35), scale=0.8)
    if k == "win":
        return square_crop(Image.open(os.path.join(RES, WIN_PICTURES[src])))
    if k == "map":
        return pips(on_ground(Image.open(EMBLEM), ground=(46, 70, 58), scale=0.62), src + 1, len(SIZES))
    if k == "diff":
        return pips(on_ground(Image.open(EMBLEM), ground=(92, 40, 36), scale=0.62), src + 1, len(DIFFS))
    if k == "wonder":
        return square_crop(Image.open(os.path.join(RES, "UI", "Wonders", f"{src}.jpg")))
    if k == "wonder_first":
        return square_crop(Image.open(os.path.join(RES, "UI", "Wonders", f"{wonders[0]['id']}.jpg")))
    if k == "wonder_all":
        return collage([os.path.join(RES, "UI", "Wonders", f"{w['id']}.jpg") for w in wonders[:4]])
    if k == "biowork_first":
        return square_crop(Image.open(os.path.join(RES, "UI", "Bioworks", f"{works[8]['id']}.jpg")))  # termite mound
    if k == "biowork_all":
        return collage([os.path.join(RES, "UI", "Bioworks", f"{w['id']}.jpg") for w in (works[2], works[8], works[13], works[11])])
    if k == "conquer":
        return square_crop(Image.open(os.path.join(RES, "UI", "MainMenu", "leaping_laelaps.jpg")))
    raise ValueError(k)


def locked(im):
    g = ImageOps.grayscale(im).convert("RGB")
    return Image.blend(g, Image.new("RGB", g.size, (0, 0, 0)), 0.45)


def main():
    items, wonders, works, missing = build_list()
    os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)
    for it in items:
        im = framed(icon(it, wonders, works))
        im.save(os.path.join(OUT, "icons", f"{it['id']}.jpg"), quality=92)
        locked(im).save(os.path.join(OUT, "icons", f"{it['id']}_locked.jpg"), quality=92)
    data = [{"id": it["id"], "icon": f"icons/{it['id']}.jpg", "icon_locked": f"icons/{it['id']}_locked.jpg", "text": it["text"]} for it in items]
    with open(os.path.join(OUT, "achievements.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("# Steam 成就清单\n\n由 `tools/steam/achievements.py` 生成，不要手改；规则在 `Assets/Scripts/Steam/Achievements.cs`。\n\n")
        f.write(f"共 {len(items)} 个。每个成就的 10 种语言名称和描述在 `achievements.json`，图标在 `icons/`（256×256 JPEG，`_locked` 为未解锁状态）。\n\n")
        f.write("| # | API 名称 | 英文名称 | 英文描述 | 中文名称 | 中文描述 |\n|---|---|---|---|---|---|\n")
        for i, it in enumerate(items, 1):
            en, zh = it["text"]["english"], it["text"]["schinese"]
            f.write(f"| {i} | `{it['id']}` | {en['name']} | {en['desc']} | {zh['name']} | {zh['desc']} |\n")
    print(f"{len(items)} achievements -> {OUT}")
    for lang, en in missing:
        print(f"  no {lang} translation for: {en}", file=sys.stderr)


if __name__ == "__main__":
    main()
