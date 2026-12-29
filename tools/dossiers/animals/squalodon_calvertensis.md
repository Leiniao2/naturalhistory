# Squalodon calvertensis - dossier

## 1. Identity
- *Squalodon calvertensis* Kellogg, 1923; "shark-toothed dolphin". Odontoceti, Squalodontidae (Platanistoidea s.l.).
- An early toothed whale shaped like a long-beaked dolphin, with heterodont teeth (conical front teeth, triangular serrated cheek teeth).
- Closest living look-alikes: long-beaked river dolphins (*Platanista*, *Inia*) for the head; *Delphinus*/*Tursiops* for the body.

## 2. Age
- Genus: Chattian to (?)Zanclean in PBDB (taxa/single.json?name=Squalodon: tei Chattian, tli Zanclean); Wikipedia: late Oligocene to middle Miocene, ~28-15 Ma.
- S. calvertensis: Calvert Formation, Maryland/Virginia, Early-Middle Miocene (~18-14 Ma). Game: Neogene-Neogene. OK.

## 3. Size
- Squalodon generally ~3 m; largest species S. whitmorei up to 5.5 m (Wikipedia). S. calvertensis is described as smaller than S. whitmorei
  (Dooley 2005, J. Paleontology abstract). No published body-length estimate for S. calvertensis found; skull fragments in the
  Calvert Marine Museum excavation: snout section 20+ in, lower jaw section 14+ in, teeth up to 80 mm long incl. root (fossilguy.com).
- Game sizeCm 300: consistent, unchanged.

## 4. Sexes and life stages
- Unknown; model the adult.

## 5. Body plan and proportions (measured)
- Restoration A (SqualodonJF.png, Wikipedia's S. calvertensis restoration, side/three-quarter): beak (tip to forehead) ~17 % of length;
  eye at ~24 %; max depth ~18 %; dorsal fin centre ~60 %; flipper root ~34 %, flipper length ~15 %; fluke span ~25 %.
- Restoration B (Squalodon_BW.jpg, N. Tamura, slight dorsal three-quarter): beak ~15.5 %; depth ~19 %; dorsal fin ~41 %; flipper ~33 %.
  Dorsal fin position disagrees (41 vs 60 %): model uses ~52 % (fin base y -0.04..0.22 of a -1..1 body).
- Skull: rostrum ~60-65 % of skull length (S. calvertensis skull USNM, Squalodon_calvertensis_skull.jpg; Wikipedia for S. grateloupii);
  skull ~28 % of body. Rostrum slender, nearly parallel-sided, slightly broadened at the tip where the procumbent incisors sit
  (fossilguy.com); cranium broad behind (dorsal view: Huaridelphis raimondii skull, a squalodelphinid relative, Bianucci/EurekAlert).
- Teeth: dental formula about 3.1.4.7 upper; front teeth conical and procumbent, cheek teeth triangular, laterally compressed,
  serrated, widely spaced (Stromer 1910 plate; Squalodon_bariensis_skull.jpg). Restoration A shows them exposed outside the lips.
- Forehead: low sloping melon (premaxillary fossae indicate a melon - Otago squalodontid page), not a bulbous dolphin melon.
- Model (final): length 2.01, beak 17 %, eye 23-24 %, max trunk depth ~17.7 %, dorsal fin ~52 %, flipper ~14 % (rounded tip),
  fluke span ~25 % crescent with notch; front: elliptical trunk, width/depth ~0.84.

## 6. Surface
- Smooth cetacean skin; faint ripple + baked "skin" normal map. Teeth and gape are geometry.

## 7. Colour (inferred)
- Not known. Restorations: A dark back, grey flanks, pale buff stripe; B mid grey with faint bands.
  Model: countershaded dark slate back, grey flanks, pale belly, dark fins.

## 8. Posture and movement
- Swims like a dolphin (fluke-driven). mapStyle Swim, colonySize 2 - fine.

## 9. Physiology and ecology
- Fish and cephalopods (game prey list); likely echolocation (skull evidence). Marine, Atlantic coastal plain.

## 10. References
- SIDE: SqualodonJF.png (Wikimedia Commons, S. calvertensis restoration) - best side profile.
- THREE-QUARTER (slightly from above): Squalodon_BW.jpg (N. Tamura, Commons).
- SKULL lateral: Squalodon_calvertensis_skull.jpg (Commons); Stromer 1910 annotated skull (Commons); Squalodon_bariensis_skull.jpg (oblique dorsal).
- TOP: no top-view body image found (searched Commons category Squalodon/Squalodon fossils and web); dorsal skull from Huaridelphis raimondii
  (https://www.eurekalert.org/multimedia/542767); body outline from above inferred from delphinids.
- FRONT: no front view found (same searches); inferred elliptical trunk from living dolphins.
- https://en.wikipedia.org/wiki/Squalodon ; https://fossilguy.com/articles/calv_squal/index.htm ;
  https://www.si.edu/object/squalodon-calvertensis-kellogg:nmnhpaleobiology_3431443 ; Dooley 2005 (J. Paleontology, new Squalodon species, abstract).

## 11. Data problems
- None found. sizeCm 300, Neogene, description text all consistent.

## Face (2026-12-14 face rework)
- References: SIDE - Wikipedia S. calvertensis restoration (SqualodonJF.png, head crop) and a living Inia geoffrensis side
  face (Commons, Inia_geoffrensis_geoffrensis_62673186.jpg); FRONT - no head-on Squalodon image exists, so the
  closest living proxy, Commons "Common bottlenose dolphin face.jpg" (front three-quarter), plus Sousa chinensis head.
- Landmarks: a rounded, convex melon rising steeply from a clear crease at the beak base (~17 % of length), then
  flattening toward the blowhole; slender parallel-sided beak; small eye set into the head just above and slightly behind
  the gape corner; pale chin/throat; procumbent front teeth pointing forward-down (not splayed), cheek teeth widely spaced.
- Old model: forehead was a straight ramp from beak to body (no melon dome or crease), eye a protruding bead, front
  incisors splayed sideways like tusks, cheek teeth a little oversized, lumpy ripple on the head. Face score 1.
- Fix (head only, body unchanged): melon top half-height at y -0.665/-0.635/-0.60/-0.56 raised 0.036->0.047, ~0.05->0.070,
  0.062->0.089, ~0.08->0.103 (convex dome with a crease), melon half-width at -0.665..-0.59 widened ~10-15 %;
  eye radius 0.0085->0.0075, sunk 0.0035 into the skin, raised 0.005; front-teeth lateral splay 0.25->0.12; cheek teeth
  ~15 % shorter; no skin ripple on the head (y < -0.45). Face now 2 from side and front. LOD0 15528 tris (unchanged).
- Note: the Blender preview of the baked "skin" normal map looks bumpy on the head; the geometry itself is smooth.

## 2026-12-28 re-audit (batch 23)
- References re-fetched via en/de/fr Wikipedia media lists: SqualodonJF.png (side), Squalodon_BW.jpg (3/4), S. bariensis skulls
  (Commons, lateral), Inia geoffrensis head-on (Amazonas_Flussdelfin_Apure_Duisburg_02.jpg) and side face
  (Inia_geoffrensis_179341177.jpg) as living face proxies, Inia skull (MUSE), Platanista photos.
- Biggest gap: the baked "skin" normal map (soft folds) made the whole body look hammered/lumpy; living odontocete skin is
  taut and smooth (as the Orca and humpback models already use). quality.json detail skin -> none.
- Face: eye radius 0.0075 -> 0.0095 (dolphin eye ~2.5 cm on 2.5-3 m, ~0.5 % of length) with a darker socket, so it reads
  as in the Inia side face; rest gape 4 -> 2 deg (teeth interlock, as in the restoration); no pink on the forward-facing jaw tips;
  colour speckle halved. Body proportions unchanged (still match section 5). LOD0 15528 tris.
