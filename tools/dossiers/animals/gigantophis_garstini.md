# Gigantophis garstini

## 1. Identity
- Gigantophis garstini Andrews 1901; Madtsoiidae, an extinct snake family outside the crown
  boas/pythons. Giant constrictor known from vertebrae. Look-alikes: Wonambi, Vasuki
  (madtsoiid restorations); living analogue for build: large pythons.

## 2. Age
- Late Eocene, ~40-34 Ma (Wikipedia; Fayum Qasr el-Sagha/Jebel Qatrani), also Algeria.
  Game Paleogene: OK.

## 3. Size
- 9.3-10.7 m (Rio & Mannion 2004 estimate as quoted), revised 6.9 +/- 0.3 m (Rio & Mannion
  2017, "use with caution") (Wikipedia). Mass unknown. Game sizeCm 900 (description says
  7-10 m): within range, kept.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (inferred)
- Only vertebrae known: large, wide, low vertebrae -> heavy, broad body (diameter ~0.058 of
  length used, as for Titanoboa).
- Head: madtsoiids had small, narrow heads barely distinct from the neck (Wonambi skull,
  Scanlon 2005 maxillae; Vasuki and Wonambi restorations). Model head 0.035 of length.
- Short tail (~0.12). Straight body: the game bends it into the slither wave.

## 6. Surface
- Scales (normal map). Nothing in geometry.

## 7. Colour
- Unknown. Kept tan with dark brown bands (inferred, desert-river setting).

## 8. Posture and movement
- Terrestrial/semi-aquatic constrictor. mapStyle Ground, mapGait Slither: OK.

## 9. Physiology and ecology
- Proposed predator of early proboscideans (Moeritherium-sized); rivers and coastal swamps.

## 10. References
- refs_mad/01 Vasuki indicus restoration (madtsoiid, three-quarter/top, coiled)
- refs_won/01 Wonambi restoration (side/top, coiled); refs_won/02 Wonambi skeleton mount
  (three-quarter, second angle)
- refs_mad/03-04 madtsoiid vertebrae (anterior/dorsal views: width of trunk)
- refs_won/04 Wonambi maxillae (Scanlon 2005; small skull)
- No restoration of Gigantophis itself and no top view found: inferred from Vasuki/Wonambi.
- https://en.wikipedia.org/wiki/Gigantophis

## 11. Data problems
- sizeCm 900 is at the high side of the 2017 revision (6.9 m) but matches the description's
  7-10 m: open question, not changed.

## Model log
- 2026-12-12: head 0.05 -> 0.035 of length and narrower (head_w 0.065 -> 0.042, madtsoiid
  small head), voxel 0.014 -> 0.011 (smoother). Tris 12.4k -> 20.3k. Verdict improved, 2 rounds.

- 2026-12-13: colour pattern: dorsal saddles now blotches that fade on the flanks (nh_pal_snake opt-in `blotch`, 0.78), pale belly kept; not full rings from above. Pattern refs: green anaconda Eunectes murinus photos (Commons; dorsal oval blotches + lateral spots).
