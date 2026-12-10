#!/usr/bin/env python3
"""Range maps for the encyclopedia's realms: Assets/Resources/UI/Realms/<faction id>.png.

Modern realms are cut from Natural Earth countries (1:50m); the continents and oceans of the
past are drawn on the MERDITH2021 plate model as reconstructed by the GPlates Web Service.
See README.md for the sources, the ages and how each realm's area is defined.

    python3 -m venv venv && venv/bin/pip install pillow shapely pyshp pyproj numpy scipy
    venv/bin/python make_maps.py --data <scratch dir> [--fetch] [--only id,id]
"""
import argparse, colorsys, json, math, os, urllib.request, zipfile

import numpy as np
import shapefile
import shapely
from PIL import Image, ImageDraw, ImageFilter
from pyproj import Proj
from scipy.ndimage import gaussian_filter, label as bodies, map_coordinates
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon, box, shape
from shapely.ops import unary_union

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(REPO, "Assets", "Resources", "UI", "Realms")
MODEL = "MERDITH2021"
GWS = "https://gws.gplates.org"
NE = "https://naciscdn.org/naturalearth/50m"

# ---------- style ----------
W, H = 1024, 512          # output size; the globe fills it with a small margin
SS = 2                    # supersampling
OCEAN = (78, 112, 134)
OCEAN_RIM = (52, 76, 94)
SHELF = (112, 144, 158)   # continental crust below sea level (paleo maps)
LAND = (214, 203, 176)
LAND_EDGE = (150, 138, 112)
GRATICULE = (255, 255, 255, 34)


# ---------- data ----------
def fetch(data):
    os.makedirs(os.path.join(data, "gws"), exist_ok=True)
    for kind, name in (("cultural", "ne_50m_admin_0_countries"), ("physical", "ne_50m_land")):
        z = os.path.join(data, name + ".zip")
        if not os.path.exists(z):
            urllib.request.urlretrieve(f"{NE}/{kind}/{name}.zip", z)
        with zipfile.ZipFile(z) as f:
            f.extractall(os.path.join(data, name))
    for t in sorted({c["age"] for c in PALEO.values()} | {0, 100}):
        for layer in ("coastlines", "static_polygons"):
            p = os.path.join(data, "gws", f"{layer}_{t}.json")
            if not os.path.exists(p):
                urllib.request.urlretrieve(f"{GWS}/reconstruct/{layer}/?time={t}&model={MODEL}", p)
        label(data, t)


def points_call(pts, t, reverse):
    """Reconstruct points (lon, lat) to/from time t; returns [(pid, (lon, lat) or None)]."""
    out = []
    for i in range(0, len(pts), 120):
        chunk = pts[i:i + 120]
        q = ",".join(f"{x:.4f},{y:.4f}" for x, y in chunk)
        url = (f"{GWS}/reconstruct/reconstruct_points/?points={q}&time={t}&model={MODEL}"
               f"&fc&return_null_points" + ("&reverse" if reverse else ""))
        feats = json.load(urllib.request.urlopen(url, timeout=180))["features"]
        assert len(feats) == len(chunk)
        for f in feats:
            g = f.get("geometry")
            out.append(((f.get("properties") or {}).get("pid"), g["coordinates"] if g else None))
    return out


def label(data, t):
    """The web service's static polygons carry no properties: give each its plate ID and present-day
    position by reverse-reconstructing a point inside it, and mark it continental if that point
    already existed at 300 Ma (oceanic crust that old is all gone)."""
    p = os.path.join(data, "gws", f"pids_{t}.json")
    if os.path.exists(p) and "old" in (json.load(open(p)) or [{}])[0]:
        return
    feats = json.load(open(os.path.join(data, "gws", f"static_polygons_{t}.json")))["features"]
    reps = []
    for f in feats:
        g = valid(shape(f["geometry"]))
        r = g.representative_point()
        reps.append((r.x, r.y))
    back = points_call(reps, t, True)
    present = [xy if xy else (0.0, 0.0) for _, xy in back]
    then = points_call(present, 300, False) if t < 300 else [(None, xy) for xy in present]
    out = [{"pid": pid, "rep": list(r), "present": xy, "old": bool(xy and old[1] is not None)}
           for (pid, xy), r, old in zip(back, reps, then)]
    json.dump(out, open(p, "w"))


def valid(g):
    return g if g.is_valid else g.buffer(0)


