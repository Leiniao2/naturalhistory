# Enhydra lutris (sea otter), model EnhydraLutris

1. **Identity**: Mustelidae, Lutrinae; the heaviest mustelid, marine, North Pacific. Look-alike: other otters (Lontra) but with a much broader, blunter head.
2. **Age**: Enhydra from the Early Pleistocene (~1.6 Ma, E. macrodonta / E. reevei; PBDB); Quaternary. Game Quaternary-present OK.
3. **Size**: 1.0-1.5 m total length including a 25-37 cm tail; males 22-45 kg, females 14-33 kg (ADW, Wikipedia). sizeCm 130 OK.
4. **Sexes / stages**: males ~1/3 heavier, otherwise alike; pups woolly, pale buff and float on the mother's chest. Pup not modelled as a form (it is carried on the mother, not a separate swimmer); say so.
5. **Body plan** (refs/01 three-quarter front, refs_face/01 face front, refs2/03 head-on in water, refs2/04 head and chest side-quarter): stocky, loose-skinned; head broad, round and flat-topped, wider than deep; muzzle very short and broad, two big puffy whisker pads with long pale whiskers, a large dark rounded-triangular nose; small dark round eyes on the front of the face; tiny ears; short forelimbs with mitten paws; huge flat webbed hind flippers; flat thick tail ~1/4 of length.
6. **Surface**: densest fur of any animal: smooth, fine noise only.
7. **Colour**: very dark brown body; head, throat and chest grizzled grey to cream (paler with age); nose and paws black. Known.
8. **Posture/movement**: rests and eats floating on its back; swims prone with the hind flippers or on its back. Map shows prone swimming, mapStyle Swim OK.
9. **Ecology**: urchins, molluscs, crabs; kelp forests; uses stones as tools.
10. **References** (Commons via w_vert2): refs_face/01 "sea otter face photo" (head-on), refs2/03 Little Tutka Bay (head-on in water), refs/01 Morro Bay (three-quarter, floating on back), refs2/04 (side-quarter head), refs/03 and refs/05 Tofino groups (several angles), refs2/06 (group). No top view of a prone swimmer; inferred from the floating photos.
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert3), 2 rounds (species script only), face check: head broader and flatter (0.095 x 0.083 -> 0.108 x 0.076 half-width x half-height), muzzle broadened (0.048 -> 0.062) with bigger whisker pads (0.032 -> 0.040), nose pad bigger and rounded-triangular (0.022 -> 0.030 half-width), eyes moved from the head top-sides onto the front of the face, larger (0.0125 -> 0.014), dark, no grey lid. Front face now matches the photos at a glance; side profile flat-faced. Tris 10620. Left: forepaws hang down like legs (real ones tucked), head colour cleaner/whiter than the grizzled photos. Unverified in-game.

## Re-audit (2026-12-28, batch 19)
- New refs (scratch b19/refs): iNaturalist research grade inat_otter/ (inat_2293215 head side-quarter close-ups, inat_37218356 floating with pup, inat_308999730 on rocks side, inat_127403691 face), Commons via Wikipedia media list: Sea_Otter_Enhydra_lutris_25169790524_crop (head-on face), Seaotterrocks (side on rocks), Northern_sea_otters_Tofino_2 (group), Enhydra_lutris_skull_MUSE.
- r0 scores: proportions 1 (trunk a slim tube: on the rocks photo the trunk is ~3.5 x its depth, model ~5x), silhouette 1, anatomy 1 (forepaws dangling like legs), face 1 (eyes ringed by a pale socket -> cartoon goggles; 7 long cat-like whiskers; nose a big black blob 0.37 of face width vs ~0.26 in the face photo; eyes too close: spacing 0.5 vs 0.6 of head width), colour 1 (head too clean grey-white, body not dark enough).
- Fixes: trunk radii +12% (0.152 -> 0.170 max) and depth scale 0.86 -> 0.94 (h/L 0.243 -> 0.264); forepaws folded up against the chest; eyes r 0.014 -> 0.0125 with a head-toned socket, moved out (x 0.050 -> 0.063); nose pad 0.030 x 0.021 -> 0.029 x 0.019 and flatter, sunk; 16 bunched shorter whiskers per side swept back-down; body fur darker (0.24,0.155,0.09 -> 0.17,0.11,0.07), head grizzled buff (0.70,0.60,0.43), muzzle (0.76,0.68,0.52).
- r3: proportions 2, silhouette 2, anatomy 2, face 2, colour 2. 10620 -> 10800 tris. Unverified in-game.
- Still missing: the pup form (woolly pale-brown pup normally carried on the mother's chest; the prone-swimming adult model cannot carry it), so verdict stays improved.
