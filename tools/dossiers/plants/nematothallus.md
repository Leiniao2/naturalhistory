# Nematothallus, plant id `nematothallus`

Game data: group Nematophyte, Silurian-Devonian, under, form Mat, size 1.0, tint #5A6A40. Terrain Lakebed.
Builder: UWNematothallus (PlantShapesUnder.cs).

## 1 Identity
- Nematothallus Lang 1937: nematophyte; thalli of cuticle-like sheets (with cell-like pattern) over interwoven tubes of two sizes, wide ones with banded thickenings (Edwards, Axe & Honegger 2013, Bot. J. Linn. Soc. 173). Affinity unresolved (alga / fungus / lichen-like; Prototaxites relative). Not a cyanobacterial mat.
## 2 Age
- PBDB Nematothallus: Rhuddanian (443 Ma) - Pragian (411 Ma). Game Sil-Dev: correct.
## 3 Size
- Fragments mm to a few cm; whole-organism size unknown (inferred: crusts of a few cm).
## 5/7 Look
- Known: sheet + tube felt, cuticle cell pattern, banded tubes. Inferred: lobed crust habit on damp ground/pool margins, dull olive-brown colour.
## 10 References
- Commons fetch rate-limited; Edwards et al. 2013 figures (SEM of cuticle and tubes).
## 11 Data problems
- form "Mat" makes it a painted MicrobialMat on lakebed tiles (UnderMeshes.Painted) - wrong kind of thing; suggest a non-painted form (e.g. "SeaLettuce" as Parka, or a new crust form) and possibly a damp-ground terrain. Reported to the coordinator, not changed here.
## Model log
- Before: AddMats flat blobs; tile painted (40 tris).
- After (r3): 2-4 overlapping lobed leathery sheets with a fine cuticle cell net, one lip lifted and torn, a felt of banded wide and fine narrow tubes spilling from under it. Specimen 4854 -> 34862 (close-up); tile still painted (form).

## Form/terrain fix (coordinator)
form Mat -> Cushion and terrains [Lakebed] -> [Rock, Lakebed]: "Mat" is painted into lakebed floors as a microbial mat (wrong kind of thing, and the 3D shape never showed on tiles). Cushion is not painted, doesn't sway, and the per-id shape UWNematothallus draws it. Rock added because the description (and Edwards et al. 2013) place it as crusts on damp ground as well as in pools; nematophytes otherwise live on Rock in the game. Lakebed tile preview: 9.6k tris.
- Budget check (batch 4): close-up meshes are encyclopedia-only (limit ~40k for 3 specimens); specimen 34862 tris - within limit, unchanged.
