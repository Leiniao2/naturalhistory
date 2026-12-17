# Palaeophis colossaeus

## 1. Identity
- Palaeophis colossaeus Rage 1983; Palaeophiidae, extinct marine snakes. Giant sea snake known
  from vertebrae. Living look-alikes: sea snakes (Hydrophis, Laticauda) - deep, laterally
  compressed body with a paddle tail (convergent).

## 2. Age
- Genus Ypresian-Priabonian (56.0-33.9 Ma); P. colossaeus middle Eocene (Lutetian) of the
  Trans-Saharan Seaway, Mali (Tamaguelelt Fm; McCartney et al. 2018). Game Paleogene: OK.

## 3. Size
- 8.1-12.3 m from isolated vertebrae (Wikipedia; McCartney et al. 2018, PLOS ONE: ~8.1 m
  "conservative"). Game sizeCm 800: lower bound, kept.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (inferred)
- Advanced Palaeophis species have strongly laterally compressed vertebrae (tall neural
  spine, long hypapophysis) -> deep, narrow trunk; the tail flattened into a paddle is inferred
  from sea snakes (description). Model: width/height ~0.75 on the trunk, ~0.35 at the paddle,
  paddle ~1.9x trunk depth, height/length 0.094, width/length 0.053.
- Head: almost no cranial material; small head as in sea snakes (0.037 of length).

## 6. Surface
- Small scales (normal map).

## 7. Colour
- Unknown: olive-grey with darker bands, pale belly (inferred, banded sea snakes).

## 8. Posture and movement
- Fully aquatic lateral undulation. mapStyle Swim, mapUndulate true: OK.

## 9. Physiology and ecology
- Marine, warm shallow epicontinental sea; fish and other prey (inferred).

## 10. References
- refs_col/01 P. colossaeus vertebrae (museum display; anterior views show compression)
- refs_lat/01-02 Laticauda colubrina (head-on and three-quarter, living analogue)
- No restoration, side view or top view of Palaeophis found; body inferred from sea snakes.
- https://en.wikipedia.org/wiki/Palaeophis
- McCartney et al. 2018, PLOS ONE 13(10): e0201946 (Trans-Saharan Seaway fauna)

## 11. Data problems
- None changed (sizeCm 800 is the low estimate of 8.1-12.3 m).

## Model log
- 2026-12-12: real paddle tail: depth scaled about each cross-section centre (was raising only
  the back into a hump), late taper (tail 0.2 -> 0.1), stronger squeeze toward the tail; head
  0.05 -> 0.037 of length; voxel 0.014 -> 0.012. Tris 14.1k -> 19.4k. Verdict improved, 4 rounds.
- 2026-12-14 recheck: no geometry change needed under the not-boxy rule (egg-shaped trunk
  sections, paddle tail); re-exported with the fixed scales bake. Second analogue source added:
  refs_hyd2/02 Hydrophis elegans (top view on sand), refs_hyd2/04 H. ornatus (side). Straight body
  kept: mapUndulate bends it on the map. Body plan still inferred (only vertebrae known).
  19404 tris. Verdict good.
