# Chrysolophus pictus — golden pheasant

1. **Identity**: *Chrysolophus pictus* (Linnaeus, 1758), golden pheasant; Phasianidae, game group Gamebird (exact). Montane forest pheasant of central China. Look-alike: Lady Amherst's pheasant (*C. amherstiae*).
2. **Age**: no fossil record of the genus in PBDB; game Quaternary OK.
3. **Size**: male 90-105 cm total, tail ~2/3 of it; female 60-80 cm, tail 31-37 cm; mass 500-700 g (Wikipedia). sizeCm 100 OK (male).
4. **Sexes**: strongly dimorphic. Male as described below; **hen** buff-brown, densely barred black, paler below, no crest or cape, tail about half the male's. Modelled as `GoldenPheasantFemale` (femaleModel). Juveniles hen-like (not modelled separately).
5. **Body plan**: compact body, small head, long legs (yellow), very long vaulted tail; crest of silky golden filaments lying back from the forehead over the crown and nape; cape (ruff) of orange feathers barred blue-black over the nape and sides of the neck, the fore-neck red between its edges.
6. **Surface**: feathers; silky crest and cape filaments; tail feathers broad, vaulted.
7. **Colour** (known): crest golden; face/throat rusty; eye pale yellow; cape golden-orange with black bars; mantle green; rump golden; tertials deep blue; flight feathers brown; underparts scarlet; tail cinnamon, densely mottled black, with scarlet-tipped side coverts; bill and legs yellow.
8. **Posture**: walks with horizontal body and tail held level or slightly raised; ground forager; flushes in short flights. Game Ground, mapLegs 1, colonySize 3 OK.
9. **Ecology**: omnivore (seeds, leaves, invertebrates). Game diet OK.
10. **References** (refs_cp, refs_cpf, Wikimedia Commons): 04 male side-ish walking (side); 06-08 male perched front; 01 male head 3/4; 03 male head/cape 3/4; 05 male from behind (dorsal: golden rump, blue tertials); refs_cpf 01 hen side (barred), 02 museum male side. No pure top view (inferred from 05).
11. **Data problems**: none.

## Model log
- r0: 11.7k tris. Crest a floating "beret" over the crown; cape a barred collar wrapping the throat too; blue tertial patch covering most of the folded wing; tail a few narrow strings; no hen.
- r1-r6: crest rebuilt as a long silky cap from forehead over the nape (plus filaments); cape bars finer and golden-orange, fore-neck rusty/scarlet; blue only on the top rear of the wing; tail 7 broader vaulted feathers (0.03→0.046 wide); eye smaller; new hen model (`--female`). 12.1k tris (male), 9.0k (hen).
