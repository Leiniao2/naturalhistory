"""
Parametric four-legged (or hopping two-legged) mammal for the Paleogene species in
tools/blender/ (pakicetus_attocki.py, uintatherium_anceps.py, mesohippus_bairdi.py ...).

One Spec describes the proportions in model units (the body is ~1.5-2.2 long):
trunk length / heights / girth, leg thickness and foot type, neck, head and snout,
ears, tail, plus a list of horns / tusks / knobs (Horn) and colours. The parts are
overlapping primitives fused into one seamless surface, repainted procedurally
(coat, darker back line, pale belly, optional stripes / dapples / face mask), then
crisp details (eyes, nose, hooves, claws, tusks) are added on top. Horns, tusks and
bony knobs carry the shader's material mark (vertex alpha nh.IVORY_ALPHA / nh.HORN_ALPHA)
and a root -> tip colour set off from the coat, fused ones too (see add_marked).

Layout (like lion.py / nh_sabretooth.py): faces -Y, pivot on the ground, shoulders
at y = -length/2, hips at y = +length/2, the four legs caught mid-stride
(left-front and right-hind forward) and the belly kept above the hip line so that
only the legs swing on the map. build() prints the belly / height fraction to use
as mapHip.

Species scripts may pass `extra(b, L)` (more shells before fusing) and
`details(mb, L, surf)` (crisp parts after fusing) for anatomy the Spec can't express, and
`surface(bm, L)` to sculpt the fused skin before painting (heavy hide folds: skin_fold()).
"""

import math
import sys
from dataclasses import dataclass, field, replace

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import nh_model as nh

EYE = (0.05, 0.035, 0.025)
EYE_SHINE = (0.30, 0.22, 0.14)
HOOF = (0.16, 0.13, 0.10)
CLAW = (0.20, 0.17, 0.14)
NOSE = (0.12, 0.09, 0.08)
TOOTH = (0.92, 0.88, 0.76)
HORN_TIP = (0.12, 0.10, 0.09)
IVORY_ROOT = (0.72, 0.60, 0.38)
IVORY_TIP = (0.95, 0.92, 0.84)


@dataclass
class Horn:
    """A cone on the head (head-local coordinates: origin = cranium centre, x right, -y forward, z up;
    in head units, i.e. multiplied by Spec.head_len). bend bends the tip toward bend_dir.
    material: "ivory" (teeth, tusks, skin-covered bony horns and knobs: nh.IVORY_ALPHA), "horn"
    (keratin: nh.HORN_ALPHA) or "skin" (fleshy flanges: painted like the coat, no mark). color is
    the root colour (set off from the coat), tip_color the tip (None = ivory paling / horn darkening)."""
    base: tuple
    direction: tuple
    length: float
    radius: float
    color: tuple = (0.55, 0.48, 0.40)
    fuse: bool = False          # skin-covered bony horn (fused into the head) or crisp tusk / horn
    bend: float = 0.0
    bend_dir: tuple = (0, 0, 1)
    flat: float = 1.0           # cross-section aspect (blade-like sabres < 1)
    mirror: bool = True         # also add the mirrored one at -x
    tip: float = 0.0            # tip radius fraction (blunt knobs > 0)
    material: str = "ivory"
    tip_color: tuple = None


@dataclass
class Spec:
    name: str
    length: float = 0.9          # shoulder to hip along y
    shoulder: float = 0.8        # top of the back over the shoulders
    hip: float = 0.78            # top of the back over the hips
    width: float = 0.17          # trunk half-width
    depth: float = 0.2           # trunk half-depth at the chest
    belly: float = 1.0           # >1 = barrel / pot belly
    hump: float = 0.0            # withers hump height
    arch: float = 0.0            # raises the middle of the back
    fore_r: float = 0.07         # upper forelimb radius
    hind_r: float = 0.08         # thigh radius
    shin: float = 0.55           # lower-leg radius as a fraction of the upper
    foot: str = "paw"            # paw, hoof, pad (columnar), web (big splayed feet), hand
    foot_r: float = 0.06
    toes: int = 4
    hock: float = 0.6            # how far the hock sits behind the foot (digitigrade / unguligrade); 0 = columnar
    stride: float = 0.1
    neck_len: float = 0.3
    neck_angle: float = 35.0     # degrees above horizontal
    neck_r: float = 0.11
    head_len: float = 0.3        # cranium + snout length scale; head-local units are multiplied by this
    head_w: float = 0.42         # cranium half-width (head units)
    head_h: float = 0.42         # cranium half-height (head units)
    snout: float = 0.6           # snout length beyond the cranium (head units)
    snout_r: tuple = (0.28, 0.18)  # snout radius at root / tip (head units)
    snout_flat: float = 1.0      # snout width / height ratio
    snout_tilt: float = 15.0     # degrees the snout points down
    head_tilt: float = 0.0       # extra pitch of the whole head (degrees, + = nose up, - = nose down)
    muzzle: str = "round"        # "round" (default tube + bulb); "carnivore": a long wedge tapering in width
                                 # and depth to a narrow nose, straight top line, tight jaw (dog / hyaenodont)
    jaw: float = 0.8             # lower jaw length as a fraction of the snout
    jaw_r: float = 0.17
    ear: float = 0.18            # ear length (head units); 0 = none
    ear_shape: str = "point"     # point, round
    ear_angle: float = 20.0      # tilt outward (degrees)
    eye: float = 0.07            # eye radius (head units)
    eye_pos: tuple = (0.32, -0.30, 0.16)  # head-local eye centre (x magnitude), pushed onto the surface
    eye_up: bool = False         # eyes looking upward (Pakicetus)
    nose_col: tuple = None       # nose leather colour (None = no nose pad)
    tail_len: float = 0.5
    tail_r: float = 0.05
    tail_angle: float = -30.0    # degrees from horizontal (negative = hanging)
    tail_curl: float = 0.0       # extra bend toward the tip (degrees)
    tail_tuft: float = 0.0       # tuft / brush radius at the tip
    tail_bush: float = 0.0       # bushy tail: radius stays thick to the tip (0-1)
    tail_relax: float = 1.0      # how much a slender tail sags under its weight and swings a little
                                 # to one side (tail()); 0 = held straight as tail_angle / tail_curl say
    horns: list = field(default_factory=list)
    coat: tuple = (0.5, 0.4, 0.3)
    back: tuple = None           # dorsal colour (None = darker coat)
    pale: tuple = (0.8, 0.72, 0.6)
    pale_amt: float = 0.8
    dark_legs: float = 0.0       # darken the lower legs (0-1)
    stripes: int = 0             # vertical stripe count on the trunk / haunches
    stripe_col: tuple = (0.25, 0.2, 0.15)
    stripe_amt: float = 0.6
    dapple: float = 0.0          # light spots on the flanks (0-1)
    dapple_col: tuple = (0.85, 0.8, 0.7)
    mask: tuple = None           # face mask colour (dark eye band / face)
    muzzle_col: tuple = None     # colour of the snout tip
    mane: float = 0.0            # short upright mane along the neck (radius)
    mane_col: tuple = (0.2, 0.15, 0.1)
    skin: float = 0.0            # wrinkly / hairless skin texture strength
    fur: float = 1.0             # fur noise strength
    biped: bool = False          # hops / runs on long hind legs, short forelimbs off the ground
    rest: bool = False           # opt-in lying-down pose (<Model>Rest.fbx); default off keeps old output
    voxel: float = 0.016
    max_tris: int = 14000
    ground: tuple = (0.45, 0.45, 0.32)
    # ---- opt-in face detail (the "Mammal faces" rule). Every default below leaves the old head
    # unchanged; a species opts in field by field. Head-local units as above (x right, -y forward,
    # z up, multiplied by head_len); "eye radii" = multiples of eye * head_len. Example values per
    # face type (primate, rhino, proboscidean, carnivore, ungulate, rodent): the species scripts that
    # set face= / eye_style= (aegyptopithecus_zeuxis, darwinius_masillae, paraceratherium_transouralicum,
    # hyaenodon_horridus, sarkastodon_mongoliensis, purgatorius_unio ...).
    face: str = "default"        # "primate": flat face instead of the round_muzzle wedge: a broad flat facial
                                 # plate in front of the cranium, the snout (snout / snout_r) as a short muzzle
                                 # under it and a rounded chin; pair with eye_fwd ~0.8, brow_bar, ear_cup
    eye_style: str = "bead"      # "set": eye set into the carved orbit (dark socket ring, iris-coloured eyeball,
                                 # pupil, catchlight, an upper-lid cap of skin) instead of the bead on the surface
    eye_fwd: float = 0.0         # 0 = eye found by casting from the side (old); 1 = from straight ahead
                                 # (forward-facing primate orbits); 0.2-0.4 for carnivores
    eye_sink: float = 0.0        # orbit depth carved into the fused skin, in eye radii (0.6-1.0 typical)
    lid: float = 0.0             # > 0 (eye_style "set"): add a lower lid this thick (eye radii, ~0.3) under the
                                 # upper hood
    iris: tuple = None           # iris colour for eye_style "set" (None = nh.eye's brown)
    orbit_rim: float = 0.0       # raised bony/skin rim round the orbit, tube radius in eye radii (primates,
                                 # 0.25-0.4); fused
    brow: float = 0.0            # brow ridge over each eye, bulge height in eye radii (0.5-1.2); fused
    brow_bar: bool = False       # join the two brows across the glabella (primate supraorbital bar)
    cheek: float = 0.0           # cheek / zygomatic bulge radius under and behind each eye (head units, 0.1-0.2)
    nose_pad: float = 0.0        # fused nose pad (rhinarium / nose leather / rhino-tapir snout disc) at the
                                 # snout tip, size as a fraction of snout_r[1] (0.6-1.0); painted nose_col
    nostrils: float = 0.0        # nostril radius as a fraction of snout_r[1] (0.15-0.35): a carved pit plus a
                                 # dark inner shell on each side of the tip
    nostril_style: str = "front" # "front": oval openings facing forward (primate, pig, rhino, tapir);
                                 # "slit": opt-in (2026-12-14) a flush comma slit oriented to the skin,
                                 # tall and narrow, facing forward-outward (horse, tapir-like ungulates)
                                 # "side": comma slits turned out to the sides (dog, cat, horse, cattle)
    nostril_spread: float = 1.0  # nostril spacing multiplier (1 = 0.35 * snout tip width each side)
    nostril_z: float = 0.0       # nostril height on the tip, in snout_r[1] (+ up)
    nostril_back: float = 0.0    # nostrils moved back from the tip along the snout (head units), e.g. into
                                 # a rhinocerotoid / brontothere nasal notch under the nasal bones (0.1-0.25)
    lip: float = 0.0             # mouth line: groove depth carved along the lips (head units, 0.01-0.03)
    lip_r: float = 0.0           # upper-lip roll fused along the mouth line (head units radius, 0.03-0.08)
    lip_corner: float = -0.1     # where the mouth corner sits along the snout (snout_pt f; < 0 = behind the
                                 # snout root, long carnivore gape)
    lip_z: float = 0.55          # mouth-line height below the snout axis, in local snout radii
    lip_path: list = None        # optional explicit mouth line [(y, z), ...] head-local, corner -> front
    lip_col: tuple = None        # lip line colour (None = darker coat)
    face_col: tuple = None       # bare facial skin colour (primate face, around the eyes and muzzle)
    face_res: int = 0            # subdivide the fused skin round the carve sites (orbits, nostrils, mouth line)
                                 # this many times (1-2) before carving, so they hold their shape
    ear_cup: float = 0.0         # > 0: ears become crisp cupped shells (bowl depth, fraction of ear width,
                                 # 0.3-0.8) with an inner colour, instead of the fused solid ears
    ear_w: float = 0.0           # cupped ear half-width as a fraction of ear length (0 = by shape:
                                 # point 0.32, round 0.45, primate 0.42)
    ear_turn: float = 0.0        # cupped ear opening turned forward from sideways (degrees; 30-60 alert ears)
    ear_inner: tuple = None      # cupped ear inner colour (None = paler, pinker coat)
    ear_pos: tuple = None        # cupped ear base, head-local (x magnitude) (None = the old ear base)


