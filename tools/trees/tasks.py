#!/usr/bin/env python3
"""Gives every Functions (morphology.json) and Behaviors (ethology.json) item the moment a species
has to live through to acquire it (Progression/TreeTasks.cs): something its real counterpart evolved
it for, counted when it happens, never by sitting somewhere for some turns.

    "task": {"kind": "escape", "count": 3, "at": "water"}

  - the moment (kind): an attack, a kill, prey eaten, a foe poisoned or held; an attack lived
    through, a getaway, a fight with an equal, a close call (an attack lived through with under a
    quarter of its HP); poison or infection thrown off, food found again after going hungry, a
    bad wound rested off; a birth, a biowork built, a center settled; crossing between water and
    land, climbing onto a hill, reaching a new kind of ground; a special action used; most groups
    at once; another item (the one brings the other on at once); once: a group underground, on the
    seabed or on high ground, a group next to another of its species, a Behaviors item
  - no two items share a task (the tool refuses to write if they do): each has its own moment with
    its own place or way, so a species earns its items one by one, each by something different
  - where or how (at), checked as it happens (and for "groups", where those groups are): in water, fresh water, on land, in the cold, in dry
    country, on open plains, in forest, on high ground; at home or away from its territory; next
    to another of its groups; while starving; badly wounded; against a bigger animal; near some
    plants (grass, algae...) or some place (rivers, caves, volcanoes...) on or next to its tile
  - gills from getting away in water, lungs from finding food again in stagnant fresh water, live
    birth from giving birth in the cold, antifreeze from giving birth by an ice sheet, kidneys
    that save water from settling in the desert, siblicide from breeding while starving, pack
    hunting from howling, the rumen from finding food again among grasses...

KIND is how many of each a cost point is worth (an item's cost grows with its column and period:
4 for the first Ediacaran items, up to about 20), so the count is round(cost * per), smaller when
it has to happen somewhere (AT_FACTOR); at least 1. A moment a species can't have (prey for a
grazer, land for a sea creature) gives way to another in the game (TreeTasks.Kinds), and a place
it never reaches is dropped (the moment counts anywhere). The free root items (cost 0) have none.

Edits the two JSON files in place (they are hand-tuned, so build_trees.py isn't re-run); safe to
run again.   python3 tools/trees/tasks.py
"""

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "Assets" / "Resources" / "Data"

# moment: count per cost point (keep the names in step with TreeTasks.cs)
KIND = {
    # fights
    "attack": 0.5, "kill": 0.3, "eat": 0.4, "subdue": 0.3, "defend": 0.5, "escape": 0.4,
    "rival": 0.4, "close_call": 0.2,
    # the body pulling through
    "cure": 0.12, "famine": 0.2, "heal": 0.3,  # cure: only venom, stings and disease poison a group
    # life events
    "reproduce": 0.4, "build": 0.25, "found": 0.12, "action": 0.5, "use": 0.4, "groups": 0.0, "item": 0.0,
    # going places
    "cross": 0.5, "climb": 0.3, "range": 0.25,  # climb: each step up onto high ground
    # where its groups are, what it has (once is enough): a group underground, on the seabed or on
    # high ground; a group next to another of its species; a Behaviors item beyond the free roots
    "burrow": 0.0, "kin": 0.0, "behavior": 0.0,
    # having lived in both dim light and bright light: the count is the two
    "light": 0.0,
    # chosen moves (once is enough): groups in two opposite places ("span", what: two of SPAN),
    # a turn beside a hunter unattacked, a turn beside another kind of animal with no fight,
    # groups side by side, a homecoming from 4 tiles out, a poisonous meal (a plant it eats or prey)
    "span": 0.0, "unharmed": 0.0, "peace": 0.0, "flock": 0.0, "homing": 0.0,
    "toxic": 0.0, "toxic_plant": 0.0, "toxic_prey": 0.0,
    # defended food (once is enough), a plant it eats that is spiny, silica-rich or lime-hard (plant_defenses.json)
    # or, always as the other way to do it, an animal with that defense attacked or eaten
    "spiny": 0.0, "silica": 0.0, "calcium": 0.0,
}
SPAN = {"cold", "warm", "fresh", "salt", "shallow", "deep", "high", "low"}  # TreeTasks.SpanSides
ONCE = {"burrow", "kin", "behavior"}
AT_FACTOR = 0.6  # a moment that has to happen somewhere, or some way, is rarer
AT = {"water", "fresh", "land", "cold", "dry", "plains", "forest", "rough",
      "home", "away", "crowd", "hungry", "wounded", "bigger", "plants", "place"}
FIGHTS = {"attack", "kill", "eat", "subdue", "defend", "escape", "rival", "close_call",
          "unharmed", "peace", "toxic_prey", "spiny", "silica", "calcium"}  # the ones with a foe ("bigger"; for peace, the neighbour)

LAND_PLANTS = ["Early land plant", "Early vascular plant", "Rhyniophyte", "Zosterophyll", "Moss", "Liverwort", "Lycopsid", "Trimerophyte"]
ALGAE = ["Green alga", "Red alga", "Brown alga", "Alga", "Calcimicrobe", "Cyanobacteria"]  # TreeTasks.PlantKinds widens these to every algal and microbial group
TREES_LATE_PALAEOZOIC = ["Lycopsid", "Horsetail", "Tree fern", "Cordaitale", "Seed fern"]
FORESTS = ["BroadleafForest", "ConiferForest", "Jungle"]
CLIFFS = ["Mountain", "Mesa", "Canyon", "Karst", "Danxia", "WhiteCliffs"]

