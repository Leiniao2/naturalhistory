# Repenomamus giganticus

## 1. Identity
- Repenomamus giganticus Hu et al. 2005; Gobiconodontidae (Eutriconodonta), an early
  carnivorous mammal. Look-alikes: badger, Tasmanian devil (long low body, long tail).

## 2. Age
- Yixian Formation (Lujiatun beds), Liaoning, China; ~125-123.2 Ma, Early Cretaceous
  (Wikipedia). Game Cretaceous: OK.

## 3. Size
- Head-body 68.2 cm, tail 36.4 cm, total >1 m; skull 16 cm; 12-14 kg (Wikipedia; Hu et al.
  2005). R. robustus: head-body 41 cm, 4-6 kg. Game sizeCm 100: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Iofrida 2023 skeletal of R. robustus, ref 03; restorations 02, 04)
- Long, low body, barrel ribcage; skull long and low, ~0.15 of total length (16/104 cm).
- Tail ~0.35 of total, slender and tapering.
- Short limbs, sprawling-to-semi-erect, plantigrade five-toed feet ("sprawling posture as in
  most small to medium living therians", Wikipedia); hip height ~0.15 of length.
- Small external ears (inferred), strong jaws.
- **Face landmarks (2026-12-14):** Face (restorations 02, 04; badger / Tasmanian devil as look-alike): broad blunt muzzle with a dark nose pad and side nostrils; small eyes on the side under a heavy brow; strong cheeks; lip line above the chin; small rounded ears; whiskers.

## 6. Surface
- Fur (inferred, mammal). Geometry: body, ears, nose, claws.

## 7. Colour
- Unknown: grizzled dark brown, paler chest (inferred).

## 8. Posture and movement
- Terrestrial walker; preyed on small dinosaurs (juvenile Psittacosaurus in R. robustus
  stomach; a fossil of R. robustus attacking an adult Psittacosaurus, 2023).
  mapStyle Ground, mapLegs 2, mapHip 0.6: OK.

## 9. Physiology and ecology
- Carnivore/scavenger of forests and plains of the Jehol Biota.

## 10. References
- https://commons.wikimedia.org/wiki/File:Repenomamus_robustus_skeletal_drawing.png (skeletal, side; best)
- https://commons.wikimedia.org/wiki/File:Repenomamus_BW.jpg (life restoration, quarter)
- https://commons.wikimedia.org/wiki/File:Repenomamus_reconstruction.jpg (life restoration, front-quarter)
- https://commons.wikimedia.org/wiki/File:Repenomamus_robustus-Paleozoological_Museum_of_China.jpg (fossil, dorsal = top view)
- https://commons.wikimedia.org/wiki/File:Repenomamus_SIZE.png (size chart)
- https://en.wikipedia.org/wiki/Repenomamus

## 11. Data problems
- None.

## Model log
- 2026-12-13: straight-sided box trunk -> barrel ribcage tapering to shoulders and hips,
  lower belly, feet set wider (semi-sprawl; a full lizard sprawl was tried in r4 and rejected),
  slimmer tapering tail, finer fur displacement (0.008 -> 0.005). 7 rounds. Verdict good;
  unverified in-game (Editor shows old mesh).

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set eyes + brow, dark nose pad mound + nostrils, cheeks and whisker pads, lip line, pale chin, cupped ears, whiskers (bead eyes, ball nose, disc ears removed).

## Re-audit 2026-12-28 (model-iterate, 3 rounds)
- References (Wikipedia media list): R. robustus skeletal drawing (Iofrida 2023, lateral with scale), Han et al. 2023
  Psittacosaurus-Repenomamus life restoration and fossil pair, R. giganticus skull (lateral), PMC mounts/slabs
  (dorsal), N. Tamura restoration (Repenomamus_BW, three-quarter); Tasmanian devil (iNaturalist) as the face
  look-alike.
- Before: tail a short stub (~0.3 of trunk; skeletal ~0.75 of head+trunk), capybara-like round blunt head with a
  ball nose, blotchy fur displacement.
- After: tail_len 0.56 -> 0.95 (thick-based, tapering), head rows re-tapered to a wedge (devil/opossum-like),
  smaller nose mound, fuzz 0.005 -> 0.003; LOD0 14.0k -> 11.4k tris.
- Map: mapHip 0.6 -> 0.22 (belly clearance / height 0.20 on the model; 0.6 had no source), added
  mapLegFront 0.22 / mapLegRear 0.49 (measured). sizeCm 100 = total length incl. tail (Hu et al. 2005 ~1 m) and the
  model's longest side now includes the long tail, consistent.
- Still differs: front view still round (wombat-like); coat colour unknown.
