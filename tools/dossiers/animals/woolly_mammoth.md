# Woolly mammoth (Mammuthus primigenius)

## 1. Identity
Proboscidean (Elephantidae), Ice Age mammoth-steppe grazer. Closest living look-alike: Asian elephant (Elephas maximus), its nearest living relative.

## 2. Age
Middle Pleistocene (~0.4-0.2 Ma) to Holocene; mainland extinction ~10 ka, Wrangel Island relict until ~4 ka. Game: Quaternary-Quaternary - matches.

## 3. Size
Bulls 2.7-3.4 m at the shoulder, up to ~6 t; cows 2.6-2.9 m, ~4 t (Wikipedia, Larramendi 2016). Head-body length roughly 4-5 m, more with tusks. sizeCm 550 kept (plausible length incl. trunk/tusk reach; not a clear error).

## 4. Sexes and life stages
Bull tusks long (to ~4 m), strongly spiralled, tips crossing; cow tusks shorter, thinner, less curved. Model = adult bull.

## 5. Body plan and proportions (mounts: Royal BC Museum, Prague National Museum; skeleton mounts)
- High, domed single-peaked skull; distinct neck dip; tall shoulder hump (fat store) is the highest point of the back; back slopes steeply to low hips.
- Hind legs shorter than front legs; hips noticeably narrower than the chest from above (barrel, widest over the ribs); hind legs placed under the body.
- Columnar, graviportal limbs; 5 toes, 4 visible nails front / 3 hind (as elephants), round padded feet.
- Small furred ears, short tail with a long hair tuft, anal flap.
- Tusks: out and down from the sockets, then forward, up and inward in a spiral; tips converge in front of the face.
- Model: height/length 0.745 incl. tusks; width/length 0.417 (tusk spread).

## 6. Surface
Double coat: underfur plus guard hairs up to ~90 cm, longest on flanks/belly (a skirt hanging to about knee level), shorter on face and trunk. Locks are geometry; fine strands are in the fur normal map.

## 7. Colour
Frozen carcasses' hair is reddish-orange (bleached); living colour inferred dark to light brown, variable (genetic MC1R evidence for some light morphs). Model: dark reddish brown with golden tips, grey bare trunk tip and soles. Inferred.

## 8. Posture and movement
Elephant walk (lateral sequence), slow; herds of cows and young, bulls solitary. mapStyle Ground, colonySize 1 - fine.

## 9. Physiology
Grazer on grasses and sedges; thick fat layer, small ears and short tail for cold.

## 10. References
- side: https://commons.wikimedia.org/wiki/File:Woolly_Mammoth-RBC.jpg (Royal BC Museum, side/three-quarter)
- three-quarter: https://commons.wikimedia.org/wiki/File:Woolly_mammoth_model_Royal_BC_Museum_in_Victoria.jpg
- front/head-on: https://commons.wikimedia.org/wiki/File:Mammoth_(3250238096).jpg ; https://commons.wikimedia.org/wiki/File:Mammoth_model_04.JPG
- three-quarter (2nd source): https://commons.wikimedia.org/wiki/File:20260307_Wollhaarmammut_(Mammuthus_primigenius)_2_Nationalmuseum_Prag_anagoria.jpg and _3_
- skeleton front: https://commons.wikimedia.org/wiki/File:Mammuthus_primigenius_fraasi.JPG
- skeleton side/three-quarter: https://commons.wikimedia.org/wiki/File:Reconstruction_of_The_Skeleton_of_a_Mammuthus_Primigenius_-_1.jpg , _-_2.jpg
- No top view found (searched Commons "dorsal"/"from above" and museum pages); width taper inferred from skeleton front/three-quarter mounts (pelvis narrower than ribcage) and Asian elephant aerial photos.

## 11. Data problems
None clear-cut. sizeCm 550 left as is.

## Model log
2026-12-13: rump/hips tapered (half-width at y0.45 0.30->0.25, y0.54 0.23->0.18), cross-sections made true ellipses (were superellipse ^0.92), skirt sections un-inverted at the rump, hind legs moved under the body (x 0.23->0.18); LOD0 23058 -> 20058 tris.

## Face (face rework, 2026-12-14)
Face photos: front and side of the Royal BC Museum restoration (Commons "Mammoth (3250238096)", "Woolly Mammoth-RBC"), the frozen calf Yuka (Commons "Мамонтёнок Юка", side: head, trunk, finger-and-mitten tip) and Yuka's skull, Asian elephant front face (Commons "Elephas maximus - Hamburg, Tierpark Hagenbeck - 3") as the closest living relative. Lyuba (Commons "Lyuba mummy 3", front) arrived late and agrees with the new head: a narrow, tall head with a trunk root nearly as wide as the face. No cave-art file came back from Commons.
Landmarks: a tall head rising to one high, rounded peak (the head's highest point, about level with the shoulder hump), a deep dip behind it to the neck; the forehead slopes straight down from the peak into a wide trunk root without a step (trunk ~half the head width where the tusks leave); small, deep-set eyes on the side of the head, about 45% down from crown to tusk sheath, just behind the face plane; small round furry ears (~0.25 of head height) right behind and a little above the eye; tusks leave fleshy sheaths beside the trunk root under the lip; short pointed lower lip; trunk tip with a long upper finger and a broad, flat lower mitten.
Old model: a plain trunk tube capped onto the face (a ledge under the eyes), a bead eye on the surface, ball tusk sheaths narrower than the tusks (ragged ivory edge poking out), a blob ear, and a narrow pointed dome from the front. New model (mammuthus_primigenius.py head/carve_face/eyes): cranium + crown + peak + sloping forehead flowing into a wide flat-fronted trunk root, tusk sheaths wrapping the tusks, carved eye sockets with hooded lids and dark skin around the eye, temporal hollows, a mouth line, short hair on the lips and sheaths, finger and mitten at the trunk tip; the face is spared from decimation. Overall height unchanged (1.748). Front and side face score 2.

## Round 2026-12-28 (batch re-audit)
Refs: Mauricio Antón paintings (Commons "Woolly mammoth (Mammuthus primigenius) - Mauricio Antón.jpg",
"Representación del hábitat del mammuthus primigenius"), "202003 Woolly mammoth.png" (3/4 restoration),
Siegsdorf and Pyskowice mounts, skull photos; Asian elephant iNaturalist obs 101782885 (front face).
- Front face: head was a narrow dome only ~1.4x the trunk-root width at eye level (elephant/restorations ~2x):
  cranium half-width 0.225 -> 0.255, forehead 0.185 -> 0.205, new temple/cheek bulges at eye level; ears moved
  out with it (x 0.228 -> 0.255, slightly larger).
- Trunk was a smooth tube: transverse ring folds (~3.5 cm apart) displaced into the trunk.
- Head coat shaggier (dome/topknot; head factor 0.35 -> 0.55 of body coat), refs show a hairy crown.
- Body proportions, tusks, hump and skirt checked against the restorations: unchanged. sizeCm 550 kept.