# item: kind | (kind, at) | (kind, "plants"/"place", [which]) | ("item"/"use", [which], or)
T = {
    # ================================================================ Functions (morphology)
    # nervous
    "nerve_cords": ("escape", "place", ["Seabed"]), "chemoreceptors": "kin", "cephalisation": ("eat", "place", ["Seabed"]), "ganglia": ("attack", "place", ["SaltWater", "FreshWater"]),  # chemoreceptors: smelling its own kind
    "compound_eyes": ("escape", "bigger"),                       # seeing the big one coming
    "dorsal_nerve_cord": ("attack", "place", ["Seabed"]), "giant_axons": ("escape", "wounded"),
    "three_part_brain": "kill", "camera_eyes": ("attack", "bigger"),
    "lateral_line_organ": ("eat", "place", ["FreshWater"]), "myelin": ("attack", "water"), "cerebellum": ("climb", "forest"),
    "electroreceptors": ("eat", "place", ["Lakebed", "Seabed"]), "pallium": ("rival", "fresh"), "eardrums": ("escape", "land"),  # pallium: remembering rivals and places in the shallows
    "large_brain": ("range", "land"),  # big brains cope with new, changing surroundings
    "neocortex": ("found", "forest"), "echolocating_ears": ("attack", "place", ["Cave", "Karst"]),  # neocortex: a flexible mind settles varied woodland
    "prefrontal_cortex": ("item", ["coalitions", "social_hierarchy", "tool_use"], "rival"),
    "electric_organs": ("subdue", "water"),
    "acute_vision": ("attack", "place", ["Plain", "Mountain"]),  # spotting prey from far off in open country and from crags
    # circulatory
    "pulsing_vessel": ("close_call", "place", ["SaltWater", "FreshWater"]), "open_circulation": ("defend", "place", ["Seabed"]), "closed_circulation": ("attack", "away"),
    "haemocyanin": ("eat", "cold"),                              # copper blood works in cold, thin water
    "haemoglobin": ("heal", "place", ["Wetland"]), "two_chambered_heart": ("rival", "water"), "three_hearts": ("kill", "place", ["SaltWater", "FreshWater"]),
    "capillaries": ("heal", "land"), "accessory_hearts": ("defend", "plants", ["Lycopsid", "Horsetail"]), "red_blood_cells": ("climb", "cold"),
    "hepatic_portal": ("famine", "place", ["SaltWater", "FreshWater"]), "three_chambered_heart": ("cross", "cold"), "blood_clotting": "close_call",  # hepatic portal: the liver stores the gut's food for lean times
    "four_chambered_heart": ("climb", "away"), "coronary_arteries": ("rival", "rough"),  # four_chambered_heart: sustained effort uphill far from home
    "countercurrent_exchange": ("eat", "place", ["IceSheet"]), "high_blood_pressure": ("climb", "place", ["Mountain"]),
    "diving_reflex": ("eat", "place", ["DeepSeabed"]), "myoglobin_stores": ("kill", "water"),
    # digestive
    "through_gut": "famine", "filter_apparatus": ("reproduce", "plants", ALGAE + ["Haptophyte alga", "Prasinophyte"]),
    "radula": ("famine", "plants", ALGAE), "mandibles": ("attack", "plants", ["Early land plant", "Moss"]),
    "gizzard": ("famine", "plants", LAND_PLANTS + ALGAE), "venom_glands": ("subdue", "bigger"), "jaws": "attack",
    "gastroliths": ("famine", "plants", ["Conifer", "Cycad", "Bennettitale", "Ginkgophyte"]),
    "acid_stomach": ("eat", "bigger"), "teeth": ("attack", "land"), "spiral_valve": ("eat", "water"),
    "crushing_jaws": ("eat", "place", ["Reef"]),  # cracking shellfish on the reef
    "tooth_replacement": ("attack", "wounded"),
    "hindgut_fermentation": ("famine", "plants", ["Seed fern", "Fern", "Horsetail", "Cordaitale", "Gigantopterid"]),
    "differentiated_teeth": ("range", "plants", ["Seed fern", "Cordaitale"]), "beak": ("reproduce", "plants", ["Cycad", "Bennettitale", "Conifer", "Flowering plant"]),
    "rumen": ("found", "plants", ["Grass", "Sedge"]),  # rumen: poor food lets it settle new grasslands
    "dental_batteries": ("reproduce", "plants", ["Conifer", "Flowering plant", "Horsetail"]),
    "cusped_molars": ("eat", "rough"), "secondary_palate": ("item", ["mammary_glands"], "famine"),  # molars: insects and seeds among the rocks; secondary_palate: the young suckle and breathe at once
    "baleen_plates": ("famine", "place", ["SaltWater"]), "tusks": ("defend", "place", ["Plain", "Wetland"]),
    # endocrine
    "neurosecretory_cells": ("reproduce", "place", ["Seabed"]), "insulin_signalling": ("eat", "place", ["Seabed", "Plain"]), "diapause": ("famine", "dry"),  # insulin_signalling: a meal tells the body to grow; diapause: low insulin signalling sets off the dormant state
    "moulting_hormone": ("heal", "place", ["Seabed"]), "pituitary": ("reproduce", "place", ["SaltWater", "FreshWater"]), "pineal_clock": ("reproduce", "place", ["Lakebed", "FreshWater"]),
    "antifreeze_proteins": ("reproduce", "place", ["IceSheet"]), "stress_hormones": ("close_call", "forest"),  # stress_hormones: fight or flight
    "thyroid": ("groups", "water"), "sex_hormones": "reproduce", "juvenile_hormone": ("reproduce", "plants", ["Lycopsid", "Horsetail"]),
    "prolactin": ("item", ["feeding_young"], "reproduce"), "aestivation": ("famine", "place", ["Desert", "Wetland"]),  # aestivation: sitting out drought in desert or a drying swamp
    "metamorphosis_hormones": ("cross", "place", ["Wetland", "FreshWater"]), "raised_metabolism": ("escape", "cold"),
    "oxytocin_bonding": ("item", ["pair_bonds"], "reproduce"), "endothermy_node": ("found", "cold"),  # endothermy_node: warm blood lets it settle the cold
    "brown_fat": ("heal", "cold"), "torpor": ("famine", "forest"), "hibernation_node": ("famine", "cold"),
    # excretory
    "osmoconformity": ("reproduce", "place", ["SaltWater"]), "nephridia": ("found", "water"), "flame_cells": ("reproduce", "place", ["Wetland"]),  # nephridia: keeping its salts lets it settle new waters
    "antennal_glands": ("heal", "water"), "ammonia_excretion": ("cure", "water"), "pronephros": ("found", "fresh"),
    "malpighian_tubules": ("eat", "dry"), "detox_liver": ("famine", "plants", ["Fern", "Cycad"]),  # a hungry animal eats what is left, bitter and toxic food too; malpighian_tubules: water kept from food in dry country
    "gill_salt_cells": ("reproduce", "place", ["Coast"]), "glomerular_kidney": ("found", "place", ["River"]),
    "water_saving_rectum": ("famine", "plants", ["Seed fern", "Conifer"]), "rectal_gland": ("eat", "place", ["SaltWater"]), "urea_cycle": ("cross", "place", ["River"]),
    "urinary_bladder": ("found", "dry"), "metanephros": ("found", "land"),
    "salt_glands": ("eat", "place", ["Coast", "SaltLake"]), "uric_acid": ("reproduce", "dry"),
    "loop_of_henle": ("groups", "dry"), "desert_kidneys": ("range", "dry"),  # desert kidneys: spreading into dry country; loop_of_henle: spreading through dry country on little water
    # immune: wounds, poison and infection lived through
    "antimicrobial_peptides": ("heal", "place", ["Seabed", "Coast"]), "pattern_receptors": ("eat", "place", ["Coast", "Lakebed"]), "encapsulation": ("heal", "place", ["Seabed", "Lakebed"]),  # antimicrobial_peptides: wounds on the seabed or shore kept clean of microbes; pattern_receptors: telling food from germs in shore and lake mud; encapsulation: grit and parasites walled off in a wound on the bottom
    "variable_receptors": ("range", "place", ["River"]), "complement": ("close_call", "crowd"), "melanisation": ("defend", "wounded"), "inflammation": "heal",  # variable_receptors: new germs met moving up rivers
    "fever": "cure", "adaptive_immunity": ("close_call", "water"), "thymus": ("famine", "wounded"), "antibodies": ("cure", "crowd"),  # thymus: shrinks when food runs short
    "spleen": ("close_call", "home"), "mhc": ("item", ["female_choice"], "reproduce"),  # mhc: mates chosen by their MHC
    "immune_memory": ("cure", "away"), "lymphatic_system": ("heal", "plants", ["Lycopsid", "Fern"]), "bone_marrow": ("close_call", "away"),
    "maternal_antibodies": ("item", ["mammary_glands", "placenta"], "reproduce"), "lymph_nodes": ("cure", "land"), "germinal_centres": ("item", ["immune_memory", "maternal_antibodies"], "cure"),  # maternal_antibodies: passed on in milk or across the placenta; germinal_centres: the antibodies it remembers and passes on are sharpened there
    # integument
    "mucus_coat": ("defend", "place", ["Lakebed"]), "chitin_cuticle": ("defend", "land"), "chromatophores": ("escape", "plants", ["Green alga", "Red alga"]),
    "dermal_armour": ("defend", "place", ["SaltWater", "FreshWater"]), "keratin_scales": ("cross", "land"), "warning_colours": ("defend", "plants", ["Flowering plant", "Fern"]),  # keratin_scales: skin sealed against drying out on land
    "countershading": ("escape", "place", ["SaltWater"]), "chemical_spray": ("defend", "dry"),
    "waterproof_cuticle": ("reproduce", "plants", ["Moss", "Liverwort", "Early land plant", "Early vascular plant", "Rhyniophyte"]),
    "spines": ("defend", "bigger"), "bioluminescence": ("escape", "place", ["DeepSeabed"]),
    "placoid_scales": ("defend", "water"), "toxic_skin": ("defend", "fresh"), "osteoderms": ("close_call", "dry"),
    "protofeathers": ("range", "rough"), "fur_and_glands": ("famine", "rough"), "horns": ("rival", "place", ["Plain", "Hill"]),  # horns: rivals clash in open country and on slopes; protofeathers: fluff keeps it warm up on hills and mountains
    "hooves": ("range", "place", ["Plain", "Steppe"]), "retractable_claws": ("attack", "place", ["Plain", "Steppe"]),
    "ink_cloud": ("escape", "place", ["Coast"]), "mimicry": ("escape", "plants", ["Flowering plant"]), "batesian_mimicry": ("escape",), "mullerian_mimicry": ("defend",), "quills": ("defend", "rough"), "feathers": ("climb", "plants", ["Conifer", "Ginkgophyte"]),
    "sweat_glands": ("escape", "plains"), "blubber": ("famine", "place", ["IceSheet"]),  # sweat: cooling on a long run in open country; blubber: a store on the ice
    "structural_colour": ("item", ["courtship_dance"], "reproduce"),
    "cnidocytes": ("defend", "place", ["Reef"]), "shell": ("close_call", "place", ["Coast", "Seabed"]),  # shell: shut in until the attacker gives up
    "thick_hide": ("rival", "place", ["Savanna"]), "venomous_spines": ("defend", "place", ["Coast"]),  # venomous_spines: stepped on or seized in the shallows
    "talons": ("kill", "place", ["Mountain"]),
    # locomotor
    "muscle_bands": "behavior", "segmentation": ("close_call", "place", ["Seabed"]), "coelom": ("escape", "place", ["Lakebed", "Seabed"]),  # muscle bands: to carry out a behavior
    "tail_weapons": ("use", ["tail_sweep", "tail_slap"], "defend"),
    "gliding": ("escape", "plants", ["Conifer", "Lycopsid", "Cordaitale", "Seed fern", "Gigantopterid"]),
    "exoskeleton": "defend", "notochord": ("escape", "home"), "jointed_limbs": ("attack", "place", ["Coast"]), "myomeres": ("escape", "away"),
    "vertebral_column": ("rival", "place", ["SaltWater", "FreshWater"]), "terrestrial_legs": "cross", "tail_fin": ("attack", "fresh"),
    "endochondral_bone": ("close_call", "land"), "insect_wings": ("climb", "plants", ["Lycopsid", "Horsetail", "Tree fern"]),  # insect_wings: climbing the first tall plants, then gliding down
    "paired_fins": ("escape", "place", ["SaltWater", "FreshWater"]), "weight_bearing_girdles": ("cross", "fresh"),  # lobe fins in shallow fresh water
    "hollow_bones": ("climb", "wounded"), "lobe_fins": ("eat", "fresh"), "digits": ("cross", "plants", ["Lycopsid", "Fern"]),
    "upright_stance": ("kill", "plains"), "feathered_wings": "climb",
    "water_vascular_system": ("found", "place", ["Seabed"]), "flippers": ("cross", "place", ["SaltWater"]),
    "bipedal_gait": ("found", "place", ["Savanna", "Plain"]),
    # respiratory
    "gills": ("escape", "water"), "tracheae": ("climb", "plants", ["Early land plant", "Moss"]), "pharyngeal_slits": ("famine", "water"),
    "book_gills": ("reproduce", "place", ["Coast", "SaltWater"]), "spiracles": ("cross", "plants", ["Early land plant", "Rhyniophyte"]), "gill_arches": ("eat", "plants", ["Haptophyte alga", "Prasinophyte"]), "book_lungs": ("cross", "dry"),
    "plastron_gill": ("escape", "fresh"), "gill_cover": ("escape", "place", ["River"]),
    "lungs": ("famine", "fresh"),                                # gulping air in stagnant fresh water
    "throat_pumping": ("cross", "place", ["Wetland"]), "swim_bladder": ("range", "fresh"), "larynx": ("reproduce", "rough"),
    "labyrinth_organ": ("eat", "place", ["Wetland", "CoalSwamp"]), "rib_breathing": ("rival", "land"),  # labyrinth_organ: hunting in stagnant, airless swamps
    "diaphragm": ("kill", "land"), "air_sacs": ("climb", "dry"), "turbinates": ("attack", "cold"), "syrinx": ("reproduce", "forest"),  # turbinates: breathing hard in a warm-blooded chase in the cold
    "blowhole": ("range", "place", ["SaltWater"]),  # surfacing to breathe while ranging the open sea
    # reproductive
    "budding": ("groups", "place", ["SaltWater", "FreshWater"]), "planktonic_larvae": ("reproduce", "water"), "yolky_eggs": ("reproduce", "plants", ["Microbial mat"]),  # buds stay by the parent; yolk: the young's food store
    "hermaphroditism": "found", "parthenogenesis": ("reproduce", "away"), "regeneration_node": ("heal", "wounded"), "spermatophores": ("reproduce", "place", ["Lakebed", "Seabed"]),  # hermaphrodites: any one they meet is a mate, so a few can settle new ground
    "internal_fertilisation": ("reproduce", "place", ["River", "FreshWater"]), "egg_cases": ("reproduce", "place", ["SaltWater", "FreshWater", "Seabed"]),  # males vie to mate; capsules guard the embryo
    "aquatic_larvae": ("reproduce", "fresh"), "complete_metamorphosis": ("range", "forest"), "colonial_living": ("groups", "place", ["Seabed"]),  # winged adults spread far from where the larvae fed
    "live_birth": ("reproduce", "cold"),                         # live bearers do best where eggs would chill
    "claspers": ("reproduce", "place", ["Coast", "SaltWater", "FreshWater"]), "amniotic_egg": ("reproduce", "land"), "hard_eggshell": ("reproduce", "place", ["Desert", "Plain"]),  # hard_eggshell: eggs that don't dry out in open ground
    "temperature_sex": ("reproduce", "place", ["Coast", "River"]), "mammary_glands": ("reproduce", "plants", ["Conifer", "Cycad"]), "pouch": ("escape", "place", ["Plain", "Steppe"]), "placenta": ("reproduce", "plains"),  # the dug nest's warmth sets the sex; the young kept safe through attacks
    "long_childhood": ("item", ["feeding_young", "large_brain"], "reproduce"),  # young fed for years while a big brain grows

    # ================================================================ Behaviors (ethology)
    # agonistic
    "retreat": "escape", "overgrowth_fights": ("rival", "place", ["Seabed"]), "threat_display": ("use", ["threat_display"], "defend"),
    "territoriality": ("rival", "home"), "siblicide": ("reproduce", "hungry"), "food_stealing": ("attack", "hungry"),
    "submission": ("rival", "wounded"), "ritualised_fighting": "rival", "rival_assessment": "action",  # rival_assessment: displays sized up before a fight
    "dear_enemy": ("rival", "away"), "border_patrols": ("attack", "home"), "winner_effect": ("kill", "home"),
    "male_combat": ("use", ["kick", "threat_display"], "rival"), "harems": ("rival", "plains"),
    "head_butting": ("item", ["horns"], "rival"), "antler_tournaments": ("item", ["horns", "head_butting"], "rival"),
    "rutting_season": ("rival", "cold"), "infanticide": ("attack", "forest"),  # infanticide: a male taking over a group attacks its young
    # antipredator
    "hiding": ("escape", "plants", ["Microbial mat"]), "burrowing_escape": "burrow", "rolling_up": ("item", ["exoskeleton", "dermal_armour"], "defend"),  # burrowing: down a hole or up a hill
    "autotomy": ("close_call", "rough"), "startle_escape": ("item", ["giant_axons"], "escape"),
    "freezing": ("escape", "place", ["Lakebed"]), "selfish_herd": ("defend", "crowd"), "stotting": ("escape", "place", ["Plain", "Savanna"]),  # stotting: showing a chaser it is too fit to catch
    "playing_dead": ("escape", "rough"), "group_vigilance": ("escape", "plants", ["Grass", "Sedge"]),
    "eyespot_display": ("defend", "place", ["SaltWater", "Rainforest"]), "mobbing": ("use", ["alarm_call"], "attack"),  # eyespot_display: false eyes startle attackers
    "distraction_display": ("defend", "plants", ["Grass"]),
    "puffing_up": ("escape", "place", ["Reef", "Wetland"]),  # pufferfish on the reef, toads in the marsh
    # communication
    "pheromones": ("reproduce", "place", ["DeepSeabed"]), "substrate_vibration": ("reproduce", "place", ["Lakebed"]),
    "colour_signals": ("item", ["chromatophores", "structural_colour"], "reproduce"),
    "electric_signals": ("item", ["electric_organs"], "reproduce"), "scent_marking": ("found", "home"),
    "stridulation": ("item", ["chitin_cuticle", "exoskeleton"], "reproduce"),
    "light_signals": ("item", ["bioluminescence"], "reproduce"), "display_postures": ("rival", "forest"),
    "waggle_dance": ("found", "plants", ["Flowering plant"]),
    "vocal_communication": ("item", ["larynx", "syrinx"], "defend"), "facial_expressions": ("defend", "place", ["Plain", "Rainforest"]),  # facial_expressions: faces settle fights within the group
    "learned_song": ("item", ["syrinx", "larynx"], "reproduce"), "alarm_calls": ("defend", "place", ["Plain", "Savanna"]),
    "infrasound": ("use", ["threat_display", "stampede"], "reproduce"), "gestures": ("item", ["facial_expressions", "display_postures"], "attack"),
    "duets": ("defend", "place", ["Rainforest", "Hill"]), "referential_calls": ("escape", "place", ["Savanna", "Plain"]),  # duets: a pair holds its territory together
    "whale_song": ("use", ["bubble_net", "lunge_feed", "tail_slap"], "reproduce"), "language": ("item", ["referential_calls", "gestures"], "groups"),
    # foraging
    "scavenging": ("eat", "wounded"), "active_predation": "eat", "patch_foraging": ("famine", "away"),
    "pursuit_hunting": ("eat", "plains"), "ambush_hunting": ("eat", "forest"),
    "plant_feeding": ("famine", "plants", LAND_PLANTS), "food_caching": ("famine", "place", ["Steppe", "Plain"]), "silk_traps": ("subdue", "forest"),  # food_caching: stores for the lean season in open country
    "omnivory_node": ("famine", "land"), "stalking": ("kill", "forest"),
    "constriction": ("subdue", "place", ["Jungle", "Rainforest"]), "blood_feeding": ("eat", "place", ["Wetland", "River"]),  # blood_feeding: mosquitoes and leeches by the water
    "nectar_feeding_node": ("reproduce", "plants", ["Flowering plant"]),
    "fruit_eating": ("famine", "plants", ["Flowering plant", "Palm"]),
    "fungus_farming": ("build", "plants", ["Fungus"]), "grass_grazing": ("reproduce", "plants", ["Grass", "Sedge"]),
    "tool_use": ("eat", "place", ["Coast", "Rainforest"]), "persistence_hunting": ("kill", "dry"),  # tool_use: cracking shellfish on the shore, nuts in the forest
    "pack_hunting": ("use", ["howl"], "kill"),
    # maintenance
    "moulting_behaviour": ("item", ["moulting_hormone"], "heal"), "basking": ("heal", "plains"),  # basking in the open sun
    "antenna_grooming": ("eat", "land"), "scratching": ("heal", "plants", ["Lycopsid", "Tree fern"]), "cleaning_stations": ("eat", "place", ["SaltWater", "Coast"]),  # scratching: rubbing an itch or a sore against trunks; antenna_grooming: clean antennae smell out food; cleaning_stations: cleaners eat the parasites they pick off clients
    "nest_sanitation": ("cure", "home"), "shade_seeking": ("heal", "dry"), "wound_licking": ("heal", "home"),
    "skin_rubbing": ("heal", "place", ["Coast", "Hill"]), "preening": ("item", ["feathers"], "heal"), "huddling": ("groups", "cold"),  # huddling: many together in the cold; skin_rubbing: rubbing sores and parasites off on pebbles and rocks
    "latrines": ("defend", "place", ["Plain", "Steppe"]), "self_medication": ("heal", "forest"),  # self-medication: bitter forest leaves and clay; latrines: shared dung piles mark the range
    "panting": ("escape", "dry"), "anting": ("cure", "forest"), "mud_wallowing": ("use", ["wallow"], "heal"),  # anting: the formic acid against parasites and sores
    "dust_bathing": ("cure", "plains"), "bathing": ("cross", "place", ["River", "Wetland"]),  # dust baths are taken together; bathing: splashing into rivers and pools and out again
    # migration
    "light_following": "light", "home_range": ("found", "rough"), "facing_current": ("eat", "place", ["River"]),
    "vertical_migration": ("range", "place", ["DeepSeabed"]), "land_excursions": ("cross", "hungry"), "seasonal_migration": ("range", "place", ["Plain", "Wetland"]),  # seasonal_migration: herds cross the plains, waterbirds move between wetlands
    "sun_compass": ("item", ["compound_eyes", "camera_eyes"], "range"), "landmark_maps": ("eat", "away"),  # finding the way back from a far foraging trip
    "mass_dispersal": ("groups", "away"), "natal_homing": ("reproduce", "place", ["River"]), "path_integration": ("found", "place", ["Desert", "Plain"]),  # path_integration: finding the way home across open, featureless ground
    "star_navigation": ("range", "cold"), "rafting": ("cross", "place", ["Coast"]),
    "swimming": ("escape", "place", ["FreshWater", "SaltWater"]),  # taking to the water to get away; diving: a kill made by the shallow bed
    "diving": ("kill", "place", ["Seabed", "Lakebed"]),
    "nomadic_herds": ("found", "crowd"), "altitudinal_migration": ("climb", "place", ["Mountain", "Hill"]), "ballooning": ("range", "plains"),  # nomadic_herds: the herd settles new pasture together
    "magnetic_navigation": "range", "ocean_migration": ("range", "water"),
    # nest building: building its bioworks (a reef, a mound, a web, a nest...)
    "tube_building": ("build", "water"), "burrow_systems": ("build", "plains"), "reef_building": ("build", "place", ["SaltWater", "FreshWater", "Seabed"]), "rock_boring": ("build", "place", ["Coast"]),  # tubes and bored holes to pull back into
    "burrow_nests": ("build", "rough"), "silk_shelters": ("build", "plants", ["Fern", "Conifer"]), "termite_mounds": ("build", "dry"),
    "dam_building": ("build", "place", ["River"]), "provisioned_cells": "subdue", "nesting": "build",  # prey stung still and sealed in for the larvae
    "mud_nests": ("build", "fresh"), "incubation": ("reproduce", "place", ["Coast", "Wetland"]),
    "nest_defence": ("defend", "home"), "woven_nests": ("build", "plants", ["Grass", "Sedge", "Palm"]),
    "paper_nests": ("build", "forest"), "wax_combs": ("build", "plants", ["Flowering plant"]), "bubble_nests": ("build", "place", ["Wetland"]),  # combs house a great colony
    "colonial_nesting": ("build", "crowd"), "bowers": ("build", "place", ["Savanna"]),  # built to win a mate
    # reproductive
    "synchronised_spawning": ("reproduce", "crowd"), "egg_sites": ("reproduce", "home"),
    "mate_guarding": ("rival", "crowd"), "egg_guarding": ("defend", "place", ["River"]), "sperm_competition": ("rival", "place", ["Coast"]),
    "courtship": ("reproduce", "place", ["CoalSwamp"]), "mouthbrooding": ("reproduce", "place", ["FreshWater"]), "feeding_young": ("eat", "home"),
    "female_choice": ("item", ["courtship", "courtship_dance", "display_postures"], "reproduce"), "nuptial_gifts": ("eat", "crowd"), "courtship_dance": ("reproduce", "place", ["Steppe", "Savanna"]),
    "pair_bonds": ("reproduce", "place", ["Rainforest", "Hill"]), "biparental_care": ("reproduce", "place", ["River", "Wetland"]),  # pair_bonds: a pair keeps a forest or hillside territory year after year
    "brood_parasitism": ("reproduce", "place", ["Plain", "Savanna"]), "leks": ("groups", "plains"), "alloparenting": ("reproduce", "wounded"),
    "teaching": ("attack", "plains"),  # teaching: the young practise on live prey in the open
    # resting
    "daily_rhythm": ("heal", "place", ["Coast"]), "shelter_resting": ("heal", "rough"), "sleep": ("heal", "place", ["SaltWater", "FreshWater"]),
    "mucus_cocoon": ("famine", "place", ["Wetland"]), "nocturnal_refuge": ("escape", "forest"),
    "roosting": ("climb", "home"), "crepuscular_activity": ("attack", "dry"),  # crepuscular_activity: out hunting or foraging in the cool of dawn and dusk in dry country; roosting: going up onto high ground in its range to roost
    "winter_dens": ("famine", "home"), "deep_sleep": ("heal", "place", ["Cave", "Plain"]),  # winter dens: the lean season sat out in its own den; deep_sleep: sound sleep in a cave or a sheltered den
    "hanging_roost": ("defend", "forest"), "communal_roosts": ("groups", "place", ["Cave", "Karst"]),  # hanging roosts: out of reach in caves and trees
    "sleeping_nests": ("build", "plants", ["Flowering plant", "Palm"]), "dreaming_sleep": ("item", ["sleep", "deep_sleep"], "heal"),
    "half_brain_sleep": ("heal", "place", ["SaltWater"]), "rafting_rest": ("range", "place", ["Coast", "SaltWater"]), "sentinels": ("defend", "away"),
    "sleeping_on_the_wing": ("item", ["feathered_wings"], "range"),
    # social
    "schooling": ("escape", "crowd"), "kin_recognition": ("defend", "place", ["SaltWater", "FreshWater", "Coast"]), "family_groups": ("groups", "crowd"),
    "herding": ("defend", "plains"), "cooperative_breeding": ("reproduce", "place", ["Savanna"]), "eusociality": ("groups", "home"),
    "creches": ("groups", "forest"), "mixed_species_flocks": ("escape", "place", ["Wetland"]), "social_hierarchy": ("rival", "place", ["Plain", "Savanna"]),  # social_hierarchy: rank settled by contests in open country
    "castes": ("build", "home"), "coalitions": ("attack", "crowd"), "social_grooming": ("heal", "crowd"),
    "superorganism": "groups", "fission_fusion": ("found", "away"), "reciprocal_altruism": ("famine", "crowd"),  # reciprocal_altruism: food shared with a hungry neighbour
    "matriarchs": ("found", "plains"),  # matriarchs: the old leader takes the herd to new grazing
    "traditions": ("item", ["teaching", "tool_use"], "reproduce"), "large_societies": ("groups", "land"),
}

