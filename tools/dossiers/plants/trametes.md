# Turkey tail, Trametes versicolor, plant id `trametes`

## 1 Identity
- Polyporaceae, Polyporales, Basidiomycota - bracket fungus. Group Fungus: ok.

## 2 Age
- Living.

## 3 Size
- Brackets 3-10 cm, 1-3 mm thick (Wikipedia). Game size 1.0: ok.

## 4 Sexes and life stages
- -

## 5 Body plan
- Thin leathery fans in shingled rows on dead hardwood logs; velvety top in concentric multicoloured zones.

## 6 Surface
- Silhouette features in geometry; fine texture by vertex colour.

## 7 Colour
- Zones of brown, rust, blue-grey, cream; pale margin; white pores. Known.

## 8 Posture
- Sessile.

## 9 Physiology and ecology
- Saprotroph on dead broadleaf wood worldwide.

## 10 References
- Photo re-score (2026-12-14), Commons: `Trametes_versicolor_fungus,_Vermont` (fans crowded in tiers along a fallen log; side/quarter), `Many-zoned_Polypore_or_Turkeytail..._geograph_7473655` (rosettes covering a log, zones dark brown/rust/yellow-cream margin; top), `2017-12-28_(163)_Trametes_versicolor..._Frankenfels` (hundreds of small shelves on a mossy stump; side). Files in $S/trametes/refs.
- Commons: T. versicolor Vermont (one photo; fetch rate-limited).
- Renders: scratchpad trametes/ (trametes_before_after.png: top = photos, middle = old, bottom = new).

## 11 Data problems
- None.

## Model
- Before: generic Bracket form. After: UFTrametes: shingled half-disc fans (UFShelf fan mode) with zones arcing round the attachment, on a fallen log (PlantShapesUnder.cs).

## B re-score vs photos
- B re-score vs photos: zoning and shingling right, but each fan was as wide as the log (R 0.28-0.4s on a log of radius 0.3s) in 4-5 groups; photos show many small fans (1/10-1/4 of the log width) in crowded, ruffled tiers. Scores before: proportions 1, silhouette 1, anatomy 2, colour 2. C round: groups 4-5 -> 6-8, fans per group 5-7 -> 6-9 at closer spacing (0.03), R 0.15-0.24s, margin wave 0.07 -> 0.12, some groups higher on the log top; shelf segments 12 -> 10. After: proportions 2, silhouette 2 (still two flank rows, no fans on the top centre), colour 2. Single specimen 8418 -> 11638 tris, specimen-of-3 23322 -> 33764, tile 13972 -> 20090. Verdict improved.
