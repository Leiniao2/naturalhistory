# Sequoiadendron giganteum (giant sequoia), plant id `sequoiadendron`

## 1 Identity
- Giant sequoia, Sierra redwood, bigtree, Wellingtonia. Family Cupressaceae (formerly Taxodiaceae), subfamily Sequoioideae. The only living species in its genus.
- Look-alikes:
  - **Coast redwood (Sequoia sempervirens)**, game id `sequoia`. Taller (to 116 m) and much slimmer, with a narrow conical crown even when old. Leaves are flat and lie in two rows (yew-like). Bark is thinner (to about 30 cm) and a darker red-brown. Cones are small (1.5-3.5 cm). It often sprouts clumps of trunks from the base.
  - **Dawn redwood (Metasequoia)**. Deciduous, with soft, opposite, feathery needles, a conical form and a fluted, buttressed base.
  - **Japanese cedar (Cryptomeria)**. Similar awl-shaped leaves, but a much smaller tree.
- How to tell it apart: a colossal cinnamon-red column that hardly tapers, with a strongly flared base. The bare bole runs to about half the tree's height. Above it sits an irregular, rounded-domed crown of dense blue-green "cord" foliage (scale/awl leaves 3-6 mm, pressed close around ropy shoots). A few huge, elbowed limbs leave the trunk near-horizontal and then turn up at the tips.

## 2 Age
- Earliest fossils that are surely *Sequoiadendron* are Miocene, about 20-10 Ma (S. chaneyi, western North America) (Wikipedia). Some Cretaceous and Paleogene Sequoiadendron-like fossils exist, but which genus they belong to is disputed.
- PBDB (`taxa/single.json?name=Sequoiadendron&show=app`): first appearance Campanian, 83.6-72.2 Ma. Last fossil occurrence Piacenzian (5.33-2.58 Ma). Marked extant (ext=1), with 22 occurrences.
- Game: firstAge Neogene, lastAge "" (extant). This fits the secure Miocene record. Taking the PBDB Campanian date at face value would mean Cretaceous, but those fossils are doubtful, so **keep Neogene**.

## 3 Size
- Height: usually 50-85 m. Record 94.8-94.9 m (Redwood Mountain Grove) (Wikipedia; Gymnosperm DB).
- DBH: typically 6-8 m. Record 8.8-8.98 m (General Grant 8.8 m; Boole 8.98 m). Gymnosperm DB gives up to 11 m.
- General Sherman (NPS): height 83.8 m; circumference at ground 31.1 m; max basal diameter 11.1 m; diameter 5.3 m at 18 m up and 4.3 m at 55 m up; largest branch 2.1 m in diameter; first large branch at 39.6 m; average crown spread 32.5 m; volume about 1,487 m3.
- Basal diameter record: 21 m (Waterfall Tree, an extreme flare on a slope) (Wikipedia).
- Crown spread of big old trees: about 25-35 m.
- Age: commonly 2,000+ years; oldest 3,200-3,266 years, Muir Snag more than 3,500 (Wikipedia).
- Bark: 30-60 cm typical, up to 90 cm at the base (Gymnosperm DB "to ca. 60 cm"; Wikipedia "0.9 m").

## 4 Life stages
- **Young (to about 100-200 yr, about 30-50 m)**: a dense, symmetrical, monopodial cone (spire). Branches reach right down to the ground, and the crown lasts at least 100 years (USDA Silvics). In parks and gardens it looks like a neat narrow-to-medium pyramid on a broad flared base. The single cones of young trees look close to the current game spire.
- **Mature/old-growth (500+ yr)**: lower branches are long gone. The bole is bare to 30-45 m (Silvics), and the leader is lost or dead (broken top). The crown becomes an irregular, rounded-domed or flat-topped head built from several huge, upturned limbs and new epicormic shoots (Gymnosperm DB: "narrowed and somewhat rounded in age").
- **Which reads best**: the **mature domed form**. People recognise "giant sequoia" by the massive, almost untapered column with a rounded, cloud-like crown on top. A thin red stick with a pointed spire reads as a young tree or as coast redwood.

## 5 Body plan and proportions
Measured on photos (pixels; there is some upward-perspective shortening, so the crown looks narrower and the top smaller than in life). These are checked against NPS figures for General Sherman.