# Moments the player chooses rather than fights (TreeTasks' span, unharmed, peace, flock, homing,
# toxic): for the items whose science is about living in two places, warning off or slipping past
# a hunter unattacked, living alongside other kinds, living close together, finding the way home,
# or coping with a poisonous diet. ("span", [two of SPAN]) for the two places.
T.update({
    # Functions
    "salt_glands": ("span", ["fresh", "salt"]),  # Salt glands let seabirds, ducks and marine reptiles drink seawater; in ducks moved from fresh to salt...
    "countercurrent_exchange": ("span", ["cold", "warm"]),  # Countercurrent heat exchangers in flippers and legs keep the core warm, which is how leatherback turtles,...
    "haemocyanin": ("span", ["cold", "deep"]),  # Haemocyanin binds oxygen best in cold, oxygen-poor water, and Antarctic and deep-sea octopuses and...
    "myoglobin_stores": ("span", ["shallow", "deep"]),  # Muscle myoglobin rises with the depth and length of dives: sperm whales and elephant seals carry about ten...
    "brown_fat": ("span", ["cold", "high"]),  # Brown fat makes heat without shivering; it is enlarged in mammals of cold regions and of high altitude,...
    "labyrinth_organ": ("span", ["warm", "fresh"]),  # Warm tropical fresh water holds little oxygen; the labyrinth organ lets gouramis and bettas gulp air in...
    "plastron_gill": ("span", ["fresh", "low"]),  # A plastron lets water beetles and bugs stay under fresh water indefinitely, yet the same adults fly...
    "warning_colours": "unharmed",  # Aposematism works only through predators that see the colours and leave the prey alone.
    "mimicry": ("unharmed", "plants", ["Ginkgophyte", "Cycad"]),  # Masquerade fools predators into ignoring the prey; a Jurassic hangingfly already mimicked ginkgo-like...
    "batesian_mimicry": ("unharmed", "plants", ["Flowering plant"]),  # Harmless hoverflies feeding on flowers in wasp colours are left alone by birds that have learned to avoid...
    "mullerian_mimicry": ("unharmed", "forest"),  # Poisonous Heliconius butterflies sharing one pattern in tropical forest each lose fewer individuals to...
    "countershading": ("unharmed", "water"),  # Dark-above, pale-below shading flattens the body's look in water so predators fail to notice it.
    "bioluminescence": ("unharmed", "place", ["DeepSeabed"]),  # Counter-illumination by light organs erases the silhouette seen by hunters looking up from below in the...
    "lateral_line_organ": ("flock", "fresh"),  # The lateral line keeps spacing in a school: fish with it blocked cannot hold position among neighbours...
    "melanisation": ("flock", "land"),  # Density-dependent prophylaxis: crowded locusts and caterpillars turn darker and melanise invaders better...
    "pallium": ("homing", "fresh"),  # The fish lateral pallium is the hippocampus homolog: goldfish lose their spatial memory when it is damaged...
    "upright_stance": ("homing", "plains"),  # Legs held under the body make walking and breathing cheap enough for long daily journeys across open ground.
    "sweat_glands": ("homing", "dry"),  # Sweating lets horses and humans keep travelling far in the heat of dry country and make it back.
    "raised_metabolism": ("homing", "land"),  # A higher aerobic capacity let therapsids and their heirs cover larger daily ranges than cold-blooded reptiles.
    "echolocating_ears": ("homing", "place", ["Cave", "Karst"]),  # Echolocation lets bats find their way back to roosts deep in dark caves after a night's foraging.
    "detox_liver": "toxic",  # The liver's enzymes (cytochrome P450s) break down poisons from food, the core of tolerating toxic plants...
    "hindgut_fermentation": ("toxic_plant", "plants", ["Cycad", "Horsetail"]),  # Gut microbes break down plant poisons as well as fibre: woodrats need theirs to eat toxic creosote (Kohl...
    "toxic_skin": ("toxic_prey", "fresh"),  # Poison frogs and some salamanders take their skin toxins from the mites, ants and beetles they eat.
    "hepatic_portal": ("toxic_prey", "water"),  # Blood from the gut passes the liver first, which clears absorbed poisons before they reach the body...
    # Behaviors
    "puffing_up": ("unharmed", "bigger"),  # Pufferfish and toads inflate beyond the gape of a larger predator, so the hunter does not try.
    "sentinels": ("unharmed", "rough"),  # Meerkat, hyrax and marmot sentinels watch from rocks and high points, so the group is not taken by surprise.
    "stotting": ("unharmed", "plains"),  # Stotting tells a chaser the gazelle is fit; cheetahs and wild dogs give up on stotting gazelles or pick...
    "alarm_calls": ("unharmed", "crowd"),  # An alarm call warns nearby group members, and a hunter that has been spotted usually gives up its ambush.
    "referential_calls": ("unharmed", "place", ["Savanna", "Plain"]),  # Vervet monkeys on the savanna give different calls for leopards, eagles and snakes, each prompting the...
    "eyespot_display": ("unharmed", "place", ["Reef", "Rainforest"]),  # Flashed eyespots make predators break off: blue tits avoid peacock butterflies showing their eyespots...
    "crepuscular_activity": ("unharmed", "dry"),  # Being active at dawn and dusk falls between the shifts of day and night hunters, which matters most in...
    "distraction_display": ("unharmed", "home"),  # A plover's broken-wing act draws a predator away from the nest in its territory without being caught.
    "half_brain_sleep": ("unharmed", "place", ["SaltWater"]),  # Dolphins and ducks sleep with one hemisphere and keep the opposite eye open toward danger (Rattenborg et...
    "nocturnal_refuge": ("unharmed", "land"),  # Being active only at night kept early mammals out of the way of daytime hunters (the nocturnal bottleneck).
    "hanging_roost": ("unharmed", "place", ["Cave", "Karst"]),  # Bats hanging from cave ceilings roost out of reach of most predators.
    "cleaning_stations": ("peace", "bigger"),  # Cleaner wrasse and shrimps pick parasites off much bigger fish that hold still and do not eat them;...
    "mixed_species_flocks": ("peace", "forest"),  # Mixed-species bird flocks in tropical forest forage side by side and share vigilance without fighting.
    "group_vigilance": ("peace", "plains"),  # Zebras, wildebeest and gazelles graze together on the plains and profit from each other's watchfulness.
    "shelter_resting": ("peace", "place", ["Seabed", "Coast"]),  # Shelters are often shared across species: gobies and pistol shrimps share one burrow, tuatara rest in...
    "schooling": ("flock", "water"),  # Schooling is many fish swimming side by side, which confuses predators and dilutes risk.
    "herding": ("flock", "plains"),  # Herds are many animals moving and feeding side by side on open ground.
    "selfish_herd": "flock",  # Hamilton's selfish herd forms when individuals bunch together so others stand between them and the predator.
    "social_grooming": ("flock", "forest"),  # Grooming needs close, stable groups living side by side, as in forest primates.
    "facial_expressions": ("flock", "place", ["Plain", "Rainforest"]),  # Facial expression repertoires grow with group size in primates (Dobson 2009): big groups living together...
    "kin_recognition": ("flock", "home"),  # Kin recognition matters where relatives settle side by side, so help goes to kin and inbreeding is avoided.
    "winter_dens": ("flock", "cold"),  # Many species share winter dens: marmot families hibernate together and garter snakes gather by the...
    "landmark_maps": "homing",  # Landmark learning is what brings wasps, ants and pigeons back to the nest after foraging far away.
    "food_caching": ("homing", "forest"),  # Scatter-hoarding jays, nutcrackers and squirrels find their caches again by spatial memory, with an...
    "fruit_eating": ("homing", "plants", ["Flowering plant", "Palm"]),  # Fruit ripens patchily, so frugivores such as spider monkeys and hornbills remember fruiting trees and...
    "latrines": ("homing", "place", ["Plain", "Steppe"]),  # Shared latrines are scent posts that badgers, rhinos and antelopes revisit on their rounds of the home range.
    "feeding_young": ("homing", "crowd"),  # Feeding young makes a parent a central-place forager: out to gather food, back to the brood.
    "daily_rhythm": ("homing", "water"),  # Limpets and chitons time their foraging trips to the tides by an internal clock and return to the same...
    "self_medication": ("toxic_plant", "forest"),  # Chimpanzees swallow bitter Vernonia pith and rough leaves against worms, eating plants other animals avoid.
    "anting": ("toxic_prey", "forest"),  # Birds that ant handle formic-acid ants, and blue jays wipe the acid off before eating them (Eisner and...
    "teaching": ("toxic_prey", "dry"),  # Meerkat helpers teach pups to handle scorpions by bringing them dead, then disabled, then intact ones...
})

