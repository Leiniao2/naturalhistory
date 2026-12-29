# Phiomia serridens

## 1. Identity
- Phiomia serridens Andrews & Beadnell 1902; early Proboscidea (Palaeomastodontidae). A
  tapir-to-small-elephant-sized early proboscidean with a short trunk and two pairs of tusks.
  Look-alike: a long-legged tapir with small tusks.

## 2. Age
- Late Eocene - early Oligocene, ~37-30 Ma; Jebel Qatrani Fm, Fayum, Egypt (Wikipedia).
  Game Paleogene: OK.

## 3. Size
- Wikipedia: P. serridens shoulder ~170 cm, ~1,200 kg (Larramendi 2016); older figures
  ~1.2-1.4 m shoulder, ~2.5-3 m long. Game sizeCm 250 and the description's "1.3 m at the
  shoulder": sources disagree, left for the user.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Commons 1/8 museum model; Knight-style 1932 drawing; AMNH skull)
- Long pillar legs, deep body, short neck, long low head; height/length ~0.45-0.5.
- Upper tusks thin, blade-like, curving down; lower incisors straight, flat, spoon-like.
- Retracted nares with strong muscle scars -> a short trunk (Wikipedia).
- Small rounded ears; thin tail with tuft.
- No top view found; width from the museum model 3/4 view.
- **Face landmarks (2026-12-14):** Face (1/8 museum model; AMNH skull; elephants as relatives): domed forehead; small deep-set eyes forward of the ears; short trunk with forward nostrils low between the down-curved upper tusks over the long shovel-tusked jaw; rounded elephant-like ears of modest size.

## 6. Surface
- Hairless wrinkled skin (inferred); geometry folds at knees/neck, cracks in the normal map.

## 7. Colour
- Unknown; grey-brown kept.

## 8. Posture and movement
- Walker in swamp forests; mapHip 0.38, mapLegs 2: OK.

## 9. Physiology and ecology
- Browsed/cut and scooped water plants with the lower tusks.

## 10. References
- https://commons.wikimedia.org/wiki/File:Em_-_Phiomia_serridens_-_2.jpg (1/8 life model, 3/4 side; best)
- https://commons.wikimedia.org/wiki/File:Phiomia_osborni.jpg (1932 restoration drawing, herd)
- https://commons.wikimedia.org/wiki/File:Phiomia_AMNH.jpg (skull + head model)
- https://commons.wikimedia.org/wiki/File:Phiomia_skull.jpg ; Phiomia_mandible.jpg
- https://en.wikipedia.org/wiki/Phiomia
- No top view found.

## 11. Data problems
- Shoulder height/size disputed (1.3 m in the description vs 1.7 m on Wikipedia): not changed.

## Model log
- 2026-12-13: r0 already meets the pass bar (proportions, short trunk, both tusk pairs, pillar
  legs match the museum model). Re-exported with --quality only. Verdict good after one round;
  unverified in-game.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set small deep eyes with heavy lids/brow, trunk-tip nostrils, cupped rounded elephant ears (flat panel ears and bead eyes removed).
- 2026-12-28 model-iterate (batch 28), 5 rounds. Refs: Wikipedia media (Phiomia_NT_small life restoration
  side, Phiomia_osborni 1932 drawing, MNHN skull side); Commons direct fetch rate-limited (Em_-_Phiomia model,
  AMNH not re-fetched). Fixes: upper tusks shortened ~25% (tip z 0.565 -> 0.615, now end level with the lip
  instead of hanging below the spoon tusks, as in the skull and restoration); proboscis ring creases halved;
  eye enlarged 0.017 -> 0.021 and set shallower (sink 0.6 -> 0.35) so it is no longer a gash; nostrils
  smaller vertical ovals instead of black beads. Tris 21893 -> 21915 (hero budget). Remaining: faint lumpy
  joins between skull parts on the forehead; shoulder height still the disputed 1.3 m vs 1.7 m.
