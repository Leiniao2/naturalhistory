# Ophiophagus hannah - King cobra

## 1. Identity
- *Ophiophagus hannah* (Cantor, 1836), king cobra; Elapidae ("Elapid snake" in game). Not a true cobra (*Naja*).
- The longest venomous snake; snake-eater. Closest look-alikes: *Naja* cobras (wider, rounder hood), rat snakes *Ptyas*.
- 2024 revision (Das et al.) split the complex: *O. hannah* s.s. (N/E India, Himalayan foothills, Indochina, S China),
  *O. kaalinga* (Western Ghats), *O. bungarus* (Sunda), *O. salvatana* (Luzon). The game entry covers the whole complex.

## 2. Age
- Pleistocene to today; game firstAge Quaternary, lastAge "" (extant). Matches; not changed (rule: living-species ages).

## 3. Size
- Typical adult 3.18-4 m, max 5.85 m (Wikipedia). Body width 8-14 cm (dimensions.com) -> diameter/length ~0.025.
- Mass: males up to ~10 kg, females ~5 kg (Kerala data, Wikipedia).
- game sizeCm 400 = typical upper adult length. OK.

## 4. Sexes and life stages
- Males larger and paler (esp. in breeding season); females to ~2.75 m. Modelled: adult (sex-neutral).
- Hatchlings 37-58 cm, black with bold white/yellow forward-pointing chevrons that fade with age.

## 5. Body plan and proportions (field photos, iNat 359903729, 3599519, 36522472, 87244055)
- Long, slender, cylindrical; cross-section egg-shaped, slightly flat belly. Diameter/length ~0.022-0.028.
- Tail ~1/5 of total length, tapering to a fine point.
- Head small and rounded, only ~1.2-1.3x the neck width, length ~3% of total; big head shields incl. a pair of large
  occipitals; rounded muzzle.
- Eyes moderately large, golden iris, round pupil, set laterally, flush with the head (no bulge).
- Hood: long and narrow, spread to about 2x head width (vs 3-4x in *Naja*), near-parallel sides, ~4 head lengths long.
- Rears up to a third of its body when threatened; hood flattened dorsoventrally when spread.

## 6. Surface
- Smooth, glossy oblique scales: 17-19 rows on neck, 15 at midbody; broad ventrals. Normal-map detail only (scales).

## 7. Colour (known; varies by region)
- Adults olive / olive-brown / grey-brown, darker to blackish toward the tail; narrow pale yellowish cross-bands forming
  forward-pointing chevrons, faint on the forebody, bolder on the hind body and tail (Indian/Chinese adults; Sunda ones
  plainer). Throat and hood underside cream-yellow with dark bars/blotches at the back of the hood; belly yellowish to
  grey, darker behind. Tongue black. Eyes golden-bronze.

## 8. Posture and movement
- Terrestrial, fast lateral undulation; good swimmer and climber. Defensive: rears, spreads hood, "growls".
- Game: mapStyle Ground, mapGait Slither, mapRear 0.3, colonySize 1, mapAttack Strike, mapDefense Coil -> all fit.

## 9. Physiology and ecology
- Eats mainly snakes (incl. venomous ones, other king cobras), also monitor lizards. Rainforest, bamboo, mangrove,
  stream sides, hill forest, plantations. Only snake to build an above-ground leaf nest (to 55 cm high, 140 cm wide).

## 10. References (viewpoints)
- side (lying + rearing, banded adult): iNat 359903729 (Kashyap Raval, India) - best side profile.
- front/head-on, hood spread: iNat 36522472 (John Clough, Tai Lam HK).
- three-quarter, rearing: iNat 87244055 (hongzhi, Guangdong); Commons "Ophiophagus hannah kaeng krachan national park".
- top / dorsal (coiled, from above): iNat 3599519 (Tommy, Tai Mo Shan HK). Also swimming dorsal iNat (sheet inat_a).
- head close-ups: Commons "Ophiophagus hannah head 3/4/5"; hatchling: Commons "Baby king cobra neck pattern".
- Text: https://en.wikipedia.org/wiki/King_cobra ; https://www.dimensions.com/element/king-cobra-ophiophagus-hannah
- 40 iNaturalist research-grade photos (field) reviewed on contact sheets: side, front, quarter, top all covered.

## 11. Data problems
- None found. sizeCm 400, ages, group, map fields and description all consistent.
- Note only: the 2024 species split means "India" in the description now partly refers to *O. kaalinga*; left as is.

## Model notes (2026-12-13, model-iterate)
- Old: body 2x too fat (diameter/length 0.047), round disc hood 3.8x neck width (width/length 0.142), bold bands
  on a uniform body, bead eyes.
- New: girth 0.030 (d/l ~0.025), head 0.080 x 0.080 wide, long narrow hood (0.34 long, 3.1x neck = ~2x head),
  olive-to-blackish body with forward chevrons (faint on forebody), cream throat with dark bar, sunk eyes, pointed tail.
  LOD0 8712 -> 10964 tris.