# Defended food (TreeTasks' spiny, silica, calcium): feeding by a plant with that defense that the
# species eats, or attacking or eating an animal with it, whichever comes. Each replaces a task
# about plain feeding or armour with the real reason the item evolved.
T.update({
    "thick_hide": ("spiny", "place", ["Savanna"]),  # Rhinos, elephants and giraffes browse thorn trees and bite spiny animals; their thick skin and lips stand the thorns...
    "dental_batteries": ("silica", "plants", ["Horsetail"]),  # Hadrosaurs ground tough, silica-rich horsetails and conifers with batteries of teeth that wore down and were replaced...
    "grass_grazing": ("silica", "plants", ["Grass", "Sedge"]),  # Grass blades are packed with silica phytoliths that wear teeth, which grazers meet with tall, ever-wearing teeth...
    "crushing_jaws": ("calcium", "place", ["Reef"]),  # Crushing jaws crack the lime shells and plates of reef animals and calcified algae...
    "radula": ("calcium", "plants", ALGAE),  # A radula rasps films off rock and lime-crusted algae: snails and chitons scrape coralline crusts...
})


def count(kind, cost, at):
    if kind == "groups":
        n = 3 + round(cost / 4)  # groups alive at once: 4 for the first items, up to 8
        return max(2, round(n * 0.7)) if at else n  # fewer of them somewhere
    if kind in ("light", "span"):
        return 2
    if kind == "flock":
        return 3
    if kind in ONCE:
        return 1
    return max(1, round(cost * KIND[kind] * (AT_FACTOR if at else 1.0)))