# ---------------------------------------------------------------- layout

class Layout:
    def __init__(self, s):
        self.s = s
        L2 = s.length / 2
        self.sh = Vector((0, -L2, s.shoulder - s.depth))     # chest centre
        self.hp = Vector((0, L2, s.hip - s.depth * 0.85))    # rump centre
        a = math.radians(s.neck_angle)
        self.neck0 = self.sh + Vector((0, -s.depth * 0.45, s.depth * 0.45))
        self.head_c = self.neck0 + Vector((0, -math.cos(a), math.sin(a))) * s.neck_len
        self.pitch = math.radians(s.head_tilt)
        self.marked = []    # (colour fn, alpha) of the shells fused under a key colour (add_marked)

    def h(self, x, y, z):
        """Head-local (head units) -> model space."""
        s = self.s
        c, sn = math.cos(self.pitch), math.sin(self.pitch)
        y2, z2 = y * c + z * sn, -y * sn + z * c
        return tuple(self.head_c + Vector((x, y2, z2)) * s.head_len)

    def hv(self, x, y, z):
        """Head-local direction -> model space (unit)."""
        c, sn = math.cos(self.pitch), math.sin(self.pitch)
        return Vector((x, y * c + z * sn, -y * sn + z * c)).normalized()

    def local(self, p):
        """Model space -> head-local (head units); the inverse of h()."""
        d = (Vector(p) - self.head_c) / self.s.head_len
        c, sn = math.cos(self.pitch), math.sin(self.pitch)
        return Vector((d.x, d.y * c - d.z * sn, d.y * sn + d.z * c))

    def snout_dir(self):
        t = math.radians(self.s.snout_tilt)
        return (0, -math.cos(t), -math.sin(t))

    def snout_pt(self, f):
        """Point along the snout axis, f = 0 at the cranium front, 1 at the tip (head-local)."""
        s = self.s
        d = self.snout_dir()
        start = Vector((0, -0.25, -0.05))
        return start + Vector(d) * s.snout * f


# ---------------------------------------------------------------- anatomy

def torso(b, L):
    s, c = L.s, L.s.coat
    w, d = s.width, s.depth
    sh, hp = L.sh, L.hp
    mid = (sh + hp) * 0.5 + Vector((0, 0, -d * 0.08 * (s.belly - 1)))
    b.add(nh.ellipsoid(tuple(sh), (w, d * 1.25, d), subdivisions=4), c)                         # chest
    b.add(nh.ellipsoid(tuple(mid), (w * s.belly, s.length * 0.42, d * 0.95 * s.belly), subdivisions=4), c)
    b.add(nh.ellipsoid(tuple(hp), (w * 0.9, d * 1.1, d * 0.9), subdivisions=4), c)             # rump
    b.add(nh.tube([tuple(sh + Vector((0, 0, d * 0.3))), tuple(mid + Vector((0, 0, d * 0.35 + s.arch))),
                   tuple(hp + Vector((0, 0, d * 0.3)))], [d * 0.75, d * 0.75, d * 0.65], sides=14,
                  scale_xy=(w / d * 1.05, 1.0)), c)                                              # back
    if s.hump > 0:
        b.add(nh.ellipsoid(tuple(sh + Vector((0, d * 0.1, d * 0.55))), (w * 0.7, d * 0.9, d * 0.4 + s.hump)), c)
    # neck from the chest to the back of the head
    base = L.neck0
    top = Vector(L.h(0, 0.15, -0.05))
    m = (base + top) * 0.5 + Vector((0, 0, s.neck_r * 0.2))
    b.add(nh.tube([tuple(base - Vector((0, -d * 0.2, 0))), tuple(m), tuple(top)],
                  [s.neck_r * 1.25, s.neck_r, s.neck_r * 0.85], sides=14), c)
    if s.mane > 0:
        b.add(nh.tube([tuple(base + Vector((0, 0.02, s.neck_r * 1.1))), tuple(m + Vector((0, 0, s.neck_r * 0.95))),
                       tuple(top + Vector((0, 0.02, s.neck_r * 0.8)))], [s.mane * 0.6, s.mane, s.mane * 0.7],
                      sides=8, scale_xy=(0.35, 1.0)), s.mane_col)


