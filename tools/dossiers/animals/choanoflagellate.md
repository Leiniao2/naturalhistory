# Choanoflagellate (Salpingoeca rosetta, rosette colony) - dossier

1. **Identity**: *Salpingoeca rosetta* Dayel et al. 2011 (Choanoflagellata, Craspedida); model = a rosette colony. Closest living relatives of animals. Living representative kept in the Ediacaran by user decision.
2. **Age**: living; game ages unchanged (user decision).
3. **Size**: cell body ovoid ~3-10 um (literature summaries; Dayel et al. 2011 Dev Biol 357:73), flagellum ~2x cell length; rosettes of 4 to ~50 cells, roughly 10-30 um across (search summary of Larson et al. 2020 PNAS 117:1303 - not confirmed verbatim). Game sizeCm 0.002 (20 um = a rosette) but sizeRange [0.0002,0.00045] (2-4.5 um, a single cell) - see 11.
4. **Stages**: thecate (attached) cells, slow and fast swimmers, chain and rosette colonies; rosettes modelled.
5. **Body plan**: cells teardrop/ovoid, basal ends joined in a central ECM core, apical collar of ~30-40 microvilli forming a funnel about as long as half the cell, flared outward; a single long apical flagellum inside the collar, ~2x cell length.
6. **Surface**: smooth cells; collar microvilli individually too fine at map size - drawn as a thin-walled funnel (as in classic textbook drawings, e.g. Mechnikov).
7. **Colour**: colourless/grey translucent (known); model pale cream cells, pale collars.
8. **Movement**: rosettes swim, flagella beat behind (pushed; mapPushed true), slow rotation. Game: Flagellate microbe via FlagellaMeshes.
9. **Ecology**: marine; bacterivorous filter feeder; rosette development induced by bacteria (Algoriphagus).
10. **References**: Commons "Dayel Protero Colonies inset.jpg" (S. rosetta rosettes, DIC, top/side), "Sphaeroeca-colony.jpg" (spherical colony, scale bar), "Monosiga Brevicollis Phase.jpg" (single cell, flagellum length), "Choanoflagellates (Mechnikov).png" (drawing, collars as funnels). Colony is roughly spherical - all views similar.
11. **Data problems**: sizeCm 0.002 lies outside sizeRange [0.0002,0.00045]: the range describes one cell, sizeCm/model/description the rosette. Not changed (no verbatim rosette-diameter source obtained; both below the 0.1 cm map floor so map size unaffected) - open question for the user: set sizeRange to the rosette (~[0.001,0.003]) or sizeCm to a single cell.

## Data fix (2026-12-13, coordinator)
Unified on the rosette colony, which the model and sizeCm (0.002 cm = 20 um) show. sizeRange [0.0002, 0.00045] cm (a single cell, 2-4.5 um) -> [0.001, 0.003] cm: S. rosetta rosettes are 10-30 um across (PMC6983409 and related rosette-size papers). The description gives no size, so no text change.
