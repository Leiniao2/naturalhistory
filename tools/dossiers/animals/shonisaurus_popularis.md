# Shonisaurus popularis

## 1. Identity
- Shonisaurus popularis Camp 1976; Shastasauridae, Ichthyosauria (Merriamosauria). Game group
  Ichthyosaur: OK. A giant, deep-bodied Late Triassic ichthyosaur; Nevada state fossil.
- Look-alikes: Shastasaurus / "Shonisaurus" sikanniensis (much slimmer, short toothless snout),
  Guizhouichthyosaurus. Living analogue for body form: a rorqual / sperm-whale-sized dolphin shape.

## 2. Age
- Luning Formation, Berlin-Ichthyosaur State Park, Nevada; late Carnian-early Norian, ~227 Ma
  (Wikipedia; Kelley et al. 2022). Game Triassic-Triassic: OK.

## 3. Size
- 13.5-15 m, 21.6-29.7 t; skull ~2.75 m (Wikipedia, citing Kosch 1990, McGowan & Motani 1999).
  NHMU (Kelley et al. 2022 press): "40-foot long, school-bus sized" adults (~12-13 m).
  Game sizeCm 1500: OK (typical large adult).

## 4. Sexes and life stages
- Unknown dimorphism. BISP is interpreted as a birthing ground (Kelley et al. 2022: embryos and
  neonates, few juveniles). Model: adult.

## 5. Body plan and proportions
- Measured on Bogdanov side restoration (Commons Shonisaurus_popularisDB) and Martyniuk silhouette
  (green, Shonisaurus_scale_mmartyniuk): trunk depth / total length ~0.20-0.22, deepest just behind
  the forefins; much deeper than S. sikanniensis (~0.15) but "more slender than traditionally
  thought" (Wikipedia, post-1990 studies), so not the old rotund barrel.
- Skull ~0.18 of length: long, narrow rostrum, moderate eye with sclerotic ring.
- Fore and hind flippers long and narrow, nearly equal (shastasaurid; "much longer and narrower than
  in other ichthyosaurs"), each ~0.17-0.19 of body length.
- Tail: long, gentle tail bend, lower lobe of the fluke the larger (bone-supported).
- Dorsal fin: no direct soft-tissue evidence; Bogdanov and Ugueto (2022, for Kelley et al.) both
  restore a small low dorsal fin; kept small.
- Teeth: adults had large sectorial (cutting) teeth (Kelley et al. 2022, jaw fragments with large,
  infolded teeth); the old "toothless adult" view (only juveniles with tip teeth) is superseded.
  Teeth are too small to model at map scale (mouth groove only).

## 6. Surface
- Smooth skin (ichthyosaur soft tissue from other genera). Geometry: none beyond fins.

## 7. Colour
- Unknown (inferred): countershaded, dark grey-brown back, warm grey flanks, pale belly, mottles.

## 8. Posture and movement
- Slow, long-distance cruiser, tail-driven with a gentle tail bend; gathered in groups at BISP
  (Kelley et al. 2022). mapStyle Swim, colonySize 1: OK.

## 9. Physiology and ecology
- Macrophagous predator of vertebrates and cephalopods (gut contents, teeth; Kelley et al. 2022).
  Viviparous.

## 10. References (viewpoint, source)
- https://commons.wikimedia.org/wiki/File:Shonisaurus_popularisDB.jpg (side life restoration,
  D. Bogdanov; best side profile)
- https://commons.wikimedia.org/wiki/File:Shonisaurus_scale_mmartyniuk.png (side silhouette,
  M. Martyniuk; second source for depth)
- https://nhmu.utah.edu/blog/2022/new-research-berlin-ichthyosaur-state-park (G. Ugueto 2022
  restoration: three-quarter and near head-on animals; toothed jaws, small dorsal, long narrow
  near-equal flippers, crescent fluke with larger lower lobe)
- https://commons.wikimedia.org/wiki/File:Shonisaurus-LasVegas.jpg (skeleton cast, side, Las Vegas
  Natural History Museum)
- https://commons.wikimedia.org/wiki/File:Shonisaurus_skull.jpg (skull cast, three-quarter)
- No true top (dorsal) or straight front view found: inferred from the Ugueto head-on/quarter animals
  and other ichthyosaurs (elliptical trunk section, width ~0.85 x depth).
- https://en.wikipedia.org/wiki/Shonisaurus ; Kelley et al. 2022, Current Biology 32: 5398-5405.

## 11. Data problems
- Description said "adults seem to have had few or no teeth": contradicted by Kelley et al. 2022
  (large cutting teeth in adults). Fixed in species.json and the 9 translations (2026-12-13).
- sizeCm, ages, group, map fields: OK.

## Model log
- 2026-12-13 model-iterate: old model had slab flippers (thick, flat, square-edged, from the voxel
  remesh) and a rotund trunk. Rebuilt with the approved sleek recipe (shonisaurus_sikanniensis.py):
  section_n 2.0, foil_fins, fin_thick 0.18, fin_curve 0.5; deeper spindle (body_h 0.180, belly_k
  1.34, body_w 0.160, y_max -0.20, rear_k 0.66; trunk depth/length ~0.21); long narrow near-equal
  flippers (fore 0.38 x 0.078, hind 0.34 x 0.072); small low dorsal (0.055 high); crescent fluke
  (up 0.13, down 0.20). 22640 -> 25428 tris LOD0. 3 rounds. Verdict improved.
- 2026-12-13 review round (coordinator: reads slimmer than the references). Measured on the
  Tamura/Bogdanov side restoration: trunk depth (no dorsal fin) ~0.22 L, kept deep from the forefin
  to the hindfin before tapering; forefin ~0.19 L, hindfin ~0.17 L, both narrow (~0.05 L) and hanging
  steeply; snout tip to eye ~0.20 L. Ugueto 2022 shows still longer flippers (0.2+ L). Model before:
  midline depth incl. dorsal 0.218 L (trunk ~0.19), flippers projected only ~0.10 L in side view
  (droop 36/sweep 40-44 hid them). Fix: body_h 0.180->0.200, belly_k 1.34->1.30, body_w 0.160->0.176,
  y_max -0.20->-0.14, rear_k 0.66->0.84 (trunk ~0.21 L, deep to the hips); fore 0.38x0.078 -> 0.48x0.086
  (~0.24 L true), hind 0.34x0.072 -> 0.43x0.080 (~0.22 L), droop 36/38 -> 50, sweep 40/44 -> 34/38;
  snout_len 0.31 -> 0.34. Sleek sections and foil flippers kept. 25428 tris LOD0 (unchanged).