def leg(b, L, x, front, stride):
    s, c = L.s, L.s.coat
    if s.biped and front:
        # short arms held under the chest
        r = s.fore_r
        sh = L.sh + Vector((x * 0.7, -s.depth * 0.3, -s.depth * 0.2))
        el = sh + Vector((0, 0.02, -s.depth * 0.9))
        wr = el + Vector((0, -s.depth * 0.6, -s.depth * 0.1))
        b.add(nh.tube([tuple(sh), tuple(el), tuple(wr)], [r, r * 0.8, r * 0.6], sides=10), c)
        b.add(nh.ellipsoid(tuple(wr + Vector((0, -r * 0.5, 0))), (r * 0.8, r * 1.1, r * 0.6)), c)
        return
    if front:
        r = s.fore_r
        top = L.sh + Vector((x * 0.75, -s.depth * 0.15, s.depth * 0.1))
        elbow = Vector((x, L.sh.y + s.depth * 0.15, L.sh.z - s.depth * 0.85))
        foot = Vector((x * 1.02, L.sh.y - 0.02 + stride, 0))
        wrist = Vector((foot.x, foot.y + 0.005, s.foot_r * 1.6 + (elbow.z - s.foot_r) * 0.18))
        b.add(nh.ellipsoid(tuple(top), (r * 1.15, r * 2.0, r * 2.4)), c)                        # shoulder mass
        b.add(nh.tube([tuple(top), tuple(elbow)], [r * 1.25, r * 1.05], sides=12), c)            # upper arm
        b.add(nh.tube([tuple(elbow), tuple((elbow + wrist) * 0.5), tuple(wrist)],
                      [r * 0.95, r * (0.6 + s.shin * 0.4), r * s.shin], sides=12), c)            # forearm
        b.add(nh.tube([tuple(wrist), tuple(foot + Vector((0, 0, s.foot_r)))], [r * s.shin, r * s.shin * 0.9],
                      sides=10), c)
    else:
        r = s.hind_r
        top = L.hp + Vector((x * 0.8, 0.0, s.depth * 0.15))
        knee = Vector((x * 1.04, L.hp.y - s.depth * 0.35, L.hp.z - s.depth * 0.95))
        foot = Vector((x * 1.02, L.hp.y + 0.03 + stride, 0))
        hz = s.foot_r * 1.6 + (knee.z - s.foot_r) * (0.15 + 0.35 * s.hock)
        hock = Vector((foot.x, foot.y + s.hock * (knee.z * 0.35) + 0.01, hz))
        b.add(nh.ellipsoid(tuple(top + Vector((0, 0, -s.depth * 0.25))), (r * 1.3, r * 2.4, r * 2.6)), c)  # haunch
        b.add(nh.tube([tuple(top), tuple(knee)], [r * 1.3, r * 1.0], sides=12), c)               # thigh
        b.add(nh.tube([tuple(knee), tuple((knee + hock) * 0.5), tuple(hock)],
                      [r * 0.95, r * (0.55 + s.shin * 0.4), r * s.shin * 0.95], sides=12), c)     # shank
        b.add(nh.tube([tuple(hock), tuple(foot + Vector((0, 0, s.foot_r)))], [r * s.shin * 0.85, r * s.shin * 0.8],
                      sides=10), c)
    foot_shell(b, L, foot, front)


# ------------------------------------------------------------ lying-down rest pose (generic)
# Opt-in (Spec.rest), the nh_pal_quad equivalent of nh_neo_quad.rest_spec()/leg_front_rest()/
# leg_hind_rest(): shoulder/hip (the top-of-back heights torso()/leg() build everything off, via
# Layout.sh/hp - there is no separate "leg length" field here, unlike nh_neo_quad's leg_f/leg_h)
# are lowered by a constant drop, and leg_rest() folds the limb forward along the (now close)
# ground instead of straight down. tail() already clamps each point to a small floor whatever the
# root height (see its "resting on the ground" comment), so it needs no REST-specific change.

def rest_spec(s):
    """A copy of s for the REST pose: shoulder/hip both lowered by a constant drop, so the belly
    settles near the ground on folded legs. leg()'s front/hind attachment points sit at roughly
    shoulder - 0.9*depth / hip - 0.7*depth above the ground (see leg()); dropping shoulder/hip
    keeps that margin and lowers the torso, neck and head together (they all read off Layout(s),
    which derives everything from shoulder/hip), the same idea as nh_neo_quad.rest_spec().

    The drop is also capped so torso()'s own chest / belly / rump shells (sized in units of
    Spec.depth, which this function never shrinks) don't punch through the ground once the body
    is this low - on a deep, barrel-bodied species (depth large relative to leg thickness) the
    original leg-only cap could lower the body further than those shells' own reach, which
    ground_to_zero then "fixes" by shifting the whole model up to that too-low point, leaving the
    real feet floating. Species with a shallower torso (most of the previously-shipped REST
    species) are unaffected: the leg-based cap was already the tighter one for them, so they get
    the same drop as before; this only holds heavier species back a little less than leg-only
    clearance would."""
    d, belly = s.depth, s.belly
    r_leg = max(s.fore_r, s.hind_r) * 1.35
    floor = r_leg * 0.2   # small extra clearance the torso shells must keep above the true ground
    sh_z0, hp_z0 = s.shoulder - d, s.hip - d * 0.85
    mid_z0 = (sh_z0 + hp_z0) * 0.5 - d * 0.08 * (belly - 1)
    caps = (
        (s.shoulder - d * 0.9) - r_leg,             # leg()'s front attachment point (unchanged)
        (s.hip - d * 0.7) - r_leg,                  # leg()'s hind attachment point (unchanged)
        (sh_z0 - d * 1.0) - floor,                  # torso()'s chest shell
        (mid_z0 - d * 0.95 * belly) - floor,        # torso()'s belly/mid shell
        (hp_z0 - d * 0.9) - floor,                  # torso()'s rump shell
    )
    drop = max(0.0, min(caps))
    return replace(s, shoulder=s.shoulder - drop, hip=s.hip - drop)


def leg_rest(b, L, x, front):
    """Folded forward, sphinx-style: the shoulder / haunch mass buried in the lowered body, the
    limb reaching forward to a foot flat on the ground - reach as a fraction of the body length
    (not of the now-tiny standing leg height), the same idea as nh_neo_quad.leg_front_rest() /
    leg_hind_rest()."""
    s, c = L.s, L.s.coat
    if s.biped and front:   # short arms held under the chest (as leg()'s biped case): unaffected by REST
        r = s.fore_r
        sh = L.sh + Vector((x * 0.7, -s.depth * 0.3, -s.depth * 0.2))
        el = sh + Vector((0, 0.02, -s.depth * 0.9))
        wr = el + Vector((0, -s.depth * 0.6, -s.depth * 0.1))
        b.add(nh.tube([tuple(sh), tuple(el), tuple(wr)], [r, r * 0.8, r * 0.6], sides=10), c)
        b.add(nh.ellipsoid(tuple(wr + Vector((0, -r * 0.5, 0))), (r * 0.8, r * 1.1, r * 0.6)), c)
        return
    if front:
        r = s.fore_r
        top = L.sh + Vector((x * 0.75, -s.depth * 0.15, s.depth * 0.1))
        reach = s.length * 0.22
        elbow = top + Vector((0, -reach * 0.4, -s.depth * 0.35))
        foot = Vector((x, top.y - reach, 0.0))
        b.add(nh.ellipsoid(tuple(top), (r * 1.15, r * 2.0, r * 2.2)), c)                  # shoulder mass
        b.add(nh.tube([tuple(top), tuple(elbow)], [r * 1.2, r * 0.95], sides=12), c)      # upper arm, folded down
        b.add(nh.tube([tuple(elbow), tuple(elbow.lerp(foot, 0.5) + Vector((0, 0, r * 0.3))), tuple(foot)],
                      [r * 0.9, r * 0.7, r * s.shin * 0.95], sides=12), c)                # forearm, forward
    else:
        r = s.hind_r
        top = L.hp + Vector((x * 0.8, 0.0, s.depth * 0.15))
        reach = s.length * 0.32
        knee = top + Vector((0, -reach * 0.4, -s.depth * 0.55))
        foot = Vector((x, top.y - reach, 0.0))
        b.add(nh.ellipsoid(tuple(top + Vector((0, 0, -s.depth * 0.25))), (r * 1.3, r * 2.4, r * 2.6)), c)  # haunch
        b.add(nh.tube([tuple(top), tuple(knee)], [r * 1.3, r * 1.0], sides=12), c)        # thigh, folded down
        b.add(nh.tube([tuple(knee), tuple(knee.lerp(foot, 0.5) + Vector((0, 0, r * 0.25))), tuple(foot)],
                      [r * 0.9, r * 0.65, r * s.shin * 0.9], sides=12), c)                # shank, tucked forward
    foot_shell(b, L, foot, front)


