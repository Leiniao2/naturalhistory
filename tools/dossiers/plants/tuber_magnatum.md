# White (Alba) truffle, Tuber magnatum, plant id `tuber_magnatum`

## 1 Identity
- Tuberaceae, Pezizales, Ascomycota - truffle. Group Fungus: ok.

## 2 Age
- Living.

## 3 Size
- Ascoma 2-12 cm, irregular, smooth (Wikipedia). Game size 0.9: ok.

## 4 Sexes and life stages
- -

## 5 Body plan
- Lumpy, nearly smooth skin; flesh pale hazel-brown with fine white marbling.

## 6 Surface
- Silhouette features in geometry; fine texture by vertex colour.

## 7 Colour
- Pale ochre/cream skin. Known.

## 8 Posture
- Sessile.

## 9 Physiology and ecology
- Underground with oak, poplar, willow, hazel, lime; Italy, Balkans.

## 10 References
- Photo re-score (2026-12-14), iNaturalist (Commons rate-limited; only 11 T. magnatum observations exist, research grade + casual): obs 203037990 (CC BY; several lumpy pale-ochre tubers, quarter), 320404705 (Roero/Asti IT, CC BY-NC; two tubers in hand, side/top), 38944985 (Smolyan BG, CC BY-NC-SA; two halves cut showing pale marbled flesh + whole tuber; top), 396167458 (Zasavica RS, CC BY-NC; tuber on soil, quarter). 13 fetched in $S/ph_tuber_magnatum.
- Commons fetch rate-limited.
- Renders: scratchpad tuber_magnatum/ (tuber_magnatum_before_after.png: top = photos, middle = old, bottom = new).

## 11 Data problems
- None.

## Model
- Before: existing AddTruffles per-id branch (UnderFlora.cs). After: No change: triage passes (PlantShapesUnder.cs).

## B re-score vs photos
- B re-score vs photos: the earlier "good" (shared AddTruffles: WartyTuber with low warts) fails: the tubers were near-perfect spheres tiled with a visible hexagonal facet pattern (reads as golf/soccer balls); photos show irregular, lumpy, potato-like, smooth-skinned tubers, pale ochre-cream with brownish patches. Scores before: silhouette 1, surface 0 (hex facets), colour 1-2. C round (4 sub-rounds): new UFWhiteTruffle (PlantShapesUnder.cs, case "tuber_magnatum"): smooth lathe tubers squashed 0.72-0.9 with strong 3D-noise lumps (0.65r + 0.18r), ochre skin with brownish patches (noise on the direction, no pole streaks); one cut in half: lower half + flat hazel-beige face with white vein flecks; same soil mound and crumbs as before. After: silhouette 2, surface 2, colour 2; veins are flecks rather than fine lines, a small notch shows on the cut face. Specimen 6182 -> 10074 (3), tile 4628 -> 2908. Verdict improved (was good).
