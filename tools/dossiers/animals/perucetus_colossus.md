# Perucetus colossus

## 1. Identity
- Perucetus colossus Bianucci et al. 2023; Basilosauridae, Archaeoceti (early whales). A
  giant, extremely heavy-boned early whale. Look-alikes: Basilosaurus (slimmer), sirenians
  (similar pachyosteosclerosis).

## 2. Age
- Paracas Formation, Pisco Basin, Peru; middle Eocene (Bartonian, ~39 Ma). Game Paleogene: OK.

## 3. Size
- 17-20 m long (Bianucci et al. 2023). Mass 85-340 t in the description; revised to about
  60-114 t (Motani & Pyenson 2024), i.e. likely not heavier than a blue whale.
  Game sizeCm 1800: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Iofrida 2023 skeletal; Bianucci 2023 life restoration)
- Known from 13 vertebrae, 4 ribs and part of the pelvis; head, limbs and tail restored from
  basilosaurids.
- Small head (~0.08-0.1 of length), the trunk deepest about 35-40 % back, depth ~0.22-0.24 of
  length, a long tail tapering to a narrow stock; small pectoral flippers; vestigial hind
  limbs; a fluke (inferred).
- **Face landmarks (2026-12-14):** Face: skull unknown (vertebrae, ribs, pelvis only); modelled on basilosaurids: rostrum with nares set back on top, eyes high under a supraorbital shelf above the gape, no external ears (inferred).

## 6. Surface
- Smooth skin (inferred). Geometry: body, flippers, fluke only.

## 7. Colour
- Unknown: grey-brown back, paler belly (kept).

## 8. Posture and movement
- Slow, probably shallow coastal swimmer; possibly a bottom feeder. mapStyle Swim,
  mapUndulate: OK.

## 9. Physiology and ecology
- Pachyosteosclerotic ribs and vertebrae as ballast; diet unknown (bottom feeding or
  scavenging suggested).

## 10. References
- https://commons.wikimedia.org/wiki/File:Perucetus_colossus.png (best side profile)
- https://commons.wikimedia.org/wiki/File:Perucetus_colossus_skeletal_drawing.png (Iofrida 2023)
- https://commons.wikimedia.org/wiki/File:Perucetus_colossus_life_reconstruction.png
- https://en.wikipedia.org/wiki/Perucetus

## 11. Data problems
- species.json description: "possibly the heaviest animal that ever lived" (2023 description)
  changed 2026-12-12 (approved) to "one of the heaviest animals ever ... Its weight is disputed:
  first put at up to 340 tonnes, it has since been re-estimated at roughly 60-114 tonnes or less,
  probably below the blue whale" (Motani & Pyenson 2024, PeerJ, ~60-114 t; Gingerich et al. 2025
  lower still), in English and all 9 translations (and tools/newspecies/paleogene*.json).

## Model log
- 2026-12-12: smooth profile and 40-sided body (new opt-in nh_pal_whale parameters), small
  head, deeper trunk set 40 % back, no speculative teeth. Verdict good, unverified in-game.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): eyes raised under a brow shelf with lids, forehead/rostrum sculpt, dorsal slit nostrils, lip line (inferred basilosaurid face).

## 2026-12-28 re-audit (batch 23), 5 rounds
- Refs (Commons via en/de Wikipedia media lists): Perucetus colossus holotype skeletal drawing (I. Iofrida 2023, side; depth
  ~0.22 of length, deepest ~40 %), two life reconstructions (side; three-quarter from above), Basilosaurus_SIZE (relatives). Skull
  unknown: face modelled on basilosaurids. No front/top view: inferred.
- Old: hammered "skin" bake on a whale, an eye of r 0.012 (~20 cm across at 18 m), a ragged carved lip groove (stitched-looking
  from the front).
- New: quality.json detail skin -> none, eye r 0.012 -> 0.0075, the carved fp lip groove replaced by a smooth thin dark mouth
  line laid on the skin (species-local mouth_line). Body profile unchanged (matches the skeletal). 17686 -> 17432 tris.
  Left: a pale, irregular throat/chin patch from the builder's countershading reads a little blotchy head-on.
