# Dead man's fingers, plant id `codium`

Game data: group Green alga, Neogene-present, under, form Fingers, size 1.0, tint #3A6A30. Terrain Seabed.
Builder: UWCodium, UWCodiumBranch (PlantShapesUnder.cs).

## 1 Identity
- Codium fragile (Codiaceae, Bryopsidales, Chlorophyta): siphonous green alga (https://en.wikipedia.org/wiki/Codium_fragile). Group correct.
## 2 Age
- No PBDB records for Codium; game Neogene kept.
## 3 Size
- To ~30 cm (rarely 90 cm); branches cylindrical, 3-10 mm thick, dichotomous, spongy/felty; spongy disc holdfast (Wikipedia; AlgaeBase).
## 5 Body plan
- Bushy tuft of repeatedly forked round branches with blunt tips.
## 6/7 Colour
- Dark green, velvety. Known.
## 10 References
- Photo re-score (2026-12-14), iNaturalist research-grade (Commons rate-limited): C. fragile obs 3773369 (Oakland CA, CC BY-NC; round dense clump from above, top), 21348893 (San Diego, CC BY; tuft on rock, many forked tubes; top/quarter); C. tomentosum obs 244876365 (Porto, CC BY; sprawled forked tubes on sand) and 138477964 (Gaia PT, CC BY-NC; tuft lying on sand, side/top). 16 fetched in $S/ph_codium, 4 used in $S/codium/photos.
- Commons fetch rate-limited; text sources.
## 11 Data problems
- None.
## Model log
- Before: shared Fingers form (12-sided tubes, forking 1-2 times), specimen 19166, tile 260576 (!).
- After (r3): 2-5 primary branches forking 2-3 times (smooth tubes, 7/4 sides), swollen tips. Specimen 16583, tile 22100.
- B re-score vs photos: dichotomous felty tubes are right, but the model had ~30-40 tips of thick tubes (radius 0.032H, ~1/15 of height) on 4-5 trunks; photos show dense bushes of 60-150 tips with tubes ~1/40 of the plant's height, olive/sage green rather than forest green. Scores before: proportions 1, silhouette 1, anatomy 2, colour 1. C round: close-up trunks 4-5 -> 6-8, forks 3 -> 4, radius 0.032H -> 0.02H, length 0.26H -> 0.21H, 6 tube sides; colour olive. After: proportions 2, silhouette 2 (dense bush), colour 2; map individuals unchanged in structure (still sparse twig clumps at map scale). Specimen 16583 -> 37752 (3 plants), tile 22100 (unchanged). Verdict improved.
