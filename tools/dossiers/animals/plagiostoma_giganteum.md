# Plagiostoma giganteum (plagiostoma_giganteum)

1. **Identity**: Plagiostoma giganteum Sowerby, giant file clam; Limidae (file clams), Limida. Epifaunal byssate suspension feeder. Living look-alike: Lima / Acesta file clams.
2. **Age**: Early Jurassic (Hettangian-Sinemurian, Blue Lias of England/Germany); genus Mid Triassic-Late Cretaceous (Wikipedia "Plagiostoma (bivalve)", PBDB). Game Jurassic-Jurassic: OK.
3. **Size**: genus up to ~12 cm (Wikipedia); P. giganteum specimens 10-15 cm (Bristol Museum photo, museum labels). Game sizeCm 12: OK.
4. **Sexes/stages**: no visible dimorphism; adult modelled.
5. **Body plan** (multiview photo, Bristol photo, 1863 figure):
   - outline obliquely ovate, anterior margin nearly straight and long, posterior broadly rounded; length:height ~1:1.05.
   - umbo near the front end of a short straight hinge with small ears (posterior ear obtuse, anterior smaller).
   - "moderately inflated" (Wikipedia); closed pair thickness:length ~0.35-0.4 on the multiview commissure view.
   - sculpture: very fine radial striae (many per cm), stronger concentric growth stops; no strong ribs.
6. **Surface**: fine striae and growth stops; geometry carries the growth stops and a faint striae relief, normal map the rest.
7. **Colour**: fossils grey/brown (Blue Lias); living colour inferred cream-white with faint buff rays (as living Lima).
8. **Posture**: lies on one valve or byssally attached, valves slightly gaping. mapStyle Fixed, mapDefense Tighten: OK.
9. **Ecology**: filter feeder on shelf mud/limestone sea floors.
10. **References** (Commons):
    - side/commissure: File:Plagiostoma_giganteum.JPG (CC BY-SA 3.0)
    - multiview (exterior, commissure, front): File:Plagiostoma_giganteum_multiview.png (CC BY-SA 4.0)
    - three-quarter exterior: File:Plagiostoma_giganteum_(Bristol_Museum).JPG
    - exterior drawing (top): File:La_terre_avant_le_déluge,_1863_"Plagiostoma_giganteum".jpg
    - Wikipedia https://en.wikipedia.org/wiki/Plagiostoma_(bivalve)
    - no skeleton (shell only); no live animal.
11. **Data problems**: none (sizeCm 12, ages, group "File clam" correct).

## Model log (2026-12-14)
- r0: valves far too flat (per-valve inflation 0.085, pair 0.14 of length vs ~0.35 real); coarse colour "rays" read as scallop ribs; striae absent in geometry. 15.1k tris.
- r2 (final): inflation 0.17/0.15 (model height/length 0.142 -> 0.252 for the two-shell group), fine radial striae 34/rad + concentric growth-stop grooves in geometry, colour rays toned down 0.45 -> 0.14, mesh 14x88 rings. 20.2k tris (two shells).