def task(spec, cost):
    if isinstance(spec, str):
        return {"kind": spec, "count": count(spec, cost, None)}
    kind = spec[0]
    if kind == "span":
        return {"kind": kind, "count": 2, "what": spec[1]}
    if kind in ("item", "use"):
        _, what, fallback = spec
        n = 1 if kind == "item" else count("use", cost, None)
        return {"kind": kind, "count": n, "what": what, "or": fallback}
    at = spec[1]
    t = {"kind": kind, "count": count(kind, cost, at), "at": at}
    if at in ("plants", "place"):
        t["what"] = spec[2]
    return t


def check(item, spec):
    if isinstance(spec, str):
        spec = (spec,)
    kind = spec[0]
    if kind not in KIND:
        return f"{item}: unknown moment {kind}"
    if kind == "span":
        return None if len(spec) == 2 and len(spec[1]) == 2 and set(spec[1]) <= SPAN and spec[1][0] != spec[1][1] else f"{item}: span needs two of {sorted(SPAN)}"
    if kind in ("item", "use"):
        return None if spec[2] in KIND and spec[2] not in ("item", "use") else f"{item}: bad or {spec[2]}"
    if len(spec) > 1:
        at = spec[1]
        if kind in ONCE or kind == "light":
            return f"{item}: {kind} is had once, anywhere: no 'at'"
        if at not in AT:
            return f"{item}: unknown at {at}"
        if at == "bigger" and kind not in FIGHTS:
            return f"{item}: 'bigger' needs a fight, not {kind}"
        if (at in ("plants", "place")) != (len(spec) == 3):
            return f"{item}: {at} needs a list"
    return None


def main():
    errors = [e for e in (check(i, s) for i, s in T.items()) if e]
    # no two items with the same task: each its own moment, place or way (or its own items to have)
    owners = {}
    for i, s in T.items():
        key = (s,) if isinstance(s, str) else tuple(tuple(x) if isinstance(x, list) else x for x in s)
        if key in owners:
            errors.append(f"{i}: the same task as {owners[key]}")
        owners.setdefault(key, i)
    if errors:
        raise SystemExit("\n".join(errors))
    seen = set()
    for tree in ("morphology", "ethology"):
        path = DATA / f"{tree}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        missing = []
        for node in data["nodes"]:
            seen.add(node["id"])
            if node.get("cost", 0) <= 0:
                node.pop("task", None)
                continue
            if node["id"] not in T:
                missing.append(node["id"])
                continue
            node["task"] = task(T[node["id"]], node["cost"])
        if missing:
            raise SystemExit(f"{tree}: no task for {missing}")
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    stale = sorted(set(T) - seen)
    if stale:
        raise SystemExit(f"tasks for unknown items: {stale}")


if __name__ == "__main__":
    main()
