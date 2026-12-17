# Giant kelp, plant id `giant_kelp`

Game data: group Brown alga, Neogene-present, layer under, form Kelp, size 1.4, tint #B09040. Terrain Seabed.
Builder: UWGiantKelp (PlantShapesUnder.cs), instead of the shared AddKelp branch (UnderMeshes.cs).

## 1 Identity
- Macrocystis pyrifera (Laminariaceae, Laminariales, Phaeophyceae): a brown alga (stramenopile), not a plant (https://en.wikipedia.org/wiki/Macrocystis_pyrifera). Look-alikes: other Macrocystis 'forms' (integrifolia, angustifolia), Nereocystis.
## 2 Age
- No body fossils in PBDB (none returned for Macrocystis). Laminariales fossils from the Miocene (Julescraneia, Monterey Fm.); molecular dates put the kelp radiation in the Oligocene-Miocene. Game Neogene: kept.
## 3 Size
- Stipes to 45 m (record ~60 m reported); blades 30-80 cm x 5-15 cm, each on a pneumatocyst ~2-3 cm; growth to 0.5 m/day (Wikipedia; Graham et al. 2007, Ann. Rev. Oceanogr. Mar. Biol.).
## 5 Body plan
- Conical holdfast of branched haptera to ~1 m; many stipes (fronds) from it, each set along its length with blades on short stalks, each blade with a gas bladder at its base, borne on one side as the apical blade splits; at the surface the fronds lie over into a canopy (Nordisk familjebok drawing, refs3_giant_kelp/06).
## 6/7 Surface and colour
- Blades wrinkled (bullate), margins toothed; golden to olive brown, the bladders paler (photos refs3_giant_kelp/03-05). Known.
## 9 Ecology
- Cool coasts, 5-30 m on rock; sea-otter/urchin cascade (description text correct).
## 10 References
- refs3_giant_kelp/04 (single sporophyte, side), /05 (forest, side-up), /03 (fronds from above, top), /06 (drawing, whole plant side). Front = side for a column of fronds.
## 11 Data problems
- None found (group, age, size and description fine).
## Model log
- Before: 2-3 short stipes with few blades, dark; tile 42560 tris.
- After (r3): haptera cone, 4-6 tall stipes (2-3 on the map) rising then bending into the current, 16 (7 map) wrinkled toothed lance blades each on a bulb, mostly one side, short at the growing tip; golden brown. Specimen 7074 -> ~45k tris (close-up only); tile 42560 -> ~23-29k.
- Trim (batch 4, coordinator; close-up meshes are encyclopedia-only, limit ~40k): blade gas bulbs drawn as icosahedra (detail 0) - small and mostly behind the blades; silhouette unchanged. Specimen 42406 -> 28966, tile 28576 unchanged.
