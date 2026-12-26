# Calamophyton primaevum (Calamophyton), plant id `calamophyton`

Game data: group Cladoxylopsid, Devonian-Devonian, layer canopy, form Wattieza, size 0.8, tall 0.9, wide 1.05, tint #D8F0B0.
Builder: AddCladoxyl, CladoSpecFor("calamophyton")

## 1 Identity
- Calamophyton primaevum, a Middle Devonian cladoxylopsid from Germany and Belgium.

## 2 Age
- Eifelian-Givetian. Game Devonian: OK.

## 3 Size
- Small tree ~2-3 m (inferred from reconstructions).

## 5 Body plan and proportions
- Short trunk, a broad crown of few digitate branches with twigs (refs/calamophyton/01-02).

## 10 References
- refs/calamophyton/01 Calamophyton reconstrucción; 02 Pseudosporochnales reconstrucción (Commons).

## 11 Data problems
- None.

## Model log
- New.

## Merged synonym: duisbergia (2026-12-21, user decision)
Giesen & Berry 2013: Duisbergia mirabilis trunks carry Calamophyton primaevum branches; the "leaves" are abscised branch bases. The separate game entry `duisbergia` was deleted and its references moved here (plants.py/plants.json, looks.json, its C# builder entry, localization, encyclopedia texts, ledger). Its former dossier, kept for reference:

## Duisbergia (duisbergia) - Duisbergia mirabilis

1. **Identity**: Duisbergia mirabilis Kräusel & Weyland 1929. Long treated as a lycopsid (or of uncertain affinity); Giesen & Berry 2013 (Int. J. Plant Sci.; orca.cardiff.ac.uk/47293) showed Calamophyton primaevum branches attached to the distal end of Duisbergia trunks and the "leaves" to be abscised branch bases -> a cladoxylopsid (Pseudosporochnales), the trunk of Calamophyton. Look-alike: the classic Kräusel-Weyland "leafy column"; living: none (a cycad-like stem is closest in feel).
2. **Age**: Middle Devonian, Middle Givetian (~385 Ma), Wuppertal/Lindlar area, Rhineland. Game Devonian-Devonian: OK.
3. **Size**: Kräusel & Weyland reconstruction: base up to ~24 cm wide, leafy stem up to ~2 m; "leaves" ~5 cm (paleoplant site, citing Giesen & Berry 2013). Game size 1.5 (Clubmoss form x0.07 scale): kept.
4. **Stages**: none known; fertile organs are those of Calamophyton (on the crown branches), not drawn on the column.
5. **Body plan** (classic reconstruction, commons Duisbergia_mirabilis.jpg): single unbranched column, H:W ~8:1, club-shaped swollen base with short roots, lower ~45% bare and longitudinally ribbed, upper half densely set with short, stiff, fan-shaped appendages in vertical rows, angled upward and shortening toward a pointed top.
6. **Surface**: ribbed trunk (tone bands only, ribs dropped as geometry), appendages flat fans (geometry).
7. **Colour**: inferred; the reconstruction drawing uses yellow-green trunk, bright green appendages (tint #88A858).
8. **Posture**: erect column, slight lean.
9. **Ecology**: Givetian coastal lowlands with Calamophyton forests. Terrains Wetland/Mossland: OK.
10. **References**:
   - commons File:Duisbergia_mirabilis.jpg - reconstruction, side view (main).
   - commons File:Duisbergia_mirabilis_34.jpg - fossil trunk slab (plan).
   - commons File:Calamophyton_reconstruccion.jpg, Pseudosporochnales_reconstruccion.jpg - cladoxylopsid habit (side), showing the club base and crown.
   - https://sites.google.com/site/paleoplant/classification/cladoxylopsid/pseudosporochnales ; Giesen & Berry 2013 (orca.cardiff.ac.uk/47293).
   - No top or 3/4 view exists; inferred from the radial build.
11. **Data problems**: FIXED group Lycopsid -> Cladoxylopsid; description said leaves "from bottom to top" and "usually placed with the lycopsids" -> corrected (+9 translations). OPEN: duisbergia is now a synonym (trunk) of calamophyton (canopy entry) - keep as the classic "leafy column" ground plant or merge? zh common name 杜伊斯堡石松 implies a clubmoss.

**Name fix (2026-12-14, coordinator):** zh common name 杜伊斯堡石松 ("clubmoss") → 杜伊斯堡木 (name entry and the description's opening, zh.json; plant_names.json zh + group Cladoxylopsid). Other languages use the genus name and needed no change. Separate entry kept pending the user's decision on merging with calamophyton.
