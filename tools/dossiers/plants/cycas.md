# Cycas (Cycad), plant id `cycas`

Model target: **Cycas revoluta** (sago cycad), adult female or male plant with a single unbranched trunk.
It is the best-documented, most recognisable arborescent Cycas. C. rumphii / C. circinalis
(taller, 3-10 m, longer, softer, more ascending fronds) are the "tree" alternative, noted where they differ.

## 1 Identity
- Genus Cycas, family Cycadaceae (sole genus), order Cycadales. 119 accepted species (Apr 2024).
  Range: E Africa/Madagascar, S and SE Asia, S China, S Japan (C. revoluta to 31 N), Malesia, Pacific, Australia (34 spp., to 26 S).
- C. revoluta: S Japan (Kyushu, Ryukyu), S China coast. C. rumphii: Malesia/New Guinea coasts. C. circinalis: S India (Western Ghats).
- Sources: en.wikipedia.org/wiki/Cycas ; en.wikipedia.org/wiki/Cycas_revoluta

## 2 Age
- Genus Cycas: earliest fossils Eocene. PBDB `taxa/single.json?name=Cycas&show=app`: first appearance
  48.07-37.71 Ma (Lutetian), last Tortonian (Miocene), 3 occurrences. Wikipedia: Cycas fushunensis, Eocene ~47.5 Ma, Fushun, NE China.
  Cycadaceae also from Eocene of Japan/China (38-54 Ma). Molecular crown age of extant Cycadaceae ~69-43 Ma (Coiro et al. 2023, New Phytol.).
- Cycas-like megasporophylls (Crossozamia, incl. C. chinensis) from the Early Permian of Taiyuan, China (~280 Ma; Gao & Thomas 1989)
  are stem-lineage, not genus Cycas. No accepted Jurassic or Cretaceous fossil of genus Cycas.
- **Game firstAge "Jurassic" is wrong for the genus; correct is Paleogene** (Eocene ~48 Ma). Jurassic is only right if the entry
  stands for "cycads in general" (Cycadales ~280 Ma Permian).

## 3 Size (C. revoluta unless stated)
| Part | Value | Source |
|---|---|---|
| Trunk height | usually 1-3 m in mature garden plants; old plants 6-7 m, record 8 m; 50-100 yr to reach that | en.wiki C. revoluta |
| Trunk diameter | typically ~20 cm (with leaf-base armour 20-30+ cm); record 1.6 m | en.wiki |
| Leaf length | 50-150 cm (FoC 0.7-1.4(-1.8) m), width 20-25(-28) cm | en.wiki; Flora of China via efloras |
| Petiole | 6-10 cm, short, with small spines | en.wiki |
| Crown (rosette) spread | ~1 m young; 1.5-2.5 m adults (=2 x leaf length) | en.wiki; photos |
| C. rumphii | trunk to 10 m, diam to 40 cm; leaves 1.5-2.5 m | en.wiki C. rumphii |
| C. circinalis | trunk 3-5(-10) m, diam 12-27 cm; leaves 1.5-2.7 m, petiole 35-70 cm | Monaco Nature Encyclopedia |

## 4 Sexes (dioecious)
- **Male**: ONE erect terminal pollen cone in the crown centre. C. revoluta: ovoid-cylindric, 30-60 x 8-15 cm, pale yellow to
  tan/buff, woolly (FoC). C. rumphii: 30-60 x 10-15 cm, **orange**, foetid (en.wiki). Measured on C. rumphii photo
  (refs_cycas2/01): cone L:D ~4.7, diameter ~0.45 x trunk diameter, length ~0.6 x visible leaf length, rises straight up
  from the apex on a short stalk of cataphylls. Old cones go brown and flop sideways (refs_cycas2/04 shows many old cones
  drooping around the apex).
