# Tasmanites, plant id `tasmanites`

Game data: group Prasinophyte, Ediacaran-Neogene (was Ordovician-Jurassic), layer under, form Plankton, size 0.6, tint #C8A040. Terrains Seabed, DeepSeabed.
Builder: UWTasmanites (PlantShapesUnder.cs).

## 1 Identity
- Tasmanites: organic-walled phycomata (resting cysts) of a pyramimonadalean prasinophyte green alga (Chlorophyta); living analogue Pachysphaera (https://en.wikipedia.org/wiki/Tasmanites; Guy-Ohlson 1996, Palynology ch. 7).
## 2 Age
- PBDB genus: Statherian (Proterozoic) to Messinian (Miocene) - https://paleobiodb.org/data1.2/taxa/single.json?name=Tasmanites&show=app; "Precambrian to possibly Holocene" (search summary of Calver 1984 / Plazi treatment). Game Ordovician-Jurassic was too short at both ends: set Ediacaran-Neogene; description changed "from the Ordovician to the Jurassic and beyond" -> "from the late Precambrian to the Neogene" (+9 translations).
## 3 Size
- Cysts mostly 100-600 um across; wall thick (~10 um, up to 1/7 of diameter), pierced by many radial pores ~1 um (Plazi Tasmanites sp. treatment).
## 5/7 Form and colour
- Smooth spheres, often split by a rupture; flattened discs in shale; amber to orange-brown, darker rims in transmitted light (refs tasm/05: 500 um scale bar). Known.
## 10 References
- refs/tasm/05 (Commons "Tasmanite algae", cysts, top/micrograph); tasm/03 (Devonian black shale palynology with Tasmanites, top); tasm/01, 04 (tasmanite oil shale, Quamby Mudstone, Permian, hand specimen). Spheres: one view suffices.
## 11 Data problems
- Ages fixed (above). Classification correct.
## Model log
- Before: drifting specks (AddPlankton); tile 29160.
- After (r4): amber cysts, 60% sunk on the bed (half of those squashed flat), the rest drifting; close-up: 320-face spheres with darker pore specks and sometimes a dark split. Specimen 3634 -> 2054 tris; tile 29160 -> 10340.
