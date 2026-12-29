# Vulcanops jennyworthyae (Vulcanops)

## 1. Identity
Mystacinidae (New Zealand burrowing / short-tailed bats), Chiroptera. Giant extinct burrowing bat.
Closest living look-alike: New Zealand lesser short-tailed bat, *Mystacina tuberculata* (used for all appearance).
Known only from teeth, jaw and limb-bone fragments (Hand et al. 2018, Sci. Rep.), so the whole look is inferred.

## 2. Age
Early Miocene, St Bathans Fauna (Bannockburn Fm, Otago), ~19-16 Ma. Game: Neogene-Neogene. OK.

## 3. Size
Mass ~40 g estimated from teeth (Wikipedia; Hand et al. 2018), ~3x *Mystacina* (12-15 g).
*Mystacina*: head-body 60-70(-80) mm, forearm 40-45 mm, wingspan 280-300 mm, ear 17-19 mm, tail ~7 mm + ~20 mm
uropatagium (Plazi/Daniel 1979; ADW). Isometric scaling by (40/14)^(1/3)=1.42: head-body ~9-10 cm, total with tail
~11-12 cm, wingspan ~40-43 cm. sizeCm 12 (body) is consistent - unchanged.

## 4. Sexes and life stages
Not known; *Mystacina* shows little dimorphism. Adult modelled.

## 5. Body plan and proportions (from *Mystacina*: Ford plate dorsal, iNat spread-wing photo, field head photo)
- Wingspan : head-body ~4.0-4.4 (280-300 / 65-70 mm). Model: 2.00 / 0.49 = 4.1.
- Head ~0.30 of head-body; short blunt muzzle with forward-facing tubular nostrils. Model 0.29.
- Ears large, separate, pointed-oval, upright-forward, long narrow tragus; ear ~0.27 of head-body. Model 0.27.
- Eyes small. Stocky, thick-furred body, egg cross-section.
- Wings: short, broad, low aspect ratio, thick leathery membranes; wing folds tightly for walking.
  Wrist about level with the head in spread view; plagiopatagium attaches at the ankle.
- Thumb long with a claw bearing an extra talon (unique to Mystacina); feet with clawed toes (also talons).
- Tail short (~7 mm), emerges through the upper surface of a modest uropatagium.
- Posture: modelled in flight, wings spread with slight dihedral.

## 6. Surface
Dense velvety fur (body), bare leathery membranes, ears and forearms. Geometry: ears, tragus, digits, claws, nostrils.

## 7. Colour (inferred from *Mystacina*)
Grey-brown to brown back, paler belly; membranes dark grey-brown; ears brownish, pinker inside.

## 8. Posture and movement
Slow, manoeuvrable flight; much foraging on the ground, walking quadrupedally on folded wings; roosts in tree
cavities in groups. mapStyle Swarm, colonySize 6, wingBeat 7 - fine.

## 9. Physiology and ecology
Omnivore: arthropods plus plant food (large blunt hypocone suggests more plant eating than living mystacinids).
Subtropical forest.

## 10. References
- https://en.wikipedia.org/wiki/Vulcanops - mass, age, material, diet.
- https://en.wikipedia.org/wiki/New_Zealand_lesser_short-tailed_bat ; Plazi treatment of *M. tuberculata* (measurements); ADW account.
- Hand et al. 2018, Sci. Rep. 8:235 (description; no full-body restoration used).
- Photos (scratch refs):
  - Ford, "Mystacina tuberculata" plate (Wikimedia, 01_MystacinaTuberculataFord) - TOP/dorsal, wings spread.
  - iNaturalist 464903265 (Aman Hunt, CC BY-NC) - spread wings, near dorsal/three-quarter.
  - Wikimedia 03_Mystacina_tuberculata_13020651 - head, front/three-quarter (ears, tragus, nostrils).
  - iNaturalist 171398837 (Chris Ecroyd, CC BY) - SIDE, walking on the ground.
  - Auckland Museum specimen LM318 - dorsal (folded).
- No skeleton of Vulcanops exists (fragmentary). No true in-flight head-on photo found (Wikimedia rate-limited, iNat
  checked); front view inferred from the head photo and the spread-wing views.

## 11. Data problems
None found: sizeCm 12, Neogene, Swarm map fields and description are consistent with sources.

## Face (2026-12-14 face rework, from *Mystacina tuberculata*)
Face photos: FRONT - iNaturalist 38205816 (Michael Jones, CC BY-NC), head-on in a glove; SIDE - iNaturalist 20865684
(Kirsty Myron, CC BY-NC), near-lateral profile; 3/4 side - Wikimedia Mystacina_tuberculata_13020651.
Landmarks: high domed, thick-furred crown with a clear stop in front of the eyes; short blunt muzzle (eye to nose tip
~ head height at the eye) with puffy bristly upper-lip pads; a fleshy, upturned nose of two short nostril tubes
separated by a shallow cleft, nostrils opening forward-outward; long mouth line from under the nose to below the eye;
small beady black eyes (~0.06-0.07 of head length) set at ~0.75 of the way from nose tip to ear base, mid-height;
large separate pointed-oval ears with rounded tips, splayed ~30-40 deg from vertical, openings facing forward-outward,
with a long narrow pale tragus (~half ear length). The old model had a long sloping shrew-like wedge head, two
separate nostril balls, no mouth, eyes halfway along the muzzle and forward-facing, blade-like ears with jagged tragi.
Rework (species script only): new head loft rows (stop + crown), lip pads, cheeks, recessed jaw, paired tubular nose
on a nose pad, mouth line and bare darker muzzle in the paint, eyes moved back/up, rounded ear tips, ears rotated
~45 deg outward and splayed, long pale tragus, tousled crown/cheek fur displacement. Whiskers not modelled (too fine).

## Face re-audit (2026-12-28)
- **New Mystacina face refs** (iNaturalist research grade): obs 05 (3/4 head), obs 07 (head-on in hand), obs 08 (side profile, mouth open) and 04 (spread wings, ventral), in scratch inat_mysta.
- **r0 problems**:
  - The paired nostril tubes were two dark balls 0.016 wide each, with black openings on a dark pad, so they read as a pair of goggle eyes on the nose tip.
  - The real eyes faced straight sideways and were invisible head-on (the photos show them from the front).
- **Fixes**:
  - the nostril tubes were removed; the nose is now one small upturned pad (0.021 wide, a low-contrast brown) with two small nostrils opening forward-up;
  - the lip pads were narrowed (x 0.022 → 0.017) and the cheeks too (0.036 → 0.033), so the muzzle tapers as in the front photo;
  - the eyes are now r 0.0066 at (±0.0385, -0.218, 0.037), set side-forward on the head surface (probed at x 0.0385) with a dark lid rim, and show in the front view.
- Tris 14,448 → 13,770. Unverified in-game. The body is still inferred from Mystacina (Vulcanops is known only from teeth and bone fragments).
