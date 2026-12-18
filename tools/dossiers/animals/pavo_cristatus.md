# Pavo cristatus — Indian peafowl

1. **Identity**: pheasant (Galliformes: Phasianidae), India and Sri Lanka.
2. **Age**: living; Pleistocene-Recent. Game firstAge Quaternary fits.
3. **Size**: male 100-115 cm without the train (train 1.3-1.6 m), 4-6 kg; female ~95 cm, 2.7-4 kg (Wikipedia "Indian peafowl"). sizeCm 110.
4. **Sexes**: strongly dimorphic: femaleModel PavoCristatusFemale exists and was checked here (rendered from build_hen directly). Chicks are buff-brown, hen-like: no separate model (not a very different form from the hen).
5. **Body plan** (refs_pavo_cristatus/01 head side, 03 head-neck three-quarter, 04/05 displaying front, 06; _common/03-05; refs_peahen/04 side, 05 hen with chicks from behind; refs_peahen/03 is a wrong image (a building)): slim small head on a long slim neck, slender pale bill; crest a narrow fan of bare shafts with flat tips (blue in the male, brown/green-tipped in the hen); male: train raised as a fan with eyes; hen: short brown tail.
6. **Surface**: feathers; train feathers as panels.
7. **Colour** (known): male: blue neck and breast, white face stripes above and below the eye, green scaly back, barred buff wings with chestnut primaries, green-bronze train with eye-spots. Hen: brown-grey with pale scallops, whitish face and throat, dark eye stripe, metallic green lower neck, whitish belly.
8. **Movement**: walker (Ground).
9. **Ecology**: omnivore.
10. **References**: w_birds2/refs_pavo_cristatus/01-06, refs_pavo_cristatus_common/01-05, refs_peahen/01-06 (hen: only 04 side and 05 rear are usable).
11. **Data problems**: none.

## Model rounds (2026-12-17, worker birds2)
- **r1**: both sexes on nh_pal_bird: ellipsoid ball head on a thick neck tube (neck_r 0.055 / 0.052), bead-and-ring goggle eyes, crest of 6 lollipops; male wings nearly invisible (two small tan blobs). Male 14.7k tris, hen 7.8k.
- **r2**: nh_pal_bird got an opt-in lofted head (head_stations, eyes snapped to the surface in a thin ring); slim neck (0.040 / 0.038); lofted bill via beak_fn; crest an 11-shaft fan with flat tips.
- **r3**: male folded wings painted along the flanks as barred buff coverts going chestnut behind. Male 15.1k tris, hen 8.2k. Unverified in-game.
