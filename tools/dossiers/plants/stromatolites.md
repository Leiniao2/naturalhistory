# Stromatolites, plant id `stromatolites`

Game data: group Microbialite, Ediacaran-present, layer under, form Stromatolite, size 1.0, tint #FFFFFF (colour from EraFloraMeshes.Stromatolite). Terrains Seabed, Lakebed.
Builder: UWStromatolites (PlantShapesUnder.cs); 4 in 5 are painted into the floor (UnderMeshes.AddUnderPlant), so the 3D heads show mainly in the encyclopedia specimen and as scattered domes.

## 1 Identity
- Stromatolites: laminated, accretionary sedimentary structures built by benthic microbial mats (mainly cyanobacteria) trapping, binding and precipitating sediment. They are microbialites (structures), not one taxon. https://en.wikipedia.org/wiki/Stromatolite
- Living look-alike: Hamelin Pool, Shark Bay (Western Australia); also Exuma Cays (Bahamas), Laguna Bacalar (Mexico).

## 2 Age
- Oldest widely accepted: ~3.48 Ga Dresser Fm, Pilbara; peak diversity ~1.25 Ga; decline from the late Proterozoic, attributed partly to grazing/burrowing animals (Wikipedia; Awramik 1971 Science). Game Ediacaran-present: OK (the game starts at the Ediacaran).

## 3 Size
- Shark Bay heads: typically 0.3-0.6 m high and 0.3-1 m across, columns up to ~1.5 m in subtidal water; intertidal heads club-shaped, subtidal ones larger, domed (Logan 1961; Jahnert & Collins 2012, Sedimentology). Fossil domes range mm to tens of metres.

## 5 Body plan and proportions
- Intertidal: crowded knobbly clubs/columns, height:width ~1-1.5, narrowing slightly to the foot, swollen rounded top; often fused in pairs/rows (photos 04, 06).
- Subtidal/pools: smooth low domes height:width ~0.4-0.6, crowns with polygonal desiccation cracks (photo 05).
- Inside: fine convex-up laminae (photos strom2/02-03, Green River Fm sections).

## 6 Surface / 7 Colour
- Surface knobbly, crusted (geometry); laminae and cracks are colour/normal-scale.
- Colour: living tops dark olive-grey to black (mat); sides grey to buff-grey limestone; dried tops pale grey with orange patches (05). Known (photos).

## 10 References
- refs/strom/04 (Commons "Stromatolites in Shark Bay", 3/4 view of clubs); 06 (Sharkbay, low oblique of clubs); 05 (Shark Bay, domes from above-oblique, cracks); 01 (underwater side view, subtidal heads); strom2/02-03 (lamination in section). No strict top view; 05 serves.

## 11 Data problems
- None (group set by coordinator to Microbialite).

## Model log
- Before: 2-4 smooth brown squashed blobs (AddStromatolites, shared) - read as pebbles, no club shape, no mat top.
- After (r4): per-id UWStromatolites: 2-4 heads, 70% knobbly clubs H = 1.5-2.4 R with a narrower foot and rounded crown, 30% low smooth domes; lumps from 3D-consistent noise; lamination banding on the sides, dark patchy mat on the crown; seabed/lakebed veil tint kept. Specimen 2614 -> 7014 tris; tile 6160 -> 11670. UWLathe displaces along the profile normal and uses 3D noise (no swirl on the crown).
