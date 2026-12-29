# Mandrillus sphinx — mandrill

1. **Identity**: *Mandrillus sphinx* (Linnaeus, 1758), mandrill; Cercopithecidae (Papionini), game group Primate (exact at the game's level). Rainforest of Gabon, Cameroon, Equatorial Guinea, Congo. Look-alike: drill (*M. leucophaeus*); closest familiar: baboons.
2. **Age**: no fossil record of the genus in PBDB; game Quaternary OK.
3. **Size**: male head-body 75-95 cm, ~25-30 kg (up to 37); female 55-66 cm, ~10-15 kg; tail 5-10 cm (Wikipedia; ADW). sizeCm 80 OK (male typical).
4. **Sexes**: very dimorphic: male twice the female's mass, with the scarlet nose stripe and pad, pale-blue ribbed paranasal ridges, yellow-orange beard, blue-violet and red rump; female smaller, duller: dark blue-grey ridges, dark muzzle, pinkish nose, small beard. Modelled female `MandrillFemale` (femaleModel, linear 0.8, head 0.21 vs 0.245). Juveniles dark-faced (not modelled).
5. **Body plan**: heavy quadruped monkey, fore and hind limbs similar length, plantigrade-ish hands/feet, stub tail held up; long muzzle (~55-60% of skull) with swollen ribbed ridges, broad nose pad, close-set forward eyes deep under a heavy brow, small round ears, a short crown crest; head carried low when walking, muzzle pointing forward-down.
6. **Surface**: fur; bare face and rump skin; the ridges' ribs are geometry (fused tubes).
7. **Colour** (known): olive-brown fur grizzled yellow, greyer limbs, whitish belly; face as in 4; amber eyes.
8. **Posture**: walks quadrupedally, troops ("hordes") up to hundreds; mostly terrestrial. Game Ground, mapLegs 2, mapHip 0.49, colonySize 3 OK.
9. **Ecology**: omnivore (fruit, seeds, insects, small vertebrates). OK.
10. **References** (refs_md, refs_mdf, refs_mdp, refs_mdfe; Wikimedia Commons): md/05 male walking three-quarter front; md/04 male standing side-3/4; mdp/01 male face front (Chester Zoo); md/01 face 3/4 side; md/02-03 skull side and skeleton; mdf/01 skull front; mdfe/01-04 Limbe Wildlife Centre group incl. female face front and rump from behind (top-ish). No dorsal photo: inferred.
11. **Data problems**: none.

## Model log
- r0: 19.6k tris. A long narrow tube muzzle ending in a red ball; eyes as beads on the sides of the skull (horse-like); a hat-like crown lump; white cheek muffs; no female.
- r1-r4: body shorter and fuller (length 0.46→0.40, girth 0.13/0.15→0.15/0.165), neck raised, head 0.32→0.245 and pitched down 50°; muzzle broader (snout 0.042→0.058); four pale-blue ribs each side with blue grooves painted between them; broad red nose pad with slit nostrils; dark brow bar; forward-facing amber eyes set from the front (builder's side eyes hidden); beard narrowed; female model. LOD0 20.3k tris (max_tris 7200).
- Remaining: brow/eyes still read as a small bar with eyes at its corners rather than deep orbits; fur shading slightly faceted (builder). Face scores 1.

## Re-audit 2026-12-28 (b20, 10 rounds)
- Refs: iNaturalist research-grade M. sphinx (obs photos: male head-on face; male three-quarter side face with beard;
  male sitting in tree; female with infant; rump close-ups; camera-trap walking groups).
- r0 face scored 0: the builder's ellipsoid cranium + tube snout read as a box "hat" with bead eyes on top and a
  tube muzzle hanging out under it. Replaced (in this script only, via q.neck_head override) by a lofted primate
  head: rounded furry cranium (widest 0.33 HL at the cheeks), a smooth forehead slope into a long, broad, flat-sided
  muzzle (half-width 0.24 HL, ~0.5 of the head, was a 0.17 HL tube), blunt nose pad, deep lower jaw; muzzle shortened
  ~20 % (tip t 1.03 -> 0.83 HL) and the head pitch 50 -> 38 deg as in the walking/side photos; a slim brow ridge with
  the eyes (r 0.0105 -> 0.015, amber) in a dark bare band under it; red nasal stripe widening into the red nose pad,
  blue ribbed ridges (pale ribs 0.58/0.70/0.95, grooves violet), dark lips, beard toned down and kept under the chin;
  chest/throat less pale (countershade 0.55 -> 0.25). Female follows the same head with its shorter, narrower muzzle;
  nose/nostril placement now follows the muzzle tip (was floating in front of the female's face).
- Tris: male 21254 -> 21780, female ~21.8k.
- Left: the face still matches only loosely (score 1): ribs on the ridges are shallow, the fur builder's faceting
  shows at close range, eyes small. Unverified in-game.