| Measure | b/05 Sherman wide (best side view) | a/05 two mature trees (L / R) | NPS Sherman real |
|---|---|---|---|
| Height : basal diameter (at ground incl. flare) | 1075/135 = 8.0 | 6.5 / 9.7 | 83.8/11.1 = 7.5 |
| Clear bole (crown base) / height | ~0.52 | 0.55 / 0.57 | 39.6/83.8 = 0.47 |
| Crown width / height | 360/1075 = 0.33 | 0.29 / 0.29 | 32.5/83.8 = 0.39 |
| Trunk mid-bole diameter / basal | 80/135 = 0.6 | ~0.6 | 5.3/11.1 = 0.48 (at 18 m) |

Modelling summary:
- **Height : basal diameter ~ 7-9** (game default about 8). Height : DBH ~ 10-12. The current "thin stick" is far too slim; the trunk should look about 3 times thicker.
- **Trunk taper**: a strong flare in the lowest ~5-8% of the height (the base is about 1.6-2 times the bole width just above it, with buttress-like root swellings and fire scars). Above that the column barely tapers. At crown base (about 0.5 H) the diameter is still about 0.4-0.5 of the base (Sherman 4.3 m at 55 m vs 11.1 m at ground). It then narrows inside the crown to the broken top.
- **Crown base at 0.45-0.55 of height**. The crown takes up the upper half.
- **Crown width : height ~ 0.33-0.4** (crown width : crown length ~ 0.7-0.8). Silhouette: an upright ellipsoid to rounded dome, often lumpy, made of 3-6 separate foliage masses. The top is rounded or blunt, not a spire. Silhouettes are often lopsided or have twin tops.
- **Limbs**: few but huge. Main limbs are up to 2 m thick (about 0.2 of trunk diameter). They leave the trunk near horizontal or slightly drooping (about 80-100 degrees from vertical), then bend up at the tips (Gymnosperm DB: "horizontal to downward-sweeping with upturned ends"). Bare limb sections are visible inside the crown. Scattered small epicormic sprigs grow on the upper bole.
- **Foliage clumps**: dense, rounded, cloud-like tufts at the ends of the upturned branches, not flat drooping tiers.
- **Cones**: woody, egg-shaped, 4-9 cm long (Wikipedia 4-7 cm; Gymnosperm DB 4-9 cm). They hang singly or in small groups on branchlets in the outer crown and are green for years. At model scale (a tree 84 m tall) they are invisible. Show them only as small brown specks at the crown edge, if at all.
- Young conical form (photo a/08): crown from near the ground to the tip, width : height ~ 0.35-0.4, point at the top.

## 6 Surface
- Bark: very thick (30-60 cm, up to 90 cm), soft, spongy and fibrous. It has no resin and resists fire. Deep vertical furrows separate long, broad, rounded ridges running up the trunk. The surface shreds into stringy fibres (photo a/02). The base is often swollen into knobby buttresses with black fire scars (b/01, a/06).

