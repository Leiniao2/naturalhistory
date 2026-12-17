# Stonewort, plant id `chara`

Game data: group Charophyte, Cretaceous (was Silurian)-present, layer under, form Charophyte, size 1.0, tint #A0C870. Terrain Lakebed.
Builder: UWCharophyte(nitella: false) (PlantShapesUnder.cs), instead of the shared AddCharophyte (UnderMeshes.cs).

## 1 Identity
- Chara (Characeae, Charales, Charophyceae, Streptophyta): a green alga (not a plant), a close algal relative of land plants (https://en.wikipedia.org/wiki/Chara_(alga)). Look-alike: C. vulgaris, C. globularis.
## 2 Age
- PBDB: Chara first record Kimmeridgian (Late Jurassic, 154.8 Ma) - https://paleobiodb.org/data1.2/taxa/single.json?name=Chara&show=app. Martín-Closas and co-workers place the crown genera (Chara, Lamprothamnium, Nitellopsis, Lychnothamnus) in a second Characeae radiation in the Late Cretaceous (UB repository 2445/181500). Charophytes as a whole: late Silurian/Devonian. Game Silurian was the clade, not the genus: set to Cretaceous (Jurassic PBDB records are form-genus assignments). The description's "gyrogonites... found from the late Silurian onwards" speaks of stoneworts in general and stays true.
## 3 Size
- Shoots 10-60 cm, up to ~1 m (C. hispida); internodes 1-5 cm; branchlets 0.5-3 cm, 6-12 per whorl (Stace; Wikipedia).
## 5 Body plan
- Erect jointed axes; at each node a whorl of unforked, segmented branchlets with bract cells at their nodes, often incurved at the shoot tip (compact 'fox-tail' heads, refs chara2/01); stipulodes at node bases; axes corticated (striped); oogonia orange-red, antheridia orange, on branchlet nodes (chara/02).
## 6/7 Surface and colour
- Grey-green to pale green, often lime-encrusted and brittle, garlic smell. Known (photos).
## 10 References
- refs/chara2/01 (C. globularis shoots, side, on white); chara/02 (C. vulgaris head with fertile branchlets, close side); chara/01 (meadow from above, top); chara/03 (whorls, side). Front = side for a radially symmetric shoot.
## 11 Data problems
- firstAge Silurian -> Cretaceous (genus vs clade). Classification correct (charophyte green alga).
## Model log
- Before: shared AddCharophyte - 3-5 thin dark stems with spiky two-part branchlets; tile 42896 tris.
- After (r3): 1-2 stiff upright shoots per clump, 5-6 nodes with internodes shortening upward, whorls of 7-9 unforked branchlets spreading 45-60 degrees and bending up/in toward the tip (fox-tail heads), node beads, orange oogonia on some branchlets, paler lime-crusted colour. Specimen 4850 -> 2658 tris; tile 42896 -> 22692.