- **Female**: NO true cone. A loose rounded "head" (cabbage) of many megasporophylls at the apex.
  Megasporophylls 14-22 cm, densely felted/tomentose, yellow-tan to pale brown; stalk 7-12 cm; blade ovate 6-11 x 4-7 cm, deeply
  comb-lobed (21-35 lobes 1-3 cm). 2-3 ovules each side of the stalk. Seeds 2(-5) per sporophyll, obovoid/ellipsoid, slightly
  flattened, (3-)4-5 x 2.5-3.5 cm, **orange to red** (FoC). Head about as wide as the trunk-with-armour (photo 05: ~0.9 x trunk width;
  ~30-45 cm across). Ripe seeds sit half-buried in the felt in a ring/cluster around the head, not out on the leaves.
- Which to model: female head (felted tan dome with an orange-red seed ring) matches fruit "#E08A30" and is more distinctive;
  or male = one upright cone (C. revoluta tan; C. rumphii orange). Either way: **exactly one reproductive structure, centred on
  the trunk apex**. The current model's 8-14 small cones dotted over the leaves is wrong.

## 5 Body plan and proportions (measured on side photos)
- **Trunk H : D** - photo refs_cycas/05 (adult female C. revoluta, Funchal): trunk ~500 px tall x ~140 px wide = **~3.6**.
  C. rumphii refs_cycas2/02: trunks 1.5-2.5 : 1 (young, partly hidden). Typical range 2-6; young plants <1 (just a bulb).
  Trunk is a straight, near-uniform cylinder, slightly thicker at the base; occasionally 2-3 basal offsets/heads (refs_cycas2/02 shows 3 trunks).
- **Crown spread : total height** - photo 05: spread ~840 px, total height (ground to crown top) ~730 px => **~1.15**.
  Crown vertical depth (top of highest frond to lowest hanging tip) ~0.35 x total height.
- **Leaf count**: adult C. revoluta 25-50+ leaves in a dense rosette (photo 05 ~25-30 visible; young plant photo 04 ~16-18;
  photo 07 ~16 in one flush). New leaves come in flushes of 10-20 at once (photo 02 shows a flush of ~20 erect, curled-tip fronds
  rising from the centre). **9-13 is too few; use ~24-36.**
- **Leaf length : trunk height** - photo 05: frond reach ~420 px vs trunk 500 px => ~0.85 (adult); young plants >>1.
- **Leaflets**: 60-150 pairs per leaf (FoC), C. rumphii 150-200 (some sources pairs, some total), C. circinalis 54-110.
  C. revoluta leaflets 8-18 cm x 0.4-0.6 cm: very narrow, linear, stiff, needle-tipped, margins rolled under (revolute),
  inserted nearly flat in one plane making a flat comb ("V" slightly keeled in section). Leaflets shortest at both ends; the lowest
  ones reduced to spines on the petiole. Leaflet length ~ 1/6-1/8 of leaf length; leaf outline narrow-oblong (width : length ~1 : 5-6).
- **Leaf arch/angle**: rachis leaves apex rising at ~30-60 deg above horizontal, then arches out; outer/older fronds horizontal or
  drooping below horizontal (photo 05 shows outer fronds drooping ~20-30 deg). Rachis fairly stiff in C. revoluta; C. rumphii fronds
  longer, more erect V/shuttlecock with bare petioles ~1/3 of leaf length and drooping leaflets (refs_cycas2/01, /03).
- **Leaf-base armour**: trunk fully covered by persistent rhomboid leaf bases and cataphylls in a tight spiral/ring pattern, giving
  a rough knobbly/scaly cylinder (photo 05: dark brown-grey scaled bands; rumphii photo 04: pale grey-tan, more weathered). Brown woolly
  cataphylls cluster at the apex just under the crown.
- **Branching**: normally unbranched; basal suckers and occasional forking after damage.
- **Cone position**: terminal, centre of the crown, emerging above the leaf bases (see section 4).

## 6 Surface
- Leaves: leathery, stiff, glossy above; leaflets sharp-pointed (pungent). Petiole with short paired spines.
- Trunk: rough, armoured with leaf-base scars, matte. Apex and young fronds covered with brown/rusty wool (tomentum).
- Megasporophylls and male cone: densely felted/velvety (woolly), not shiny.
- Seeds: smooth-ish, slightly velvety, fleshy sarcotesta.

