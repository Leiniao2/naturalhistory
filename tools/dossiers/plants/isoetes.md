# Quillwort, plant id `isoetes`

Game data: group Lycopsid, Triassic-, layer under, form Seagrass, size 0.9, tint #90C070, terrain Lakebed.
Builder: UWQuillwort (PlantShapesUnder.cs); before: AddSeagrass "isoetes" branch (UnderMeshes.cs, unchanged).

## 1 Identity
- Isoetes, Isoetaceae, Isoetales, Lycopodiopsida (a vascular plant, lycophyte). https://en.wikipedia.org/wiki/Isoetes ; POWO. GROUP correct.
## 2 Age
- Genus Isoetes: PBDB Barremian (Early Cretaceous)-Recent (https://paleobiodb.org/data1.2/taxa/single.json?name=Isoetes&show=app); Isoetites (very similar fossils) from the Triassic/Jurassic; isoetalean lineage (Pleuromeia) Triassic. Game "Tri" is generous for the genus; left, flagged below.
## 3 Size
- Leaves 5-20 cm (I. lacustris 8-20 cm), corm 1-2 cm; rosette 10-25 cm across (Flora of Britain / Wikipedia).
## 5 Form
- Rosette of 15-40 stiff, round-sectioned, awl-shaped quills from a 2-3-lobed corm; inner ones erect, outer ones arching out (starburst from above, refs 02, 05); bases swollen, pale/whitish, holding the sporangia; white roots.
## 7 Colour
- Dark to bright green quills, pale whitish bases (ref 01).
## 10 References
- refs_isoetes/01 (plant out of water, side/base), 02 (top view, rosette), 04 (Thomé 1885 plate), 05 (underwater, quarter).
## 11 Data problems
- firstAge Tri: Isoetes s.s. is Cretaceous in PBDB; Triassic only for the isoetalean line / Isoetites. Open question for the coordinator (kept).
## Model log
- Before: flat dark blades (14-20); specimen 1590, tile 16968.
- After (r2): round tapering quills (SmoothTube) in a spiral rosette, inner upright, outer arching, pale swollen bases, corm, roots in close-up. Specimen 6906 (single 2294), tile 21856.

## Age fix (coordinator decision)
firstAge Triassic -> Cretaceous: the entry is the genus Isoetes, whose sourced first appearance is Barremian (Early Cretaceous, PBDB). The Triassic-Jurassic records (Isoetites, Pleuromeia) are isoetaleans broadly; the description already names Pleuromeia as a Triassic relative, so it needs no change. Triassic-Jurassic lakebeds still have stromatolites, Spirogyra, lake mats, Botryococcus, Stellatochara and Aclistochara.
