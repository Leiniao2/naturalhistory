# Thoatherium minusculum

## 1. Identity
- *Thoatherium minusculum* Ameghino; Litopterna, Proterotheriidae. A tiny, gazelle-like, single-hoofed South American native ungulate.
- Closest living look-alike: a small hornless gazelle / duiker (body), with a horse-like single hoof (convergent).

## 2. Age
- PBDB (genus): Burdigalian 20.45 Ma - Langhian 16.3 Ma; Wikipedia: Santacrucian, ~17.5-16.3 Ma (Santa Cruz Fm., Ituzaingo Fm.).
- Game: Neogene-Neogene. Matches.

## 3. Size
- Length ~70 cm, mass ~20 kg (Wikipedia, Thoatherium). Scale chart (Commons "Barinasuchus scale with southamerican mammals", T. crepidatum): ~0.7 m long, ~0.5 m to the head top, ~0.35-0.4 m at the withers.
- sizeCm 70: correct.

## 4. Sexes and life stages
- No known dimorphism (no horns or tusks). Adult modelled.

## 5. Body plan and proportions (Scott 1910 skeleton plate, Princeton Patagonia reports; checked against the scale-chart silhouette and Knight 1905)
- Height (head top) : length (snout-rump) ~0.68 (skeleton 830/1220 px; silhouette ~0.7).
- Chest depth : withers height ~0.41 (skeleton 290/715 px); elbow clearance ~0.59 of withers height.
- Croup ~6% higher than withers (sacrum above thoracic spines); back slightly arched; belly line rising from a deep chest to a tucked flank.
- Skull ~0.30-0.33 of withers height, short pointed skull with shortened nasals, deep mandible, big orbit high and far back.
- Neck short, carried low-moderate (skeleton ~20-30 deg; Knight and silhouette raise it more ~40 deg). Model follows a 40 deg compromise.
- Tail moderately short, carried slightly raised (Knight), drooping in the skeleton.
- Limbs long and slender, digitigrade-unguligrade, monodactyl: only digit III with a small horse-like hoof; lateral digits reduced to tiny nodules, NO splint bones (more reduced than a horse).
- Ears: not preserved; inferred pointed, mid-sized (Knight).

## 6. Surface
- Short sleek hair (inferred). Normal map "skin" (sleek); fur bake tested and rejected (too shaggy for a small runner).

## 7. Colour (inferred)
- Warm fawn-brown, darker saddle, pale belly/throat/inner legs, darker lower legs and muzzle (by analogy to small antelopes). Knight shows a uniform dark coat (black-and-white plate).

## 8. Posture and movement
- Fast cursorial runner, small groups; mapGait Run, mapStyle Ground, mapLegs 2 fine. mapHip 0.51 -> 0.56 (builder belly/height of the rebuilt mesh).

## 9. Physiology and ecology
- Brachydont browser of soft leaves (Wikipedia); open woodland/plains of Patagonia.

## 10. References
- Side skeleton: Scott 1910 plate, Commons "Reports of the Princeton University Expeditions to Patagonia ... (14749873255).jpg" (lateral, full skeleton).
- Side restoration: Charles R. Knight 1905, Commons "Thoatheriumknight.jpg" (two animals, side and three-quarter-front).
- Side silhouette/scale: Commons "Barinasuchus scale with southamerican mammals.png" (T. crepidatum, independent modern artist).
- Skull: Commons "Thoatherium crepidatum.JPG" (lateral skull cast, AMNH).
- Front and three-quarter: living analog Thomson's gazelle, iNaturalist research-grade photos (Eudorcas thomsonii; front-facing standing, three-quarter-front).
- Top view: no top view found (Commons category Thoatherium has 8 files, none dorsal; gazelle iNat set had none from above). Width inferred from gazelle front photos and the narrow ribcage of the skeleton: body width ~0.2 of length.
- https://en.wikipedia.org/wiki/Thoatherium ; https://paleobiodb.org/data1.2/taxa/single.json?name=Thoatherium&show=app

## 11. Data problems
- Description said side toes "shrunk to tiny splints"; Thoatherium lacked splint bones (Wikipedia: "Thoatherium even lacked splint bones"). Fixed to "tiny nubs, without even the splint bones a horse keeps" + 9 translations.
- mapHip 0.51 -> 0.56 to match the rebuilt mesh.

## Face (face rework 2026-12-14)
- References: side = Knight 1905 heads (both animals) + AMNH T. crepidatum skull cast (lateral); front = common duiker (Sylvicapra grimmia) head-on and three-quarter faces, iNaturalist research-grade photos (living hornless-face look-alike; no head-on Thoatherium restoration found).
- Measured on the skull/Knight: head length ~0.32 of withers height; short snout, orbit high and ~0.36-0.40 L from the poll; mandible very deep below the orbit (~0.5 L), a clear throat notch behind the jaw; nearly straight top line; blunt, slightly deep muzzle with soft lips. Knight's ears: medium, pointed, upright on the poll. Duiker front: face widest across the eyes, tapering to a small dark nose pad.
- Model: head lofted from 9 measured cross-sections (HEAD_PROFILE in the species script, after hipparion_mediterraneum.py), widest at eye level (0.225 L half-width) and deepest at the jaw (0.32 L half-depth + jaw-angle and masseter lobes); eye at t 0.36 just under the top line; small nostril wings and comma nostrils; chin and upper lip; dark nose pad, pale chin/lips, mouth line, pale eye ring, darker brow/nasal bridge (colours inferred); cupped pointed ears 0.072 tall (replacing stick ears). Head pitch 48 deg kept; neck tip radius 0.062 -> 0.038 and the neck-base wedge shortened so the throat narrows under the jaw.

## Re-audit 2026-12-28 (batch 18)
- Refs (Wikipedia media lists): Thoatheriumknight.jpg (Knight 1905, SIDE/running), Princeton Patagonia reports plate
  (skeleton SIDE), Thoatherium_crepidatum_skull_cast (skull SIDE), Barinasuchus size chart (silhouette); no top view.
- Found: lower legs pin-thin (cannon radius ~0.45 of upper; skeleton metapodials ~0.55-0.6 of the radius/tibia width
  incl. soft tissue); ears tall (0.072 m on a 0.5 m-high animal vs medium ears in Knight); eyes oversized beads.
- Changes: leg_r (0.031, 0.031) -> (0.033, 0.034), leg_taper 0.45 -> 0.56; ears 0.072 x 0.021 -> 0.06 x 0.02; eye_r 0.017 ->
  0.0145. Detail kept "skin" (fur bake too shaggy for a sleek small runner). Tris 11.8k (same).
- Left: the builder's hind leg has no visible hock angle and its eye carries a thick lid cap (nh_neo_quad, shared).