def foot_shell(b, L, foot, front):
    s, c = L.s, L.s.coat
    fr = s.foot_r * (1.0 if front else 1.05)
    if s.foot == "hoof":
        b.add(nh.tube([tuple(foot + Vector((0, 0, fr * 1.8))), tuple(foot + Vector((0, -fr * 0.15, 0.002)))],
                      [fr * 0.85, fr], sides=12), HOOF)
    elif s.foot == "pad":
        b.add(nh.tube([tuple(foot + Vector((0, 0, fr * 1.6))), tuple(foot + Vector((0, 0, 0.002)))],
                      [fr * 0.95, fr * 1.05], sides=14), c)
    elif s.foot == "web":
        b.add(nh.ellipsoid(tuple(foot + Vector((0, -fr * 0.9, fr * 0.35))), (fr * 1.1, fr * 2.0, fr * 0.35)), c)
    else:  # paw / hand
        long = 1.4 if s.foot == "hand" else 1.15
        b.add(nh.ellipsoid(tuple(foot + Vector((0, -fr * 0.4, fr * 0.55))), (fr, fr * long, fr * 0.6)), c)
        n = max(1, s.toes)
        for i in range(n):
            a = (i / max(1, n - 1) - 0.5) * 1.5 if n > 1 else 0.0
            t = foot + Vector((math.sin(a) * fr * 0.85, -fr * long * 0.95 - math.cos(a) * fr * 0.25, fr * 0.3))
            b.add(nh.ellipsoid(tuple(t), (fr * 0.28, fr * 0.38, fr * 0.3)), c)


def head(b, L):
    s, c, h = L.s, L.s.coat, L.h
    k = s.head_len
    b.add(nh.ellipsoid(h(0, 0, 0), (s.head_w * k, 0.42 * k, s.head_h * k), subdivisions=4), c)   # cranium
    if s.face == "primate":
        primate_muzzle(b, L)
    elif s.muzzle == "carnivore":
        carnivore_muzzle(b, L)
    else:
        round_muzzle(b, L)
    head_parts(b, L)


def primate_muzzle(b, L):
    """Opt-in (Spec.face = "primate"): a flat face. A broad, shallow facial plate in front of the
    cranium carries the orbits; the snout (snout, snout_r, snout_flat, snout_tilt) is a short
    rounded muzzle under it, with a rounded chin (jaw, jaw_r) below."""
    s, c, h = L.s, L.s.coat, L.h
    k = s.head_len
    sr0, sr1 = s.snout_r
    b.add(nh.ellipsoid(h(0, -0.26, 0.0), (s.head_w * 0.86 * k, 0.24 * k, s.head_h * 0.8 * k), subdivisions=4), c)
    m0 = Vector(L.snout_pt(0.15))
    b.add(nh.ellipsoid(h(*m0), (sr0 * s.snout_flat * k, (0.12 + s.snout * 0.35) * k, sr0 * k), subdivisions=4), c)
    m1 = Vector(L.snout_pt(0.85))
    b.add(nh.ellipsoid(h(*m1), (sr1 * s.snout_flat * k, sr1 * 0.85 * k, sr1 * 0.9 * k), subdivisions=3), c)
    if s.jaw > 0:
        ch = Vector(L.snout_pt(s.jaw * 0.6)) + Vector((0, 0.06, -sr0 * 0.75))
        b.add(nh.ellipsoid(h(*ch), (s.jaw_r * s.snout_flat * k, (0.1 + s.snout * 0.35) * k, s.jaw_r * 0.75 * k),
                           subdivisions=3), c)


def carnivore_muzzle(b, L):
    """Opt-in (Spec.muzzle = "carnivore"): a chain of ellipsoids from the cranium front to the
    nose, narrowing and shallowing steadily (wedge), the top line running straight from the brow
    to the nose, the jaw tight under it; snout_r gives the root / tip half-height (head units)."""
    s, c, h = L.s, L.s.coat, L.h
    k = s.head_len
    sr0, sr1 = s.snout_r
    top0 = s.head_h * 0.55
    tip_top = L.snout_pt(1.0)[2] + sr1
    n = 9
    for i in range(n):
        f = -0.15 + 1.15 * i / (n - 1)
        u = max(0.0, f)
        rz = sr0 + (sr1 - sr0) * u ** 0.85
        rx = rz * (s.snout_flat + (1.0 - s.snout_flat) * (1 - u)) * (1.0 + 0.25 * (1 - u))
        p = Vector(L.snout_pt(f))
        p.z = top0 + (tip_top - top0) * (f + 0.15) / 1.15 - rz      # straight top line
        b.add(nh.ellipsoid(h(*p), (rx * k, (s.snout * 0.11 + rz * 0.4) * k, rz * k)), c)
    b.add(nh.ellipsoid(h(*L.snout_pt(1.0)), (sr1 * k * s.snout_flat, sr1 * 0.9 * k, sr1 * k)), c)
    if s.jaw > 0:
        j0 = Vector(L.snout_pt(-0.05)) + Vector((0, 0.1, -sr0 * 0.75))
        j1 = Vector(L.snout_pt(s.jaw)) + Vector((0, 0, -sr1 * 0.6))
        b.add(nh.tube([h(*j0), h(*((j0 + j1) * 0.5)), h(*j1)], [s.jaw_r * k, s.jaw_r * 0.7 * k, sr1 * 0.6 * k],
                      sides=12, scale_xy=(s.snout_flat * 0.9, 1.0)), c)


def round_muzzle(b, L):
    s, c, h = L.s, L.s.coat, L.h
    k = s.head_len
    sr0, sr1 = s.snout_r
    pts = [tuple(Vector(h(*L.snout_pt(f)))) for f in (0.0, 0.5, 1.0)]
    rr = [sr0 * k, (sr0 + sr1) * 0.5 * k, sr1 * k]
    b.add(nh.tube(pts, rr, sides=14, scale_xy=(s.snout_flat, 1.0)), c)
    b.add(nh.ellipsoid(pts[-1], (sr1 * k * s.snout_flat, sr1 * k * 0.9, sr1 * k)), c)            # rounded tip
    # face: bridges the cranium into the snout so the head reads as one deep wedge
    fc = Vector(L.snout_pt(0.22)) + Vector((0, 0, 0.02))
    b.add(nh.ellipsoid(h(*fc), (s.head_w * 0.82 * k, (0.3 + s.snout * 0.22) * k, s.head_h * 0.85 * k)), c)
    if s.snout > 0.5:
        fm = Vector(L.snout_pt(0.5))
        b.add(nh.ellipsoid(h(*fm), (sr0 * 0.95 * s.snout_flat * k, s.snout * 0.3 * k, sr0 * 0.95 * k)), c)
    if s.jaw > 0:
        j0 = Vector(L.snout_pt(0.0)) + Vector((0, 0.15, -s.snout_r[0] * 0.55))
        j1 = Vector(L.snout_pt(s.jaw)) + Vector((0, 0, -s.snout_r[1] * 0.75))
        b.add(nh.tube([h(*j0), h(*j1)], [s.jaw_r * k, s.jaw_r * 0.65 * k], sides=12,
                      scale_xy=(s.snout_flat * 0.9, 1.0)), c)


def head_parts(b, L):
    s, c, h = L.s, L.s.coat, L.h
    k = s.head_len
    if s.ear > 0 and s.ear_cup <= 0:
        for sx in (-1, 1):
            base = Vector((sx * s.head_w * 0.6, 0.18, s.head_h * 0.75))
            a = math.radians(s.ear_angle)
            tipd = Vector((sx * math.sin(a), 0.25, math.cos(a))).normalized()
            if s.ear_shape == "round":
                cen = base + tipd * s.ear * 0.5
                b.add(nh.ellipsoid(h(*cen), (s.ear * 0.5 * k, s.ear * 0.18 * k, s.ear * 0.55 * k)), c)
            else:
                tip = base + tipd * s.ear
                b.add(nh.tube([h(*base), h(*(base + tipd * s.ear * 0.45)), h(*tip)],
                              [s.ear * 0.32 * k, s.ear * 0.26 * k, 0.0], sides=8, scale_xy=(1.0, 0.6)), c)
    for hn in s.horns:
        if hn.fuse:
            for shell, root, tip in horn_shells(L, hn):
                if hn.material == "skin":
                    b.add(shell, hn.color)
                else:
                    add_marked(b, L, shell, horn_paint(s, hn, root, tip), horn_alpha(hn))


def add_marked(b, L, shell, color, alpha):
    """Adds a shell to be fused into the body (a skin-covered horn, knob or shield: seamless join)
    under a unique key colour; build() finds the key on the fused surface, repaints it with color
    (rgb or fn(co, n)) and marks it with alpha (nh.IVORY_ALPHA / nh.HORN_ALPHA), which fuse()
    would otherwise lose."""
    L.marked.append((color if callable(color) else (lambda co, n, c=color: c), alpha))
    b.add(shell, (1.0, 0.0, len(L.marked) / 64.0))


