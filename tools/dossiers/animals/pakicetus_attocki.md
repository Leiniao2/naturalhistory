# Pakicetus attocki

## 1. Identity
Pakicetus attocki (West 1980); Cetacea, Pakicetidae: one of the earliest whales, a terrestrial/wading wolf-sized mammal. Look-alike: a long-snouted dog with slender legs and a thick tail.

## 2. Age
Ypresian-Lutetian, ~48.7-45.4 Ma (Wikipedia), Kuldana Fm, Pakistan. Game Paleogene: OK.

## 3. Size
1-2 m long (Wikipedia); skeleton (Thewissen et al. 2001) wolf-sized. sizeCm 150: OK.

## 4. Sexes and life stages
Unknown. Adult.

## 5. Body plan and proportions (Thewissen et al. 2001 skeletal reconstruction)
- Deep, stocky trunk (depth about equal to leg length) on fairly slender legs with small hooves; r0 was a thin low body with short legs (height/length 0.30). Model: depth 0.14 -> 0.20, width 0.12 -> 0.16, shoulder 0.52 -> 0.64, short thick neck, big long head (head_len 0.33) with the carnivore wedge muzzle, thick tapering tail.
- Long narrow snout, eyes high on top of the head facing upward (eye_up), small ears.
- Long, robust tail.
- **Face landmarks:** skull/skeleton (Thewissen 2001) + model/restorations: long narrow toothed snout, eyes high and close together on top of the head, small ears, small dark nose at the tip, long gape. Photos: refs/04 model, refs/03 restoration.

## 6. Surface
Sparse short hair (inferred); bake only.

## 7. Colour (inferred)
Brown with darker back and pale belly.

## 8. Posture and movement
Walker / wader; mapStyle Ground. mapHip 0.43 -> 0.39 (measured), mapLegFront 0.30, mapLegRear 0.64.

## 9. Physiology and ecology
Ate fish and small animals in shallow streams; whale-type thickened ear bones.

## 10. References
- https://en.wikipedia.org/wiki/Pakicetus
- Thewissen J.G.M. et al. 2001, Nature 413:277-281 (skeleton, long legs)
- Commons Pakicetus_inachus.jpg (side restoration, Nobu Tamura: best side), Pakicetus_attocki_Model.jpg (3/4 museum model, 2nd source), Pakicetus_Canada.jpg (mounted cast, 3/4 front, Canadian Museum of Nature), Pakicetus_attocki_astragalus.png (bone figure).
- No top view found; inferred from the slender skeleton.

## 11. Data problems
None.

## Model log
- 2026-12-14 face rework: set eyes 0.095 high (eye_up) under a brow, long gape mouth line, row of conical teeth along the lip (species more()), small nose pad + slit nostrils, small cupped ears 0.11; score 0 -> 2

## 2026-12-28 re-audit (batch 23), 3 rounds
- Refs (Commons via en/de Wikipedia media lists): Pakicetus_Canada.jpg (mounted skeleton, side three-quarter: long slender legs,
  deep long skull), Pakicetus attocki ROM mount (side), Pakicetus_SIZE.png (side silhouette), Pakicetus_BW.jpg (N. Tamura
  restoration, side: slim wolf-like trunk, long legs, long thin tail). No top view: inferred from the mounts.
- Old: deep sausage trunk on short legs (belly clearance/height 0.36), thick tail, a dark pig-disc nose tip, tiny teeth.
- New: shoulder/hip 0.64/0.68 -> 0.70/0.74, depth 0.20 -> 0.18, width 0.16 -> 0.15 (belly clearance/height 0.36 -> 0.47, matching the
  mounts and restoration, so species.json mapHip 0.39 -> 0.49), tail radius 0.07 -> 0.055, nose pad 0.4 -> 0.15, nostrils 0.3 -> 0.2,
  muzzle tip colour near the coat (no pig disc), teeth 6 x 0.04 -> 7 x 0.065. 15414 -> 15494 tris.
