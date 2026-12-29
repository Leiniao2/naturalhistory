# Machairodus aphanistus (dossier)

## 1. Identity
Machairodus aphanistus Kaup, 1832. Felidae, Machairodontinae (Machairodontini). Early, lion/tiger-sized
scimitar/sabre-toothed cat of Late Miocene Eurasia. Closest living look-alike: lion/tiger with a long neck,
narrow skull and blade-like upper canines.

## 2. Age
PBDB (taxa/single, M. aphanistus): Langhian-Piacenzian range of occurrences (15.98-2.58 Ma, 19 occs); main
record Vallesian-Turolian (~11-8.5 Ma, Batallones-1 MN10, Pikermi). Game: Neogene-Neogene. OK.

## 3. Size
Wikipedia (Machairodus): "comparable to a tiger in size", 117-285 kg, mean ~153 kg. Salesa et al. skeletal
(Wikimedia "Machairodus aphanistus and Promegantereon ogygia", CC BY 4.0) with 50 cm bar. Head-body ~1.9-2.2 m.
Game sizeCm 200 (longest side) - fine, unchanged.

## 4. Sexes
Marked dimorphism: males much larger, relatively larger canines (Anton, chasingsabretooths 2018). Model = adult male.

## 5. Body plan (measured on Anton side restoration + Salesa skeletal)
- nose-to-rump : withers height = 2.2 (Anton), 1.96 (skeletal). Model r6 ~2.0.
- head length : nose-rump = 0.13 (Anton), 0.14 (skeletal). Model r1 0.21-0.23 (too big) -> r6 ~0.17.
- neck proportionally longer than a tiger's (Anton, Linnean Soc. 2020); head held about withers level, a
  neck-length ahead of the shoulder. Model r1: head tucked against chest -> r6 neck visible, narrower than chest.
- withers slightly higher than croup; long limbs; belly clearance ~0.45 of withers height (model ~0.47).
- digitigrade, 4 visible toes per foot, retractile claws; small orbits, narrow skull.
- upper canines: long, thin, laterally flattened, knife-like, tip reaching about the mandibular flange/chin
  (Batallones skull replicas, Pikermi canine). Mostly sheathed by the lips in life (Anton).
- tail: skeletal tail reaches near ground; Anton tail ends at hock. Model in between (kept).

## 6. Surface
Short fur; muscle masses (shoulder, haunch) in geometry, fur texture in normal map.

## 7. Colour (inferred)
Anton's restorations: tawny-olive with dark broken vertical stripes and blotches on flanks and legs, pale
belly/throat/muzzle. Model now: tawny coat with faint vertically drawn-out dark blotches (inferred).

## 8. Posture and movement
Walking/running Ground quadruped; ambush predator, good jumper, not a long-distance chaser. mapStyle Ground,
mapGait Run, mapLegs 2 (same as the other cats). mapHip 0.44 -> 0.47 (builder-measured belly/height after
the lowered, longer-necked head).

## 9. Ecology
Hypercarnivore, Hipparion/large ungulate prey; open woodland/savanna.

## 10. References
- side: Anton, "machairodus-dimorfismo" (chasingsabretooths.wordpress.com/2018/02/24/...) - best side profile.
- front/three-quarter: Anton, "machairodus-couple" (same page), resting pair, one head-on.
- skeleton lateral: commons File:Machairodus_aphanistus_and_Promegantereon_ogygia.jpg (Salesa et al.).
- skeleton second angle: commons File:Machairodus_NNHM.jpg (slab, lateral-oblique);
  File:Machairodus_giganteus.JPG skull 3/4; Batallones skull/mandible replicas (commons).
- top view: no top view found (searched Commons and Anton's blog); inferred from lion/tiger dorsal outline
  (neck narrower than shoulders, head wider than neck).

## 11. Data problems
- mapHip 0.44 -> 0.47 (fixed). Description text consistent with sources. No other changes.

## Face (face rework, 2026-12-14)
Refs: front = Anton "machairodus-couple" (head-on male, chasingsabretooths 2018); side = Anton "machairodus-dimorfismo"
profile; skull = Commons "Machairodus aphanistus female skull - Batallones" (long low cranium, straight nasal line, canine
tip at the mandibular flange); soft parts checked on lion photos (Commons "Male lion face", "Battle Face" profile).
Old face scored front 0 / side 1: bead eyes at the forehead corners, nose leather level with the eyes on a short
round snout, a bulbous all-white muzzle with a wide dark band reading as an open mouth, tiny disc ears, notch
behind the skull. New head (species script only, builder untouched): lower, longer cranium + occiput blended into the
neck; taller forehead; one straight ~27 deg slope from forehead to a pinkish-brown triangular nose leather now well
below the eyes (top : eye : nose : chin ~ 0.39 : 0.61 : 1 of face height, as in Anton/lion); almond eyes sunk
under brow ridges with dark rims, slit-round pupils and pale under-eye patches; narrower cheeks; smaller whisker pads
and a closed mouth with a thin lip seam; pale chin/pad fronts only, darker bridge and small forehead spots; larger
rounded upright ears with dark backs. Sabres raised 0.025 head units so only the tips clear the chin (Anton shows
them sheathed). Head remeshed at 6.5 mm voxel and spared from decimation (body decimated harder); LOD0 20368 -> 19876.
Face now 2 front / 2 side. mapHip hint 0.47 -> 0.46 only because the taller ears raise the top (belly unchanged; data
left at 0.47).

## Model review 2026-12-28 (b22), 7 rounds
Refs: en.wikipedia media list - Machairodus_from_Cerro_de_Batallones (Anton-style restoration, lying, side), Machairodus_aphanistus_reconstructed (skull / musculature / head plate, side), Machairodus.png (old illustration, three-quarter), Batallones-1 skeleton slab; living-relative body and face: iNaturalist research-grade lion photos (obs 18038547 lioness head-on face; others side/three-quarter).
Findings: the builder's limbs were stacks of blobs - a flat forearm cap sticking out behind the elbow (the "slab" on the near foreleg), block forearms, clown-shoe paws ~1.4x forearm width, a withers hump and muscle ripples; eyes large lemon-yellow beads; muzzle narrow next to lion/Anton.
Changes (species script only; builder untouched): new cat_torso / cat_front_leg / cat_hind_leg / cat_paw installed over nh_sabretooth for this species (install_cat_body(module), reusable by the other sabretooth scripts): deep keeled chest, tucked-up loin, flush withers, continuous upper arm -> rounded elbow -> forearm starting inside the elbow and tapering to a slim wrist, short pastern, compact paws (r 0.098 -> 0.082, toes tucked), stifle and hock spheres, lean gaskin; body smoothing x2.4. Face: muzzle bridge 15 % wider, cheeks and whisker pads fuller, nose leather 18 % wider; eyes amber-brown (0.50,0.34,0.10) instead of lemon, slightly smaller and set into the lids. LOD0 19876 -> 19869 tris (budget-capped). mapHip still 0.47 (builder print).
Left: a faint crease where the near forearm meets the elbow; coat pattern still the builder's blotches. Unverified in-game.
Later in the same session: a rounded point-of-shoulder joint was added under the upper arm (its flat shoulder cap had poked out in front of the near elbow); patches moved into install() so smilodon_gracilis/populator import install_cat_body and _build/_Painter from this script. Re-exported.