def marked_index(c):
    """The add_marked index of a fused-surface colour, or -1."""
    if c[0] < 0.98 or c[1] > 0.02:
        return -1
    return int(round(c[2] * 64.0)) - 1


def horn_colours(s, hn):
    """A horn's root and tip colours: its color set off from the coat, and its tip_color (else a
    darker keratin tip, or paler on a dark horn; ivory: yellower root, clean pale tip)."""
    base = nh.contrast(hn.color, s.coat)
    if hn.tip_color is not None:
        return base, hn.tip_color
    if hn.material == "horn":
        return base, (nh.lerp(base, HORN_TIP, 0.7) if nh.luminance(base) > 0.2 else nh.lerp(base, (0.62, 0.58, 0.52), 0.45))
    return nh.lerp(base, IVORY_ROOT, 0.25), nh.lerp(base, IVORY_TIP, 0.6)


def horn_paint(s, hn, root, tip):
    base, tipc = horn_colours(s, hn)
    return nh.horn_gradient(root, tip, base, tipc)


def horn_alpha(hn):
    return nh.HORN_ALPHA if hn.material == "horn" else nh.IVORY_ALPHA


def horn_shells(L, hn):
    """[(shell, root, tip)] for the horn (and its mirror), root and tip in model space."""
    out = []
    k = L.s.head_len
    for sx in ((1, -1) if hn.mirror else (1,)):
        base = Vector((hn.base[0] * sx, hn.base[1], hn.base[2]))
        d = Vector((hn.direction[0] * sx, hn.direction[1], hn.direction[2])).normalized()
        bd = Vector((hn.bend_dir[0] * sx, hn.bend_dir[1], hn.bend_dir[2])).normalized()
        pts, rr = [], []
        n = 6
        p = base.copy()
        for i in range(n + 1):
            t = i / n
            pts.append(L.h(*p))
            rr.append(hn.radius * k * ((1 - t) + hn.tip * t) if i < n or hn.tip > 0 else 0.0)
            step = (d + bd * hn.bend * t).normalized() * hn.length / n
            p = p + step
        out.append((nh.tube(pts, rr, sides=10, scale_xy=(hn.flat, 1.0)), pts[0], pts[-1]))
        if hn.tip > 0:
            out.append((nh.ellipsoid(pts[-1], (rr[-1] * hn.flat,) * 1 + (rr[-1], rr[-1])), pts[0], pts[-1]))
    return out


def tail(b, L):
    s = L.s
    if s.tail_len <= 0:
        return []
    root = L.hp + Vector((0, s.depth * 0.85, s.depth * 0.35))
    pts = [root]
    n = 10
    a = math.radians(s.tail_angle)
    # A real tail is never a straight rod: a slender one sags under its own weight (more the longer
    # and thinner it is), comes to rest along the ground if it reaches it, and swings a little to
    # one side toward the tip. A tail held up on purpose (tail_angle above 15) keeps its line and
    # only swings; a short thick one barely sags.
    slender = s.tail_len / max(s.tail_r, 1e-4)
    relax = max(0.0, s.tail_relax) * (1.0 - 0.4 * s.tail_bush)
    droop = 0.0 if s.tail_angle > 15 else math.radians(min(45.0, max(0.0, (slender - 6.0) * 2.0))) * relax
    swing = math.radians(min(25.0, 6.0 + slender * 0.6)) * relax if slender > 6 else 0.0
    floor = s.tail_r * 0.9
    for i in range(1, n + 1):
        t = i / n
        ang = a + math.radians(s.tail_curl) * t * t - droop * t ** 1.3
        yaw = swing * t * t
        step = Vector((math.sin(yaw) * math.cos(ang), math.cos(yaw) * math.cos(ang), math.sin(ang))) * s.tail_len / n
        p = pts[-1] + step
        if p.z < floor:  # resting on the ground: it runs along it
            p.z = floor
        pts.append(p)
    rr = []
    for i in range(n + 1):
        t = i / n
        thin = 1.0 - 0.75 * t
        bush = 1.0 + 0.5 * math.sin(t * math.pi * 0.8)
        rr.append(max(s.voxel * 1.3, s.tail_r * (thin * (1 - s.tail_bush) + bush * s.tail_bush)))
    b.add(nh.tube([tuple(p) for p in pts], rr, sides=10), s.coat)
    b.add(nh.ellipsoid(tuple(pts[-1]), (rr[-1],) * 3), s.coat)
    if s.tail_tuft > 0:
        b.add(nh.ellipsoid(tuple(pts[-1]), (s.tail_tuft * 0.8, s.tail_tuft * 1.3, s.tail_tuft)), s.back or s.coat)
    return pts


# ---------------------------------------------------------------- paint

class Painter:
    def __init__(self, L, tail_pts):
        self.L, self.s = L, L.s
        self.tail_pts = tail_pts
        s = L.s
        self.back = s.back or tuple(c * 0.72 for c in s.coat)

    def __call__(self, co, n):
        s, L, p = self.s, self.L, co
        c = s.coat
        top = max(s.shoulder, s.hip)
        # dorsal darkening
        c = nh.lerp(c, self.back, nh.smoothstep(0.3, 0.9, n.z) * nh.smoothstep(top * 0.6, top * 0.95, p.z))
        # pale underside (belly, throat, inner legs)
        under = nh.smoothstep(-0.15, -0.65, n.z)
        if p.z < 0.1 * top:
            under *= 0.2
        c = nh.lerp(c, s.pale, under * s.pale_amt)
        # stripes across the back and haunches
        if s.stripes and L.sh.y - s.depth < p.y < L.hp.y + s.depth * 1.2 and p.z > top * 0.35:
            u = (p.y - (L.sh.y - s.depth * 0.5)) / (s.length + s.depth * 1.5)
            band = 0.5 + 0.5 * math.cos(u * s.stripes * math.tau + 0.4 * noise.noise(p * 4))
            c = nh.lerp(c, s.stripe_col, s.stripe_amt * nh.smoothstep(0.55, 0.85, band) * nh.smoothstep(-0.3, 0.3, n.z + 0.2))
        if s.dapple > 0 and p.z > top * 0.3 and L.sh.y - s.depth < p.y < L.hp.y + s.depth:
            v = noise.noise(p * 14.0)
            c = nh.lerp(c, s.dapple_col, s.dapple * nh.smoothstep(0.25, 0.4, v) * nh.smoothstep(-0.5, 0.2, n.z))
        # lower legs
        if s.dark_legs > 0 and p.z < top * 0.35:
            c = nh.lerp(c, self.back, s.dark_legs * nh.smoothstep(top * 0.35, top * 0.15, p.z))
        # face
        q = Vector(p) - L.head_c
        if s.mask is not None and q.length < s.head_len * 0.9:
            ey = Vector(L.h(s.eye_pos[0], s.eye_pos[1], s.eye_pos[2]))
            dz = abs(p.z - ey.z) / s.head_len
            if dz < 0.12 and p.y < L.head_c.y + 0.1 * s.head_len:
                c = nh.lerp(c, s.mask, 0.75 * (1 - nh.smoothstep(0.06, 0.12, dz)))
        if s.face_col is not None and q.length < s.head_len * (1.0 + s.snout):
            ql = L.local(p)
            ez = s.eye_pos[2]
            wf = nh.smoothstep(-0.12, -0.32, ql.y) * (1 - nh.smoothstep(ez + 0.12, ez + 0.28, ql.z))
            wf *= 1 - nh.smoothstep(s.head_w * 0.75, s.head_w * 0.95, abs(ql.x))
            c = nh.lerp(c, s.face_col, wf)
        if s.muzzle_col is not None:
            tip = Vector(L.h(*L.snout_pt(1.0)))
            dd = (Vector(p) - tip).length / s.head_len
            c = nh.lerp(c, s.muzzle_col, 1 - nh.smoothstep(0.15, 0.35, dd))
        if (s.nose_pad > 0 or s.lip > 0 or s.lip_r > 0) and q.length < s.head_len * (1.2 + s.snout):
            ql = L.local(p)
            if s.nose_pad > 0:
                sr1 = s.snout_r[1] * s.nose_pad
                dn = (ql - nose_tip(L))
                dn = Vector((dn.x / max(s.snout_flat, 0.3), dn.y * 1.6, dn.z / 0.85)).length / max(sr1, 1e-4)
                c = nh.lerp(c, s.nose_col or NOSE, 1 - nh.smoothstep(0.9, 1.15, dn))
            if s.lip > 0 or s.lip_r > 0:
                lp = lip_points(L)
                if ql.y < lp[0].x + 0.05:
                    w = max(0.02, s.lip * 1.2, s.lip_r * 0.5)
                    dd = _seg_dist(Vector((ql.y, ql.z)), lp)
                    lc = s.lip_col or tuple(x * 0.55 for x in s.coat)
                    c = nh.lerp(c, lc, 0.8 * (1 - nh.smoothstep(w * 0.25, w * 0.7, dd)))
        # mottling
        c = nh.lerp(c, self.back, 0.12 * max(0.0, noise.noise(p * 7.0)))
        return c


