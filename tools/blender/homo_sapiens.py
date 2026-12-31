"""
Procedural modern human (Homo sapiens, Late Pleistocene to today) for map colonies.

A tall, slender human with long legs, a high, rounded skull over a small flat face, a faint
brow, a small projecting nose and a chin. Shown walking upright, with dark hair, brown skin
and a hide wrap round the waist. Built with nh_neo_hominin.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_sapiens.py -- [--female] [--rest] [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/HomoSapiens.fbx
  --female  the woman (HomoSapiensFemale.fbx, species.json femaleModel)
  --rest    the resting pose: seated on the ground knapping a flint core with a hammerstone
            (HomoSapiensRest.fbx / HomoSapiensFemaleRest.fbx; not leg-animated), the same
            sit_knap pose nh_neo_hominin.py built for the Neanderthal (homo_neanderthalensis.py
            --rest) - this is the generic, opt-in part of the shared builder, so any human_body
            Spec can use it. Build with --lods --bake --map-size 1024 like the walker.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402

import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_hominin as q  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

# ---------------------------------------------------------------- a modelled human head
# The shared builder's face (stacked ellipsoids, tube nose, almond eyes looking sideways, a lump
# beard) read as a cartoon. Here the head is one smooth metaball surface built from facial
# landmarks of a real adult head (metres, for a 1.72 m man; x right, -y forward, z up, origin at
# the builder's cranium centre hc, about brow height between the ears): glabella 9.5 cm ahead,
# eyes 2.5 cm below it and 6.4 cm apart, nose tip 7 cm below the brow, chin 13 cm below hc.
# The shape follows the Spec (brow, midface, chin, vault, nose, beard), so the Neanderthal uses
# it too (homo_neanderthalensis.py). Joined in through the builder's human_eyes hook.
REF_HR = 0.1066   # the builder's cranium radius (0.062 x 1.72 m) these numbers are measured for
TS, TH, TL, TN = (0, 1, 0), (1, 0, 0), (0, 0, 1), (1, 1, 0)   # tags: skin, hair, lips, nostrils


def _metaball(elems, res, max_tris):
    import australopithecus_afarensis as A   # its metaball polygoniser (read-only use)
    return A.metaball_mesh(elems, res, max_tris)


def face_elements(s):
    """[(centre, semi-axes, tag, euler or None, negative)] in REF units for the Spec."""
    mf, br, ch, nz, v, bd = s.midface, s.brow, s.chin, max(s.nose, 0.5), s.vault, s.beard
    fy = -0.012 * mf                       # the Neanderthal midface pulled forward
    E = []

    def e(c, ax, tag, rot=None, neg=False):
        E.append((c, ax, tag, rot, neg))

    def pair(c, ax, tag, rot=None, neg=False):
        for sx in (-1, 1):
            r = None if rot is None else (rot[0], sx * rot[1], sx * rot[2])
            e((sx * c[0], c[1], c[2]), ax, tag, r, neg)

    # braincase (under the builder's hair cap): high and round, or long and low
    e((0, 0.006, 0.012 * v), (0.073, 0.096 + 0.012 * (1 - v), 0.072 + 0.016 * v), TH)
    e((0, 0.060, -0.030), (0.058, 0.040, 0.050), TH)                                   # occiput / nape
    # forehead: steep and high (sapiens) or low and sloping behind the brow (Neanderthal)
    e((0, -0.064 + 0.012 * (1 - v), 0.018 * v), (0.058, 0.036, 0.034 + 0.016 * v), TS)
    pair((0.056, -0.036, -0.004), (0.018, 0.034, 0.034), TS)                           # temples
    # brow: a faint bar (sapiens), or a heavy double arch over each orbit (Neanderthal)
    e((0, -0.084 + fy * 0.5, -0.010), (0.046, 0.016 + 0.006 * br, 0.010 + 0.006 * br), TS)
    if br > 0.4:
        pair((0.026, -0.090 + fy * 0.6, -0.010), (0.026, 0.014 + 0.008 * br, 0.012 + 0.006 * br), TS)
    # midface core, cheekbones, cheeks
    e((0, -0.058 + fy * 0.6, -0.046), (0.050, 0.038, 0.036), TS)
    pair((0.044, -0.064 + fy * 0.4, -0.042), (0.017, 0.020, 0.014), TS)                # zygomatic
    pair((0.036, -0.066 + fy * 0.7, -0.056), (0.016, 0.018, 0.018), TS)                # cheek
    # nose: bridge from between the eyes, a rounded tip and two alae
    e((0, -0.096 + fy, -0.040), (0.0085, 0.013, 0.024 * (0.8 + 0.2 * nz)), TS, (math.radians(-28), 0, 0))
    e((0, -0.112 + fy - 0.006 * (nz - 1), -0.063), (0.0105 * nz ** 0.5, 0.011 * nz ** 0.6, 0.0105 * nz ** 0.5), TS)
    pair((0.0125 * nz ** 0.6, -0.101 + fy, -0.068), (0.0078 * nz ** 0.5, 0.009, 0.0075), TS)
    # mouth region: philtrum and upper lip, lips, the mandible and chin
    e((0, -0.082 + fy * 0.8, -0.081), (0.024, 0.016, 0.011), TS)
    e((0, -0.0955 + fy * 0.8, -0.0875), (0.0170, 0.0058, 0.0046), TL)
    pair((0.011, -0.0925 + fy * 0.8, -0.0880), (0.0092, 0.0050, 0.0040), TL)
    e((0, -0.093 + fy * 0.7, -0.0965), (0.0160, 0.0068, 0.0056), TL)
    e((0, -0.060 + fy * 0.4, -0.098), (0.043, 0.036, 0.023), TS)                        # mandible body
    pair((0.043, -0.024, -0.084), (0.010, 0.024, 0.028), TS)                           # jaw angles
    if ch > 0.2:
        e((0, -0.087 - 0.004 * ch, -0.116), (0.017, 0.012 * ch + 0.004, 0.012), TS)    # chin
    else:
        e((0, -0.078 + fy * 0.5, -0.112), (0.022, 0.014, 0.012), TS)                  # receding
    e((0, -0.030, -0.112), (0.040, 0.040, 0.026), TS)                                  # under the jaw
    e((0, 0.010, -0.150), (0.046, 0.046, 0.040), TS)                                   # neck
    # ears, with a hollow bowl (under long hair they still show their lobes)
    pair((0.074, 0.010, -0.032), (0.0065, 0.017, 0.029), TS, (math.radians(-12), 0, math.radians(18)))
    pair((0.078, 0.006, -0.032), (0.004, 0.011, 0.018), None, (math.radians(-12), 0, math.radians(18)), True)
    # beard: short and close over the jaw, chin and upper lip
    if bd > 0:
        e((0, -0.084 + fy * 0.5, -0.117 - 0.004 * bd), (0.022, 0.014 + 0.004 * bd, 0.012 + 0.006 * bd), TH)
        e((0, -0.0985 + fy * 0.8, -0.0815), (0.019, 0.0045, 0.0032 + 0.002 * bd), TH)  # moustache
    # carved: eye sockets, mouth slit, nostrils
    pair((0.032, -0.090 + fy * 0.4, -0.026), (0.0145, 0.0095, 0.0085 + 0.0015 * br), None, None, True)
    e((0, -0.1015 + fy * 0.8, -0.0920), (0.017, 0.0055, 0.0013), None, None, True)
    pair((0.0085 * nz ** 0.5, -0.104 + fy - 0.004 * (nz - 1), -0.0705), (0.0040, 0.0045, 0.0028), TN, None, True)
    return E


def metaball_head(s, hc, hr, R=None):
    """The head as one coloured bmesh, posed by R about hc. Returns (bmesh, local -> world)."""
    from mathutils.bvhtree import BVHTree
    k = hr / REF_HR
    Rm = R if R is not None else Matrix.Identity(3)

    def hm(p):
        return hc + Rm @ (Vector(p) * k)

    elems, tags = [], nh.MeshBuilder()
    for c, ax, tag, rot, neg in face_elements(s):
        M = Rm @ (Euler(rot).to_matrix() if rot is not None else Matrix.Identity(3))
        axw = tuple(a * k for a in ax)
        elems.append((hm(c), axw, M, neg))
        if tag is not None:
            bm = nh.ellipsoid((0, 0, 0), axw, subdivisions=2, rotation=M)
            for vv in bm.verts:
                vv.co += hm(c)
            tags.add(bm, tag)
    head = _metaball(elems, 0.0022 * k * s.stature / 1.72, getattr(s, "head_tris", 4200))
    src = tags.bm
    bmesh.ops.triangulate(src, faces=src.faces)
    src.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(src)
    scol = tags.col
    skin, hair = Vector(s.skin), Vector(s.hair)
    lip = skin.lerp(Vector((0.45, 0.20, 0.18)), 0.35) * 0.85
    hcol = head.loops.layers.color.new("Col")
    vc = {}
    for vv in head.verts:
        _h, _n, idx, _d = tree.find_nearest(vv.co)
        t = src.faces[idx].loops[0][scol] if idx is not None else (0, 1, 0, 1)
        if t[0] > 0.5 and t[1] > 0.5:
            c = skin * 0.55       # nostrils: shadowed skin, not black (smoothing smeared black under the nose)
        elif t[0] > 0.5:
            c = hair
        elif t[2] > 0.5:
            c = lip
        else:
            c = skin
        # hairline and beard by position: hair above the forehead and over the temples; the beard
        # on the jaw, chin and upper lip (the metaball parts overlap, so tags alone leave patches)
        lo = Rm.transposed() @ (vv.co - hc) / k
        if c is hair and lo.z < 0.0 and lo.y < -0.02:
            c = skin            # the beard's metaballs: coloured by position below, not by their patchy tags
        hl = 0.034 + 0.010 * s.vault - 0.03 * nh.smoothstep(-0.05, 0.02, lo.y)
        if lo.z > hl or (abs(lo.x) > 0.050 and lo.y > -0.045 and lo.z > -0.012 and not (abs(lo.x) > 0.068 and -0.02 < lo.y < 0.04 and lo.z < 0.0)):
            c = hair
        if s.beard > 0 and lo.y < 0.0 and t[2] < 0.5:
            bz = -0.084 + 0.03 * nh.smoothstep(-0.05, 0.0, lo.y)          # up the cheeks toward the ears
            w = nh.smoothstep(bz + 0.004, bz - 0.006, lo.z) * min(1.0, s.beard * 1.6)
            w = max(w, min(1.0, s.beard * 1.6) * (1 - nh.smoothstep(0.002, 0.006, abs(lo.z + 0.0810))) * (1 - nh.smoothstep(0.016, 0.022, abs(lo.x))) * nh.smoothstep(-0.085, -0.095, lo.y))
            c = c.lerp(hair, w * 0.9)
        vc[vv] = c
    # soften the colour borders (the beard edge, the lips) by averaging over neighbours twice
    for _ in range(4):
        nv = {}
        for vv in head.verts:
            acc, n = Vector(vc[vv]), 1
            for ed in vv.link_edges:
                acc += vc[ed.other_vert(vv)]
                n += 1
            nv[vv] = acc / n
        vc = nv
    for f in head.faces:
        f.smooth = True
        for l in f.loops:
            c = vc[l.vert]
            l[hcol] = (c[0], c[1], c[2], 1.0)
    src.free()
    return head, hm


def human_eyes(mb, tree, s, hc, hr, R=None):
    """Replaces the builder's eye hook: adds the metaball head, then eyes set in its sockets
    looking straight ahead - a white showing only at the corners, a brown iris under a
    skin upper lid, a lower lid line - aimed from in front onto the new head."""
    from mathutils.bvhtree import BVHTree
    head, hm = metaball_head(s, hc, hr, R)
    htree = BVHTree.FromBMesh(head)
    k = hr / REF_HR
    Rm = R if R is not None else Matrix.Identity(3)
    fy = -0.012 * s.midface
    r = 0.0118 * k
    skin = Vector(s.skin)
    for sx in (-1, 1):
        c = hm((sx * 0.032, -0.081 + fy * 0.4, -0.026))         # eyeball centre in the socket
        fwd = Rm @ Vector((-sx * 0.04, -1, 0)).normalized()
        up = Rm @ Vector((0, 0, 1))
        mb.add(nh.ellipsoid(tuple(c), (r, r, r), subdivisions=3), s.sclera or (0.9, 0.88, 0.84))
        mb.add(nh.ellipsoid(tuple(c + fwd * r * 0.80), (r * 0.50,) * 3, subdivisions=2), s.iris)
        mb.add(nh.ellipsoid(tuple(c + fwd * r * 0.93), (r * 0.24,) * 3, subdivisions=2), (0.01, 0.01, 0.01))
        mb.add(nh.ellipsoid(tuple(c + fwd * r * 0.98 + up * r * 0.28 + Rm @ Vector((sx * r * 0.15, 0, 0))),
                            (r * 0.08,) * 3, subdivisions=1), (0.95, 0.95, 0.92))
        # lids: an upper lid hooding the top of the iris and a thin lower lid, in skin colour
        rot = Rm @ Euler((math.radians(-8), 0, 0)).to_matrix()
        mb.add(nh.ellipsoid(tuple(c + up * r * 0.50 + fwd * r * 0.22), (r * 1.18, r * 0.95, r * 0.62), subdivisions=3,
                            rotation=rot), tuple(skin * 0.86))
        mb.add(nh.ellipsoid(tuple(c - up * r * 0.78 + fwd * r * 0.12), (r * 1.08, r * 0.85, r * 0.36), subdivisions=2,
                            rotation=rot), tuple(skin * 0.92))
    mb.add(head)
    _ = htree


def human_head(b, s, hc, hr, HAIR, SKIN):
    """Replaces the builder's face: only a core inside the new head joins the neck to the body
    (the builder's hair cap and locks still fuse round it)."""
    b.add(nh.ellipsoid(tuple(hc + Vector((0, hr * 0.05, -hr * 0.45))), (hr * 0.55, hr * 0.6, hr * 0.6)), SKIN)


def hair(b, s, hc, hr, LOCK):
    """Replaces the builder's hair: a cap that fits this head (the builder's cap was ~25% wider
    than a real skull and stood round the face like a helmet), and the same falling locks."""
    k = hr / REF_HR
    v = s.vault
    b.add(nh.ellipsoid(tuple(hc + Vector((0, 0.012 + 0.010 * (1 - v), 0.018 * v)) * k), (0.081 * k, (0.091 + 0.014 * (1 - v)) * k, (0.078 + 0.012 * v) * k)), LOCK)
    lh = s.long_hair
    if lh <= 0:
        return
    b.add(nh.ellipsoid(tuple(hc + Vector((0, hr * 0.58, -hr * (0.45 + 0.9 * lh)))), (hr * 0.62, hr * 0.34, hr * (0.55 + 0.9 * lh))), LOCK)
    n = 17
    for i in range(n):
        ang = math.radians(-100 + 200 * i / (n - 1))
        out = Vector((math.sin(ang), math.cos(ang), 0))
        root = hc + Vector((0, hr * 0.20, hr * 0.05)) + out * hr * 0.70
        side = abs(math.sin(ang))
        ln = hr * (0.8 + 2.7 * lh) * (1.0 - 0.25 * side)
        front = max(0.0, -math.cos(ang))
        wob = 0.06 * math.sin(i * 2.3)
        mid = root + out * hr * (0.08 + 0.10 * side + wob) + Vector((0, -front * hr * 0.20, -ln * 0.45))
        end = root + out * hr * (0.10 + 0.26 * side) + Vector((0, -front * hr * 0.45 + (1 - side) * hr * 0.20, -ln))
        b.add(nh.tube([tuple(root), tuple(mid), tuple(end)], [hr * 0.19, hr * 0.17, hr * 0.09], sides=10), LOCK)


def use_modelled_head(spec, head_tris=4200):
    """Switches the shared builder to this head for `spec` (only in this process)."""
    spec.head_tris = head_tris
    q.human_head = human_head
    q.human_eyes = human_eyes
    q._hair = hair

FEMALE = "--female" in sys.argv   # the woman (HomoSapiensFemale.fbx, species.json femaleModel)
REST = "--rest" in sys.argv       # seated, knapping a stone (…Rest.fbx)

SPEC = q.Spec(
    name="HomoSapiensFemale" if FEMALE else "HomoSapiens",
    stature=1.72, leg=0.50, arm=0.43, shoulder=0.145, hip=0.11, chest=0.10, belly=1.0, bulk=1.05,
    head=0.062, muzzle=0.12, brow=0.2, forehead=1.0, stoop=1, toe_splay=0.0, fur=0.0,
    hair=(0.10, 0.07, 0.05), skin=(0.55, 0.38, 0.27), wrap=(0.50, 0.36, 0.22), shag=0.0,
    sclera=(0.92, 0.90, 0.86), eye=0.16, eye_sink=0.02, nose=0.8,
    # modelled face: high round vault, flat face, small brow, a chin; short beard; muscled body
    human_face=True, chin=1.0, midface=0.0, vault=1.0, beard=0.4, long_hair=0.0, muscles=True,
    human_body=True, max_tris=5000, voxel=0.010, fine_tris=3400,
)

if FEMALE:   # smaller and lighter-built, no beard, breasts, long hair
    SPEC.stature *= 0.93
    SPEC.bulk *= 0.88
    SPEC.shoulder *= 0.92
    SPEC.hip *= 1.05
    SPEC.brow *= 0.7
    SPEC.beard = 0.0
    SPEC.breasts = 1.0
    SPEC.long_hair = 0.9

if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

if __name__ == "__main__":
    use_modelled_head(SPEC)
    q.main(SPEC)
