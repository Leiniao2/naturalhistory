# Neomeris, plant id `neomeris`

Game data: group Dasyclad, sciName Neomeris, Cretaceous-living, layer under, form Fingers, size 0.8, tint #A0C890.
Builder: UWDasyclad with UWDasyKinds["neomeris"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Neomeris (Dasycladaceae), Dasycladales, Chlorophyta - green alga (AlgaeBase).
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- Living. PBDB genus Barremian (125.8 Ma) - (living); game Cre-living correct. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Neomeris&show=app,parent
## 3 Size
- N. annulata: club-shaped thalli 1-3 cm tall, 2-4 mm thick (Littler & Littler, Caribbean Reef Plants).
## 5 Form
- Small club / finger, narrow at the base, widening upward; lower 2/3 a white calcified crust ringed by whorls of branch tips; top a tuft of fine green hairs. In groups of a few to dozens on rock.
## 7 Colour
- Known: chalk-white sleeve, green hairy tip.
## 10 References
- No Commons photo returned by fetch_refs ('Neomeris', 'Neomeris annulata') - shape from Littler & Littler descriptions and Berger & Kaever 1992 figures (text only here).
- Pass 2 photos ($S/p2refs/neomeris_inat/, 8 images): iNaturalist research-grade observations (api.inaturalist.org, CC-licensed, one photo per observation; obs ids + licences in sources.txt) (N. annulata): single thallus side close-up, clumps from above, pale calcified tubes. Files: 00.jpg, 01.jpg, 02.jpg, 03.jpg, 04.jpg, 05.jpg, 06.jpg, 07.jpg; sources.txt there.

## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 19166 tris, tile 138704.
- After (5 rounds, UWDasyclad): white pored club with green tip and hair tuft (was green fingers). Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 39793 tris (3 clumps), tile 13349.
- Unverified in-game (no Unity check).

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs iNat photos (before): proportions 1 (stout club L:D ~4, photos 6-10), colour 0 (chalk-white body; living N. annulata is bright yellow-green, whitish only when old), surface 0 (dark dot pores read as a cactus; real surface finely ringed/smooth). C: UWDasyKinds neomeris r 0.1->0.062, n 4->6, lime 0.95->0.3, tip 0.14->0.45, pores 0.3->0.07 (fine, nearly invisible), lean 0.4. After: proportions 2, silhouette 2, anatomy 2 (finger thalli with apical hair tuft), colour 2, surface 1 (annulations not modelled). Specimen 39.8k->41.7k, tile 13.3k->13.4k.
Sheet: $S/neomeris/neomeris_before_after.png (top = photos, middle = old r1, bottom = new).