def displace(bm, s):
    bm.normal_update()
    for v in bm.verts:
        if v.co.z < 0.03:
            continue
        p = v.co
        d = 0.0012 * s.fur * noise.noise(p * 45.0)
        if s.skin > 0:
            d += 0.004 * s.skin * noise.noise(Vector((p.x * 30, p.y * 12, p.z * 40)))
        v.co += v.normal * d
    bm.normal_update()


def skin_fold(bm, path, depth, width, lip=0.6, x_min=0.0, x_max=9.0, z_min=-1.0):
    """Carves one heavy skin fold into the fused surface (for a species' surface hook): a groove
    along `path`, a polyline of (y, z) points in the side view, applied on both flanks where
    x_min <= |x| <= x_max and z >= z_min, with a rolled lip of skin hanging over it on the left
    of the path direction (lip = its height as a fraction of depth). width = groove half-width."""
    segs = [(Vector(a), Vector(b)) for a, b in zip(path, path[1:])]
    reach = width * 3.5
    for v in bm.verts:
        ax = abs(v.co.x)
        if ax < x_min or ax > x_max or v.co.z < z_min:
            continue
        q = Vector((v.co.y, v.co.z))
        best, side = 1e9, 0.0
        for a, b in segs:
            ab = b - a
            t = max(0.0, min(1.0, (q - a).dot(ab) / max(ab.length_squared, 1e-9)))
            dist = (q - (a + ab * t)).length
            if dist < best:
                best = dist
                side = 1.0 if ab.x * (q - a).y - ab.y * (q - a).x > 0 else -1.0
        if best > reach:
            continue
        fade = 1.0
        if x_min > 0:
            fade = nh.smoothstep(x_min, x_min + width * 3, ax)
        groove = -math.exp(-(best / width) ** 2)
        roll = lip * math.exp(-((best - width * 1.6) / (width * 1.1)) ** 2) if side > 0 else 0.0
        v.co += v.normal * (depth * fade * (groove + roll))


# ---------------------------------------------------------------- crisp details

class Surface:
    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def hit(self, origin, direction):
        loc, normal, _i, _d = self.tree.ray_cast(Vector(origin), Vector(direction).normalized())
        if loc is None:
            loc, normal, _i, _d = self.tree.find_nearest(Vector(origin))
        return loc, normal


# ---------------------------------------------------------------- opt-in face detail

def face_on(s):
    """True when the Spec opts into any of the face fields (else the old head is built untouched)."""
    return bool(s.face != "default" or s.eye_style != "bead" or s.eye_sink or s.orbit_rim or s.brow
                or s.cheek or s.nose_pad or s.nostrils or s.lip or s.lip_r or s.face_res or s.ear_cup
                or s.face_col is not None)


def eye_frame(n, up):
    """(across, up) unit axes in the plane of an eye looking along n."""
    a = n.cross(up)
    a = a.normalized() if a.length > 1e-6 else Vector((1, 0, 0))
    u2 = a.cross(n).normalized()
    return a, (u2 if u2.dot(up) >= 0 else -u2)


def eye_cast(L, surf, sx):
    """(point, normal) where the eye sits on `surf`: cast toward eye_pos from the side (eye_fwd 0)
    or from straight ahead (eye_fwd 1), in the head's frame."""
    s = L.s
    ex, ey, ez = s.eye_pos
    f = max(0.0, min(1.0, s.eye_fwd))
    target = Vector(L.h(sx * ex * (0.3 + 0.7 * f), ey, ez))
    out = L.hv(sx * (1.0 - f) + 1e-4 * sx, -f, 0.6 if s.eye_up else 0.0)
    return surf.hit(target + out * 2.0, -out)


def _snout_r_at(s, f):
    sr0, sr1 = s.snout_r
    return sr0 + (sr1 - sr0) * max(0.0, min(1.0, f))


def lip_points(L):
    """The mouth line, head-local [(y, z)] from the corner to the front of the snout tip."""
    s = L.s
    if s.lip_path:
        return [Vector(p) for p in s.lip_path]
    pts = []
    n = 6
    for i in range(n + 1):
        f = s.lip_corner + (1.0 - s.lip_corner) * i / n
        p = Vector(L.snout_pt(f)) + Vector((0, 0, -_snout_r_at(s, f) * s.lip_z))
        pts.append(Vector((p.y, p.z)))
    sr1 = s.snout_r[1]
    tip = Vector(L.snout_pt(1.0)) + Vector(L.snout_dir()) * sr1 * 0.85 + Vector((0, 0, -sr1 * s.lip_z))
    pts.append(Vector((tip.y, tip.z)))
    return pts


def _seg_dist(q, pts):
    best = 1e9
    for a, b in zip(pts, pts[1:]):
        ab = b - a
        t = max(0.0, min(1.0, (q - a).dot(ab) / max(ab.length_squared, 1e-12)))
        best = min(best, (q - (a + ab * t)).length)
    return best


def nose_tip(L):
    """Head-local centre of the nose pad (front of the snout tip)."""
    s = L.s
    return Vector(L.snout_pt(1.0)) + Vector(L.snout_dir()) * s.snout_r[1] * 0.55


def face_shells(b, L):
    """Fused face parts (before fuse()): brow ridges / supraorbital bar, orbit rims, cheeks, the
    nose pad and the upper-lip rolls. The eye positions come from casting onto the unfused shells."""
    s, c = L.s, L.s.coat
    k = s.head_len
    r = s.eye * k
    up, fwd = L.hv(0, 0, 1), L.hv(0, -1, 0)
    surf = Surface(b.bm)
    eyes = [(sx,) + tuple(eye_cast(L, surf, sx)) for sx in (-1, 1)]
    for sx, p, n in eyes:
        if s.brow > 0:
            # oriented to the eye: long across it, short along its gaze, brow-high (no shelf)
            a, u2 = eye_frame(n, up)
            b.add(nh.ellipsoid(tuple(p + u2 * r * 1.0 - n * r * 0.2), (r * 1.5, r * 0.8, r * s.brow * 0.6),
                               subdivisions=3, rotation=Matrix((a, n, u2)).transposed()), c)
        if s.orbit_rim > 0:
            a = n.cross(up)
            a = a.normalized() if a.length > 1e-6 else Vector((1, 0, 0))
            bb = a.cross(n).normalized()
            ring = [p + (a * math.cos(t * math.tau / 14) + bb * math.sin(t * math.tau / 14)) * r * 1.3
                    for t in range(15)]
            b.add(nh.tube([tuple(q) for q in ring], [r * s.orbit_rim] * len(ring), sides=8), c)
        if s.cheek > 0:
            cc = p - up * r * 1.5 - n * r * 0.2 - fwd * r * 0.6
            b.add(nh.ellipsoid(tuple(cc), (s.cheek * k, s.cheek * 1.2 * k, s.cheek * 0.8 * k), subdivisions=3), c)
    if s.brow > 0 and s.brow_bar:
        (_, pl, _nl), (_, pr, _nr) = eyes
        gl = (pl + pr) * 0.5 + up * r * 0.85 + fwd * r * 0.45
        b.add(nh.tube([tuple(pl + up * r * 1.0), tuple(gl), tuple(pr + up * r * 1.0)],
                      [r * s.brow * 0.5, r * s.brow * 0.45, r * s.brow * 0.5], sides=12), c)
    sr1 = s.snout_r[1]
    if s.nose_pad > 0:
        b.add(nh.ellipsoid(L.h(*nose_tip(L)), (sr1 * s.nose_pad * s.snout_flat * k, sr1 * 0.5 * s.nose_pad * k,
                                               sr1 * s.nose_pad * 0.85 * k), subdivisions=3), c)
    if s.lip_r > 0:
        lp = lip_points(L)
        for sx in (-1, 1):
            pts, rr = [], []
            for i, q in enumerate(lp[:-1]):
                f = s.lip_corner + (1.0 - s.lip_corner) * i / (len(lp) - 2)
                x = _snout_r_at(s, f) * s.snout_flat * 0.78
                pts.append(L.h(sx * x, q.x, q.y + s.lip_r * 0.4))
                rr.append(s.lip_r * k * (0.6 + 0.4 * i / (len(lp) - 2)))
            b.add(nh.tube(pts, rr, sides=10), c)
        q = lp[-1]
        b.add(nh.ellipsoid(L.h(0, q.x + sr1 * 0.35, q.y + s.lip_r * 0.4),
                           (sr1 * s.snout_flat * 0.75 * k, s.lip_r * 1.2 * k, s.lip_r * 1.1 * k)), c)