## 7 Colour
- Leaves top: deep semiglossy dark green (en.wiki), approx #2F5A2A-#3E6B34; underside paler matt green, approx #6E8C5A.
  Rachis yellow-green to pale green (#B8C860 in sun, see photo 02). New flush pale yellow-green / lime (#B8D07A) with rusty wool.
  C. rumphii leaves brighter glossy mid-green; some C. revoluta photos look grey-green (#6E8A78) under glasshouse light (photo 06).
- Trunk: dark brown-grey (#4A4238-#5A4E44) in leaf-base bands; old trunks weather to pale grey-tan (#A89880).
- Apex wool / cataphylls: rusty orange-brown (#B07840).
- Male cone: C. revoluta pale yellow-tan (#D8B880); C. rumphii orange (#D88A40), browning (#7A4A30) after shedding.
- Female megasporophylls: buff/golden tan felt (#D8B888-#E8C8A0, photo 03).
- Seeds: orange to red (#E07030-#C04A2A); dried seeds red-brown (#8A3A2A, photo 01).

## 8 Growth habit
- Very slow: trunk a few cm/yr; one leaf flush per year or less. Lifespan 200+ years (zh.wiki).
- Palm-like: single armoured trunk with terminal rosette; fronds held as a flat-topped shuttlecock/umbrella.
- Reproduction every 1-several years; male cone lasts weeks; female head persists months while seeds ripen.

## 9 Ecology (short)
- Habitats by species: C. revoluta coastal cliffs, scrub and open forest on rocky ground in subtropical Japan/China;
  C. rumphii coastal forest and beach-strand; C. circinalis dry deciduous forest/hills; many Australian Cycas in savanna woodland
  and grassy open forest (fire-tolerant). Generally understorey/shrub to small-tree layer, open or semi-shaded, well-drained soils.
- Pollinated by beetles/thrips; seeds dispersed by gravity, water (rumphii seeds float), bats/birds. Toxic (cycasin, BMAA).
  Coralloid roots with cyanobacteria fix nitrogen.

## 10 References
Local images (scratchpad, best side views first):
1. `/private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/refs_cycas/05_2016_Cycas_revoluta_Funchal_Madeira_Portugal_111_jpg.jpg` - BEST: full side view, adult female C. revoluta, trunk + crown + female head (measurements above).
2. `/private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/refs_cycas2/01_Cycas_rumphii_BotGard1105MalePlantWithCone11_JPG.jpg` - male C. rumphii, single upright orange cone, armoured trunk.
3. `/private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/refs_cycas2/02_Cycas_rumphii_IMG_9702_JPG.jpg` - side view, three short trunks, ascending V crown.
4. `.../refs_cycas/04_Cycas_du_Japon_JARDIN_D_ESSAI_OUIDAH_15_jpg.jpg` - young trunkless C. revoluta rosette, side.
5. `.../refs_cycas/03_Cycas_revoluta_Thunb_i_ka_JPG.jpg` - female head close-up (felted tan megasporophylls).
6. `.../refs_cycas/02_Cycas_revoluta1327A_JPG.jpg` - new leaf flush, apex wool, leaflet comb close-up.
7. `.../refs_cycas/01_Cycas_revoluta_MHNT_BOT_2018_28_17_jpg.jpg` - megasporophylls with seeds, 1 cm scale bar.
8. `.../refs_cycas2/04_Cycas_rumphii_Saint_Petersburg_Botanical_Garden_jpg.jpg` - tall trunk, old drooping male cones.
9. `.../refs_cycas2/03_Cycas_rumphii_in_Itabashi_Botanical_Gardens_Tokyo_jpg.jpg` - tall erect fronds with long bare petioles.
Others: refs_cycas/06,07 (top views of crown), 08 (leaf detail); refs_cycas_cone/ (female heads).
Sources list with licences: `sources.txt` in each folder (Wikimedia Commons, CC BY / BY-SA).

Web:
- https://en.wikipedia.org/wiki/Cycas ; https://en.wikipedia.org/wiki/Cycas_revoluta ; https://en.wikipedia.org/wiki/Cycas_rumphii ; https://zh.wikipedia.org/wiki/苏铁
- Flora of China, Cycas revoluta: http://www.efloras.org/florataxon.aspx?flora_id=2&taxon_id=200005230 (numbers via search snippet; page 403 to fetch)
- Monaco Nature Encyclopedia, Cycas circinalis: https://www.monaconatureencyclopedia.com/cycas-circinalis/?lang=en
- PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Cycas&show=app
- Coiro et al. 2023, New Phytologist: https://nph.onlinelibrary.wiley.com/doi/10.1111/nph.19010
- Gao & Thomas 1989, Crossozamia, Lower Permian Taiyuan: https://sciencedirect.com/science/article/pii/0034666789900444
- The Cycad Pages (plantnet.rbgsyd.nsw.gov.au/PlantNet/cycad/*) now return HTTP 410; not used.

## 11 Data problems
- **firstAge Jurassic**: genus Cycas first appears Eocene (~48 Ma, PBDB; C. fushunensis 47.5 Ma). Should be **Paleogene**,
  unless the entry is meant as a generic "cycad" (then it is fine, but then scientificName should not be Cycas, or a
  Jurassic cycad genus like Nilssonia/Pseudoctenis/Leptocycas (Triassic) should be used).
- **layer "canopy"**: Cycas is shrub/understorey to small tree (1-3 m typical, 10 m max); "understory"/shrub layer fits better.
- **terrains**: Savanna good (Australian/Asian savanna-woodland species); Rainforest acceptable (C. rumphii, forest-margin species,
  though most avoid closed wet rainforest); FernPrairie plausible as open ground. A coastal/beach terrain would also suit.
- **fruitForm "Strobilus"**: correct only for the male. Female Cycas has a loose head of megasporophylls with naked orange-red seeds
  (the "fruit" colour #E08A30 really matches these seeds). Either way exactly one structure at the apex.
- **Current model**: 9-13 fronds too few (use 24-36); fronds too short (leaf length should be ~0.8-1 x trunk height in adults,
  narrow comb with 60-150 pairs of needle leaflets); 8-14 cones scattered over leaves is wrong (one terminal cone/head);
  trunk H:D 1.5-4 is OK for a middle-aged C. revoluta (measured 3.6), but trunk needs leaf-base armour.
- **tint #E0F0C0**: very pale; real leaves are deep glossy green. Only new flushes are that pale. accent #5A4E44 matches trunk well.

## Model status (model-iterate, 2026-12-12)
- Own shape `Cycas` (PlantShapesSpecies.cs, AddCycasTree): diamond-cushioned trunk ~0.6 H (h:d ~4.5 after stretch), 24-32 stiff
  comb fronds (22 leaflet pairs) in a flat shuttlecock ~1.1x as wide as the plant is tall, youngest rising and lighter; one central
  female felted head ringed with orange seeds (65% of plants) or a single upright male cone. No cones dotted on the leaves.
- Data: firstAge Jurassic -> Paleogene (genus first known from the Eocene; the description already said Paleogene).
- Not changed (uncertain / structural): layer canopy (it is an understorey plant), tint. Verdict good after 3 rounds.
  Unverified in the Unity Editor.
- 2026-12-12 data: layer canopy -> ground (forests [] ). In tools/flora/plants.py, "canopy" = forest trees, "ground" = open
  ground and the understory under the trees of forest tiles (CreatePlantStand's understory), "under" = seabed/lakebed/cave,
  "climber" = lianas. Cycas is an understorey shrub-palm (C. revoluta trunk 1-3 m), so ground. The ground-layer drawing now
  also dispatches by shape (EraFloraMeshes.AddGroundPlant -> AddShapedCycad), so it keeps the Cycas model. Checked: under kapok
  (stand ceiba,,cycas) the cycads stand below the lowest limbs, tile 33.1k (williamsonia understory 46.5k, hydrangea 43.1k);
  open ground (ground cycas) 7.9k. Under the tree fern Dicksonia it adds ~18k (ferns ~12-13k), heavier but within neighbours.
- 2026-12-13: leaflet pairs 22 -> 18 (tiles: dicksonia+cycas 56144 -> 53720, ceiba+cycas 33147 -> 31043, ground 7860 -> 6836; specimen 1672 -> 1464); the crown still reads full and feathery.
