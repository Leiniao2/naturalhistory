# Builds Assets/Resources/Data/plant_defenses.json: the physical and chemical defences of plants
# beside their poison (plant_toxins.json): spines, silica, calcium, acid, stinging. Each kind is
# tied to a defense or attack type of damage_types.json, so a plant's tag reads in the same
# attribute list as an animal's. Edit the lists below and rerun; plant_defenses.py checks the file.
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/Resources/Data")
plants = json.load(open(os.path.join(ROOT, "plants.json"), encoding="utf-8"))["plants"]
by_id = {p["id"]: p for p in plants}

KINDS = [
    {"kind": "spines",   "defense": "spines",  "description": "Thorns, prickles and spiny leaves, husks or fruit that keep browsers off."},
    {"kind": "silica",   "defense": "silica",  "description": "Tissue stiffened with glassy silica (phytoliths) that wears teeth and is hard to chew."},
    {"kind": "calcium",  "defense": "calcium", "description": "A hard crust or segments of lime (calcite, aragonite) that make the plant stony to bite."},
    {"kind": "acid",     "attack": "acid",      "description": "Sour or corrosive acid in the tissue (oxalic, formic, ginkgolic, usnic acid)."},
    {"kind": "stinging", "attack": "pierce",    "description": "Hollow stinging hairs that stab the skin and inject an irritant."},
]

# id -> (basis, note). Only plants whose description or whose living lineage documents it; in doubt, left out.
SPINES = {
 "psilophyton": "Its stems were smooth or covered in spiny outgrowths (enations).",
 "sawdonia": "Its leafless stems were densely covered in small spines.",
 "discalis": "Its forking stems were covered in small spines that may have deterred early plant-eating arthropods.",
 "junggaria": "A Silurian plant whose species name means 'spiny'; its stems bore spines.",
 "fagus": "Its nuts sit in prickly husks.",
 "castanea": "Its nuts are packed inside a spiny husk.",
 "castanopsis": "Its nuts sit in spiny or warty cups.",
 "acacia": "The thorn trees of African savannas carry paired thorns.",
 "opuntia": "Prickly pears carry spines and fine barbed glochids on their pads.",
 "saguaro": "A columnar cactus whose ribs are armed with spines.",
 "echinocactus": "Its ribs are armed with stiff golden spines.",
 "euphorbia": "Spiny, leafless cactus-like spurges of Africa.",
 "aloe": "Thick leaves with spiny edges.",
 "ilex": "Holly has glossy, spiny leaves.",
 "victoria": "Its giant floating leaves have a spiny underside.",
 "erythrina": "Its trunk and branches are often thorny.",
 "pyrus_calleryana": "Wild Callery pears are thorny.",
 "crataegus": "Hawthorn is a thorny shrub.",
 "bombax": "A tree with a spiny trunk.",
 "rosa": "Wild roses are prickly shrubs and climbers.",
 "rubus": "Brambles are prickly, arching shrubs.",
 "ziziphus": "Jujubes are thorny shrubs and trees.",
 "durio": "Its large fruits are covered in thorns.",
 "artocarpus_heterophyllus": "The jackfruit's rind is studded with hard, spiky bumps.",
 "agave": "Its thick leaves end in a sharp spine and are toothed along the edge.",
 "yucca": "Its stiff leaves end in a sharp spine.",
 "fouquieria": "A fan of thorny, cane-like stems.",
 "ananas_comosus": "A rosette of stiff, spiny strap leaves.",
 "aechmea_fasciata": "Spiny leaf margins and spiny pink bracts.",
 "cirsium": "Thistle leaves and stems bristle with spines.",
 "smilax": "Its stems are often armed with prickles.",
 "calamus": "Rattan climbs by spiny leaf sheaths.",
 "bougainvillea": "A thorny, scrambling shrub.",
 "gleditsia_triacanthos": "Its trunk and branches are armed with branched thorns up to 20 cm long.",
 "trapa": "Water chestnuts form horned, spiny fruits.",
 "stratiotes": "Water soldier has saw-toothed, spiny-edged leaves.",
 "phoenix": "Date palms carry long, sharp spines on the leaf stalks.",
 "washingtonia": "Its leaf stalks are armed with hooked teeth.",
 "triodia": "Spinifex leaves are sharp, rigid and needle-pointed.",
 "cenchrus": "Its seed heads are burs with sharp spines.",
 "cladium": "Sawgrass leaves are edged with sharp, saw-like teeth.",
}
SILICA_GROUPS = {"Horsetail": "Horsetails (Equisetum and kin) build silica into their ribbed stems.",
                 "Grass": "Grasses store silica as phytoliths in their leaves.",
                 "Sedge": "Sedges store silica in their leaf edges and tissues.",
                 "Diatom": "Diatoms build their cell wall of glassy silica.",
                 "Demosponge": "A siliceous sponge, its body held up by silica."}