def subdivide_head(bm, L, times):
    """More vertices where the face is carved (round the orbits and nostrils, along the mouth
    line) so the carving holds its shape without spending triangles on the rest of the head."""
    s = L.s
    k = s.head_len
    surf = Surface(bm)
    sites = [(p, s.eye * k * 2.6) for _sx, p, _n in (((sx,) + tuple(eye_cast(L, surf, sx))) for sx in (-1, 1))]
    if s.nostrils > 0:
        rn = s.nostrils * s.snout_r[1] * k
        sites += [(p, rn * 3.0 + s.snout_r[1] * k * 0.3) for _sx, p, _n in
                  (((sx,) + tuple(nostril_anchor(L, surf, sx))) for sx in (-1, 1))]
    lp = lip_points(L) if (s.lip > 0 or s.lip_r > 0) else None
    lw = max(0.02, s.lip * 1.2) * 3.0
    R = k * (0.6 + 0.8 * s.snout)

    def near(co):
        if (co - L.head_c).length > R:
            return False
        if any((co - p).length < rad for p, rad in sites):
            return True
        if lp is not None:
            q = L.local(co)
            return q.y < lp[0].x + lw and _seg_dist(Vector((q.y, q.z)), lp) < lw
        return False

    for _ in range(times):
        edges = [e for e in bm.edges if near(e.verts[0].co) and near(e.verts[1].co)]
        if not edges:
            return
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, smooth=0.0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    # relax the finer patches so the old facets don't show as ridges
    hv = [v for v in bm.verts if near(v.co)]
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=hv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()


def nostril_anchor(L, surf, sx):
    s = L.s
    sr1 = s.snout_r[1]
    t = nose_tip(L) + Vector((sx * sr1 * 0.35 * s.snout_flat * s.nostril_spread, 0, sr1 * s.nostril_z))
    d = Vector(L.snout_dir())
    if s.nostril_back:
        t = t - d * s.nostril_back
    if s.nostril_style == "side":
        out = L.hv(sx * 0.75, d.y * 0.65, d.z * 0.65)
    elif s.nostril_style == "slit":
        out = L.hv(sx * 0.45, d.y * 0.9, d.z * 0.9)
    else:
        out = L.hv(sx * 0.15, d.y, d.z)
    target = Vector(L.h(*t))
    return surf.hit(target + out * 1.5, -out)


def face_sculpt(bm, L):
    """After fuse(): optional head subdivision, then carve the orbits, nostril pits and mouth line.
    Stores L.face_eyes [(side, point, normal)] and L.face_nostrils for face_details()."""
    s = L.s
    k = s.head_len
    if s.face_res > 0:
        subdivide_head(bm, L, s.face_res)
    bm.normal_update()
    surf = Surface(bm)
    r = s.eye * k
    L.face_eyes = [(sx,) + tuple(eye_cast(L, surf, sx)) for sx in (-1, 1)]
    L.face_nostrils = [(sx,) + tuple(nostril_anchor(L, surf, sx)) for sx in (-1, 1)] if s.nostrils > 0 else []
    R = s.head_len * (0.95 + s.snout)
    head_v = [v for v in bm.verts if (v.co - L.head_c).length < R]
    if s.eye_sink > 0:
        for _sx, p, n in L.face_eyes:
            rad, depth = r * 1.35, r * s.eye_sink
            for v in head_v:
                d = (v.co - p).length
                if d < rad:
                    v.co -= n * depth * (1 - (d / rad) ** 2) ** 2
    rn = s.nostrils * s.snout_r[1] * k
    for _sx, p, n in L.face_nostrils:
        rad = rn * 1.5
        for v in head_v:
            d = (v.co - p).length
            if d < rad:
                v.co -= n * rn * 0.7 * (1 - (d / rad) ** 2) ** 2
    if s.lip > 0:
        lp = lip_points(L)
        w = max(0.02, s.lip * 1.2)
        y_back = lp[0].x + w * 2
        for v in head_v:
            q = L.local(v.co)
            if q.y > y_back:
                continue
            dd = _seg_dist(Vector((q.y, q.z)), lp)
            if dd < w * 2.5:
                v.co -= v.normal * s.lip * k * math.exp(-(dd / w) ** 2)
    bm.normal_update()


