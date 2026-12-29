# Proconsul africanus - dossier

## 1. Identity
- *Proconsul africanus* Hopwood, 1933; Proconsulidae, stem hominoid (early ape). Game group "Great ape".
- A baboon-sized, tailless, monkey-bodied early ape from the Early Miocene forests of Kenya (Koru, Songhor, Rusinga).
- Closest living look-alike: a large macaque/baboon in body plan and gait; chimpanzee for the face (inferred).

## 2. Age
- Genus ~21-17 Ma (Wikipedia "Proconsul (primate)"); P. africanus ~20-19 Ma (Koru/Songhor). Game: Neogene-Neogene. OK.

## 3. Size
- Body mass P. africanus ~10-18 kg (literature summaries; Wikipedia gives ~18 kg average; some analyses up to 35 kg for the genus' larger species). P. (Ekembo) heseloni ~10-15 kg.
- Head-body of a 10-18 kg baboon-like primate ~55-70 cm. sizeCm 70: kept.

## 4. Sexes
- Moderately dimorphic (male canines large). Modelled: adult, sex-neutral body, male-sized.

## 5. Body plan and proportions
- Skeleton KNM-RU 2036 (P. heseloni; Walker & Pickford 1983; Ward 1993; Zurich mount, Commons): pronograde above-branch
  quadruped, long flexible lumbar back, narrow chest, no tail (sacrum), arms a little shorter than legs (IMI ~87-89),
  palmigrade hands, grasping feet with opposable hallux, curved phalanges. Brachial index ~96 (search summary).
- Skull (KNM-RU 7290, casts at AMNH/Tubingen/Italy, Commons): rounded vault, no brow torus, moderately prognathic
  muzzle, large male canines, large round orbits.
- Restorations: Nobu Tamura-style "Proconsul NT" (side), "Proconsul africanus.jpg" drawing (side, on branch), ZICA line
  drawing (side, three-quarter). They agree: level back, deep chest, belly clearance ~0.45-0.5 of height,
  height/length ~0.7, head carried low at shoulder level, ~0.2 of total length.
- Model (final): height/length 0.69, width/length 0.32, belly clearance/height 0.44, head ~0.2 of length, level back.

## 6. Surface
- Medium-length fur (inferred), displaced into the geometry; fine strands in the fur normal map. Bare face, palms, soles.

## 7. Colour (inferred)
- Dark grey-brown fur, darker limbs and underside; bare dark-grey face; brown eyes. Restorations vary (grey to black-brown).

## 8. Posture and movement
- Quadrupedal walk along branches and on the ground; climbing. mapStyle Ground, mapLegs 2. mapHip 0.49 -> 0.45 to match
  the new belly clearance (0.44 of height).

## 9. Physiology and ecology
- Frugivore; humid to subhumid tropical seasonal forest (Wikipedia, MAP ~2000 mm).

## 10. References
- Side: Commons "Proconsul_NT.jpg" (restoration, side) - best side profile.
- Side/climbing: Commons "Proconsul_africanus.jpg" (drawing); "ProconsulZICA.png" (line drawing, three-quarter-ish side).
- Skeleton: Commons "Proconsul skeleton reconstitution (University of Zurich).JPG" (mount, oblique), "Proconsul nyanzae skeleton.jpg", "Ekembo nyanzae skeleton 7.jpg" (laid-out bones, dorsal-ish).
- Skulls: "Proconsul africanus rusinga 18maf.jpg" (front-oblique), "Proconsul heseloni Tubingen.jpg" (side), "Fragmented skull with mandible of Proconsul africanus (cast)" (oblique).
- Living analogue: Commons "Rhesus macaque walking against a white sky background.jpg" (side/quarter gait).
- Text: https://en.wikipedia.org/wiki/Proconsul_(primate)
- Front view: only skulls (front-oblique); body front inferred from the macaque/restorations.
- No top view found (Commons searches "Proconsul", "baboon from above" gave none usable); dorsal outline inferred from the
  skeleton (narrow chest, long loins) and macaques: smooth spindle, shoulders ~= hips.

## 11. Data problems
- mapHip 0.49 -> 0.45 (model change). sizeCm 70 kept. Description accurate.

## Face (face rework, 2026-12-13)
- References: front = chimpanzee face (Commons "Pan troglodytes Karlsruhe Zoo") + Proconsul skull front (Commons
  "Proconsul skull face (University of Zurich)"); side = Nobu Tamura restoration ("Proconsul NT"), the
  "Proconsul africanus.jpg" drawing, and the skull sides ("Proconsul skull side left (University of Zurich)",
  "Proconsul heseloni Tubingen"). No usable living chimp side-profile photo downloaded (rate limits); the side
  follows the two restorations + skulls.
- Landmarks: big forward-facing orbits under a thin continuous supraorbital bar (no torus), narrow interorbital,
  flat upper face, narrow nasal bridge, flat catarrhine nose at the top of the muzzle, moderately prognathic
  muzzle (skull side) with a convex upper lip and thin lips, receding chin, deep mandible, round ears at eye
  level close behind the face (restorations), bare dark face, fur on vault.
- Old head: hippo-like bulbous snout, goggle eyes on the face surface, horn-like brow corners, no cheeks or jaw,
  ears invisible. New head (species script only): rebuilt from vault, upper face, brow bar, cheekbones, nasal
  bridge, muzzle, lips, mandible + ramus, cheek fill, cupped ears with rolled rim; orbits carved after the fuse
  (eyes sit in sockets, visible in profile); mouth slit and nostrils on the surface. Fine remesh (voxel 0.0042)
  with the body decimated harder than the head (custom fuse in the script); body unchanged. Tris 11286 -> 13718.

## Re-audit 2026-12-28 (model-iterate, 3 rounds)
- References (Wikipedia media list): life restoration (side, on a branch), Zurich skeleton reconstitution (lateral),
  AMNH skull (three-quarter front), Manchester Museum Proconsul skull (front); chimpanzee faces (iNaturalist
  research-grade, front + three-quarter) as the face analogue.
- Scores: proportions 2 (pronograde, legs a little longer than arms, level back, no tail), face 2 (flat ape face,
  forward orbits under a light brow, projecting muzzle, nostrils, lips), anatomy 1 -> 2: hands and feet had been
  smoothed into flat slabs - head_weight() now also protects everything below z 0.035 from the body smoothing and
  decimation, so the fingers, the set-apart thumb and big toe read; buttocks rounded (no flat tube cap).
- LOD0 13.7k -> 16.4k tris (MAX_TRIS 12800 -> 15500 so the trunk is not decimated harder for the finer hands).
- Still differs: trunk slightly faceted from the weighted decimation; coat colour inferred.