## 7 Colour
- Bark: bright cinnamon to rusty orange-red in sun, hex about #B0603A to #C87848. Deeper red-brown in shade (#7A3E28) and greyish-purple on weathered ridges (a/02). It is warmer and lighter than coast redwood.
- Foliage: dull blue-green to grey-green, about #5E7A50 to #7A9A6A. Young shoots are lighter yellow-green, and sunlit crowns look olive-green (#8A9A50) (b/01).
- Cones: green when young, red-brown to brown (#7A5A30) when old and dry.
- Game: accent #985A40 is a plausible bark red but slightly dull (could warm toward #B06440). Tint #A8C890 is too pale and yellow; real foliage is a darker blue-green (#6A8A60).

## 8 Growth habit
- A single trunk (unlike coast redwood, it does not sprout from stumps or roots). It is monopodial when young. It loses its lower branches when old, and the top dies back from lightning and drought, so old trees have broken or rounded tops. Young open-grown trees add up to 60 cm of height a year (Silvics). It starts bearing cones at about 12 years and carries about 11,000 cones at once in maturity, adding about 1,500 new ones a year (Silvics, Wikipedia).
- Roots are shallow (mostly in the top 0.6 m) but spread widely, 30 m or more (Silvics).

## 9 Ecology
- About 68-81 groves on the western Sierra Nevada, California, at 1,400-2,150 m on deep, well-drained soils, with 900-1,400 mm of precipitation falling mostly as snow. It grows in mixed conifer forest with white fir, sugar pine, ponderosa pine and incense cedar.
- Fire-adapted: thick bark, and cones open in fire heat (also opened by Douglas squirrels and the long-horned beetle Phymatodes). It needs bare mineral soil and light to regenerate. Wildfires in 2020-21 killed about 13-19% of large sequoias.

## 10 References
Local photos, in the scratchpad `/private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/`. Best side views come first.
1. `refs_sequoiadendron_b/05_2009_08_27_General_Sherman_Tree_wide_jpg.jpg`: **best mature side view**. Whole General Sherman from a distance, with little perspective. Shows the column, flare, crown base at about half height and rounded lumpy crown.
2. `refs_sequoiadendron/05_Sequoiadendron_giganteum_giant_sequoia_trees_SaatPilot_jpg.jpg`: two whole mature trees in sun. Shows the cinnamon fluted bole and a blunt, rounded-ellipsoid crown with a bare lower half. Slight upward view.
3. `refs_sequoiadendron/08_Sequoia_sempervirens_and_Sequoiadendron_giganteum_OB_Wroc_aw.jpg`: younger planted trees (Wrocław botanic garden) with a conical crown down to low level. Mixed with coast redwood, so use it only as a hint of the young form.
4. `refs_sequoiadendron_b/01_General_Sherman_Tree_2013_jpg.jpg`: Sherman, tall panorama looking up. Good for the basal flare and buttress knobs, bark colour, and upturned limbs in the crown.
5. `refs_sequoiadendron_b/02_United_States_California_Sequoia_National_Park_General_Sherm.jpg`: Sherman panorama. Crown made of several upturned masses; strongly foreshortened.
6. `refs_sequoiadendron/06_00_2581_Sequoiadendron_giganteum_California_Sierra_Nevada_jp.jpg`: base with a ring of people for scale (Grizzly Giant type). Flare and fire scar.
7. `refs_sequoiadendron/02_..._Lightning_2448px_jpg.jpg`: close-up of bark texture (fibrous ridges, orange to grey-purple).
8. `refs_sequoiadendron/01_Giant_sequoias_in_Sequoia_National_Park_2013_jpg.jpg`: looking straight up. Bark and crown colour only.
9. `refs_sequoiadendron/04_Sequoiadendron_giganteum_cone_seed_jpg.jpg`: cone and seed close-up. `03_..._Arnold_Arbor.jpg`: close-up of a trunk with a sign (little use). `07_...`: trunks of both species, mostly coast redwood (avoid).
- (No clean isolated young conical tree was fetched because Commons rate-limited the requests, HTTP 429. Search "Wellingtonia" or "Sequoiadendron giganteum park" later.)

Web sources:
- https://en.wikipedia.org/wiki/Sequoiadendron_giganteum
- https://www.conifers.org/cu/Sequoiadendron.php (Gymnosperm Database)
- https://www.nps.gov/seki/learn/nature/sherman.htm (General Sherman dimensions)
- https://research.fs.usda.gov/silvics/giant-sequoia (Weatherspoon, Silvics of North America, Ag. Handbook 654)
- https://paleobiodb.org/data1.2/taxa/single.json?name=Sequoiadendron&show=app

## 11 Data problems
- **shape "Redwood" (shared with coast redwood) is wrong for the mature tree.** Giant sequoia needs its own shape:
  - a massive, flared column (H : basal D ~ 8);
  - a bare bole to about 0.5 H;
  - a rounded, lumpy dome crown (width ~ 0.35 H);
  - a few thick limbs that are horizontal and then turn up.
  
  The current version is a thin stick with a pointed drooping-tier spire.
- tall 0.95 / wide 1.15 vs redwood tall 1.15 / wide 0.85. The direction is right: shorter than coast redwood (84-95 m vs 116 m) and much bulkier. "wide" should mainly mean trunk girth and crown breadth, not a squat tree. The crown is still taller than wide.
- tint #A8C890 is too pale and yellowish for the blue-green foliage; suggest about #6A8A60. accent #985A40 is acceptable; it could be warmer (#B06440).
- Ages: Neogene first appearance is fine (secure Miocene fossils). PBDB says Campanian (Cretaceous), but those are doubtful assignments. No change needed.
- Terrains ["Hill"]: acceptable (montane slopes at 1,400-2,150 m). The game has no mountain terrain. Rock is not appropriate (it needs deep soils).
- Description: "about 70 groves" is fine (sources give 65-81). "Bark can be over half a metre thick" is fine (to 60-90 cm).

## Model status (model-iterate, 2026-12-12)
- Own shape `GiantSequoia` (PlantShapesSpecies.cs, AddGiantSequoia), no longer the coast redwood's spire: fluted, buttress-flared
  column (height : base ~8), crown base ~0.5 H, crown ~0.33 H wide, a lumpy blunt dome of foliage clouds on 7-9 level limbs
  with upturned ends. Data: accent #985A40 -> #B06440 (cinnamon). Tint kept (it multiplies a darker base leaf colour).
- Verdict good after 4 rounds. Unverified in the Unity Editor.
