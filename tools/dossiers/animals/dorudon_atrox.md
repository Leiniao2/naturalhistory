# Dorudon atrox

## 1. Identity
- Dorudon atrox (Andrews 1906); Basilosauridae (Dorudontinae), Archaeoceti. Dolphin-shaped
  early fully marine whale. Living look-alike: dolphins / small toothed whales (no melon).

## 2. Age
- Middle-late Eocene, 41.0-33.9 Ma (Wikipedia); Wadi Al-Hitan, Egypt (Priabonian). Game
  Paleogene: OK.

## 3. Size
- 5 m, 1-2.2 t (Wikipedia; Uhen 2004 monograph). Skull 850 mm (Uhen 2004). Game sizeCm 500: OK.

## 4. Sexes and life stages
- Unknown dimorphism; many juveniles at Wadi Al-Hitan. Model: adult.

## 5. Body plan and proportions (Uhen 2004; mounted skeletons, refs_skel)
- Head 0.17 of length; long, narrow rostrum, conical incisors/canines and serrated double-
  rooted cheek teeth; eyes on the side of the skull above the back of the tooth row.
- Trunk deepest over the thorax ~0.35 back; depth ~0.17-0.18 of length (mass check: 1.5 t at
  5 m gives ~0.175); long tail, narrow stock, fluke inferred from the ball vertebra.
- Flattened forelimb flippers (steering); tiny hind limbs; no evidence for a dorsal fin.
- **Face landmarks (2026-12-14):** Face (Dorudon skulls and mounts; restorations): as Basilosaurus: narrow toothed rostrum, nares set back on top, rising forehead, eyes high on the side under a shelf above the long gape, no external ears.

## 6. Surface
- Smooth skin (inferred). Geometry: body, jaw, teeth, flippers, hind limbs, fluke.

## 7. Colour
- Unknown: dark blue-grey back, pale belly (countershading inferred).

## 8. Posture and movement
- Caudally propelled swimmer with fluke strokes (Uhen 2004). mapStyle Swim, no mapUndulate:
  OK. colonySize 2: OK (small groups unknown, harmless).

## 9. Physiology and ecology
- Small fish and molluscs; juveniles preyed on by Basilosaurus (bite marks on skulls).

## 10. References
- refs_skel/02 Dorudon atrox skeleton mount (side/below three-quarter; best lateral)
- refs_skel/01 skeleton (lateral), refs_skel/04 museum mount (ventral three-quarter, second
  angle), refs_skel/03 skeleton in situ at Wadi Al-Hitan (top-ish, in the ground)
- No life-restoration top or front view found (Commons fetch rate-limited); width from mounts.
- https://en.wikipedia.org/wiki/Dorudon
- Uhen 2004, Papers on Paleontology 34 (U. Michigan): https://hdl.handle.net/2027.42/48670

## 11. Data problems
- None.

## Model log
- 2026-12-12: depth 0.20 -> 0.17 of length (trunk deepest at 0.35), head 0.2 -> 0.17 with a
  narrower rostrum, smooth profile, 32 sides x 80 rings (nh_pal_whale opt-ins), voxel 0.012 ->
  0.010. Tris 12.3k -> 14.3k. Verdict improved, 2 rounds.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): eyes raised under a supraorbital shelf with lids, forehead/rostrum/jaw sculpt, dorsal slit nostrils, long lip line.

## 2026-12-28 re-audit (batch 23), 2 rounds
- Refs (Commons via en/de Wikipedia media lists): Dorudon_atrox_Senckenberg and Dorudon_atrox_skeleton mounts (side /
  three-quarter), Basilosaurid_sizes.png (side silhouettes), Dorudon_serratus.png (life restoration, side), Abel 1919 annotated skull
  (lateral), Dorudon head tooth close-ups (upper/lower incisors-canine, premolars, molars), endocast figure. No top view: inferred.
- Old: an even comb of 9 equal fangs per side, eye r 0.013 (~6.5 cm across at 5 m), hammered "skin" bake.
- New: basilosaurus_cetoides.heterodont_teeth (3 spaced conical front teeth, 5 broad triangular cheek teeth, upper/lower
  interlocking, size 0.015), eye r 0.013 -> 0.010, quality detail skin -> none. 16236 -> 16814 tris. Body unchanged (matches mounts).
