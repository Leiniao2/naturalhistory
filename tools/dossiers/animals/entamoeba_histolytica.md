# Entamoeba histolytica - dossier

1. **Identity**: *Entamoeba histolytica* Schaudinn 1903, Amoebozoa, Archamoebae, Entamoebidae.
2. **Age**: living. Game Quaternary - fine.
3. **Size**: trophozoite 10-60 um (invasive, erythrophagocytic forms commonly 20-40 um); mature cyst 10-15 um, round, 4 nuclei, chromatoid bodies with blunt ends (Wikipedia "Entamoeba histolytica"; CDC DPDx Amebiasis). Game sizeCm 0.003 (30 um) - fine; **sizeRange was [0.0015, 0.002] (15-20 um), not even containing sizeCm - fixed to [0.001, 0.006]** (10-60 um).
4. **Forms**: trophozoite (main) and the infective cyst (named in the description). **Cyst added** as form `EntamoebaCyst` (share 0.3), sized ~0.4 of the 30 um trophozoite.
5. **Body plan**: trophozoite: flat irregular amoeba with a broad hyaline lobopodium, granular endoplasm, one nucleus with central karyosome, ingested red blood cells. Cyst: refractile sphere, 4 nuclei with karyosomes, rod-shaped chromatoid bodies.
6-7. **Surface/colour**: colourless; stylised lilac/grey; RBCs red.
8. **Movement**: Drift (amoeboid).
9. **Ecology**: human colon; amoebic dysentery, liver abscess.
10. **References**: Wikipedia "Entamoeba histolytica" (trophozoite with ingested RBCs; cyst micrographs); CDC DPDx (drawings of trophozoite and cyst, sizes). Commons fetch timed out - no photo downloaded.
11. **Data problems**: sizeRange fixed (above). Unverified in-game.

## Rounds
- r0 (2996 tris): trophozoite with pseudopod, nucleus, RBCs - matches the descriptions (RBCs shown as discs at the surface - stylised); unchanged.
- r1: new cyst form EntamoebaCyst (1280 tris, --cyst) + species.json `forms`; sizeRange fixed. Recorded improved (no reference photo).
