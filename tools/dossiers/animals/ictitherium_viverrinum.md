# Ictitherium viverrinum, model IctitheriumViverrinum

1. **Identity**: Hyaenidae, Ictitheriinae; Ictitherium viverrinum Roth & Wagner 1854 (Pikermi). An early, civet/jackal-like hyaenid, not yet bone-cracking. Closest living look-alikes: African civet / golden jackal in build; aardwolf/striped hyena only distantly.
2. **Age**: Late Miocene, ~13-7 Ma (Vallesian-Turolian; PBDB Ictitherium 13.8-5.3 Ma range). Game Neogene-Neogene OK.
3. **Size**: total length ~1.1-1.2 m incl. tail, shoulder ~0.40-0.45 m, ~15-25 kg (Werdelin & Solounias 1991; Wikipedia "Ictitherium"). sizeCm 120 OK as total length.
4. **Sexes / stages**: no known dimorphism worth a form; single model.
5. **Body plan** (Wikipedia "Ictitherium"; Werdelin & Solounias 1991 skull/skeleton descriptions; Ictitherium restorations, from memory - no photo downloaded): long trunk, moderately long legs (shoulder height ~0.5 of head-body length), digitigrade, 4 toes (a vestigial 5th fore); skull long with a long but deep muzzle, zygomatic breadth ~0.55 of skull length, shearing carnassials, small sagittal crest; ears inferred medium, upright; tail ~1/3 of total length, bushy (inferred).
6/7. **Surface / Colour**: fur; coat entirely inferred: tawny, faint dark back stripes, pale cheeks/throat, darker muzzle top.
8. **Posture/movement**: trotting/running generalist. mapGait Run OK; mapHip 0.52 -> 0.40 (model hip fraction).
9. **Ecology**: omnivore/small-prey hunter, insects; fits game diet.
10. **References** (Commons, refs_ic, late download): 02 "Ictitherium DB24" (Bogdanov life restoration, side, best: civet build, small rounded ears, long bushy banded tail held straight back, tawny-yellow with rows of dark blotches and neck/shoulder bars, dark legs), 01 skull (side: long deep muzzle, broad zygomatic arch), 03 Tianjin NHM mount (three-quarter skeleton). Missing: front and top views (inferred).
11. **Data**: mapHip 0.52 -> 0.40 (fixed); prey "Small animals" (not a species, group or tag - validate.py error) -> "Insect".

## Model review 2026-12-28 (b06), 8 rounds
- r0: nh_neo_quad: horse-like long legs on a thin trunk (height/length 0.56 incl tail), an anteater tube snout on a tiny head, spike ears; 15618 tris. Proportions 0, face 0.
- Changes: legs 0.40/0.38 -> 0.27/0.26, girth (0.11,0.15) -> (0.12,0.15), deeper chest, neck slimmer; own lofted head in the species script (jackal/civet profile, brow, zygomatic cheeks, masseters, lips, eye sockets), almond eyes facing forward-out, upright rounded-point ears with pale insides, black rhinarium with nostrils, dark lip line, pale cheeks/throat, darker muzzle; tail bushier; max_tris 7000 -> 3600.
- r6-r8 (after the Bogdanov restoration): tail 0.40 -> 0.60 and held straight back (droop 0.12), thicker, dark rings; smaller ears; tawny-yellow coat, flank blotches and neck bars, dark lower legs.
- r8: 11608 tris (15618 before). height/length 0.49 incl tail, belly clearance 0.21. Scores: proportions 2, silhouette 2, anatomy 2, face 2 (jackal-like, inferred), posture 2, surface 1 (builder muscle lumps on the hindquarters), colour 1 (pattern fainter than the restoration's). Unverified in-game.
