# Hand-picked requirements and grants for evolution links (fifth part: the links of the 284 species
# added in the 2026-12-26 species audit, placed in the tree on 2026-12-27; the links already there kept),
# keyed "from>to": (functions required, behaviors required, functions granted, behaviors granted).
REVIEWED = {
    "paramecium>didinium_nasutum": ([], [], [], []),  # Ciliate-to-ciliate step has no item candidates; predation by toxicysts is not modelled by items.
    "paramecium>lacrymaria_olor": ([], [], [], []),  # Ciliate-to-ciliate step has no item candidates; the extensible neck is not an item.
    "paramecium>stentor_coeruleus": ([], [], [], []),  # Ciliate-to-ciliate step has no item candidates.
    "paramecium>mesodinium_rubrum": ([], [], [], []),  # Ciliate-to-ciliate step has no item candidates; kleptoplasty is not an item.
    "choanoflagellate>trichoplax_adhaerens": (["chemoreceptors", "regeneration_node"], [], ["epidermis"], ["foraging"]),  # Trichoplax senses and grazes biofilm on the bottom, regrows from fragments and has true epithelial cell layers; ocean migration does not fit.
    "eocyathispongia_qiania>otavia_antiqua": (["filter_apparatus", "phagocytes"], ["settling"], [], []),  # A simple sponge filters water through canals with amoeboid cells and settles as a fixed adult.
    "chancelloria_eros>saccorhytus_coronarius": (["bilateral_body", "spines"], ["foraging"], [], []),  # Saccorhytus is a bilateral, spiny meiofaunal animal feeding on the sediment surface, unlike the radial sessile Chancelloria.
    "pikaia>cathaymyrus_diadexus": (["myomeres", "pharyngeal_slits"], ["burrowing_escape"], [], []),  # A lancelet-like chordate with zigzag muscle blocks and gill slits that probably dug into sand like living amphioxus.
    "pikaia>shankouclava_shankouense": (["pharyngeal_slits", "hermaphroditism"], ["facing_current"], [], []),  # A sessile tunicate filtering water through a gill-slit basket; tunicates are hermaphrodites.
    "hallucigenia>jianshanopodia_decora": (["cephalisation", "chitin_cuticle"], ["active_predation"], [], []),  # A large armoured lobopodian whose head bore grasping frontal appendages for predation.
    "eldonia_ludwigi>herpetogaster_collinsi": (["bilateral_body", "through_gut"], ["settling"], [], []),  # A bilateral ambulacrarian with a through gut that anchored to the bottom by its tail and caught particles with tentacles.
    "capinatator_praetermissus>timorebestia_koprii": (["hermaphroditism", "ganglia"], ["pursuit_hunting"], [], []),  # A chaetognath-line open-water hunter; arrow worms are hermaphrodites with a ventral ganglion.
    "capinatator_praetermissus>amiskwia_sagittiformis": (["cephalisation", "chemoreceptors"], ["active_predation"], [], []),  # A small finned swimmer with sensory head tentacles and jaw elements for catching prey.
    "anomalocaris>tamisiocaris_borealis": (["filter_apparatus", "compound_eyes"], ["patch_foraging"], [], []),  # A radiodont that turned its frontal appendages into a fine plankton sweep-net, cruising between plankton patches.
    "anomalocaris>peytoia_nathorsti": (["compound_eyes", "jointed_limbs"], ["scavenging"], [], []),  # A radiodont with jointed spiny frontal appendages that sifted the bottom and scavenged.
    "haplophrentis_carinatus>orthotheca_suavis": (["filter_apparatus", "through_gut"], ["withdrawal"], [], []),  # An orthothecid hyolith with a U-shaped gut that fed from the water and pulled in behind its operculum.
    "caryocrinites_ornatus>sollasina_cthulhu": (["water_vascular_system", "coelom"], ["patch_foraging"], [], ["foraging"]),  # A mobile ophiocistioid walking on large tube feet to gather food from the sea floor, unlike the stalked cystoid.
    "monograptus_priodon>retiolites_geinitzianus": (["filter_apparatus", "epidermis"], ["vertical_migration"], [], []),  # A planktonic graptolite colony of filter-feeding zooids whose epidermis secreted the latticework periderm.
    "helianthaster_rhenanus>palaeocucumaria_hunsrueckiana": (["water_vascular_system", "filter_apparatus"], ["facing_current"], [], []),  # A sea-cucumber relative using tentacle-like tube feet to filter food, holding them up to the current.
    "waptia_fieldensis>praelepas_jaworskii": (["filter_apparatus", "hermaphroditism"], ["facing_current"], [], ["settling"]),  # A stalked barnacle combing plankton with its cirri; barnacles are hermaphrodites whose larvae settle permanently.
    "archaeocidaris_wortheni>miocidaris_keyserlingi": (["spines", "water_vascular_system"], ["foraging"], [], []),  # A regular urchin with club-like spines grazing the sea floor on its tube feet.
    "halysites_catenularia>michelinia_vesiculosa": (["colonial_living", "budding"], ["reef_building"], [], []),  # A colonial tabulate coral budding packed corallites into solid reef-building mounds.
    "telonema_subtile>noctiluca_scintillans": ([], [], [], []),  # Protist step has no item candidates.
    "noctiluca_scintillans>erythropsidinium_agile": ([], [], [], []),  # Protist step has no item candidates.
    "dawsonoceras_annulatum>cenoceras_urii": (["beak", "chemoreceptors"], ["vertical_migration"], [], []),  # A coiled nautilid with a beak and keen smell, using its buoyant shell to migrate vertically like living Nautilus (no ink, no lens eye).
    "srokalarva_berthei>grauvogelia_arzvilleriana": (["insect_wings", "complete_metamorphosis"], ["egg_sites"], [], []),  # An early true fly with flight wings and full metamorphosis, laying eggs at aquatic larval sites.
    "shonisaurus_popularis>utatsusaurus_hataii": (["live_birth", "tail_fin"], ["active_predation"], [], []),  # An early viviparous ichthyosaur with a low tail fin that caught fish by eel-like swimming.
    "shonisaurus_popularis>shastasaurus_pacificus": (["live_birth", "myoglobin_stores"], ["active_predation"], [], []),  # A slim viviparous deep-diving ichthyosaur that suction-fed on soft cephalopods and fish.
    "cartorhynchus_lenticarpus>chaohusaurus_geishanensis": (["live_birth", "digits"], ["foraging"], [], []),  # Chaohusaurus is known from a fossil giving birth, kept five-fingered limbs and crushed shellfish from the bottom.
    "placodus_gigas>pistosaurus_longaevus": (["live_birth", "teeth"], ["pursuit_hunting"], [], []),  # A viviparous sauropterygian with sharp fish-catching teeth that chased prey with paddle limbs, unlike shell-crushing Placodus.
    "morganucodon_watsoni>haramiyavia_clemmenseni": (["cusped_molars", "differentiated_teeth"], ["omnivory_node"], [], []),  # Haramiyavia's multi-cusped grinding molars mark a shift from insect-hunting to a mixed diet.
    "miocidaris_keyserlingi>hemicidaris_intermedia": (["spines", "water_vascular_system"], ["foraging"], [], []),  # A regular urchin with heavy spines grazing algae and encrusting life on the sea floor.
    "asteroceras>phylloceras_heterophyllum": (["beak", "radula"], ["vertical_migration"], [], []),  # A smooth open-water ammonite with beak-like jaws and radula, a likely vertical migrant of deeper waters.
    "asteroceras>lytoceras_fimbriatum": (["radula", "planktonic_larvae"], ["vertical_migration"], [], []),  # An opportunistic ammonite whose tiny planktonic hatchlings let it spread fast after extinctions.
    "wyoteuthis_linsterorum>passaloteuthis_bisulcata": (["ink_cloud", "camera_eyes"], ["pursuit_hunting"], [], []),  # A belemnite preserved with ink sac and hooked arms, a fast-swimming visual hunter.
    "wyoteuthis_linsterorum>hibolithes_hastatus": (["ink_cloud", "camera_eyes"], ["pursuit_hunting"], [], []),  # A fast squid-like belemnite with hooked arms and ink sac hunting in open water.
    "lichnomesopsyche_gloriae>juracimbrophlebia_ginkgofolia": (["insect_wings", "complete_metamorphosis"], ["hiding"], ["mimicry"], []),  # A hangingfly whose wings mimicked ginkgo leaves, letting it hide in plain sight.
    "castorocauda_lutrasimilis>microdocodon_gracilis": (["larynx", "fur_and_glands"], ["nocturnal_refuge"], [], []),  # A tiny furry arboreal docodont with the earliest mammal-like hyoid apparatus in its throat.
    "castorocauda_lutrasimilis>arboroharamiya_jenkinsi": (["cusped_molars", "fur_and_glands"], ["omnivory_node"], [], []),  # A tree-dwelling haramiyid with multi-cusped molars for a mixed diet, unlike the fish-eating swimmer Castorocauda.
    "megachirella_wachtleri>bellairsia_gracilis": (["keratin_scales", "tooth_replacement"], ["basking"], [], []),  # A tiny stem squamate with scaly skin and replacing teeth, warming itself in the sun like lizards.
    "plesiosaurus_dolichodeirus>thalassiodracon_hawkinsii": (["live_birth", "camera_eyes"], ["pursuit_hunting"], [], []),  # An early viviparous plesiosaur with big eyes for dim water, chasing fish.
    "plesiosaurus_dolichodeirus>rhomaleosaurus_cramptoni": (["chemoreceptors", "live_birth"], ["active_predation"], [], []),  # A big-headed pliosaur-like predator that smelled prey underwater through its skull passages.
    "uintacrinus_socialis>neocrinus_decorus": (["filter_apparatus", "water_vascular_system"], ["facing_current"], [], []),  # A stalked crinoid holding its feathery arms like a bowl into the current to strain food.
    "cenoceras_urii>eutrephoceras_dekayi": (["beak", "chemoreceptors"], ["vertical_migration"], [], []),  # A nautilid with beak and keen smell that rode its buoyant shell through the water column and survived the K-Pg extinction.
    "belemnitella_americana>naefia_neogaiea": (["ink_cloud", "camera_eyes"], ["pursuit_hunting"], [], []),  # A squid-like coleoid with an internal shell, ink and good eyes, hunting in cold seas.
    "belemnitella_americana>haboroteuthis_poseidon": (["beak", "giant_axons"], ["active_predation"], [], []),  # A giant squid with a massive beak that crushed ammonites; squid have giant axons for fast escapes.
    "praelepas_jaworskii>pollicipes_pollicipes": (["filter_apparatus", "hermaphroditism"], ["aggregation"], [], []),  # A goose barnacle living in dense clumps on surf-beaten rocks, sweeping plankton with its cirri.
    "leptolepis_coryphaenoides>andinichthys_bolivianensis": (["electroreceptors", "spines"], ["foraging"], [], []),  # An early catfish with a dorsal fin spine and catfish electroreception, foraging along the bottom.
    "manipulator_modificaputis>meiatermes_bertrani": (["mandibles", "insect_wings"], ["cooperative_breeding"], [], ["eusociality"]),  # A basal termite with chewing mandibles and winged dispersers, living in a cooperative colony that marks the start of termite eusociality, still without soldier castes.
    "ophthalmosaurus_icenicus>platypterygius_australis": (["live_birth", "teeth"], ["pursuit_hunting"], [], []),  # A toothed late ichthyosaur with broad flippers hunting fish, turtles and birds.
    "mosasaurus_hoffmannii>platecarpus_tympaniticus": (["tail_fin", "live_birth"], ["pursuit_hunting"], [], []),  # A sleek mosasaur with a big tail fluke and preserved fish in its gut, a fast open-water hunter.
    "mosasaurus_hoffmannii>clidastes_propython": (["live_birth", "keratin_scales"], ["active_predation"], [], []),  # A small slender mosasaur with a small tail fin, swimming with eel-like waves after prey.
    "mosasaurus_hoffmannii>globidens_dakotensis": (["teeth", "live_birth"], ["foraging"], [], []),  # A mosasaur with blunt knob teeth crushing clams gathered from the sea floor.
    "mosasaurus_hoffmannii>plotosaurus_bennisoni": (["tail_fin", "live_birth"], ["pursuit_hunting"], [], []),  # The most fish-like mosasaur with a big crescent fluke, built for fast pursuit in the open ocean.
    "mosasaurus_hoffmannii>tethysaurus_nopcsai": (["tail_fin", "keratin_scales"], ["active_predation"], [], []),  # A small basal mosasaur with a small tail fluke and long limbs, an agile fish-eater.
    "mosasaurus_hoffmannii>dallasaurus_turneri": (["digits", "weight_bearing_girdles"], ["active_predation"], [], []),  # A tiny semi-aquatic mosasaur with leg-like limbs that could still crawl onto shore, hunting small coastal prey.
    "najash_rionegrina>haasiophis_terrasanctus": (["keratin_scales", "digits"], ["ambush_hunting"], [], []),  # A small marine snake that kept tiny hind feet with toes, catching prey with a wide-gaped skull.
    "sinodelphys_szalayi>eomaia_scansoria": (["fur_and_glands", "differentiated_teeth"], ["nocturnal_refuge"], [], []),  # A furry climbing eutherian with differentiated insectivore teeth; placenta is not assumed since it still had epipubic bones.
    "micraster_coranguinum>diadema_antillarum": (["spines", "water_vascular_system"], ["nocturnal_refuge"], [], ["aggregation"]),  # A long-spined reef urchin that grazes algae at night and shelters in groups by day, unlike the burrowing heart urchin.
    "uintacrinus_socialis>antedon_bifida": (["filter_apparatus", "regeneration_node"], ["autotomy"], [], []),  # A feather star that strains plankton with pinnuled arms and sheds and regrows arms when attacked.
    "antedon_bifida>metacrinus_rotundus": (["filter_apparatus", "water_vascular_system"], ["facing_current"], [], []),  # A stalked crinoid anchored by cirri, tilting its arm crown into the current to filter food.
    "ceratodus_sturii>protopterus_annectens": (["lungs", "urea_cycle"], ["mucus_cocoon"], ["aestivation"], []),  # The African lungfish gulps air, switches to urea and aestivates in a mucus cocoon when its swamp dries.
    "mongolarachne_jurassica>mastophora_hutchinsoni": (["book_lungs", "venom_glands"], ["hiding"], ["mimicry"], []),  # The bolas spider sits motionless by day looking like a bird dropping, a new mimicry hallmark.
    "pollicipes_pollicipes>lepas_anatifera": (["filter_apparatus", "hermaphroditism"], ["rafting"], [], []),  # A pelagic goose barnacle that lives hanging from drifting flotsam.
    "rosamygale_grauvogeli>atypus_affinis": (["book_lungs", "venom_glands"], ["ambush_hunting"], [], ["tube_building"]),  # A purse-web spider that waits in its silk tube and strikes through the wall at passing prey.
    "mastophora_hutchinsoni>hogna_carolinensis": (["venom_glands", "book_lungs"], ["active_predation"], [], ["egg_guarding"]),  # A webless wolf spider running down prey on open ground; females carry their egg sac and spiderlings.
    "mastophora_hutchinsoni>agelena_labyrinthica": (["venom_glands", "book_lungs"], ["silk_traps"], [], ["silk_shelters"]),  # A funnel-weaver catching insects on a sheet web and waiting in a silk funnel retreat.
    "mastophora_hutchinsoni>deinopis_subrufa": (["venom_glands", "book_lungs"], ["silk_traps"], [], ["nocturnal_refuge"]),  # A net-casting spider that hangs like a twig by day and at night throws a silk net over passing insects.
    "mastophora_hutchinsoni>scytodes_thoracica": (["venom_glands", "chemical_spray"], ["stalking"], [], ["egg_guarding"]),  # A spitting spider that creeps up and sprays venomous glue; females carry the egg sac in their jaws.
    "titanomyrma_gigantea>cyphomyrmex_rimosus": (["mandibles", "chemoreceptors"], ["fungus_farming"], [], ["nest_sanitation"]),  # A tiny attine ant manuring a fungus garden and keeping it clean of waste.
    "didelphodon_vorax>proborhyaena_gigantea": (["differentiated_teeth", "fur_and_glands"], ["ambush_hunting"], [], []),  # A bear-sized hypercarnivorous sparassodont with specialised killing teeth; no pouch assumed.
    "arsinoitherium_zitteli>titanohyrax_ultimus": (["hindgut_fermentation", "cusped_molars"], ["plant_feeding"], [], []),  # Hyraxes are hindgut-fermenting leaf chewers with ridged cheek teeth.
    "pezosiren_portelli>halitherium_schinzii": (["hindgut_fermentation", "diving_reflex"], ["plant_feeding"], ["flippers"], []),  # Halitherium dug seagrass with tusks and swam on paddle flippers, its hind legs lost.
    "pezosiren_portelli>protosiren_fraasi": (["hindgut_fermentation", "diving_reflex"], ["plant_feeding"], ["flippers"], []),  # Protosiren grazed seagrass and swam with tail and paddle-like forelimbs.
    "pezosiren_portelli>sobrarbesiren_cardieli": (["hindgut_fermentation", "diving_reflex"], ["plant_feeding"], [], []),  # Sobrarbesiren was a heavy seagrass grazer that still walked and swam.
    "pezosiren_portelli>prorastomus_sirenoides": (["hindgut_fermentation", "cusped_molars"], ["plant_feeding"], [], []),  # Prorastomus was a four-legged wading plant eater of swamps.
    "moeritherium_lyonsi>eritherium_azzouzorum": (["cusped_molars", "differentiated_teeth"], ["plant_feeding"], [], []),  # Eritherium was a tiny leaf-chewing proboscidean with low-crowned cheek teeth.
    "moeritherium_lyonsi>phosphatherium_escuilliei": (["cusped_molars", "hindgut_fermentation"], ["plant_feeding"], [], []),  # Phosphatherium sheared leaves with crested cheek teeth.
    "moeritherium_lyonsi>daouitherium_rebouli": (["cusped_molars", "hindgut_fermentation"], ["plant_feeding"], [], []),  # Daouitherium chopped leaves with crested molars as a large early browser.
    "moeritherium_lyonsi>numidotherium_koholense": (["tusks", "hindgut_fermentation"], ["plant_feeding"], [], []),  # Numidotherium browsed with short tusk-like incisors and a flexible snout.
    "moeritherium_lyonsi>barytherium_grave": (["tusks", "hindgut_fermentation"], ["plant_feeding"], [], []),  # Barytherium was a heavy semi-aquatic browser with two pairs of tusk-like incisors.
    "icaronycteris_index>onychonycteris_finneyi": (["large_brain", "neocortex"], ["active_predation"], [], []),  # Onychonycteris was an insect-eating bat that climbed and hung with clawed fingers.
    "darwinius_masillae>archicebus_achilles": (["large_brain", "neocortex"], ["active_predation"], [], []),  # Archicebus was a tiny day-active insect hunter with big forward-facing eyes.
    "darwinius_masillae>eosimias_sinensis": (["large_brain", "neocortex"], ["omnivory_node"], [], []),  # Eosimias was a tiny arboreal primate eating insects and plant food.
    "eurotamandua_joresi>eomanis_waldi": (["neocortex", "fur_and_glands"], ["omnivory_node"], ["keratin_scales"], ["rolling_up"]),  # Eomanis was the first pangolin covered in overlapping keratin scales.
    "eurotamandua_joresi>patriomanis_americana": (["keratin_scales", "neocortex"], ["rolling_up"], [], []),  # Patriomanis was a scaly tree-climbing ant and termite eater.
    "archaeotherium_mortoni>diacodexis_pakistanensis": (["cusped_molars", "upright_stance"], ["omnivory_node"], [], []),  # Diacodexis was a long-legged early artiodactyl eating leaves, fruit and insects.
    "archaeotherium_mortoni>protylopus_petersoni": (["hooves", "cusped_molars"], ["plant_feeding"], [], []),  # Protylopus was a small hoofed forest browser, the first camel.
    "protylopus_petersoni>poebrotherium_wilsoni": (["hooves", "rumen"], ["plant_feeding"], [], []),  # Poebrotherium was a slender cud-chewing camel running on open plains.
    "protylopus_petersoni>oxydactylus_longipes": (["hooves", "rumen"], ["plant_feeding"], ["high_blood_pressure"], []),  # Oxydactylus was a long-necked, long-legged hoofed camel browsing treetops.
    "archaeotherium_mortoni>archaeomeryx_optatus": (["cusped_molars", "hooves"], ["plant_feeding"], ["rumen"], []),  # Archaeomeryx was the first ruminant, with the beginnings of a fermenting stomach.
    "paraceratherium_transouralicum>metamynodon_planifrons": (["hindgut_fermentation", "cusped_molars"], ["plant_feeding"], [], []),  # Metamynodon was a hippo-like amphibious rhinocerotoid plant eater.
    "pakicetus_attocki>remingtonocetus_harudiensis": (["diving_reflex", "myoglobin_stores"], ["active_predation"], [], []),  # Remingtonocetus hunted fish in shallow coastal water, paddling with its feet.
    "pakicetus_attocki>protocetus_atavus": (["diving_reflex", "myoglobin_stores"], ["pursuit_hunting"], ["flippers"], []),  # Protocetus was a streamlined fish-hunter with paddle-like front limbs.
    "pakicetus_attocki>maiacetus_inuus": (["diving_reflex", "myoglobin_stores"], ["active_predation"], [], []),  # Maiacetus hunted fish at sea but still came ashore, probably to give birth.
    "pakicetus_attocki>georgiacetus_vogtlensis": (["diving_reflex", "myoglobin_stores"], ["active_predation"], [], []),  # Georgiacetus was a large marine whale taking big fish and turtles.
    "hoplophoneus_primaevus>hesperocyon_gregarius": (["cusped_molars", "differentiated_teeth"], ["omnivory_node"], [], []),  # Hesperocyon was a small early canid eating rodents, invertebrates and fruit.
    "hesperocyon_gregarius>enaliarctos_mealsi": (["diving_reflex", "myoglobin_stores"], ["pursuit_hunting"], ["flippers"], []),  # Enaliarctos turned its limbs into webbed flippers to chase fish.
    "pakicetus_attocki>simocetus_rayi": (["diving_reflex", "blowhole"], ["active_predation"], ["echolocating_ears"], []),  # Simocetus, the oldest toothed whale, already had skull features for echolocation.
    "pakicetus_attocki>mystacodon_selenensis": (["diving_reflex", "flippers"], ["foraging"], ["blowhole"], []),  # Mystacodon was a fully marine early mysticete suction-feeding near the sea floor.
    "mystacodon_selenensis>janjucetus_hunderi": (["blowhole", "diving_reflex"], ["active_predation"], [], []),  # Janjucetus was a big-eyed toothed mysticete that gripped and tore large prey.
    "mystacodon_selenensis>llanocetus_denticrenatus": (["diving_reflex", "blowhole"], ["active_predation"], ["blubber"], []),  # Llanocetus was a giant Antarctic toothed mysticete slicing flesh in cold seas.
    "mystacodon_selenensis>coronodon_havensteini": (["blowhole", "diving_reflex"], ["foraging"], ["filter_apparatus"], []),  # Coronodon's packed many-pointed teeth may have sieved small prey.
    "mystacodon_selenensis>aetiocetus_weltoni": (["blowhole", "diving_reflex"], ["foraging"], ["baleen_plates"], []),  # Aetiocetus combined teeth with the first baleen plates.
    "mystacodon_selenensis>mammalodon_colliveri": (["blowhole", "diving_reflex"], ["foraging"], [], []),  # Mammalodon sucked small animals off the sea floor.
    "confuciusornis_sanctus>palaeotis_weigelti": (["feathers", "air_sacs"], ["omnivory_node"], [], []),  # Palaeotis was a flightless feathered ground bird, an early palaeognath.
    "kumimanu_biceae>waimanu_manneringi": (["diving_reflex", "myoglobin_stores"], ["pursuit_hunting"], [], []),  # Waimanu was already a flightless wing-propelled diver hunting at sea.
    "kumimanu_biceae>crossvallia_unienwillia": (["diving_reflex", "myoglobin_stores"], ["pursuit_hunting"], [], []),  # Crossvallia was a mid-sized Antarctic penguin still swimming partly by kicking.
    "kumimanu_biceae>palaeeudyptes_klekowskii": (["diving_reflex", "countercurrent_exchange"], ["pursuit_hunting"], [], []),  # Palaeeudyptes was a giant Antarctic flipper-swimming spear-billed hunter.
    "kumimanu_biceae>kairuku_waitaki": (["diving_reflex", "salt_glands"], ["pursuit_hunting"], [], []),  # Kairuku was a slender, fast-swimming giant penguin spearing fish.
    "physornis_fortis>paleopsilopterus_itaboraiensis": (["beak", "feathers"], ["active_predation"], [], []),  # Paleopsilopterus was a flightless hook-beaked forest predator.
    "clypeaster_aegyptiacus>dendraster_excentricus": (["water_vascular_system", "spines"], ["aggregation"], [], []),  # Dendraster sits half-buried in dense beds, catching particles with spines and tube feet.
    "lepas_anatifera>semibalanus_balanoides": (["exoskeleton", "filter_apparatus"], ["withdrawal"], [], []),  # Semibalanus is an acorn barnacle that seals its plates at low tide and filters plankton.
    "semibalanus_balanoides>chelonibia_testudinaria": (["filter_apparatus", "exoskeleton"], ["settling"], [], []),  # Chelonibia settles on turtles and other hosts and filters plankton.
    "semibalanus_balanoides>coronula_diadema": (["filter_apparatus", "chemoreceptors"], ["settling"], [], []),  # Coronula larvae settle on whales by chemical cues and filter plankton for life.
    "andinichthys_bolivianensis>hypostomus_plecostomus": (["dermal_armour", "spines"], ["egg_guarding"], [], []),  # Hypostomus is an armoured algae-scraping catfish whose males guard eggs.
    "hypostomus_plecostomus>clarias_batrachus": (["labyrinth_organ", "chemoreceptors"], ["land_excursions"], [], []),  # Clarias breathes air with an organ above the gills and wriggles over land.
    "hypostomus_plecostomus>silurus_glanis": (["chemoreceptors", "lateral_line_organ"], ["ambush_hunting"], [], ["nocturnal_refuge"]),  # Wels hunt at night by smell and vibration, lying up in deep holes by day.
    "hypostomus_plecostomus>synodontis_nigriventris": (["countershading", "spines"], ["nocturnal_refuge"], [], []),  # Synodontis swims belly-up with reversed countershading and squeaks with its spines.
    "megapiranha_paranensis>hypophthalmichthys_molitrix": (["filter_apparatus", "swim_bladder"], ["startle_escape"], [], ["seasonal_migration"]),  # Silver carp strain plankton with fused gill rakers, leap when startled and migrate upriver to spawn.
    "hypophthalmichthys_molitrix>ctenopharyngodon_idella": (["swim_bladder", "teeth"], ["plant_feeding"], [], []),  # Grass carp shred water plants with throat teeth and migrate to spawn in floods.
    "saniwa_ensidens>chamaeleo_caroliquarti": (["chromatophores", "camera_eyes"], ["ambush_hunting"], [], ["colour_signals"]),  # Chameleons are turret-eyed, colour-changing ambush hunters.
    "thylacosmilus_atrox>borhyaena_tuberata": (["differentiated_teeth", "cusped_molars"], ["active_predation"], [], []),  # Borhyaena was a bone-cracking wolf-sized sparassodont predator.
    "titanohyrax_ultimus>procavia_capensis": (["hindgut_fermentation", "cusped_molars"], ["basking"], [], ["latrines"]),  # Rock hyraxes are tusked fermenting browsers that bask in colonies and use latrines.
    "thalassocnus_natans>hapalops_elongatus": (["hindgut_fermentation", "fur_and_glands"], ["plant_feeding"], [], []),  # Hapalops was a small climbing ground sloth browsing leaves.
    "deinotherium_giganteum>stegodon_zdanskyi": (["tusks", "cusped_molars"], ["plant_feeding"], [], []),  # Stegodon was a huge tusked grinder of plants.
    "desmostylus_hesperus>orycteropus_afer": (["chemoreceptors", "fur_and_glands"], ["nocturnal_refuge"], [], ["burrow_systems"]),  # Aardvarks sniff out termites at night and dig burrows with powerful claws.
    "thoatherium_minusculum>astrapotherium_magnum": (["hindgut_fermentation", "cusped_molars"], ["plant_feeding"], [], []),  # Astrapotherium was a tusked hippo-sized plant eater of rivers and marshes.
    "aepycamelus_giraffinus>hemiauchenia_macrocephala": (["rumen", "cusped_molars"], ["plant_feeding"], [], []),  # Hemiauchenia was a cud-chewing llama-like camel of grassland and woods.
    "aepycamelus_giraffinus>camelops_hesternus": (["rumen", "loop_of_henle"], ["plant_feeding"], [], []),  # Camelops was a cud-chewing desert camel browsing shrubs and grasses.
    "sivatherium_giganteum>canthumeryx_sirtensis": (["rumen", "hooves"], ["plant_feeding"], [], []),  # Canthumeryx was an early ruminant giraffoid browser.
    "sivatherium_giganteum>discokeryx_xiezhi": (["rumen", "hooves"], ["plant_feeding"], [], ["head_butting"]),  # Discokeryx had a thick skull and elaborate neck joints for head-butting.
    "sivatherium_giganteum>prolibytherium_magnieri": (["rumen", "sex_hormones"], ["plant_feeding"], [], ["display_postures"]),  # Prolibytherium males carried huge flared ossicones for display.
    "sivatherium_giganteum>bohlinia_attica": (["rumen", "high_blood_pressure"], ["plant_feeding"], [], []),  # Bohlinia was a long-necked giraffid browsing treetops.
    "megacerops_coloradensis>dinohippus_mexicanus": (["hindgut_fermentation", "cusped_molars"], ["grass_grazing"], ["hooves"], ["herding"]),  # Dinohippus was a single-hoofed grassland grazer close to Equus.
    "dinohippus_mexicanus>hippidion_principale": (["hooves", "hindgut_fermentation"], ["grass_grazing"], [], []),  # Hippidion was a stocky single-hoofed Pampas grazer.
    "anisodon_grande>moropus_elatus": (["hindgut_fermentation", "cusped_molars"], ["plant_feeding"], [], []),  # Moropus was a large claw-footed browser of leaves.
    "anisodon_grande>ancylotherium_pentelicum": (["hindgut_fermentation", "cusped_molars"], ["plant_feeding"], [], []),  # Ancylotherium browsed tougher savanna plants with high-crowned teeth.
    "sivatherium_giganteum>eotragus_sansaniensis": (["rumen", "hooves"], ["plant_feeding"], ["horns"], []),  # Eotragus was the first bovid with permanent keratin-sheathed horns.
    "ursavus_elmensis>agriotherium_africanum": (["cusped_molars", "differentiated_teeth"], ["scavenging"], [], []),  # Agriotherium killed, scavenged and cracked bones as well as eating plants.
    "smilodon_gracilis>pseudaelurus_quadridentatus": (["retractable_claws", "differentiated_teeth"], ["stalking"], [], []),  # Pseudaelurus was a lithe early cat stalking prey with retractable claws.
    "smilodon_gracilis>megantereon_cultridens": (["retractable_claws", "differentiated_teeth"], ["ambush_hunting"], [], []),  # Megantereon ambushed and pinned large prey with strong forelimbs and sabre canines.
    "smilodon_gracilis>dinofelis_barlowi": (["retractable_claws", "differentiated_teeth"], ["ambush_hunting"], [], []),  # Dinofelis kept the cat toolkit of retractile claws and stabbing canines and ambushed grazers with powerful forelimbs.
    "enhydriodon_dikikae>megalictis_ferox": (["cusped_molars", "differentiated_teeth"], ["ambush_hunting"], [], []),  # Megalictis was a giant bone-crushing mustelid that likely ambushed large prey.
    "enhydriodon_dikikae>ekorus_ekakeran": (["differentiated_teeth", "upright_stance"], ["pursuit_hunting"], [], []),  # Ekorus evolved long, leopard-like legs for fast pursuit in woodland.
    "pachycrocuta_brevirostris>ictitherium_viverrinum": (["cusped_molars", "differentiated_teeth"], ["omnivory_node"], [], []),  # Ictitherium was a civet-like early hyena with grinding molars that ate small animals, insects and plants.
    "allodesmus_kernensis>puijila_darwini": (["digits", "fur_and_glands"], ["pursuit_hunting"], [], []),  # Puijila was an otter-like walking seal with webbed feet and fur that chased fish in Arctic lakes.
    "allodesmus_kernensis>imagotaria_downsi": (["flippers", "blubber"], ["pursuit_hunting"], [], []),  # Imagotaria was a sea-lion-shaped early walrus that chased fish with flippers.
    "allodesmus_kernensis>pontolis_magnus": (["flippers", "myoglobin_stores"], ["aggregation"], [], []),  # Pontolis was a giant flippered walrus that dived for food and likely hauled out in groups.
    "teleoceras_major>tapirus_polkensis": (["hindgut_fermentation", "hooves"], ["plant_feeding"], [], ["nocturnal_refuge"]),  # The dwarf tapir was a hindgut-fermenting forest browser, largely active at night.
    "squalodon_calvertensis>physeter_macrocephalus": (["echolocating_ears", "blowhole"], ["family_groups"], [], ["alloparenting"]),  # Sperm whales are deep-diving echolocators living in female family units that babysit each other's calves.
    "squalodon_calvertensis>eurhinodelphis_cocheuteuxi": (["echolocating_ears", "blowhole"], ["pursuit_hunting"], [], []),  # Eurhinodelphis was a sword-snouted echolocating dolphin that slashed at schooling fish.
    "squalodon_calvertensis>zygophyseter_varolai": (["echolocating_ears", "blowhole"], ["active_predation"], [], []),  # Zygophyseter was a raptorial sperm whale with a sonar spermaceti organ that seized large prey.
    "mystacodon_selenensis>cetotherium_rathkii": (["filter_apparatus", "blowhole"], ["foraging"], ["baleen_plates"], []),  # Cetotherium was a small baleen whale that suction-filtered prey from near the sea floor.
    "sivapithecus_indicus>oreopithecus_bambolii": (["cusped_molars", "digits"], ["plant_feeding"], [], []),  # Oreopithecus was a long-armed island ape with shearing molars for a leaf diet.
    "sivapithecus_indicus>dryopithecus_fontani": (["digits", "large_brain"], ["fruit_eating"], [], []),  # Dryopithecus was a careful climbing, fruit-eating early great ape.
    "australopithecus_afarensis>orrorin_tugenensis": (["bipedal_gait", "digits"], ["omnivory_node"], [], []),  # Orrorin was an early upright walker that still climbed and ate a mixed diet.
    "australopithecus_afarensis>australopithecus_africanus": (["bipedal_gait", "large_brain"], ["family_groups"], [], []),  # A. africanus walked upright with a slightly larger brain while keeping climbing arms.
    "australopithecus_afarensis>paranthropus_boisei": (["cusped_molars", "bipedal_gait"], ["plant_feeding"], [], []),  # Paranthropus boisei walked upright and had huge grinding molars for tough plant food such as grasses and sedges.
    "australopithecus_afarensis>homo_habilis": (["bipedal_gait", "prefrontal_cortex"], ["tool_use"], [], ["scavenging"]),  # Homo habilis made Oldowan stone tools and used them to butcher scavenged carcasses.
    "pelagornis_chilensis>garganornis_ballmanni": (["beak", "gizzard"], ["plant_feeding"], [], []),  # Garganornis was a giant flightless island goose that ate plants.
    "phorusrhacos_longissimus>titanis_walleri": (["beak", "bipedal_gait"], ["pursuit_hunting"], [], []),  # Titanis was a large hook-beaked terror bird that ran down prey.
    "gigantospongia_discoforma>euplectella_aspergillum": (["filter_apparatus", "osmoconformity"], ["settling"], [], []),  # Euplectella is a deep-sea glass sponge anchored in mud, filtering water through its lattice.
    "euplectella_aspergillum>clathrina_clathrus": (["filter_apparatus", "regeneration_node"], ["settling"], [], []),  # Clathrina is a small calcareous sponge that settles on shallow rocks and filters water.
    "ammodiscus_incertus>syringammina_fragilissima": ([], [], [], []),  # No candidates are available for this link.
    "tedania_ignis>chondrocladia_lyra": (["spines", "phagocytes"], ["ambush_hunting"], [], []),  # Chondrocladia snags passing crustaceans on hooked spines and engulfs them cell by cell.
    "chironex_fleckeri>aurelia_aurita": (["nerve_net", "planktonic_larvae"], ["aggregation"], [], []),  # Aurelia is a mild-stinging moon jelly that forms large coastal blooms.
    "chironex_fleckeri>pelagia_noctiluca": (["nerve_net", "bioluminescence"], ["vertical_migration"], [], []),  # Pelagia noctiluca is a bioluminescent open-ocean jelly that migrates vertically.
    "chironex_fleckeri>turritopsis_dohrnii": (["nerve_net", "regeneration_node"], ["settling"], [], []),  # Turritopsis can revert to a polyp that settles and regrows, reversing its life cycle.
    "chironex_fleckeri>hydra_vulgaris": (["nerve_net", "budding"], ["ambush_hunting"], ["regeneration_node"], []),  # Hydra is a budding freshwater polyp famous for regeneration that waits for prey with stinging tentacles.
    "physalia_physalis>velella_velella": (["nerve_net", "countershading"], ["aggregation"], [], []),  # Velella is a blue surface-drifting hydrozoan that occurs in vast wind-driven swarms.
    "physalia_physalis>praya_dubia": (["nerve_net", "bioluminescence"], ["ambush_hunting"], [], []),  # Praya is a long bioluminescent siphonophore fishing with a curtain of stinging tentacles.
    "cothonion_sympomatum>heliopora_coerulea": (["colonial_living", "budding"], ["reef_building"], [], []),  # Heliopora is a colonial blue coral that builds reef skeletons.
    "heliopora_coerulea>gorgonia_ventalina": (["colonial_living", "filter_apparatus"], ["facing_current"], [], []),  # Sea fans grow as colonies oriented across the current to filter plankton.
    "purple_sea_urchin>colobocentrotus_atratus": (["water_vascular_system", "spines"], ["facing_current"], [], []),  # The helmet urchin clings with tube feet and tiled spines on surf-battered rocks.
    "myxine_glutinosa>petromyzon_marinus": (["variable_receptors", "gill_salt_cells"], ["pheromones"], [], ["seasonal_migration"]),  # Sea lampreys osmoregulate between sea and river, find spawning streams by larval pheromones and migrate upriver.
    "helianthaster_rhenanus>asterias_rubens": (["water_vascular_system", "regeneration_node"], ["foraging"], [], []),  # Asterias crawls on tube feet over mussel beds and can regrow lost arms.
    "asterias_rubens>pisaster_ochraceus": (["water_vascular_system", "spines"], ["active_predation"], [], []),  # Pisaster is a spiny keystone predator prying open mussels with strong tube feet.
    "asterias_rubens>acanthaster_planci": (["water_vascular_system", "spines"], ["aggregation"], [], []),  # The crown-of-thorns is a many-armed spiny sea star that forms coral-eating outbreaks.
    "bohadschia_argus>scotoplanes_globosa": (["water_vascular_system", "osmoconformity"], ["aggregation"], [], []),  # Scotoplanes walks on leg-like tube feet in herds over deep-sea mud.
    "bohadschia_argus>enypniastes_eximia": (["water_vascular_system", "bioluminescence"], ["foraging"], [], []),  # Enypniastes is a swimming, bioluminescent deep-sea cucumber that grazes the sea floor.
    "bohadschia_argus>cucumaria_frondosa": (["water_vascular_system", "filter_apparatus"], ["facing_current"], [], []),  # Cucumaria spreads feathery tentacles into the current to catch plankton.
    "palaeocoma_egertoni>ophiocoma_wendtii": (["water_vascular_system", "regeneration_node"], ["nocturnal_refuge"], [], []),  # Ophiocoma wendtii hides in crevices by day, feeds at night and regrows lost arms.
    "ophiocoma_wendtii>gorgonocephalus_arcticus": (["water_vascular_system", "filter_apparatus"], ["facing_current"], [], []),  # The basket star spreads its branched arms into the night current to catch plankton.
    "aturia_ziczac>nautilus_pompilius": (["haemocyanin", "chemoreceptors"], ["vertical_migration"], [], []),  # Nautilus scents prey with many tentacles and migrates vertically on reef slopes.
    "nautilus_pompilius>allonautilus_scrobiculatus": (["haemocyanin", "chemoreceptors"], ["vertical_migration"], [], []),  # Allonautilus is a nautilus with a hairy shell that also scavenges by scent and migrates vertically.
    "mawsonia_gigas>latimeria_chalumnae": (["lobe_fins", "electroreceptors"], ["shelter_resting"], ["live_birth"], ["nocturnal_refuge"]),  # Latimeria has lobe fins and a rostral electroreceptor organ, rests in caves by day and bears live young.
    "salmo_salar>polypterus_senegalus": (["lungs", "dermal_armour"], ["nocturnal_refuge"], [], []),  # Polypterus keeps lungs and thick ganoid scales and hunts at night in swamps.
    "dermatophagoides_farinae>varroa_destructor": (["jointed_limbs", "chitin_cuticle"], ["chemical_signals"], [], []),  # Varroa is a flattened mite that finds bee brood by chemical cues.
    "architeuthis_dux>spirula_spirula": (["chromatophores", "bioluminescence"], ["vertical_migration"], [], []),  # Spirula has a gas-filled internal shell, a light organ and migrates vertically.
    "syllipsimopodi_bideni>vampyroteuthis_infernalis": (["bioluminescence", "haemocyanin"], ["quiescence"], [], []),  # Vampyroteuthis is a low-metabolism bioluminescent drifter of oxygen-poor depths.
    "waptia_fieldensis>calanus_finmarchicus": (["diapause", "filter_apparatus"], ["vertical_migration"], [], []),  # Calanus filters diatoms, migrates vertically and overwinters in deep diapause.
    "calanus_finmarchicus>lernaea_cyprinacea": (["planktonic_larvae", "chemoreceptors"], ["taxis"], [], []),  # Lernaea's free-swimming larvae locate a fish host, where the female anchors and becomes a worm-like parasite.
    "calanus_finmarchicus>pennella_balaenopterae": (["planktonic_larvae", "chemoreceptors"], ["taxis"], [], []),  # Pennella's larvae home in on a whale host, where the female buries her head in the blubber.
    "enteroctopus_dofleini>opisthoteuthis_californiana": (["three_hearts", "camera_eyes"], ["foraging"], [], []),  # Opisthoteuthis is a webbed cirrate octopus that settles on the deep sea floor to forage.
    "enteroctopus_dofleini>tremoctopus_violaceus": (["chromatophores", "ink_cloud"], ["tool_use"], [], []),  # Tremoctopus females have an iridescent web and wield torn man o' war tentacles as weapons.
    "enteroctopus_dofleini>argonauta_argo": (["three_hearts", "chromatophores"], ["egg_guarding"], [], []),  # Argonaut females secrete a floating egg case they brood their eggs in.
    "enteroctopus_dofleini>thaumoctopus_mimicus": (["chromatophores", "camera_eyes"], ["display_postures"], ["batesian_mimicry"], []),  # The mimic octopus impersonates venomous animals with colour and postures.
    "semibalanus_balanoides>anelasma_squalicola": (["planktonic_larvae", "hermaphroditism"], ["settling"], [], []),  # Anelasma is a hermaphrodite barnacle whose larvae settle on deep-sea sharks and root into their flesh.
    "anelasma_squalicola>sacculina_carcini": (["planktonic_larvae", "chemoreceptors"], ["settling"], [], []),  # Sacculina's larva settles on a young crab and invades it as a web of root-like threads.
    "anelasma_squalicola>trypetesa_lampas": (["filter_apparatus"], ["rock_boring"], [], []),  # Trypetesa dissolves burrows in whelk shells and filters plankton.
    "hypostomus_plecostomus>vandellia_cirrhosa": (["chemoreceptors", "gills"], ["taxis"], [], []),  # The candiru follows gill-water scent into a host's gill chamber.
    "vandellia_cirrhosa>malapterurus_electricus": (["electroreceptors", "lateral_line_organ"], ["nocturnal_refuge"], ["electric_organs"], []),  # The electric catfish is nocturnal and stuns prey with a body-wrapping electric organ.
    "hypophthalmichthys_molitrix>carassius_auratus": (["swim_bladder", "lateral_line_organ"], ["omnivory_node"], [], []),  # Goldfish are hardy omnivorous carp relatives.
    "carassius_auratus>cyprinus_carpio": (["chemoreceptors", "swim_bladder"], ["foraging"], [], []),  # Common carp use barbels to sort food from bottom mud.
    "carassius_auratus>misgurnus_anguillicaudatus": (["chemoreceptors", "lateral_line_organ"], ["burrowing_escape"], [], []),  # The pond loach uses whiskers and burrows into mud.
    "carassius_auratus>rhodeus_ocellatus": (["lateral_line_organ", "swim_bladder"], ["egg_sites"], [], ["colour_signals"]),  # Bitterling females lay eggs inside mussels and males show bright nuptial colours.
    "carassius_auratus>catostomus_commersonii": (["chemoreceptors", "lateral_line_organ"], ["foraging"], [], ["seasonal_migration"]),  # White suckers vacuum the bottom and make spring spawning runs upstream.
    "cathedral_termite>periplaneta_americana": (["compound_eyes", "insect_wings"], ["nocturnal_refuge"], [], ["startle_escape"]),  # The American cockroach is a winged nocturnal scavenger famed for lightning escape runs.
    "cathedral_termite>cryptocercus_punctulatus": (["mandibles", "chitin_cuticle"], ["family_groups"], [], ["feeding_young"]),  # Cryptocercus chews rotting wood in family groups and feeds its young gut fluids carrying wood-digesting symbionts.
    "arachnocampa_luminosa>cochliomyia_hominivorax": (["complete_metamorphosis", "compound_eyes"], ["egg_sites"], [], []),  # Screwworm females lay eggs in wounds where larvae eat living flesh.
    "pleurosaurus_goldfussi>sphenodon_punctatus": (["keratin_scales", "temperature_sex"], ["nocturnal_refuge"], ["pineal_clock"], []),  # The tuatara is a nocturnal reptile with temperature sex determination and a parietal eye.
    "phrynosoma_cornutum>gekko_gecko": (["keratin_scales", "eardrums"], ["vocal_communication"], [], ["autotomy"]),  # Tokay geckos bark loudly and can shed their tails.
    "phrynosoma_cornutum>draco_volans": (["gliding", "keratin_scales"], ["territoriality"], [], ["colour_signals"]),  # Draco glides on rib-supported patagia and flashes a coloured dewlap at rivals.
    "phrynosoma_cornutum>varanus_priscus": (["venom_glands", "teeth"], ["active_predation"], [], ["ambush_hunting"]),  # Megalania was a giant monitor with serrated teeth and likely oral venom glands, an ambush predator of large prey.
    "phrynosoma_cornutum>ouroborus_cataphractus": (["osteoderms", "live_birth"], ["shelter_resting"], [], ["family_groups"]),  # The armadillo girdled lizard is bony-scaled and live-bearing, shelters in rock crevices, and lives in family groups.
    "green_iguana>brookesia_micra": (["camera_eyes", "keratin_scales"], ["freezing"], [], ["playing_dead"]),  # The tiny leaf chameleon relies on independently moving eyes, freezes among leaf litter and feigns death when touched.
    "phrynosoma_cornutum>amphisbaena_alba": (["keratin_scales", "chemoreceptors"], ["burrow_systems"], [], ["burrowing_escape"]),  # The worm lizard is a ringed-scale burrower that finds prey by smell underground.
    "red_kangaroo>didelphis_marsupialis": (["pouch", "fur_and_glands"], ["omnivory_node"], [], ["playing_dead"]),  # The common opossum is a pouched omnivore known for feigning death.
    "red_kangaroo>dromiciops_gliroides": (["pouch", "torpor"], ["nocturnal_refuge"], ["hibernation_node"], ["nesting"]),  # The monito del monte is a nocturnal pouched marsupial that hibernates in moss nests.
    "megatherium_americanum>mylodon_darwinii": (["hindgut_fermentation", "fur_and_glands"], ["plant_feeding"], ["osteoderms"], ["shelter_resting"]),  # Mylodon was a shaggy herbivorous ground sloth with dermal ossicles, known from cave shelters.
    "megatherium_americanum>glossotherium_robustum": (["hindgut_fermentation", "fur_and_glands"], ["plant_feeding"], ["osteoderms"], ["burrow_systems"]),  # Glossotherium was a grazing mylodontid with dermal ossicles, linked to giant palaeoburrows.
    "megatherium_americanum>scelidotherium_leptocephalum": (["hindgut_fermentation", "fur_and_glands"], ["plant_feeding"], ["osteoderms"], []),  # Scelidotherium was a long-snouted ground sloth with dermal ossicles, likely a burrow digger.
    "glyptodon_clavipes>tolypeutes_matacus": (["osteoderms", "chemoreceptors"], ["active_predation"], [], ["rolling_up"]),  # The three-banded armadillo is an armoured insect-eater that rolls into a complete ball.
    "glyptodon_clavipes>dasypus_novemcinctus": (["osteoderms", "chemoreceptors"], ["burrow_systems"], [], ["burrow_nests"]),  # The nine-banded armadillo is an armoured, smell-guided digger that raises young in burrows.
    "american_manatee>dugong_dugon": (["flippers", "hindgut_fermentation"], ["plant_feeding"], [], []),  # The dugong is a seagrass-grazing sirenian whose males grow incisor tusks.
    "american_manatee>hydrodamalis_gigas": (["flippers", "hindgut_fermentation"], ["plant_feeding"], ["blubber"], ["family_groups"]),  # Steller's sea cow was a giant kelp-eating sirenian with thick blubber, living in groups.
    "american_manatee>trichechus_inunguis": (["flippers", "hindgut_fermentation"], ["plant_feeding"], [], ["seasonal_migration"]),  # The Amazonian manatee grazes aquatic plants and moves with the seasonal floods.
    "deinotherium_giganteum>mammut_americanum": (["tusks", "hindgut_fermentation"], ["plant_feeding"], [], []),  # The mastodon was a tusked browsing proboscidean of forests and wetlands.
    "mammut_americanum>palaeoloxodon_namadicus": (["tusks", "hindgut_fermentation"], ["herding"], [], []),  # Palaeoloxodon was a giant tusked elephant feeding on plants in groups.
    "mammut_americanum>elephas_maximus": (["tusks", "large_brain"], ["matriarchs"], [], ["infrasound"]),  # Asian elephants live in matriarch-led herds and communicate with infrasound.
    "mammut_americanum>loxodonta_cyclotis": (["tusks", "large_brain"], ["matriarchs"], [], ["infrasound"]),  # Forest elephants live in matriarchal family groups and use infrasonic calls.
    "orycteropus_afer>elephantulus_myurus": (["chemoreceptors", "fur_and_glands"], ["active_predation"], [], ["pair_bonds"]),  # The rock elephant shrew is a small insectivore living in monogamous territorial pairs.
    "desmodus_rotundus>pteropus_vampyrus": (["camera_eyes", "fur_and_glands"], ["fruit_eating"], [], ["communal_roosts"]),  # The large flying fox navigates by sight, eats fruit and roosts in big camps.
    "desmodus_rotundus>rhinolophus_ferrumequinum": (["echolocating_ears", "fur_and_glands"], ["hanging_roost"], ["hibernation_node"], []),  # The greater horseshoe bat echolocates with a nose-leaf and hibernates in caves.
    "megatherium_americanum>myrmecophaga_tridactyla": (["chemoreceptors", "fur_and_glands"], ["active_predation"], [], []),  # The giant anteater finds ant and termite nests by smell and laps up insects.
    "mandrillus_sphinx>carlito_syrichta": (["camera_eyes", "fur_and_glands"], ["nocturnal_refuge"], [], ["ambush_hunting"]),  # The Philippine tarsier is a huge-eyed nocturnal primate that leaps on insect prey.
    "mandrillus_sphinx>macaca_fuscata": (["neocortex", "fur_and_glands"], ["social_hierarchy"], [], ["traditions"]),  # Japanese macaques live in ranked troops famous for cultural traditions like food washing.
    "mandrillus_sphinx>hylobates_lar": (["neocortex", "large_brain"], ["pair_bonds"], [], ["duets"]),  # Lar gibbons live in pair-bonded families and sing duets.
    "mandrillus_sphinx>cebuella_pygmaea": (["neocortex", "fur_and_glands"], ["family_groups"], [], ["cooperative_breeding"]),  # Pygmy marmosets live in family groups where helpers carry the twins.
    "elephantulus_myurus>chrysochloris_asiatica": (["fur_and_glands", "torpor"], ["burrow_systems"], [], []),  # The Cape golden mole is a blind burrower with iridescent fur that uses torpor.
    "chrysochloris_asiatica>tenrec_ecaudatus": (["spines", "fur_and_glands"], ["omnivory_node"], ["hibernation_node"], ["threat_display"]),  # The common tenrec is a spiny omnivore that hibernates and raises its crest in threat.
    "smutsia_gigantea>manis_palaeojavanica": (["keratin_scales", "chemoreceptors"], ["rolling_up"], [], []),  # The giant Javan pangolin was a scaled ant-eater that defended itself by rolling up.
    "white_tailed_deer>hydropotes_inermis": (["hooves", "rumen"], ["plant_feeding"], [], ["territoriality"]),  # The antlerless water deer has tusk-like canines and holds territories.
    "white_tailed_deer>okapia_johnstoni": (["hooves", "rumen"], ["plant_feeding"], [], ["infrasound"]),  # The okapi is a solitary forest browsing ruminant that communicates by infrasound.
    "dinohippus_mexicanus>equus_przewalskii": (["hooves", "hindgut_fermentation"], ["grass_grazing"], [], ["harems"]),  # Przewalski's horse is a single-toed grazer living in stallion-led harems.
    "elasmotherium_sibiricum>ceratotherium_simum": (["horns", "hindgut_fermentation"], ["grass_grazing"], [], ["latrines"]),  # The white rhino is a horned grazer that uses dung middens.
    "elasmotherium_sibiricum>rhinoceros_unicornis": (["horns", "hindgut_fermentation"], ["mud_wallowing"], [], ["latrines"]),  # The Indian rhino wallows, uses dung latrines and fights with tusk-like lower incisors.
    "elasmotherium_sibiricum>dicerorhinus_sumatrensis": (["horns", "fur_and_glands"], ["mud_wallowing"], [], []),  # The Sumatran rhino is a hairy two-horned browser that wallows in mud.
    "mandrillus_sphinx>microcebus_berthae": (["torpor", "fur_and_glands"], ["nocturnal_refuge"], [], ["shelter_resting"]),  # Madame Berthe's mouse lemur is a tiny nocturnal primate that uses torpor and sleeps in tree holes.
    "microcebus_berthae>lemur_catta": (["neocortex", "fur_and_glands"], ["social_hierarchy"], [], ["basking"]),  # Ring-tailed lemurs live in female-dominated troops and sunbathe in the morning.
    "microcebus_berthae>daubentonia_madagascariensis": (["eardrums", "teeth"], ["nocturnal_refuge"], [], ["sleeping_nests"]),  # The aye-aye listens for grubs with large ears, gnaws with ever-growing incisors and builds nests.
    "microcebus_berthae>prolemur_simus": (["detox_liver", "fur_and_glands"], ["plant_feeding"], [], []),  # The greater bamboo lemur eats cyanide-rich bamboo and must detoxify it.
    "microcebus_berthae>archaeolemur_majori": (["differentiated_teeth", "fur_and_glands"], ["omnivory_node"], [], []),  # Archaeolemur was a terrestrial, monkey-like omnivorous lemur with specialised teeth.
    "microcebus_berthae>palaeopropithecus_ingens": (["hindgut_fermentation", "fur_and_glands"], ["plant_feeding"], [], []),  # Palaeopropithecus was a large suspensory leaf-eating sloth lemur.
    "microcebus_berthae>megaladapis_edwardsi": (["hindgut_fermentation", "fur_and_glands"], ["plant_feeding"], [], []),  # Megaladapis was a giant koala-like leaf-eating lemur.
    "microcebus_berthae>archaeoindris_fontoynontii": (["hindgut_fermentation", "fur_and_glands"], ["plant_feeding"], [], []),  # Archaeoindris was a gorilla-sized, mostly ground-dwelling leaf-eating lemur.
    "bison_priscus>bos_primigenius": (["horns", "rumen"], ["herding"], [], []),  # The aurochs was a horned, herd-living ruminant grazer.
    "bison_priscus>ovis_canadensis": (["horns", "rumen"], ["head_butting"], [], ["altitudinal_migration"]),  # Bighorn rams clash horns, and herds move up and down mountains with the seasons.
    "lion>homotherium_latidens": (["teeth", "differentiated_teeth"], ["pack_hunting"], [], []),  # Homotherium was a scimitar-toothed cat thought to hunt large prey in groups.
    "giant_otter>gulo_gulo": (["fur_and_glands", "differentiated_teeth"], ["scavenging"], [], ["food_caching"]),  # The wolverine is a thick-furred scavenger-predator that caches food in snow.
    "giant_otter>meles_meles": (["fur_and_glands", "differentiated_teeth"], ["burrow_systems"], [], ["latrines"]),  # The European badger digs large setts and uses communal latrines.
    "allodesmus_kernensis>odobenus_rosmarus": (["blubber", "flippers"], ["foraging"], ["tusks"], []),  # The walrus is a blubbery pinniped that forages for clams on the sea floor and grows tusks.
    "odobenus_rosmarus>zalophus_californianus": (["flippers", "blubber"], ["pursuit_hunting"], [], ["territoriality"]),  # California sea lions chase fish in open water and males defend breeding territories.
    "odobenus_rosmarus>arctocephalus_pusillus": (["flippers", "diving_reflex"], ["pursuit_hunting"], [], ["harems"]),  # The Cape fur seal has dense fur, hunts fish and breeds in harems.
    "odobenus_rosmarus>mirounga_leonina": (["blubber", "diving_reflex"], ["harems"], ["myoglobin_stores"], []),  # Southern elephant seals are extreme deep divers with huge myoglobin stores and harem breeding.
    "odobenus_rosmarus>leptonychotes_weddellii": (["blubber", "diving_reflex"], ["pursuit_hunting"], ["myoglobin_stores"], []),  # Weddell seals make long deep dives under Antarctic ice, powered by myoglobin-rich muscles.
    "odobenus_rosmarus>lobodon_carcinophaga": (["blubber", "flippers"], ["patch_foraging"], ["filter_apparatus"], []),  # The crabeater seal sieves krill through intricately lobed teeth.
    "tapirus_polkensis>tapirus_indicus": (["hooves", "hindgut_fermentation"], ["plant_feeding"], [], []),  # The Malayan tapir is a large browsing hindgut fermenter of tropical forest.
    "balaenoptera_musculus>eubalaena_glacialis": (["baleen_plates", "blubber"], ["seasonal_migration"], [], []),  # The North Atlantic right whale skims plankton with long baleen and migrates seasonally.
    "pan_troglodytes>pan_paniscus": (["prefrontal_cortex", "neocortex"], ["fission_fusion"], [], []),  # Bonobos are large-brained apes living in fission-fusion communities.
    "pan_troglodytes>gorilla_gorilla": (["prefrontal_cortex", "hindgut_fermentation"], ["harems"], [], []),  # Western gorillas live in silverback-led groups and ferment a leafy diet.
    "pan_troglodytes>gigantopithecus_blacki": (["cusped_molars", "large_brain"], ["plant_feeding"], [], []),  # Gigantopithecus was a giant ape with massive grinding molars for tough plant food.
    "australopithecus_afarensis>paranthropus_robustus": (["bipedal_gait", "cusped_molars"], ["plant_feeding"], [], []),  # Paranthropus was a bipedal hominin with huge crushing molars for tough plant food.
    "paranthropus_robustus>homo_erectus": (["bipedal_gait", "sweat_glands"], ["tool_use"], [], ["traditions"]),  # Homo erectus was a long-legged sweating walker that carried on the Acheulean handaxe tradition.
    "paranthropus_robustus>homo_heidelbergensis": (["bipedal_gait", "prefrontal_cortex"], ["tool_use"], [], ["pack_hunting"]),  # Homo heidelbergensis was a large-brained toolmaker that hunted big game cooperatively with spears.
    "paranthropus_robustus>homo_floresiensis": (["bipedal_gait", "differentiated_teeth"], ["tool_use"], [], []),  # Homo floresiensis was a small bipedal island hominin that made stone tools.
    "paranthropus_robustus>homo_naledi": (["bipedal_gait", "differentiated_teeth"], ["omnivory_node"], [], []),  # Homo naledi was a small-brained bipedal hominin known from South African caves.
    "casuarius_casuarius>dromaius_novaehollandiae": (["feathers", "air_sacs"], ["incubation"], [], ["nomadic_herds"]),  # Emu males incubate the eggs, and emus wander long distances following the rains.
    "dinornis_robustus>rhea_americana": (["feathers", "gizzard"], ["incubation"], [], ["herding"]),  # Rhea males incubate clutches from several females, and rheas live in flocks.
    "struthio_camelus>pachystruthio_dmanisensis": (["feathers", "gizzard"], ["plant_feeding"], [], []),  # Pachystruthio was a giant flightless ostrich grinding plant food with a gizzard.
    "dinornis_robustus>eudromia_elegans": (["feathers", "gizzard"], ["incubation"], ["feathered_wings"], ["hiding"]),  # The elegant crested tinamou, unlike wingless moa, has flight wings; males incubate and birds hide in cover.
    "hieraaetus_moorei>stephanoaetus_mahery": (["feathered_wings", "beak"], ["active_predation"], [], []),  # The Malagasy crowned eagle was a powerful forest raptor taking lemurs.
    "phorusrhacos_longissimus>cariama_cristata": (["beak", "feathers"], ["active_predation"], [], ["duets"]),  # The red-legged seriema can fly, unlike terror birds, hunts small animals and calls in duets.
    # --- the 18 modern teleosts (2026-12-27) ---
    "leptolepis_coryphaenoides>arapaima_gigas": (["lungs", "dermal_armour"], ["ambush_hunting"], [], ["nest_defence"]),  # gulps air at the surface; huge bony scales; both parents guard the brood
    "leptolepis_coryphaenoides>anguilla_anguilla": (["skin_breathing", "chemoreceptors"], ["land_excursions"], [], ["seasonal_migration"]),  # breathes through its skin to cross wet ground; migrates to the Sargasso Sea to spawn
    "leptolepis_coryphaenoides>esox_lucius": (["lateral_line_organ", "teeth"], ["ambush_hunting"], [], ["hiding"]),  # lies still in the weeds and strikes at what moves nearby
    "anguilla_anguilla>gymnothorax_javanicus": (["teeth", "chemoreceptors"], ["ambush_hunting"], [], ["cleaning_stations"]),  # hunts by smell from crevices; visits cleaner shrimp and wrasse
    "leptolepis_coryphaenoides>betta_splendens": (["labyrinth_organ", "structural_colour"], ["male_combat"], [], ["bubble_nests"]),  # breathes air in stagnant pools; males fight and build bubble nests
    "leptolepis_coryphaenoides>xiphias_gladius": (["countercurrent_exchange", "lateral_line_organ"], ["pursuit_hunting"], [], ["vertical_migration"]),  # warms its eyes and brain; rises at night from the deep
    "leptolepis_coryphaenoides>gadus_morhua": (["antifreeze_proteins", "lateral_line_organ"], ["schooling"], [], ["spawning_aggregations"]),  # cold-water schools gathering in huge numbers to spawn
    "xiphias_gladius>pleuronectes_platessa": (["chromatophores", "lateral_line_organ"], ["hiding"], [], ["burrowing_escape"]),  # changes colour to match the bottom and buries itself in sand
    "xiphias_gladius>sphyraena_barracuda": (["teeth", "lateral_line_organ"], ["pursuit_hunting"], [], ["stalking"]),  # lunging predator with fang-like teeth
    "leptolepis_coryphaenoides>pterophyllum_scalare": (["chromatophores", "lateral_line_organ"], ["pair_bonds"], [], ["egg_guarding"]),  # pairs stay together and guard their eggs and young
    "leptolepis_coryphaenoides>thunnus_thynnus": (["countercurrent_exchange", "lateral_line_organ"], ["schooling"], [], ["seasonal_migration"]),  # warm-bodied schools crossing oceans
    "leptolepis_coryphaenoides>arothron_hispidus": (["spines", "detox_liver"], ["threat_display"], [], ["hiding"]),  # inflates with spines raised; tetrodotoxin stored in its organs
    "arothron_hispidus>synanceia_verrucosa": (["venom_glands", "mimicry"], ["ambush_hunting"], [], []),  # a rock-like ambusher with venomous dorsal spines
    "leptolepis_coryphaenoides>periophthalmus_barbarus": (["skin_breathing", "paired_fins"], ["land_excursions"], [], ["burrow_nests"]),  # walks on mudflats on its fins and breathes through its skin; males dig burrows
    "leptolepis_coryphaenoides>regalecus_glesne": (["filter_apparatus", "lateral_line_organ"], ["vertical_migration"], [], []),  # a ribbon-bodied filter feeder of the open ocean
    "periophthalmus_barbarus>melanocetus_johnsonii": (["bioluminescence", "teeth"], ["ambush_hunting"], [], []),  # a glowing lure and a huge toothed mouth in the dark
    "periophthalmus_barbarus>hippocampus_kuda": (["dermal_armour", "chromatophores"], ["pair_bonds"], [], ["egg_guarding"]),  # bony rings for armour; pairs bond and the male broods the eggs
    "melanocetus_johnsonii>bolbometopon_muricatum": (["teeth", "tooth_replacement"], ["schooling"], [], ["patch_foraging"]),  # fused teeth form a beak, always replaced, for grazing coral in herds
}