def polys(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    if g.geom_type in ("MultiPolygon", "GeometryCollection"):
        return [p for q in g.geoms for p in polys(q)]
    return []


class Age:
    """One reconstruction: coastlines and plate polygons at t Ma."""

    def __init__(self, data, t):
        d = os.path.join(data, "gws")
        self.t = t
        self.coast = unary_union([valid(shape(f["geometry"])) for f in
                                  json.load(open(f"{d}/coastlines_{t}.json"))["features"]])
        feats = json.load(open(f"{d}/static_polygons_{t}.json"))["features"]
        labels = json.load(open(f"{d}/pids_{t}.json"))
        self.plates = [(lab["pid"], lab["old"], valid(shape(f["geometry"])), lab["present"])
                       for f, lab in zip(feats, labels)]
        self.crust = unary_union([g for _, old, g, _ in self.plates if old])

    def plate_crust(self, test):
        """Continental crust of the plates for which test(pid, present-day lon/lat) holds."""
        return unary_union([g for pid, old, g, pr in self.plates if old and pid is not None and test(pid, pr)])


# ---------- the projection: Robinson, the globe turned to centre (lon0, lat0) ----------
def xyz(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def lonlat(v):
    return np.degrees(np.arctan2(v[..., 1], v[..., 0])), np.degrees(np.arcsin(np.clip(v[..., 2], -1, 1)))


def turn(lon0, lat0):
    """The rotation that brings (lon0, lat0) to (0, 0)."""
    a, b = math.radians(lon0), math.radians(lat0)
    rz = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    return ry @ rz


class Map:
    """A Robinson map of the whole globe, turned so (lon0, lat0) is at its centre (lat0 = 0: an
    ordinary map with central meridian lon0). Drawn per pixel: each pixel's place on the globe is
    found once, and a layer is the pixels inside a geometry, so nothing has to be cut at the edge."""

    def __init__(self, lon0, lat0=0.0):
        self.lon0, self.lat0 = lon0, lat0
        self.R = turn(lon0, lat0)
        self.robin = Proj(proj="robin", lon_0=0, ellps="WGS84")
        xmax, ymax = abs(self.robin(179.9999, 0)[0]), abs(self.robin(0, 90)[1])
        self.scale = min((W - 12) / (2 * xmax), (H - 6) / (2 * ymax)) * SS
        self.img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        # the globe's outline and the pixels inside it
        lats = np.linspace(-90, 90, 181)
        rim = [self.robin(-179.9999, la) for la in lats] + [self.robin(179.9999, la) for la in lats[::-1]]
        self.rim = [self.px(x, y) for x, y in rim]
        g = Image.new("L", self.img.size, 0)
        ImageDraw.Draw(g).polygon(self.rim, fill=255)
        self.globe_mask = g
        inside = np.asarray(g) > 0
        py, px = np.nonzero(inside)
        self.inside = (py, px)
        mx = (px + 0.5 - W * SS / 2) / self.scale
        my = (H * SS / 2 - (py + 0.5)) / self.scale
        rl, rp = self.robin(mx, my, inverse=True)
        rl, rp = np.nan_to_num(np.clip(rl, -180, 180)), np.nan_to_num(np.clip(rp, -90, 90))
        self.lon, self.lat = lonlat(xyz(rl, rp) @ self.R)        # back to the globe's own frame

    def px(self, x, y):
        return (W * SS / 2 + x * self.scale, H * SS / 2 - y * self.scale)

    def forward(self, lon, lat):
        """Pixel positions of points on the globe."""
        rl, rp = lonlat(xyz(np.asarray(lon, float), np.asarray(lat, float)) @ self.R.T)
        x, y = self.robin(np.clip(rl, -179.9999, 179.9999), rp)
        return np.column_stack(self.px(np.asarray(x), np.asarray(y))), rl

    def layer(self, values):
        """A mask from per-pixel values in 0..1 (pixels inside the globe)."""
        a = np.zeros(self.img.size[::-1], np.uint8)
        a[self.inside] = np.clip(np.asarray(values, float) * 255, 0, 255).astype(np.uint8)
        return Image.fromarray(a, "L")

    def mask(self, g):
        if g is None or g.is_empty:
            return self.layer(np.zeros(len(self.lon)))
        shapely.prepare(g)
        return self.layer(shapely.contains_xy(g, self.lon, self.lat))

    def field(self, f):
        """A mask from a field on the 0.5 degree grid (see Grid)."""
        return self.layer(GRID.sample(f, self.lon, self.lat))

    def fill(self, m, colour, alpha=255):
        layer = Image.new("RGBA", self.img.size, tuple(colour[:3]) + (255,))
        self.img.paste(layer, (0, 0), Image.eval(m, lambda v: v * alpha // 255))

    def edge(self, m, colour, width=3):
        ring = Image.composite(Image.new("L", m.size, 0), m.filter(ImageFilter.MaxFilter(width)), m)
        self.fill(ring, colour)

    def globe(self):
        self.fill(self.globe_mask, OCEAN)
        grat = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(grat)
        lines = [([lon] * 181, np.linspace(-90, 90, 181)) for lon in range(-180, 180, 30)]
        lines += [(np.linspace(-180, 180, 361), [lat] * 361) for lat in range(-60, 61, 30)]
        for lo, la in lines:
            pts, rl = self.forward(lo, la)
            run = [tuple(pts[0])]
            for i in range(1, len(pts)):
                if abs(rl[i] - rl[i - 1]) > 90:      # across the map's edge
                    if len(run) > 1:
                        d.line(run, fill=GRATICULE, width=SS)
                    run = []
                run.append(tuple(pts[i]))
            if len(run) > 1:
                d.line(run, fill=GRATICULE, width=SS)
        self.img.alpha_composite(grat)

    def dots(self, g, colour, outline, r=3):
        """Islands too small to see, marked with a dot."""
        d = ImageDraw.Draw(self.img)
        for p in polys(g):
            c = p.centroid
            (x, y), = self.forward([c.x], [c.y])[0]
            R = r * SS
            d.ellipse((x - R, y - R, x + R, y + R), fill=tuple(colour) + (255,), outline=tuple(outline) + (255,),
                      width=SS)

    def save(self, path):
        self.edge(self.globe_mask, OCEAN_RIM, 5)
        self.img.resize((W, H), Image.LANCZOS).save(path, optimize=True)
        print("wrote", os.path.relpath(path, REPO))


class Grid:
    """Fields on a 0.5 degree grid of the globe, for the seas."""

    def __init__(self, step=0.5):
        self.step = step
        self.lons = np.arange(-180, 180, step) + step / 2
        self.lats = np.arange(-90, 90, step) + step / 2
        lo, la = np.meshgrid(self.lons, self.lats)
        self.lon, self.lat = lo.ravel(), la.ravel()
        self.v = xyz(self.lon, self.lat)

    def sample(self, f, lon, lat):
        f = np.asarray(f).reshape(len(self.lats), len(self.lons))
        i = (np.asarray(lat) + 90) / self.step - 0.5
        j = (np.asarray(lon) + 180) / self.step - 0.5
        return map_coordinates(np.pad(f, ((0, 0), (1, 1)), mode="wrap"), [i, j + 1], order=1, mode="nearest")

    def blur(self, f, deg):
        f = np.asarray(f).reshape(len(self.lats), len(self.lons))
        return gaussian_filter(f, deg / self.step, mode=("nearest", "wrap")).ravel()


GRID = Grid()


def arc(chord):
    return np.degrees(2 * np.arcsin(np.clip(chord / 2, 0, 1)))


def shore(g, step=0.25):
    """Points along the shores of g on the globe (not the cuts at the date line or the poles)."""
    pts = []
    for p in polys(g):
        for ring in [p.exterior, *p.interiors]:
            c = shapely.get_coordinates(shapely.segmentize(ring, step))
            pts.append(c[(np.abs(c[:, 0]) < 179.9) & (np.abs(c[:, 1]) < 89.9)])
    c = np.concatenate(pts) if pts else np.zeros((0, 2))
    return xyz(c[:, 0], c[:, 1])


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def between(a, b, reach, landg, close, one=False):
    """How much each grid point lies in the sea between a and b: in a gulf or seaway of the land
    (inside its closing of `close` degrees, see open_ocean) and within `reach` degrees of both
    shores. It follows the coasts on both sides and fades out where the sea opens to the wider
    ocean (wider than twice `close`) and beyond `reach`. one: only its largest open body."""
    da = arc(cKDTree(shore(a)).query(GRID.v)[0])
    db = arc(cKDTree(shore(b)).query(GRID.v)[0])
    near = 1 - smooth(0.6 * reach, reach, np.maximum(da, db))
    f = (1 - open_ocean(landg, close)) * near
    if one:
        shapely.prepare(landg)
        # open sea only: bodies touching only along a coast or across land count apart
        f = main_body(f, (np.minimum(da, db) > 3) & ~shapely.contains_xy(landg, GRID.lon, GRID.lat))
    return GRID.blur(f, 1.0)


def main_body(f, offshore, cut=0.5):
    """The field's largest connected body only (stray inlets elsewhere dropped), softly."""
    g = np.asarray(f).reshape(len(GRID.lats), len(GRID.lons))
    parts, n = bodies((g > cut) & offshore.reshape(g.shape))
    if n <= 1:
        return f
    sizes = np.bincount(parts.ravel())[1:]
    # grown back over the coastal strip left out of the bodies
    keep = gaussian_filter((parts == 1 + int(np.argmax(sizes))).astype(float), 8, mode=("nearest", "wrap"))
    return (g * np.clip(keep * 3, 0, 1)).ravel()


def open_ocean(landg, close=25, soft=5):
    """The open ocean: the sea outside the land once its gulfs are closed (a morphological closing
    of `close` degrees on the globe fills the Tethys and the seas among the drifting blocks),
    fading over a few `soft` degrees across their mouths."""
    shapely.prepare(landg)
    on = shapely.contains_xy(landg, GRID.lon, GRID.lat)
    d = np.where(on, 0, arc(cKDTree(shore(landg)).query(GRID.v)[0]))
    near = d <= close
    # how far the closing reaches beyond the plain buffer of the coast: nothing off a straight
    # or convex coast, much in a gulf
    s = np.zeros(len(d))
    s[near] = arc(cKDTree(GRID.v[~near]).query(GRID.v[near])[0])
    return np.where(near, 1 - smooth(1, 1 + 2 * soft, s + d - close), 1.0)


def centre(f):
    """The weighted centre of a field, as (lon, lat)."""
    w = np.asarray(f) * np.cos(np.radians(GRID.lat))
    v = (GRID.v * w[:, None]).sum(0)
    lon, lat = lonlat(v / np.linalg.norm(v))
    return float(lon), float(lat)


def centre_of(g):
    pts = [(p.representative_point(), p.area) for p in polys(g)]
    v = sum(xyz(p.x, p.y) * a for p, a in pts)
    lon, lat = lonlat(v / np.linalg.norm(v))
    return float(lon), float(lat)


def view(lon, lat, polar=60):
    """Centred on the realm's meridian; turned towards it too if it lies beyond `polar` degrees."""
    lon0 = round(lon / 5) * 5
    return Map(lon0, round(lat / 5) * 5 if abs(lat) > polar else 0)


# ---------- colours ----------
def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def lum(c):
    return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255


def dist(a, b):
    return math.dist(a[:3], b[:3])


def outline_of(c):
    # a darker rim, or a lighter one for the dark colours
    return mix(c, (255, 255, 255), 0.55) if lum(c) < 0.33 else mix(c, (0, 0, 0), 0.5)


SEA_ALPHA = 0.8


def readable(c, sea, secondary=None):
    """The faction's colour made to stand out from the ocean and the land, its hue kept: light and
    translucent for seas, at least mid-light for land. A colour without hue takes its secondary's."""
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in c))
    if s < 0.06 and secondary:
        h, s = colorsys.rgb_to_hls(*(x / 255 for x in secondary))[0], 0.4
    s = max(s, 0.45)
    target = min(max(l, 0.62), 0.74) if sea else max(l, 0.42)
    best = None
    for L in np.arange(0.30, 0.86, 0.02):
        rgb = tuple(int(round(x * 255)) for x in colorsys.hls_to_rgb(h, L, s))
        seen = mix(OCEAN, rgb, SEA_ALPHA) if sea else rgb
        if dist(seen, OCEAN) >= 75 and (sea or dist(rgb, LAND) >= 75):
            if best is None or abs(L - target) < abs(best[0] - target):
                best = (L, rgb)
    return best[1] if best else tuple(int(round(x * 255)) for x in colorsys.hls_to_rgb(h, target, s))


# ---------- modern realms (Natural Earth) ----------
def P(*pts):
    return Polygon(pts)


# Neotropic lowlands and Cape region of Mexico, southern Florida (Nearctic north of it)
NEO_NORTH = P((-125, 5), (-111, 22.4), (-110.3, 24.3), (-109.2, 24.0), (-109.0, 26.8), (-108.3, 27.4),
              (-106, 24), (-104.5, 21.5), (-103, 19.6), (-100, 19.3), (-98.5, 19.4), (-97.8, 20.8),
              (-98.6, 22.5), (-98.5, 24.5), (-97.3, 25.9), (-96, 26.0), (-75, 26.0), (-75, 5))
HAWAII = box(-179, 15, -150, 30)
# Indomalaya south of the Kirthar-Sulaiman ranges, the Himalaya, the Hengduan Shan and the
# Qinling-Huai line (Palearctic north of it)
INDOMALAYA = P((61, 20), (66.5, 24.8), (67.3, 26.5), (68.2, 28.2), (69.5, 29.5), (70.3, 31.5), (71.0, 33.0),
               (71.8, 34.3), (73.3, 34.0), (74.5, 33.5), (75.8, 32.8), (77.0, 32.3), (78.5, 31.0), (80, 30.2),
               (81.5, 29.8), (83.5, 29.0), (85.5, 28.2), (88, 27.9), (92, 27.9), (94, 28.6), (96, 28.9),
               (97.8, 28.3), (98.8, 27.0), (100, 26.8), (101.5, 28.5), (102.6, 30.2), (103.5, 31.2), (105, 32.5),
               (107, 33.4), (109, 33.6), (111, 33.3), (113, 32.7), (115, 32.4), (117, 32.6), (119, 32.6),
               (121, 32.4), (124, 31.5), (124, 18), (100, -15), (60, -15))
# Afrotropic south of the Sahara
SAHEL = P((-30, 17), (0, 17), (10, 17), (20, 16.5), (24, 16), (30, 16), (34, 16.5), (37.5, 18.5), (39, 19),
          (60, 19), (60, -40), (-30, -40))
# southwestern Arabia and Dhofar
SOUTH_ARABIA = P((38, 22), (40.5, 20.5), (42.5, 18.5), (44, 17.6), (46.5, 17.3), (50, 17.5), (52, 17.5),
                 (54, 17.4), (56, 18.0), (57, 18.5), (60, 18.5), (60, 10), (38, 10))
# east of Wallace's Line: Lombok, Sulawesi and the islands beyond
WALLACEA = P((115.7, -12), (115.7, -8.2), (116.5, -6.5), (117.6, -4.5), (118.6, -2.5), (119, 0), (119.6, 1.5),
             (120.5, 3.5), (125, 4.5), (127.5, 5.5), (130, 10), (160, 10), (160, -12))
SUBANTARCTIC = box(-180, -90, 180, -45)

N_AFRICA_PA = {"MAR", "SAH", "DZA", "TUN", "LBY", "EGY"}
IM_SOUTH_ASIA = {"IND", "LKA", "BGD", "MDV", "IOT", "IOA"}
IM_EAST_ASIA = {"TWN", "HKG", "MAC"}


def modern_pieces(a3, cont, sub, g):
    """(realm, geometry) pieces of one Natural Earth country."""
    def split(region, inside, outside):
        return [(inside, g.intersection(region)), (outside, g.difference(region))]

    if a3 in ("USA",):
        haw = g.intersection(HAWAII)
        rest = g.difference(HAWAII)
        return [("oceanian", haw), ("neotropic", rest.intersection(NEO_NORTH)), ("nearctic", rest.difference(NEO_NORTH))]
    if a3 == "MEX":
        return split(NEO_NORTH, "neotropic", "nearctic")
    if a3 in ("CHN", "PAK", "NPL", "BTN"):
        return split(INDOMALAYA, "oriental", "palearctic")
    if a3 in ("MRT", "MLI", "NER", "TCD", "SDN"):
        return split(SAHEL, "afrotropic", "palearctic")
    if a3 in ("SAU", "YEM", "OMN"):
        return split(SOUTH_ARABIA, "afrotropic", "palearctic")
    if a3 == "IDN":
        return split(WALLACEA, "australasia", "oriental")
    if a3 == "FRA":
        west, south = box(-180, -90, -30, 90), box(40, -40, 60, -10)
        return [("neotropic", g.intersection(west)), ("afrotropic", g.intersection(south)),
                ("palearctic", g.difference(west).difference(south))]
    if a3 == "NLD":
        return split(box(-180, -90, -30, 90), "neotropic", "palearctic")
    if a3 in ("NOR", "ZAF", "AUS", "NZL"):   # Bouvet, Prince Edward, Macquarie, Auckland and Campbell Is.
        home = {"NOR": "palearctic", "ZAF": "afrotropic"}.get(a3, "australasia")
        return split(box(-180, -90, 180, -48) if a3 == "NZL" else SUBANTARCTIC, "antarctic", home)  # not Stewart I.
    if a3 == "SHN":
        return split(box(-180, -90, 180, -30), "antarctic", "afrotropic")
    if a3 == "ATF":
        return split(box(-180, -90, 180, -35), "antarctic", "afrotropic")
    if a3 == "CHL":
        return split(box(-112, -30, -105, -25), "oceanian", "neotropic")  # Rapa Nui
    if a3 == "JPN":
        return split(box(139, 20, 143, 28), "oceanian", "palearctic")     # Ogasawara
    if a3 == "FJI":
        return [("oceanian", g)]
    if a3 == "TLS":
        return [("australasia", g)]
    if a3 in N_AFRICA_PA:
        return [("palearctic", g)]
    if a3 in IM_SOUTH_ASIA or a3 in IM_EAST_ASIA:
        return [("oriental", g)]
    if a3 in ("SGS", "HMD", "ATA"):
        return [("antarctic", g)]
    if a3 in ("SYC", "MUS"):
        return [("afrotropic", g)]
    realm = {
        "Europe": "palearctic", "Africa": "afrotropic", "South America": "neotropic", "Antarctica": "antarctic",
    }.get(cont)
    if realm:
        return [(realm, g)]
    realm = {
        "Northern America": "nearctic", "Caribbean": "neotropic", "Central America": "neotropic",
        "Western Asia": "palearctic", "Central Asia": "palearctic", "Eastern Asia": "palearctic",
        "Southern Asia": "palearctic", "South-Eastern Asia": "oriental",
        "Australia and New Zealand": "australasia", "Melanesia": "australasia",
        "Micronesia": "oceanian", "Polynesia": "oceanian",
    }.get(sub)
    if realm:
        return [(realm, g)]
    raise ValueError(f"no realm for {a3} {cont} {sub}")


def modern_realms(data):
    r = shapefile.Reader(os.path.join(data, "ne_50m_admin_0_countries", "ne_50m_admin_0_countries.shp"))
    pieces = {}
    for s, rec in zip(r.shapes(), r.records()):
        d = rec.as_dict()
        g = valid(shape(s.__geo_interface__))
        for realm, piece in modern_pieces(d["ADM0_A3"], d["CONTINENT"], d["SUBREGION"], g):
            if not piece.is_empty:
                pieces.setdefault(realm, []).append(piece)
    return {k: unary_union(v) for k, v in pieces.items()}


def land(data):
    r = shapefile.Reader(os.path.join(data, "ne_50m_land", "ne_50m_land.shp"))
    return unary_union([valid(shape(s.__geo_interface__)) for s in r.shapes()])


# Zealandia's continental crust (MERDITH2021 plates that existed at 100 Ma, before the Tasman
# Sea opened, found in their present-day positions) and the Norfolk Ridge-New Caledonia-Northland
# arm, which the model does not carry that far back (traced from Mortimer et al. 2017)
ZEALANDIA_PIDS = {813, 833, 868, 869, 883, 884, 885, 886}
NORFOLK_ARM = P((163.5, -19.5), (165, -19.3), (168.5, -22.5), (169.8, -26), (172.5, -31), (175, -34.2),
                (178.8, -37.5), (178.5, -40.2), (176, -42), (173.5, -40.5), (171.8, -37), (169.8, -34),
                (167, -29.5), (165.3, -25.5), (162.8, -21.5))


def zealandia_crust(data):
    d = os.path.join(data, "gws")
    now = [valid(shape(f["geometry"])) for f in json.load(open(f"{d}/static_polygons_0.json"))["features"]]
    tree = shapely.STRtree(now)
    out = []
    for lab in json.load(open(f"{d}/pids_100.json")):
        if lab["pid"] in ZEALANDIA_PIDS and lab["present"]:
            pt = Point(lab["present"])
            for i in tree.query(pt):
                if now[i].contains(pt):
                    out.append(now[i])
    return unary_union(out + [NORFOLK_ARM])


def render_modern(fid, colour, realms, landg, lon0=10, zealandia=None, all_realms=None):
    m = Map(lon0)
    m.globe()
    if zealandia is not None:
        # the sunken continent plain in the light colour, the land above the sea in the strong one
        sunk, strong = colour
        zm = m.mask(zealandia)
        m.fill(zm, sunk, int(255 * 0.9))
        m.edge(zm, mix(sunk, (0, 0, 0), 0.35), 3)
        colour = strong
    L = m.mask(landg)
    m.fill(L, LAND)
    m.edge(L, LAND_EDGE, 3)
    group = all_realms if all_realms else {fid: colour}
    for rid, c in group.items():
        g = realms[rid]
        if zealandia is not None:
            g = g.intersection(zealandia.buffer(0.5))
        rm = m.mask(g)
        m.fill(rm, c)
        m.edge(rm, outline_of(c), 3)
        if rid == "oceanian":
            m.dots(g, c, outline_of(c), 3)
        elif rid == "antarctic":   # the sub-Antarctic islands
            m.dots(g.difference(box(-180, -90, 180, -60)), c, outline_of(c), 3)
    return m


# ---------- the past (GPlates, MERDITH2021) ----------
def first(pid):
    return int(str(pid)[0])


def p2(pid):
    return str(pid)[:2]


LAURENTIA = {101, 102, 107, 121, 303, 318}               # N America craton, Greenland, Baffin, Arctic islands, NW Scotland, Rockall
AVALONIA = {184, 185, 315}                               # E Newfoundland-Nova Scotia (Avalon/Meguma), Carolinia, England-Wales-Belgium
BALTICA = {302, 330}                                     # East European craton, Denmark-southern Sweden margin
NORWAY_SVALBARD = {301, 309, 311}                        # Caledonian slivers that sit beside Greenland in the model
SIBERIA = {401, 4012}
KAZAKH = {458, 459, 460, 461, 465, 466, 467, 468, 4591, 4592, 4593, 4601, 4602, 4661, 4662, 4671, 4672, 4673}
AMURIA = {4100, 4101, 430, 453, 454, 455}                # Mongolia, Bureya-Jiamusi-Khanka
PERI_GONDWANA_EUROPE = {304, 305, 306, 319, 322, 323, 329, 374, 375, 3061, 3062, 3063, 3201, 3202, 3203,
                        3222, 3223, 3307, 3323}         # Iberia, Armorica, Bohemia, Italy and the Mediterranean blocks
CIMMERIA = {505, 506, 50601, 50602, 522, 525, 526, 520, 521, 580, 590, 591}
AZANIA_INDIA = {501, 502, 5011, 5014, 5021, 5032, 5034, 702, 77021, 77022, 77023}
EAST_ANTARCTICA = {802, 803, 8031}


def gondwana(pid, pr):
    s = str(pid)
    if s.startswith("59"):          # Arabian-Nubian shield
        return True
    if pid in CIMMERIA:
        return False
    return first(pid) in (2, 5, 7, 8)


def cathaysia(pid, pr):
    # North China, South China, Indochina (with Hainan); not Sibumasu (603) or Qiangtang (606)
    return p2(pid) == "60" and pid not in (603, 606)


def laurasia(pid, pr):
    if pid in CIMMERIA or pid in {457, 456, 4561, 606, 616, 61601, 61602}:
        return True             # Cimmerian blocks and Tibet, docked with Asia by the Jurassic
    if first(pid) not in (1, 3, 4, 6):
        return False
    return pr is not None and pr[1] > -6     # not the Banda arc and New Guinea terranes


def laurentia(pid, pr): return pid in LAURENTIA
def avalonia(pid, pr): return pid in AVALONIA
def baltica(pid, pr): return pid in BALTICA
def siberia(pid, pr): return pid in SIBERIA
def euramerica(pid, pr): return pid in LAURENTIA | AVALONIA | BALTICA | NORWAY_SVALBARD
def rheic_south(pid, pr): return gondwana(pid, pr) or pid in PERI_GONDWANA_EUROPE or pid == 109
def ural_west(pid, pr): return pid in BALTICA | {301}
def ural_east(pid, pr): return pid in SIBERIA | KAZAKH
def mo_north(pid, pr): return pid in SIBERIA
def mo_south(pid, pr): return pid in AMURIA | {601, 6013}
def moz_west(pid, pr): return first(pid) == 7 and pid not in AZANIA_INDIA
def moz_east(pid, pr): return pid in AZANIA_INDIA | EAST_ANTARCTICA


# age (Ma); land: the realm's plates; between: an ocean between two groups of plates;
# outside: the world ocean around the largest landmass, but its gulf between Laurasia and Gondwana
PALEO = {
    "laurentia":     dict(age=470, land=laurentia),
    "baltica":       dict(age=470, land=baltica),
    "avalonia":      dict(age=460, land=avalonia),
    "siberia":       dict(age=500, land=siberia),
    "cathaysia":     dict(age=300, land=cathaysia),
    "gondwana":      dict(age=500, land=gondwana),
    "euramerica":    dict(age=380, land=euramerica),
    "pangaea":       dict(age=250, land="largest"),
    "laurasia":      dict(age=150, land=laurasia, one=True),
    "tethys":        dict(age=180, between=(laurasia, gondwana), reach=40, close=30),
    "panthalassa":   dict(age=250, outside=True),
    "iapetus":       dict(age=470, between=(laurentia, lambda p, r: baltica(p, r) or avalonia(p, r)), reach=45, close=30),
    "rheic":         dict(age=400, between=(euramerica, rheic_south), reach=30, close=20),
    "ural":          dict(age=380, between=(ural_west, ural_east), reach=30, close=20),
    "mozambique":    dict(age=650, between=(moz_west, moz_east), reach=35, close=25),
    "mongolokhotsk": dict(age=200, between=(mo_north, mo_south), reach=30, close=20),
}


def largest(g):
    return max(polys(g.buffer(0.3)), key=lambda p: p.area).buffer(-0.3)


def render_paleo(fid, colour, cfg, ages):
    t = cfg["age"]
    A = ages.setdefault(t, Age(DATA, t))
    land = unary_union([A.coast, A.crust])
    realm = sea = None
    if cfg.get("land") == "largest":
        realm = largest(A.crust)
    elif "land" in cfg:
        realm = A.plate_crust(cfg["land"])
        if cfg.get("one"):
            realm = largest(realm)
    if "between" in cfg:
        sea = between(*(A.plate_crust(f) for f in cfg["between"]), cfg["reach"], land, cfg["close"])
        m = view(*centre(sea), polar=45)
    elif cfg.get("outside"):
        # all the sea but the Tethys gulf between Pangaea's northern and southern halves
        sea = 1 - between(A.plate_crust(laurasia), A.plate_crust(gondwana), 40, land, 25, one=True)
        m = view(centre_of(largest(A.crust))[0], 0)    # around Pangaea
    else:
        m = view(*centre_of(realm))
    m.globe()
    if sea is not None:
        c = readable(colour, True)
        m.fill(m.field(sea), c, int(255 * SEA_ALPHA))  # no rim: it fades out to the open ocean
    m.fill(m.mask(A.crust), SHELF)
    if realm is not None:
        c = readable(colour, False)
        m.fill(m.mask(realm), mix(SHELF, c, 0.5))
    L = m.mask(A.coast)
    m.fill(L, LAND)
    m.edge(L, LAND_EDGE, 3)
    if realm is not None:
        m.fill(m.mask(realm.intersection(A.coast)), c)
        m.edge(m.mask(realm), outline_of(c), 3)
    return m


DATA = None


def main():
    global DATA
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="scratch directory for the downloaded data")
    ap.add_argument("--fetch", action="store_true", help="download Natural Earth and GPlates data first")
    ap.add_argument("--only", default="", help="comma-separated faction ids (and 'modern')")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    DATA = args.data
    if args.fetch:
        fetch(args.data)
    os.makedirs(args.out, exist_ok=True)
    factions = json.load(open(os.path.join(REPO, "Assets", "Resources", "Data", "factions.json")))["factions"]
    colours = {f["id"]: hexrgb(f["primaryColor"]) for f in factions}
    secondary = {f["id"]: hexrgb(f["secondaryColor"]) for f in factions if f.get("secondaryColor")}
    only = set(filter(None, args.only.split(",")))
    realms = landg = None
    ages = {}
    modern = ["palearctic", "nearctic", "oriental", "afrotropic", "neotropic", "australasia", "oceanian", "antarctic"]
    for f in factions:
        fid = f["id"]
        if only and fid not in only:
            continue
        c = colours[fid]
        if fid in PALEO:
            m = render_paleo(fid, c, PALEO[fid], ages)
        else:
            if realms is None:
                realms, landg = modern_realms(args.data), land(args.data)
            if fid == "zealandia":
                realms["zealandia"] = unary_union([realms["australasia"], realms["antarctic"]])
                pair = (readable(c, True, secondary.get(fid)), readable(c, False, secondary.get(fid)))
                m = render_modern(fid, pair, realms, landg, lon0=150, zealandia=zealandia_crust(args.data))
            else:
                m = render_modern(fid, c, realms, landg, lon0=-170 if fid == "oceanian" else 10)
        m.save(os.path.join(args.out, f"{fid}.png"))
    if not only or "modern" in only:
        if realms is None:
            realms, landg = modern_realms(args.data), land(args.data)
        m = render_modern("modern", None, realms, landg, all_realms={k: colours[k] for k in modern})
        m.save(os.path.join(args.out, "modern.png"))


if __name__ == "__main__":
    main()
