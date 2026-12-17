# Microbial matground, plant id `ediacaran_matground`

Game data: group Microbial mat, Ediacaran-Ordovician, layer under, form Mat, size 1.0, tint #78784C (was #FFFFFF). Terrains Seabed, Lakebed.
Builder: UWMatground (PlantShapesUnder.cs). On water tiles mats are painted into the floor (UnderMeshes.Painted), so the 3D form shows in the encyclopedia specimen.

## 1 Identity
- A "matground": a firm sea floor sealed by an extensive, cohesive microbial mat (mainly cyanobacteria with EPS slime), typical of the Ediacaran (Seilacher 1999, Palaios 14; Gehling 1999 Palaios 14: "elephant skin" textures and the death-mask model). Community/structure, not one taxon. Look-alike: modern cohesive tidal-flat mats (Mellum, Bahamas, Storr's Lake).
## 2 Age
- Widespread in the Ediacaran; largely destroyed by bioturbation in the Cambrian ("agronomic/Cambrian substrate revolution", Bottjer et al. 2000 GSA Today), persisting in stressed settings (Ordovician and later wrinkle structures). Game Edi-Ord: OK.
## 3 Size
- Mats mm thick, covering m to km of bed; elephant-skin ridges mm-cm spaced (Gehling 1999).
## 5 Body plan / 6 Surface
- A thin sheet following the bed; surface "elephant skin": reticulate network of small ridges round dimples; wrinkle structures, torn and rolled-up mat edges (roll-ups), shrinkage cracks.
## 7 Colour
- Fossils are rock-coloured; living analogue mats olive-green to brown on top, layered below (inferred from modern mats, refs lakemat3/03).
## 10 References
- No Commons photo of elephant-skin texture found ("Ediacaran elephant skin", "Kinneyia", "wrinkle marks microbial", "Microbially induced sedimentary structures" returned nothing). Used: refs/edia3/01 (Kimberella diorama: green mat with grazing traces, reconstruction, oblique); refs/rock3/02-03 (cracked microbial mat, Storr's Lake, San Salvador, top-ish view); lakemat3/03 (mat layers in section).
## 11 Data problems
- tint #FFFFFF made the mat white: changed to #78784C (olive mat colour). Group set by coordinator (Microbial mat).
## Model log
- Before: 3-5 flat white blobs + bubbles (AddMats).
- After (r5): 1-2 broad lobed olive sheets with an elephant-skin ridge network (ridged noise, two scales) shown in geometry and shade, a torn edge curling up, a layered cut edge. Specimen 4854 -> 9686 tris; water tile painted (680 tris, unchanged).