def sculpt(bm, L, c, r, d, mirror=True, axis=None, res=0):
    """Species helper for surface(bm, L) (not called by the builder): push the fused skin inside the
    head-local ellipsoid centre c, radii r (head units) by d head units with a smooth falloff, along
    each vertex normal (axis None) or along axis, the head-local outward direction of that patch (e.g.
    (1, 0, 0) for the side of the +x snout, (0, 0, 1) for the top); + out, - in. mirror: also at -x.
    res: first subdivide (and relax) the skin inside 1.3x the ellipsoid this many times, so a sharp
    hollow holds its shape. Use it to shape a species' snout (nasal notch, dished face, muzzle planes)."""
    k = L.s.head_len
    cs = [Vector(c)] + ([Vector((-c[0], c[1], c[2]))] if mirror and abs(c[0]) > 1e-6 else [])
    R = (max(r) + 0.01) * k

    def inside(co, cc, grow):
        q = L.local(co) - cc
        return (q.x / r[0]) ** 2 + (q.y / r[1]) ** 2 + (q.z / r[2]) ** 2 < grow

    for _ in range(res):
        edges = [e for e in bm.edges if any(inside(e.verts[0].co, cc, 1.7) and inside(e.verts[1].co, cc, 1.7)
                                            for cc in cs)]
        if edges:
            bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, smooth=0.0)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    if res:
        hv = [v for v in bm.verts if any(inside(v.co, cc, 1.7) for cc in cs)]
        for _ in range(2):
            bmesh.ops.smooth_vert(bm, verts=hv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update()
    for cc in cs:
        cw = Vector(L.h(*cc))
        ax = None
        if axis is not None:
            a = Vector(axis)
            if cc.x * c[0] < 0:
                a.x = -a.x
            ax = L.hv(*a)
        for v in bm.verts:
            if (v.co - cw).length > R:
                continue
            q = L.local(v.co) - cc
            t = (q.x / r[0]) ** 2 + (q.y / r[1]) ** 2 + (q.z / r[2]) ** 2
            if t < 1.0:
                v.co += (ax if ax is not None else v.normal) * d * k * (1.0 - t) ** 2
    bm.normal_update()


def cup_ear(mb, L, sx):
    """A crisp cupped ear: a thin bowl (ear_cup deep) opening sideways / turned forward (ear_turn),
    its base sunk into the head; the concave side painted ear_inner."""
    s = L.s
    E = s.ear
    Lh = E * 0.5
    wdef = {"point": 0.32, "round": 0.45, "primate": 0.42}.get(s.ear_shape, 0.4)
    W = E * (s.ear_w or wdef)
    T = W * 0.14
    base = (Vector((sx * s.ear_pos[0], s.ear_pos[1], s.ear_pos[2])) if s.ear_pos
            else Vector((sx * s.head_w * 0.6, 0.18, s.head_h * 0.75)))
    a = math.radians(s.ear_angle)
    u = Vector((sx * math.sin(a), 0.25, math.cos(a))).normalized()
    tr = math.radians(s.ear_turn)
    t = Vector((sx * math.cos(tr), -math.sin(tr), 0))
    t = (t - u * t.dot(u)).normalized()
    wa = u.cross(t).normalized()
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        nx, ny, nz = v.co.normalized()
        s01 = (nz + 1) * 0.5
        if s.ear_shape == "point":
            wf = 1.25 * (1.0 - 0.8 * s01 ** 1.3)
        elif s.ear_shape == "primate":
            wf = 1.0 + 0.15 * (1 - s01)          # C-shaped, a little broader below
        else:
            wf = 1.0
        X = nx * W * wf
        U = nz * Lh
        Tt = ny * T + s.ear_cup * W * (nx * wf) ** 2 * (0.6 + 0.4 * s01)
        q = base + u * (Lh * 0.72 + U) + wa * X + t * Tt
        v.co = Vector(L.h(*q))
    tm = L.hv(*t)
    inner = s.ear_inner or nh.lerp(s.coat, (0.78, 0.55, 0.50), 0.45)
    mb.add(bm, lambda co, n: inner if n.dot(tm) > 0.3 else s.coat)


def lid_cap(at, n, side, rad, cut):
    """An eyelid: the part of a sphere (centre at, radius rad) whose direction d has
    d.side > cut and faces forward (d.n > -0.1), as an open skin cap over the eyeball."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    gone = [v for v in bm.verts if v.co.normalized().dot(side) < cut or v.co.normalized().dot(n) < -0.1]
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    for v in bm.verts:
        v.co = Vector(at) + v.co.normalized() * rad
    return bm


def face_details(mb, L, surf):
    """Crisp face parts after fuse(): eyes set in the carved orbits (eye_style "set"), lower lids,
    nostril openings and cupped ears."""
    s = L.s
    k = s.head_len
    r = s.eye * k
    up, fwd = L.hv(0, 0, 1), L.hv(0, -1, 0)
    skin = s.face_col or s.coat
    if s.eye_style == "set":
        for _sx, p, n in L.face_eyes:
            at = p - n * r * (0.75 + 0.4 * s.eye_sink)     # eyeball front about flush with the old skin
            a, u2 = eye_frame(n, up)
            rot = Matrix((a, n, u2)).transposed()
            # eyeball (iris colour), black pupil, catchlight, and a thin dark socket ring behind it
            mb.add(nh.ellipsoid(tuple(at - n * r * 0.35), (r * 1.3, r * 0.4, r * 1.15), subdivisions=2, rotation=rot),
                   tuple(c * 0.5 for c in skin))
            mb.add(nh.ellipsoid(tuple(at), (r, r * 0.9, r), subdivisions=3, rotation=rot), s.iris or (0.30, 0.19, 0.09))
            mb.add(nh.ellipsoid(tuple(at + n * r * 0.62), (r * 0.42, r * 0.3, r * 0.42), subdivisions=2, rotation=rot),
                   (0.01, 0.01, 0.01))
            mb.add(nh.ellipsoid(tuple(at + (n * 0.85 + u2 * 0.4 + fwd * 0.15).normalized() * r * 0.92), (r * 0.15,) * 3,
                                subdivisions=1), (0.95, 0.95, 0.92))
            # lids: caps of skin hugging the eyeball (concentric, a little larger), the upper one
            # hooding its top third, the lower one (lid > 0) its bottom edge
            lidc = tuple(c * 0.85 for c in skin)
            mb.add(lid_cap(at, n, u2, r * 1.08, 0.3), lidc)
            if s.lid > 0:
                mb.add(lid_cap(at, n, -u2, r * 1.06, 1.0 - s.lid * 1.6), lidc)
    rn = s.nostrils * s.snout_r[1] * k
    for sx, p, n in L.face_nostrils:
        if s.nostril_style == "slit":
            a, u2 = eye_frame(n, up)
            tw = Matrix.Rotation(sx * 0.35, 3, n)          # top of the slit leaning outward
            rot = (tw @ Matrix((a, n, u2)).transposed())
            mb.add(nh.ellipsoid(tuple(p - n * rn * 0.75), (rn * 0.42, rn * 0.28, rn * 1.0), subdivisions=2,
                                rotation=rot), (0.03, 0.02, 0.02))
            continue
        if s.nostril_style == "side":
            rad = (rn * 0.45, rn * 1.1, rn * 0.6)
        else:
            rad = (rn * 0.8, rn * 0.5, rn * 0.65)
        mb.add(nh.ellipsoid(tuple(p - n * rn * 0.55), rad, subdivisions=2), (0.03, 0.02, 0.02))
    if s.ear > 0 and s.ear_cup > 0:
        for sx in (-1, 1):
            cup_ear(mb, L, sx)


def details(mb, L, surf):
    s, k = L.s, L.s.head_len
    if face_on(s):
        face_details(mb, L, surf)
    for sx in ((-1, 1) if s.eye_style == "bead" else ()):
        ex, ey, ez = s.eye_pos
        target = Vector(L.h(sx * ex * 0.3, ey, ez))
        origin = target + Vector((sx * 2.0, 0, 0.6 if s.eye_up else 0.0))
        p, n = surf.hit(origin, target - origin)
        r = s.eye * k
        mb.add(nh.ellipsoid(tuple(p - n * r * 0.5), (r, r, r * 0.85), subdivisions=2), EYE)
        mb.add(nh.ellipsoid(tuple(p + n * r * 0.45 + Vector((0, -r * 0.2, r * 0.25))), (r * 0.25,) * 3,
                            subdivisions=1), EYE_SHINE)
    if s.nose_col is not None and s.nose_pad <= 0:
        tip = Vector(L.h(*(L.snout_pt(1.0) + Vector(L.snout_dir()) * 1.0)))
        p, n = surf.hit(tip, Vector(L.h(*L.snout_pt(0.6))) - tip)
        r = s.snout_r[1] * k
        mb.add(nh.ellipsoid(tuple(p + n * r * 0.05), (r * 0.75 * s.snout_flat, r * 0.25, r * 0.5), subdivisions=2),
               s.nose_col)
    for hn in s.horns:
        if not hn.fuse:
            for shell, root, tip in horn_shells(L, hn):
                if hn.material == "skin":
                    mb.add(shell, hn.color)
                else:
                    mb.add(shell, horn_paint(s, hn, root, tip), alpha=horn_alpha(hn))


def build(s, extra=None, more=None, surface=None):
    """--rest (s.rest): the belly settles near the ground on folded legs (rest_spec()/leg_rest(),
    the nh_pal_quad equivalent of nh_neo_quad.rest_spec()/leg_front_rest()/leg_hind_rest()) - see
    that module's rest_spec() docstring. torso()/head()/tail() all read off Layout(s) (built from
    the lowered spec below), so they settle with the rest of the body automatically; a species'
    own extra()/surface()/more() hook may still assume the walking pose's leg/tail positions, so
    check each one before shipping its REST export (same caveat as nh_neo_quad species)."""
    rs = rest_spec(s) if s.rest else s
    L = Layout(rs)
    b = nh.MeshBuilder()
    torso(b, L)
    w = rs.width * 0.78
    if rs.rest:
        leg_rest(b, L, -w, True)
        leg_rest(b, L, w, True)
        leg_rest(b, L, -w * 1.05, False)
        leg_rest(b, L, w * 1.05, False)
    else:
        leg(b, L, -w, True, -s.stride)
        leg(b, L, w, True, s.stride)
        leg(b, L, -w * 1.05, False, s.stride)
        leg(b, L, w * 1.05, False, -s.stride)
    head(b, L)
    tail_pts = tail(b, L)
    if extra:
        extra(b, L)
    if face_on(s):
        face_shells(b, L)
    fused = b.fuse(voxel=s.voxel, smooth=5, smooth_factor=0.5, max_tris=s.max_tris)
    displace(fused, s)
    if face_on(s):
        face_sculpt(fused, L)
    if surface:  # species-specific sculpting of the fused skin (folds, creases): surface(bm, L)
        surface(fused, L)
        fused.normal_update()
    surf = Surface(fused)
    belly, _n = surf.hit((0, 0.0, -0.5), (0, 0, 1))
    mb = nh.MeshBuilder()
    paint = Painter(L, tail_pts)
    # keep hoof colour (painted on the parts) where the fused surface came from hooves
    col = fused.loops.layers.color["Col"]
    for f in fused.faces:
        for l in f.loops:
            c0 = l[col]
            if s.foot == "hoof" and l.vert.co.z < s.foot_r * 1.9 and abs(c0[0] - HOOF[0]) < 0.12 and c0[0] < 0.3:
                continue
            # fused horns / knobs (add_marked): their own gradient and material mark
            mi = marked_index(c0)
            if mi >= 0:
                fn, alpha = L.marked[mi]
                pc = fn(l.vert.co, l.vert.normal)
                l[col] = (pc[0], pc[1], pc[2], alpha)
                continue
            pc = paint(l.vert.co, l.vert.normal)
            if s.mane > 0 and all(abs(c0[i] - s.mane_col[i]) < 0.05 for i in range(3)):
                pc = s.mane_col
            l[col] = (pc[0], pc[1], pc[2], 1.0)
    mb.add(fused)
    details(mb, L, surf)
    if more:
        more(mb, L, surf)
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    zmin_shift = 0.0
    print(f"{s.name}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


def main(spec, extra=None, more=None, surface=None):
    nh.run(lambda: build(spec, extra, more, surface), spec.name, ground=spec.ground,
           views=((35, 20), (-90, 5), (150, 35)))
