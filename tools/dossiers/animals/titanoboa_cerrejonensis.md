# Titanoboa cerrejonensis

## 1. Identity
- Titanoboa cerrejonensis Head et al. 2009; Boidae (Boinae). The largest known snake.
  Living look-alike: green anaconda (Eunectes murinus) and boas.

## 2. Age
- Middle-late Paleocene, ~60-58 Ma, Cerrejon Formation, Colombia (Wikipedia). Game
  Paleogene: OK.

## 3. Size
- 12.8 m +/- 2.2 m (Head et al. 2009); skull-based up to 14.3 m (Wikipedia, 2013 skull study).
  Mass 730-1135 kg (earlier 652-1819 kg). Game sizeCm 1300: OK.
- Body thickness: popular accounts "about 1 m at the widest" (Smithsonian, press); a 1.1 t,
  12.8 m tapered cylinder gives only ~0.5-0.6 m. Model ~0.75 m (diameter 0.058 of length),
  between the two.

## 4. Sexes and life stages
- Unknown; boid females are larger. Model: large adult.

## 5. Body plan and proportions
- Skull 40 cm (0.031 of length; Wikipedia). Head barely wider than the neck and ~0.55 of the
  mid-body width (anaconda photos, refs_eun). Eyes small, high on the head (anaconda).
- Thickest at mid-body; short tail ~0.13 of length (boids). Robust, wide vertebrae with
  T-shaped neural spines (back slightly ridged; not modelled).
- Model is straight along Y: the game bends it into the slither wave (nh_pal_snake).

## 6. Surface
- Small smooth scales (boid); normal map only.

## 7. Colour
- Unknown. Restorations: tan/olive with dark dorsal saddles and side blotches, pale belly
  (Titanoboa NT restoration; anaconda olive with black ovals). Kept olive with dark saddles.

## 8. Posture and movement
- Rectilinear/lateral undulation on land, largely aquatic in rivers. mapStyle Ground,
  mapGait Slither: OK (could also swim; not changed).

## 9. Physiology and ecology
- Piscivorous skull adaptations (high tooth counts); fish (lungfish), maybe turtles and
  crocodyliforms. Hot rainforest rivers.

## 10. References
- refs/01 Titanoboa_NT.jpg (Nobu Tamura restoration, coiled, three-quarter/top-ish)
- refs_eun/01-06 Eunectes murinus photos (head three-quarter, top, side; living analogue)
- refs_common/02 paratype vertebra (front/anterior view: wide, low vertebra -> body wider
  than deep)
- refs_rec/01 size comparison sketch (side)
- No true top view of a restoration found; inferred from anaconda photos.
- https://en.wikipedia.org/wiki/Titanoboa

## 11. Data problems
- None in species.json (description says "weighing over a tonne": within 730-1135 kg upper
  range; left as is).

## Model log
- 2026-12-12: body diameter 0.079 -> 0.058 of length (girth 0.095 -> 0.07), head length
  0.0625 -> 0.037 of length and narrower than the body (skull 40 cm), 26 narrower saddles,
  finer voxel (0.014 -> 0.011). Tris 16.5k -> 20.3k. Verdict improved, 4 rounds.

- 2026-12-13: colour pattern: dorsal saddles now blotches that fade on the flanks (nh_pal_snake opt-in `blotch`, 0.78), pale belly kept; not full rings from above. Pattern refs: green anaconda Eunectes murinus photos (Commons; dorsal oval blotches + lateral spots).
