# Coralline algae, plant id `coralline_algae`

Game data: group Red alga, Cretaceous-present, under, form Coralline, size 1.0, tint #E8A8B8. Terrain Seabed. Sci. name Lithothamnion.
Builder: UWCorallineCrust (PlantShapesUnder.cs).

## 1 Identity
- Lithothamnion (Hapalidiaceae, Hapalidiales, Rhodophyta): non-geniculate crustose coralline red alga; forms crusts and rhodoliths/maerl (https://en.wikipedia.org/wiki/Lithothamnion).
## 2 Age
- PBDB Lithothamnion 119.6-113.2 Ma (Aptian) to Recent. Game Cretaceous correct.
## 3 Size
- Crusts mm-cm thick, spreading tens of cm; warty protuberances a few mm; rhodoliths 1-10+ cm (Wikipedia; Foster 2001).
## 5 Body plan
- Low, rock-hard crust with knobbly warts, paler growing margin; loose knobbly balls nearby.
## 6/7 Colour
- Pink to mauve, margins whitish. Known.
## 10 References
- Photo re-score (2026-12-14), iNaturalist (Commons rate-limited; iNat "Lithothamnion" includes taxa since moved to new genera): obs 25184357 (Boreolithothamnion phymatodeum, Pachena Bay BC, CC BY-NC; lilac crust crowded with small warts; top), 101516892 (Roseolithon crispatum, Auckland, CC BY; rhodolith on sandy bed underwater; side), 124623541 (Lithophyllum incrustans, Leça PT, CC BY-NC; pale crust with thick wavy lobed margins; quarter), 103056053 (Phymatolithon calcareum maerl bed, Plougastel FR, CC BY-NC; top). 18 fetched in $S/ph_coralline_algae.
- Commons fetch rate-limited; text sources.
## 11 Data problems
- None.
## Model log
- Before: shared coralline blobs + coin-chain tufts + rhodoliths, dark crimson; specimen 20094, tile 174800 (!). (On water beds the Coralline form is also painted into the floor.)
- After (r5): one knobbly crust (lathe with Gaussian warts, pale margin) and 1-3 knobbly rhodoliths, mid pink. Specimen 4870, tile 5390.
- B re-score vs photos: crust colour and knobs right in kind, but the crust was a perfect disc (photos: irregular, lobed outlines spreading over rock), knobs few and large (photos: crowded small warts), colour too sugary pink (photos lilac-mauve), rhodoliths smooth domes (photos knobbly short-branched nodules). Scores before: silhouette 1, surface 1, colour 1. C round: lobed outline term (3- and 5-lobe sines at the rim), close-up warts 9-13 -> 30-41 and narrower, lathe 40x12 -> 64x18 (close), lilac-mauve tint, knobblier rhodoliths. After: silhouette 2, colour 2, surface 1-2 (warts still coarser than real). Specimen 4870 -> 8694 (3), tile 5390 -> 5460. Verdict improved.
