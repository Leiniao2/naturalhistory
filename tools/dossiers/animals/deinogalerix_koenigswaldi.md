# Deinogalerix koenigswaldi (Giant Moonrat)

## 1. Identity
- *Deinogalerix koenigswaldi* Freudenthal 1972, Galericinae (gymnures / moonrats), Erinaceidae, Eulipotyphla.
- Giant insular gymnure (hairy hedgehog relative, no spines) of the Gargano palaeo-island, Italy.
- Closest living look-alike: moonrat *Echinosorex gymnura* (SE Asia), scaled up with a relatively bigger head.

## 2. Age
- Late Miocene, ~10-5 Ma (Wikipedia: "Late Miocene 10-5 Ma"; Gargano fissure fillings). Game: Neogene-Neogene. OK.

## 3. Size
- Skull up to 21 cm; whole animal ~60 cm (Wikipedia, citing Freudenthal 1972 / Butler 1980). The 60 cm is
  usually read as head-and-body. Tail incompletely known; restorations and the moonrat (tail ~0.6-0.7 of HB)
  suggest ~0.5-0.6 HB. Mass not published in sources reached (cat-sized, a few kg, inferred).
- Game sizeCm 60: matches the sourced figure. No change.

## 4. Sexes and life stages
- No known dimorphism. Modelled adult.

## 5. Body plan and proportions (Naturalis Leiden mount, side/three-quarter; moonrat photos)
- Head very large: skull 21 cm of ~60 cm HB = ~0.35 HB. Skull deep behind (tall braincase, sagittal crest),
  rostrum long and evenly tapering - a cone, not a tube (skull photo, Wikimedia "Deinogalerix koenigswaldi head").
- Neck short; back low at the shoulders rising to the lumbar region / hips (mount; moonrat side photos).
- Limbs moderately long, semi-erect; feet plantigrade, 5 clawed toes (erinaceid). Belly clearance ~0.3-0.4 of
  back height in the mount; living moonrats walk more crouched.
- Ears small, rounded, nearly naked (moonrat). Eyes small, mid-side of the head, well behind the snout.
- Tail long, tapering, naked/scaly (moonrat; restorations).
- Top view (moonrat roadkill photo, iNat; three-quarter-from-above iNat photo): teardrop - widest at hips,
  narrowing forward through the short neck into the long cone of the head. No dorsal view of a Deinogalerix
  restoration found (Wikimedia rate-limited; inferred from moonrat + mount).

## 6. Surface
- Coarse, long, shaggy guard hair (no spines). Naked tail, nose pad, ears. Geometry: fur only as gentle
  displacement; detail in the normal map (skin style chosen; the fur bake gave vertical bark-like streaks).

## 7. Colour (inferred)
- Body dark/grizzled brown, paler face (moonrats have a pale head), pink nose, ears and tail. Unknown in the fossil.

## 8. Posture and movement
- Ground walker, trot; solitary or pairs; forages by smell (chemoreception gene fits). mapStyle Ground, mapLegs 2
  (pairs), mapHip 0.33 (model belly/height ~0.37: fine).

## 9. Physiology and ecology
- Insectivore/carnivore: beetles, crickets, snails, probably small vertebrates and carrion. Island gigantism.

## 10. References
- https://en.wikipedia.org/wiki/Deinogalerix - sizes, age, description, diet.
- Villier & Carnevale 2013, JVP 33(4): 902-923, new skeleton (abstract only).
- Wikimedia: Deinogalerix_koenigswaldi-Naturalis-PeterMaas.JPG - mounted skeleton, side/three-quarter (best side).
- Wikimedia: Deinogalerix_koenigswaldi_head.jpg - skull, lateral three-quarter.
- Wikimedia: Echinosorex_gymnurus_431075148.jpg - living moonrat head, front/three-quarter.
- iNaturalist research-grade Echinosorex gymnura photos (api.inaturalist.org): side (walking), three-quarter from
  above, top (roadkill) views.
- Missing: dorsal view of the fossil animal (inferred from moonrat); front view of the skeleton.

## 11. Data problems
- None found. sizeCm 60, ages, map fields and description agree with sources.

## Model notes (2026-12-13)
- nh_neo_quad; species script adds a cone fill for the snout and a neck/shoulder blend ellipsoid.
- Head 0.40, trunk 0.40, tail 0.62 (model units); 11.2k tris LOD0.

## Face (2026-12-14)
- Refs: moonrat front (iNaturalist research-grade photo, head-on), moonrat side (Wikimedia "Haarigel Echinosorex
  gymnura" mount), Deinogalerix skull (Wikimedia, lateral three-quarter) and the Naturalis mount.
- Landmarks: head a deep cone with a straight dorsal line from crown to nose (no stop), deepest behind the eye;
  small black eyes at ~0.44 of the head, mid-side; a dark band through the eye towards the ear (moonrat; inferred
  for the fossil); upper lip and a pink, slightly bulbous rhinarium overhang a short slender lower jaw (chin ~0.12
  head lengths behind the nose), with a mouth line running back to below the eye; full cheeks; small rounded
  naked ears set low at the back of the head.
- Old model faults: anteater/tapir-like tube snout ending in a large pink bulb, no mouth line or jaw, brown bead
  eyes, teddy-bear ears on top of the skull, a cheek lump with a dent behind it.
- Rework (species script only): head lofted from measured rows (top/bottom/half-width at 10 stations), separate
  lower-jaw shell giving the mouth crease, smaller nose pad, low lateral ear discs, black eyes with catchlight, eye
  band and lip colour; voxel 0.010 -> 0.008. LOD0 11.2k -> 16.6k tris. Face scored 2 front and side vs. the moonrat.

## Re-audit 2026-12-28 (body refinement, "still too crude")
- Refs: Commons Naturalis mount (Peter Maas, side/three-quarter skeleton); iNaturalist research-grade Echinosorex
  gymnura (moonrat) photos obs 46714477 (dorsal/three-quarter, face), 203565909 (three-quarter front, face),
  173415790, 302048266 (head in burrow: long pale whiskers, pink rhinarium) - closest living relative for coat.
- Found: trunk a slab with a pinched waist (top view) and stick legs hanging off its sides (front), smooth plastic
  coat with no hair, ears tiny discs, no whiskers.
- Changed (species script only): one closed oval trunk loft (_trunk, 6 sections, up to 1.16 gy wide / 1.10 gz deep,
  rounded ends); legs leg_r .034/.038 -> .040/.046; ears .042 -> .052; shag .0045 -> .011 masked off the snout,
  naked tail and feet; 10 long fine whiskers fanning back from the snout; voxel .008 -> .007; normal map skin -> fur
  (coarse shaggy coat as in moonrats). LOD0 16560 -> 18316 tris; builder mapHip ~0.34 (data 0.33, kept).
- Colour unchanged (brown body, pale face, dark eye band: inferred; moonrats are black with a white head).