CALCIUM_GROUPS = {"Dasyclad": "Dasyclad green algae encase their branches in lime.",
                  "Calcimicrobe": "A microbe that hardened itself with lime.",
                  "Charophyte": "Charophytes are crusted with lime, their egg cases calcified."}
CALCIUM = {  # individual plants of other groups, or those groups' exceptions below
 "coralline_algae","archaeolithophyllum","gymnocodium","corallina","permocalculus","amphiroa","anchicodium","halimeda","vermiporella",
 "ivanovia","eugonophyllum","dimorphosiphon","palaeoporella","beresella","ovulites","penicillus","udotea","donezella","calcifolium",
 "padina","ischadites","fisherites","girvanella","thrombolites","discoaster","emiliania","solenopora",
}
CALCIUM_NOT = {"medusaegraptus","chaetocladus","anthracoporella","palaeonitella","nitella","eochara","sycidium","moellerina","aclistochara","atopochara"}
ACID = {
 "rumex": ("Sorrels and docks taste sour from oxalic acid.", "known"),
 "urtica": ("Nettle stings carry formic acid with histamine.", "known"),
 "usnea": ("Beard lichens contain usnic acid.", "known"),
 "ginkgo_biloba": ("Ginkgo leaves and the fleshy seed coat carry ginkgolic acids.", "known"),
}
STINGING = {"urtica": ("Nettles carry hollow stinging hairs that inject an irritant.", "known")}

out = []
def add(i, kind, note, basis=None):
    out.append({"id": i, "kind": kind, "basis": basis or "known", "note": note})
for p in plants:
    i, g = p["id"], p["group"]
    if i in SPINES: add(i, "spines", SPINES[i])
    if g in SILICA_GROUPS: add(i, "silica", SILICA_GROUPS[g], "inferred" if p.get("lastAge") and g == "Horsetail" else None)
    if i in CALCIUM_NOT: pass
    elif i in CALCIUM: add(i, "calcium", "Lime-hardened; known from its calcified skeleton or crust.")
    elif g in CALCIUM_GROUPS: add(i, "calcium", CALCIUM_GROUPS[g])
    if i in ACID: add(i, "acid", *ACID[i])
    if i in STINGING: add(i, "stinging", *STINGING[i])
missing = [i for i in list(SPINES) + list(CALCIUM) + list(ACID) + list(STINGING) if i not in by_id]
assert not missing, missing
doc = {"notes": "Defences of plants other than poison (plant_toxins.json): spines, silica, calcium, acid, stinging. kind -> kinds[]: a defense type (damage_types.json defenses) or an attack type it hits with, so a plant's tag is read in the same attribute list as an animal's. A plant can have several kinds, one entry each, in plants.json order. basis known = documented for the species, its genus or (fossils) its preserved skeleton; basis inferred = a fossil in a lineage that all has it. Generated by tools/foodweb/build_plant_defenses.py, checked by tools/foodweb/plant_defenses.py; when in doubt a plant is left out.",
       "kinds": KINDS, "plants": out}
with open(os.path.join(ROOT, "plant_defenses.json"), "w", encoding="utf-8") as f:
    f.write('{\n "notes": ' + json.dumps(doc["notes"], ensure_ascii=False) + ',\n "kinds": [\n')
    f.write(",\n".join("  " + json.dumps(k, ensure_ascii=False) for k in KINDS) + '\n ],\n "plants": [\n')
    f.write(",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in out) + "\n ]\n}\n")
from collections import Counter
print(len(out), Counter(e["kind"] for e in out))
