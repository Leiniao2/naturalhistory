# Barbourofelis fricki

## 1. Identity
- *Barbourofelis fricki* Schultz, Schultz & Martin 1970; Barbourofelidae (in game group "Nimravid"), "false sabre-tooth".
- Lion-sized, bear-like ambush predator with the most extreme sabre-tooth skull of any placental. Closest living look-alike: lion with a bear's limbs.

## 2. Age
- Late Miocene, ~9-7 Ma, North America (Wikipedia, Barbourofelis). Game: Neogene-Neogene: OK.

## 3. Size
- Shoulder height ~90 cm (Wikipedia). Mass 328 kg (2021 est.) / 256 kg (2024 est.); Uchytel chart 180-300 kg.
- Nose-rump ~185-190 cm on Uchytel's scaled size chart (shoulder ~92 cm there). sizeCm 190: OK.

## 4. Sexes and life stages
- Dimorphism unknown; upper canines erupt late (FLMNH, B. loveorum). Modelled: adult.

## 5. Body plan and proportions (Anton 2015 side restoration; Uchytel size chart)
- nose-rump : shoulder height ~2.0 (both sources).
- belly clearance / shoulder height ~0.42 (Anton) - 0.44 (Uchytel). Lion ~0.5: legs short but not stumpy.
- head length / nose-rump ~0.22 (Uchytel) - 0.26 (Anton, mouth open).
- back nearly level, croup slightly below withers (~0.86-0.9 of withers height).
- neck long and very thick, head carried about withers level.
- tail "diminutive" (FLMNH); ~0.15-0.25 of nose-rump in restorations, hanging or curled.
- limbs: very robust humerus, brachial index 0.69-0.72, crural 0.65-0.74; subdigitigrade / semi-plantigrade (FLMNH; literature cited on carnivora.net). Forelimbs massively muscled.
- skull: short, deep, broad muzzle; postorbital bar; eyes small and laterally oriented; ears low and lateral (Naples & Martin 2000 clay restoration, front + lateral views).
- upper canines: laterally flattened broad blades, exposed length ~skull height (UF24447 photo); sheathed by a very deep mandibular flange reaching ~2/3 down the blade.

## 6. Surface
- Short fur (inferred, all restorations). Geometry: muscle masses, flange; fine detail in normal map ("skin" detail, like the other sabretooths in quality.json).

## 7. Colour
- Unknown (inferred): plain tawny-brown, darker back line, paler belly; Anton uses greyer underparts and legs.

## 8. Posture and movement
- Ambush walker, not a runner; walking stride. mapStyle Ground, mapLegs 2 (game quadruped convention); mapHip updated to the rebuilt model's belly fraction 0.41.

## 9. Physiology and ecology
- Hypercarnivore, wooded savanna; large prey (rhinos, camels, horses).

## 10. References
- Side (best): Mauricio Anton, B. fricki full body 2015, https://chasingsabretooths.wordpress.com/wp-content/uploads/2015/02/barbourofelis-fricki-full-body-2015.jpg
- Head sketches 3/4 + side (Anton): https://chasingsabretooths.wordpress.com/wp-content/uploads/2015/02/barbourofelis-head-collage-baja-b.jpg
- Side, scaled (Roman Uchytel size comparison): https://uchytel.com/Barbourofelis-fricki-Smilodon-populator
- Front + lateral head (Naples & Martin 2000 clay restoration): https://nimravid.wordpress.com/2008/03/01/barbourofelid-reconstruction/
- Skeleton, front three-quarter (B. loveorum mount, FLMNH): Wikimedia Commons File:Barbourofelis_loveorum.jpg
- Skull lateral UF24447: https://www.floridamuseum.ufl.edu/florida-vertebrate-fossils/species/barbourofelis-loveorum/
- Text: https://en.wikipedia.org/wiki/Barbourofelis ; https://carnivora.net/barbourofelis-fricki-t358.html
- No top view found (searched Wikimedia Commons (rate-limited), museum pages, blogs/forums); inferred from the lion plan and the broad-chested robust skeleton.

## 11. Data problems
- mapHip 0.29 -> 0.41 (rebuilt model's belly fraction). Others OK.

## Face
- References: front = Naples & Martin 2000 clay head (anterior view) + lioness head-on (Wikimedia, Kruger); side = Anton 2015 head painting and sketches + the same clay head (lateral view); skull UF24447 (FLMNH).
- Old head (face score 1/0): two puffy lip balls (walrus look), tiny bean nose, short stubby muzzle that was no longer than eye-to-ear, knob ears 0.04 high on the skull top, a separate chin ball between the sabres.
- Rework (face 2 front and side): long straight nasal bridge ending in a big rhinarium (0.046 x 0.03 head units) that is the most anterior point, with the upper lips hanging below and behind it (muzzle +0.055 head units, eye-to-nose ~1.6x eye-to-ear as in Anton); one broad muzzle block (half-width 0.118); zygomatic cheeks lower and further back; low brow; big rounded ears (0.06 x 0.066) set low on the sides and turned 40 deg out and tilted 55 deg sideways (clay head: "ears lower and more lateral"); eyes aimed more to the side (clay head: "more laterally oriented"); jowls over the jaw and flat, front-to-back chin flange plates the width of the muzzle, with the blades lying against them. Body, size and proportions unchanged; LOD0 19988 tris (max_tris 18300).

## Re-audit (2026-12-28, batch 19)
- New refs (Wikipedia media lists, scratch b19/refs/wp_barb): Barbourofelis_fricki.JPG (skull + flange, lateral-oblique), Barbourofelis_loveorum.jpg (mount, three-quarter front), Barbourofelis_reconstructed.jpg (Anton: skull, jaw muscles, head restoration side), Teloceras_and_Barbourofelis.jpg (mount, second angle). Plus the dossier's Anton 2015 side and Naples & Martin clay head.
- r0 scores: proportions 2, silhouette 2, anatomy 2, face 1 (nasal bridge a flat-topped box: tube scaled 1.45 x 0.8; upper lips two round balls hanging under the muzzle; flange lobes round bags), posture 2, colour 2.
- Fixes (species script only): bridge tube 14 -> 20 sides, scale 1.45x0.8 -> 1.25x0.95 (rounded); muzzle block rounder and longer (0.118x0.10x0.075 -> 0.108x0.115x0.078); lip balls replaced by one long upper-lip flap per side (0.046x0.115x0.056, nose to mouth corner) plus whisker pads; flange lobes thinner, deeper plates (0.04x0.07x0.08 -> 0.026x0.078x0.085), chin flange smaller.
- r2: face 2 (front and side, against Anton's head and the lioness), the rest unchanged at 2. LOD0 19988 tris (unchanged). Unverified in-game. Left: the flange still reads a little rounded from the side (skin-covered plate).
