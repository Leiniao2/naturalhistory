# Bradypus tridactylus (pale-throated three-toed sloth), models ThreeToedSloth (male) + ThreeToedSlothFemale

1. **Identity**: Bradypodidae; three-toed sloth of N Amazonia and the Guianas. Look-alike: brown-throated sloth B. variegatus (brown throat).
2. **Age**: Bradypus fossils are almost unknown (Pleistocene at most); living species. Game: Quaternary-present OK.
3. **Size**: head-body 45-60 cm, tail 3-9 cm, 3.5-6 kg (ADW, Wikipedia). sizeCm 55 OK.
4. **Sexes / stages**: males carry a dorsal speculum, an orange-yellow patch with a black central stripe between the shoulders, which females lack; same size. Main model = male, femaleModel = female. Young cling to the mother: no form.
5. **Body plan** (refs/01 front, refs/03 side climbing, refs/06 side-lying face, refs/07 skeleton side, refs2/03 hanging): small round head on a long neck (9 cervicals), flat round face, short blunt muzzle, small eyes, ears hidden in fur; arms ~1.5x leg length, three long hooked claws on all feet; stubby tail. Model shows the ground crawl (belly low, arms splayed), which is how sloths move on the ground.
6. **Surface**: long coarse shaggy hair (geometry tufts + normal map).
7. **Colour** (refs/01, 03, 04): greyish-brown shaggy coat with greenish algal tinge, golden-buff face framed by darker brown hair, a narrow dark stripe running back from each eye, pale yellowish throat, black nose. Known.
8. **Posture/movement**: crawls on the ground with arms dragging; arboreal. mapStyle Ground, mapHip 0.4 OK.
9. **Ecology**: folivore, very low metabolism.
10. **References** (Commons): refs/01 Bradypus (front, face); refs/03 REBIO do Uatuma (side, climbing); refs/02 Taruma (hanging, back); refs/06 Anavilhanas (side face, lying); refs/07 skull/skeleton plate; refs2/02 NYZS; refs2/03 DPLA hanging. No top view of a crawling animal; back seen in refs/02.
11. **Data**: added femaleModel.

Model review 2026-12-17 (w_vert2), 4 rounds: face was a featureless pale ball with a broad dark "sunglasses" band -> golden-buff face (linear 0.70/0.56/0.30) inside a dark brown hood, eye stripes narrowed to 0.55 width (new opt-in nh_tree_sloth fields mask_w, hood); coat darker grey-brown; male orange speculum with black stripe (new opt-in field speculum) and a female without it. 4892 tris each. Unverified in-game.

## 2026-12-28 re-audit (batch 23), 3 rounds
- New references: iNaturalist research-grade photos (all rights per observation; viewed only): obs376524008 (side, crossing a road,
  belly flat on the asphalt), obs65248439 (three-quarter from above, crawling on laterite - the best top/quarter view),
  obs180326536 (face close-up, 3/4: golden face, dark stripe back from each small eye, bulbous dark nose, pale throat, grey coat with
  whitish blotches), obs124342565 (front, sitting on red soil), obs20355372 (front, male speculum on a wall); Commons
  Bradypus_tridactylus_03_MWNH_832 (mount), Bradypus_tridactylus_skull.
- Old model (nh_tree_sloth, 4892 tris): faceted potato body, a ball head with bead eyes on stalks, broad dark "goggle" band; face 0.
- New: species-local fine builder (build_fine in bradypus_tridactylus.py, also used by choloepus_didactylus.py; nh_tree_sloth untouched):
  voxel 0.009 -> 0.0055, sculpted head (cranium + flat facial disc + cheeks + blunt muzzle + bare nose pad with nostrils + upturned
  mouth line), eyes set in dark sockets (eye r 0.115 head radii, 0.40 apart), eye stripe narrowed (mask_w 0.55 -> 0.38), face kept dense
  by a weighted decimation, coat locks streaked along the hair flow (down the flanks, along the limbs), slimmer tapering arms,
  greyer coat (0.36/0.33/0.28 -> 0.40/0.39/0.35) with pale mottling, algae tinge 0.55 -> 0.30. quality.json detail skin -> fur.
  LOD0 4892 -> 10722 tris (male and female). Proportions unchanged (length 1.17, longest side = body length; arms splayed 1.05).
