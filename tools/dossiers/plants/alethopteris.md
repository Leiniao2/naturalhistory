# Alethopteris (medullosan seed-fern foliage), plant id `alethopteris`

## 1 Identity
- Form genus for the fronds of medullosan seed ferns (Medullosales), e.g. Medullosa noei; whole-plant habit as for `neuropteris`/`odontopteris` (tools/dossiers/plants/neuropteris.md).
- No living relative; habit look-alike a tree fern / cycad-like crown of huge fronds.
- Sources: en.wikipedia.org/wiki/Alethopteris; Wikipedia "Medullosa"; Taylor, Taylor & Krings, Paleobotany (2009) ch. 15.

## 2 Age
- Alethopteris: Mississippian/Pennsylvanian to Early Permian (A. schneideri etc.); A. serlii: Westphalian (Bashkirian-Moscovian). PBDB lumps it as Pecopteris (Alethopteris) with stray Mesozoic records - unreliable.
- Entry is genus-level (text covers "Carboniferous and Permian"); game Carboniferous-Permian fits the genus. Data fix: scientificName "Alethopteris serlii" -> "Alethopteris" (the species alone would be Carboniferous-only).

## 3 Size
| Part | Value | Source |
|---|---|---|
| Plant | Medullosa: stem 3-5 m (to ~10 m), crown of large fronds | Wikipedia Medullosa |
| Frond | several metres, forked near base, bi-/tripinnate | Wikipedia; Taylor et al. |
| Pinnules | long, narrow, parallel-sided, 1-3 cm, joined to the rachis along the whole base (decurrent), strong midrib, dense veins | Wikipedia; refs c/01-04 |
- plants.json Shrub size 1.2: fine at the decided shrub scale.

## 4 Sexes and life stages
- Seeds (Pachytesta, Trigonocarpus) and pollen organs (Whittleseya etc.) on the fronds; modelled seed-bearing.

## 5 Body plan
- Upright stem with leaf-base armour and skirt of dead petioles; crown of 5-6 huge arching, forked fronds; pinnae combs of narrow confluent pinnules.

## 6 Surface
- Pinnule venation: colour only.

## 7 Colour
- Inferred: mid green fronds, brown stem, orange-brown seeds (fruit #D08A34).

## 8 Posture
- Fronds arching and weeping from the crown.

## 9 Ecology
- Coal-swamp margins and better-drained Pennsylvanian lowlands. Terrains FernPrairie/CoalSwamp fine.

## 10 References
- refs/alethopteris_c/04 Commons (NHM Braunschweig): A. mantelli frond, top - best frond view.
- refs/alethopteris_c/01 Commons (PMG): A. serlii pinnae, top.  refs/alethopteris_c/02 Commons (St Clair PA): A. serlii, top.
- refs/alethopteris_c/03 Commons (PA Museum): Alethopteris frond, top.
- refs/neuropteris_b/01: Medullosa stellata stem section (stem only).
- No whole-plant photo (fossil): habit from Medullosa reconstructions (neuropteris dossier). No side/top view of a whole plant.

## 11 Data problems
- Fixed: scientificName -> genus "Alethopteris".

## Model
- AddMedullosan with a new opt-in `aleth` flag (default false, neuropteris/odontopteris unchanged): same stem/skirt/forked crown, pinnae as combs of 4 narrow confluent pinnules a side, 5 pairs. ~2420 tris/plant, tile 28.7k (= neuropteris).
