# Smilodon gracilis (dossier)

## 1. Identity
Smilodon gracilis Cope, 1880. Felidae, Machairodontinae (Smilodontini). Earliest and smallest Smilodon,
jaguar-sized sabre-toothed cat of North America (reaching northern South America). Closest living look-alike:
jaguar / lion with a short bobbed tail, long thick neck and long flattened upper canines.

## 2. Age
PBDB (taxa/single S. gracilis, show=app): Zanclean - Late Pleistocene in PBDB occurrences; Wikipedia: ~2.5 Ma -
0.5 Ma (early Blancan to Irvingtonian). Game: Neogene-Quaternary. OK.

## 3. Size
Wikipedia (Smilodon): 55-100 kg, "about the size of a jaguar"; late Irvingtonian specimens larger. No direct
length/height published for gracilis; scaling S. fatalis (shoulder 100 cm, head-body 175 cm, 160-280 kg) by
mass^(1/3) (~0.7) gives head-body ~120-130 cm, shoulder ~70 cm, plus a short tail ~25 cm. Game sizeCm 160
(longest model side incl. head and tail) - consistent, unchanged.

## 4. Sexes
Weak size dimorphism in Smilodon (unlike Machairodus). Model = adult.

## 5. Body plan (UCMP S. fatalis/californicus mount lateral; LACM Page Museum mount 3/4; Anton/Wikipedia head series)
- head-body : shoulder height ~1.75 (fatalis 175/100). Model r4 ~1.8.
- head length : nose-rump ~0.16-0.18 (UCMP mount skull ~0.20 incl. sabres). Model r1 ~0.22 -> r4 ~0.18.
- long, thick, muscular neck; head carried about withers level a neck-length ahead of the shoulder (UCMP and
  LACM mounts, "Powerful Thrust" cervical display). Model r1 head tucked on the chest -> r4 neck visible.
- high scapula / withers above a lower croup; short lumbar region; short bobbed tail hanging down
  (to roughly mid-thigh/hock-top). Robust forelimbs, relatively short feet; digitigrade, 4 toes visible.
- belly clearance ~0.4 of withers height; model belly/height 0.34 (overall height incl. head).
- upper canines long, laterally compressed, smaller and with more compressed base than in fatalis
  (Wikipedia); tips reach below the chin flange. Long upper lip sheathing the roots (Anton restorations).
- small low rounded ears, eyes forward-facing, broad nose.

## 6. Surface
Short fur; shoulder and haunch muscle masses in geometry, fur in the normal map (skin detail).

## 7. Colour (inferred)
Unknown. Restorations show plain tawny or faint spots (Wikipedia: both used). Kept plain tawny with darker back
line, pale belly, throat and muzzle.

## 8. Posture and movement
Ambush predator, Ground/Run quadruped like the other cats in the game (mapLegs 2, mapGait Run). mapHip
0.37 -> 0.34 (builder belly/height after the deeper trunk and raised head).

## 9. Ecology
Hypercarnivore on medium-large ungulates; open woodland/savanna. Matches species.json.

## 10. References
- side: commons "Smilodon stalking Palaeolama" (S. populator side, life restoration) - best side profile.
- side skeleton: commons File:Smilodon_californicus_skeleton_UCMP.JPG (lateral mount).
- three-quarter front: commons "Saber-toothed cat Smilodon fatalis reconstruction, Natural History Museum"
  (life model); "Smilodon Populator1.JPG" (taxidermy-style model, side-3/4).
- front / head-on: commons File:Smilodon_Walking_With_Beasts_puppet.jpg (face on).
- skeleton second angle: commons File:Smilodon_fatalis_skeleton.jpg (LACM mount, 3/4 rear-top);
  "Powerful Thrust" Page Museum neck display; Wikipedia head/skull series (Anton-style A-D).
- gracilis material: commons ANSP 44.1 skull and mandibles (S. gracilis), Sao Paulo skull.
- top view: no true dorsal view found (searched Commons "Smilodon skull dorsal" and Hartman's
  skeletaldrawing.com, which has no Smilodon); inferred from the LACM 3/4-top mount and jaguar/lion dorsal
  outline (neck narrower than shoulders, smooth barrel trunk).

## 11. Data problems
- mapHip 0.37 -> 0.34 (fixed). sizeCm, ages, description consistent with sources; no other changes.

## Face (face rework, 2026-12-14)
References: front = jaguar face (commons "Cheetah vs leopard vs jaguar comparison face"), Smilodon life model
(commons "Smilodon fatalis 2.JPG", near-front); side = Anton-style Smilodon head series D (commons
"Smilodon reconstructed.jpg"). Old face scored 0-1: bead eyes on stalks, small nose bead level with the eyes,
one pale bulb muzzle over an open-looking jaw, stub ears, domed forehead (read as pug/sea lion). Rework in the
species script only (head, eyes, nose; body unchanged): straight forehead-to-nose slope with the nose leather
~0.06 head units below eye level at the muzzle tip (Anton: nose well below the eye); broad triangular nose;
eyes set into the face along a forward orbit axis (~20 deg off the midline) under a brow ridge, larger
(r 0.029 head units) and slightly almond, no bulge; wide zygomatic cheeks below the eyes (face width ~2x muzzle,
jaguar ~2.4); two whisker pads with a long upper lip draping over the sabre roots and the closed jaw, small chin;
rounded upright ears on the back corners of the skull, opening forward-outward. Face now 2 from front and side.
LOD0 20368 -> 20608 tris.

## Model review 2026-12-28 (b22), 4 rounds
Refs: en.wikipedia Smilodon media list (Commons): Smilodon_californicus_mount (side skeleton), S. populator Tellus mount (three-quarter skeleton), NPS S. fatalis illustration (front-quarter life), Knight painting (side), Smilodon_reconstructed (Anton-style head series A-D, side), Sabertoothcat.JPG (skull front-quarter); living-relative body/face: iNaturalist lion photos.
Findings: the shared nh_sabretooth limbs were blob stacks (a flat-capped upper-arm cone sticking out at the near shoulder/elbow, clown-shoe paws, block forearms), lumpy trunk with an extra barrel tube; the builder face paint drew a wide dark band at the mouth that read as an open mouth / moustache.
Changes (species script only, builder untouched): uses the cat body from machairodus_aphanistus.py (install_cat_body: continuous upper arm/forearm with shoulder, elbow, wrist, stifle and hock joints rounded, compact paws, flush withers, tucked loin) and its finer-head remesh with body smoothing x1.6; plain cat torso instead of builder torso + barrel tube; Machairodus face painter (thin lip seam, dark eye rims, pale pads/chin).
Data: mapHip 0.34 -> 0.38 (builder-measured belly/height of the new body). LOD0 20608 -> ~20590 tris. Left: chin flange painted rather pale. Unverified in-game.
