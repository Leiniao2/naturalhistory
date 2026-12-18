using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Ground-layer species drawn after their own dossiers (tools/dossiers/plants/<id>.md), by
    // plant id, instead of their form's generic shape. AddGroundPlant (EraFloraMeshes.cs) asks
    // AddGroundSpecies first; an id not listed here falls through to the form's shape, so the
    // other species of the form are unchanged.
    //   `size` is AddGroundPlant's cell size and `m` its per-plant multiplier (plant.size, scale,
    //   age, HerbScale and the random spread): the form defaults draw at size * m * a per-form
    //   factor (GroundFern 0.09, Moss 0.04, Shrub 0.045, Grass 1, Flower 1, …).
    // Species whose shape draws its own spores, cones, flowers or fruit are listed in
    // GroundDrawsOwn, so AddGroundPlant doesn't add the generic ones on top (EarlyTrees.cs
    // DrawsOwnSpores).
    public static partial class MapFeatureMeshes
    {
        static readonly HashSet<string> GroundDrawsOwn = new()
        {
            "otozamites", // (w16)
            "cryptospore_moss", "tetrad_plant", "dyad_spore_plant", "oman_sporangia", // (mi-g)
            "drepanophycus", "protolepidodendron", // (mi-g)
            "yuccites", "archaefructus", "nymphaea", "welwitschia", "larrea", "saguaro", // (mi-g)
            "carex_duriuscula", "changii_indicum", // (mi-g)
            "salix_arctica", "betula_nana", // (mi-g)
            "phragmites", "typha", "papyrus", // (mi-g)
            "ibyka", // (mi-g)
            "horneophyton", "nothia", // (mi-g)
            "salopella", "tortilicaulis", "steganotheca", "uskiella", "caia", "aberlemnia", "junggaria", "hicklingia", "cooksonia_barrandei", "trilete_spore_plant", // (mi-g)
            "elkinsia", // (mi-g)
            "runcaria", "sporogonites", // (mi-g2)
            "sawdonia", "crenaticaulis", "serrulacaulis", "discalis", "gosslingia", "tingia", "psygmophyllum", "lobatannularia", // (mi-g2)
            "eohostimella", "ventarura", "bathurstia", "moresnetia", "taeniocrada", "eviostachya", "iridopteris", "trizygia", // (mi-g2)
            "monetianthus", "microvictoria", "pluricarpellatia", "cobbania", "eichhornia", "azolla_arctica", // (mi-g2)
            "muscites", "hepaticites", "protosphagnum", "naiadita", // (mi-g2)
            "polysporia", "paurodendron", "oxroadia", // (mi-g2)
            "yarravia", "renalia", "huvenia", "stockmansella", "lyonophyton", "sciadophyton", "kidstonophyton", "remyophyton", // (mi-g3)
            "hyenia", "trimerophyton", "stauropteris", "eophyllophyton", // (mi-g3)
            "metzgeriothallus", "pallaviciniites", // (mi-g3)
            "wielandiella", "williamsoniella", // (mi-g3)
            "eusphenopteris", "corynepteris", "ankyropteris", "emplectopteris", "eboracia", "onychiopsis", "rhacopteris", // (mi-g3)
            "lycopodiopsis", "annalepis", "adoketophyton", "colpodexylon", // (mi-g3)
            "phylladoderma", "pachypteris", "pentoxylon", "aethophyllum", "leptocycas", "sanmiguelia", // (mi-g3)
            "sarracenia", "ananas_comosus", "barnebyanthus", // (mi-g4)
            "guzmania_lingulata", "aechmea_fasciata", "vriesea_splendens", "nepenthes", "triticum_dicoccoides", "spartina_anglica", "lythrum", "gentiana", "rafflesia", // (mi-g4)
            "lavandula", "yucca", "fouquieria", "lithops", "iris_pseudacorus", "echinocactus", "syntrichia_caninervis", // (mi-g4)
            "phalaenopsis_amabilis", "cypripedium_calceolus", "ophrys_apifera", "meliorchis", "succinanthera", // (mi-g4)
            "welwitschiophyllum", "monanthesia", "azolla", "cladium", "zingiberopsis", // (mi-g4)
            "canrightia", "leefructus", "hyrcantha", "callianthus", "silvianthemum", "teixeiraea", "klitzschophyllites", "araripia", "endressinia", "virginianthus", // (mi-g4)
            "caltha", // (w15)
            "eopolytrichum", // (w15)
            "tatarina", // (w15)
            "xylopteris", // (w15)
            "asteroxylon", // (w15)
            "rhynia", // (w13)
            "senftenbergia", // (w13)
            "baragwanathia", // (w13)
            "cooksonia", // (w13)
            "haloxylon", // (w13)
            "carex_myosuroides", // (w13)
            "duisbergia", // (w13)
            "haskinsia", // (w13)
            "ruffordia", // (w13)
            "supaia", // (w13)
            "kniphofia", // (w11)
            "digitalis", // (w14)
            "marchantites", // (w14)
            "leucanthemum_vulgare", // (w14)
            "dryas", // (w14)
            "anthoceros_agrestis", // (w14)
            "danaeopsis", // (w14)
            "macroneuropteris", // (w14)
            "chaloneria", // (w14)
            "tetraxylopteris", "aneurophyton", // (w14)
            "lilium", // (w11)
            "strelitzia", // (w11)
            "eriophorum", // (w11)
            "triodia", // (w11)
            "pertica", // (w11)
            "sphenopteridium", // (w11)
            "comia", // (w11)
            "autunia", // (w11)
            "lotus_corniculatus", // (w12)
            "zosterophyllum", "distichophytum", // (w12)
            "callistophyton", // (w12)
            "hedeia", // (w12)
            "aglaophyton", // (w12)
            "leclercqia", // (w12)
            "rhacophyton", // (w12)
            "archaeosigillaria", // (w12)
            "vaccinium", // (w12)
            "marattiopsis", // (w11)
            "conocephalum_conicum", // (w09)
            "weichselia", // (w09)
            "rellimia", // (w09)
            "nuphar", // (w09)
            "ilex", // (w09)
            "allium", // (w09)
            "dictyophyllum", // (w10)
            "phyllotheca", // (w10)
            "alethopteris", // (w10)
            "leonotis", // (w10)
            "angelica", // (w10)
            "helianthus", // (w10)
            "leymus_chinensis", // (w10)
            "lepidopteris", // (w10)
            "hylocomium_splendens", // (w10)
            "racomitrium_lanuginosum", // (w10)
            "trifolium", // (w09)
            "bouteloua", // (w09)
            "euphorbia", // (w09)
            "dicranophyllum", // (w08b)
            "schizoneura", // (w09)
            "botryopteris", // (w08b)
            "salvia", // (w08b)
            "dawsonites", // (w08b)
            "neocalamites", // (w08b)
            "onobrychis_viciifolia", // (w07)
            "lupinus", // (w07)
            "rhododendron", // (w08)
            "anomozamites", // (w07)
            "knautia_arvensis", // (w07)
            "taraxacum_officinale", // (w08)
            "nostoc_commune", // (w08)
            "calluna", // (w07)
            "microcoleus_vaginatus", // (w08)
            "sphenophyllum", // (w07)
            "funaria_hygrometrica", // (w07)
            "barinophyton", // (w06)
            "lunularia_cruciata", // (w07)
            "ptilophyllum", // (w06)
            "zygopteris", // (w06)
            "ranunculus_acris", // (w07)
            "cycadeoidea", // (w06)
            "rubus", // (w06)
            "tedelea", // (w07)
            "cenchrus", // (w06)
            "selaginellites", // (w05)
            "hyparrhenia_rufa", // (w06)
            "noeggerathia", // (w06)
            "hostinella", // (w06)
            "peltaspermum", // (w06)
            "solidago", // (w05)
            "tamarix", // (w05)
            "acrostichum", // (w04)
            "rainforest_fern", // (w04)
            "agave", // (w05)
            "rosa", // (w04)
            "gleichenites", // (w05)
            "cirsium", // (w04)
            "williamsonia", // (w04)
            "centaurea_scabiosa", // (w05)
            "viburnum", // (w04)
            "leucobryum_glaucum", // (w05)
            "phaeoceros_laevis", // (w05)
            "marchantia_polymorpha", // (w05)
            "montrichardia", // (w05)
            "verbascum", // (w04)
            "festuca", // (w04)
            "banksia", // (w03)
            "aloe", // (w03)
            "opuntia", // (w03)
            "sagenopteris", // (w04)
            "artemisia", // (w03)
            "poa", // (w03)
            "pterophyllum", // (w04)
            "ephedra", // (w03)
            "paracalamites", "hydrangea", // (w03)
            "taeniopteris", // (w03)
            "sphagnum", "todites", "stipa", "psilophyton", // (w03)
            "polytrichum_commune", "clathropteris", // (w03)
            "neuropteris", "odontopteris", "themeda", "pleuromeia", "pseudoctenis", "archaeocalamites", "onoclea", "osmunda", "lycopodium", "selaginella",
            "equisetum", "equisetites", "cladophlebis", "sphenopteris", "andropogon", "deschampsia_cespitosa", // (w00)
        };

        static bool AddGroundSpecies(Builder b, System.Random rng, Vector3 root, float size, float m, PlantDefinition plant)
        {
            // shrubs are drawn twice the old size (AddGroundPlant's m); in the old periods the age
            // boost (AgeSize) is damped to its square root for them, so the Devonian and
            // Carboniferous shrubs don't fill a cell
            bool oldShrub = plant.form == "Shrub" && AgeSize > 1f;
            if (oldShrub) m /= Mathf.Sqrt(AgeSize);
            switch (plant.id)
            {
                case "caltha": AddMarshMarigold(b, rng, root, size * m, plant); return true; // (w15)
                case "eopolytrichum": AddHaircapMoss(b, rng, root, size * 0.04f * m, plant); return true; // (w15)
                case "tatarina": AddTatarina(b, rng, root, size * 0.045f * m, plant); return true; // (w15)
                case "xylopteris": AddXylopteris(b, rng, root, size * 0.045f * m, plant); return true; // (w15)
                case "asteroxylon": AddAsteroxylon(b, rng, root, size * 0.07f * m * 1.4f, plant); return true; // (w15)
                case "osmunda": AddRoyalFern(b, rng, root, size * 0.09f * m * 1.25f, plant); return true;
                case "lycopodium": AddStaghornClubmoss(b, rng, root, size * 0.07f * m); return true;
                case "selaginella": AddSpikemossMat(b, rng, root, size * 0.07f * m); return true;
                case "equisetum": AddFieldHorsetail(b, rng, root, size * 0.09f * m); return true;
                case "equisetites": AddGiantHorsetail(b, rng, root, size * 0.09f * m); return true;
                case "cladophlebis": AddCladophlebis(b, rng, root, size * 0.09f * m * 1.15f, plant); return true;
                case "sphenopteris": AddSphenopteris(b, rng, root, size * 0.09f * m * 1.1f); return true;
                case "early_flowers": AddChloranthus(b, rng, root, size * m, plant); return true;
                case "andropogon": AddBigBluestem(b, rng, root, size * m * 0.15f, plant); return true;
                case "deschampsia_cespitosa": AddHairGrass(b, rng, root, size * m * 0.13f, plant); return true;
                case "matonia": AddMatonia(b, rng, root, size * 0.09f * m, plant); return true;
                case "onoclea": AddSensitiveFern(b, rng, root, size * 0.09f * m * 1.15f, plant); return true;
                case "ziziphus": AddJujube(b, rng, root, size * 0.045f * m, plant); return true;
                case "coniopteris": AddConiopteris(b, rng, root, size * 0.09f * m, plant); return true;
                case "archaeocalamites": AddArchaeocalamites(b, rng, root, size * 0.09f * m, plant); return true;
                case "pseudoctenis": AddPseudoctenis(b, rng, root, size * 0.8f * m, plant); return true;
                case "woodwardia": AddChainFern(b, rng, root, size * 0.09f * m * 1.2f, plant); return true;
                case "pleuromeia": AddPleuromeia(b, rng, root, size * 0.07f * m, plant); return true;
                case "urtica": AddNettle(b, rng, root, size * m, plant); return true;
                case "themeda": AddRedOatGrass(b, rng, root, size * m, plant); return true;
                case "neuropteris": AddMedullosan(b, rng, root, size * 0.045f * m, plant, false); return true;
                case "odontopteris": AddMedullosan(b, rng, root, size * 0.045f * m, plant, true); return true;
                case "clathropteris": AddClathropteris(b, rng, root, size * 0.09f * m * 1.2f, plant); return true;
                case "polytrichum_commune": AddHaircapMoss(b, rng, root, size * 0.04f * m, plant); return true;
                case "psilophyton": AddPsilophyton(b, rng, root, size * 0.09f * m, plant); return true;
                case "stipa": AddFeatherGrass(b, rng, root, size * m * 0.1f, plant); return true;
                case "protea": AddKingProtea(b, rng, root, size * m, plant); return true;
                case "todites": AddTodites(b, rng, root, size * 0.09f * m * 1.15f, plant); return true;
                case "sphagnum": AddPeatMoss(b, rng, root, size * 0.04f * m, plant); return true;
                case "achillea": AddYarrow(b, rng, root, size * m, plant); return true;
                case "taeniopteris": AddTaeniopteris(b, rng, root, size * 0.8f * m, plant); return true;
                case "rumex": AddSorrel(b, rng, root, size * m, plant); return true;
                case "hydrangea": AddHydrangea(b, rng, root, size * 0.045f * m, plant); return true;
                case "paracalamites": AddParacalamites(b, rng, root, size * 0.09f * m, plant); return true;
                case "ephedra": AddEphedra(b, rng, root, size * 0.045f * m, plant); return true;
                case "pterophyllum": AddPterophyllum(b, rng, root, size * 0.8f * m, plant); return true;
                case "poa": AddMeadowGrass(b, rng, root, size * m * 0.12f, plant); return true;
                case "artemisia": AddSagebrush(b, rng, root, size * 0.045f * m, plant); return true;
                case "sagenopteris": AddSagenopteris(b, rng, root, size * 0.045f * m, plant); return true;
                case "opuntia": AddOpuntia(b, rng, root, size * 0.3f * m * 1.25f, plant); return true;
                case "aloe": AddAloe(b, rng, root, size * 0.18f * m, plant); return true;
                case "banksia": AddBanksia(b, rng, root, size * 0.045f * m, plant); return true;
                case "festuca": AddFescue(b, rng, root, size * m * 0.14f, plant); return true;
                case "verbascum": AddMullein(b, rng, root, size * m, plant); return true;
                case "montrichardia": AddAninga(b, rng, root, size * m, plant); return true;
                case "marchantia_polymorpha": AddLiverwort(b, rng, root, size * 0.04f * m, plant); return true;
                case "phaeoceros_laevis": AddHornwort(b, rng, root, size * 0.06f * m, plant); return true;
                case "leucobryum_glaucum": AddPincushion(b, rng, root, size * 0.04f * m, plant); return true;
                case "viburnum": AddViburnum(b, rng, root, size * 0.045f * m, plant); return true;
                case "centaurea_scabiosa": AddKnapweed(b, rng, root, size * m, plant); return true;
                case "williamsonia": AddWilliamsonia(b, rng, root, size * 0.8f * m, plant); return true;
                case "cirsium": AddThistle(b, rng, root, size * m, plant); return true;
                case "gleichenites": AddGleichenites(b, rng, root, size * 0.09f * m * 1.3f, plant); return true;
                case "rosa": AddWildRose(b, rng, root, size * 0.045f * m, plant); return true;
                case "agave": AddAgave(b, rng, root, size * 0.18f * m, plant); return true;
                case "rainforest_fern": AddBirdsNestFern(b, rng, root, size * 0.09f * m * 1.9f, plant); return true;
                case "acrostichum": AddMangroveFern(b, rng, root, size * 0.09f * m * 1.8f, plant); return true;
                case "tamarix": AddTamarisk(b, rng, root, size * 0.045f * m, plant); return true;
                case "solidago": AddGoldenrod(b, rng, root, size * m, plant); return true;
                case "peltaspermum": AddPeltaspermum(b, rng, root, size * 0.045f * m, plant); return true;
                case "hostinella": AddHostinella(b, rng, root, size * 0.09f * m, plant); return true;
                case "noeggerathia": AddNoeggerathia(b, rng, root, size * 0.045f * m, plant); return true;
                case "hyparrhenia_rufa": AddJaragua(b, rng, root, size * m * 0.15f, plant); return true;
                case "selaginellites": AddSelaginellites(b, rng, root, size * 0.07f * m, plant); return true;
                case "cenchrus": AddElephantGrass(b, rng, root, size * m * 0.21f, plant); return true;
                case "tedelea": AddTedelea(b, rng, root, size * 0.09f * m * 1.1f, plant); return true;
                case "rubus": AddBramble(b, rng, root, size * 0.045f * m, plant); return true;
                case "cycadeoidea": AddCycadeoidea(b, rng, root, size * 0.8f * m * 1.4f, plant); return true;
                case "ranunculus_acris": AddMeadowButtercup(b, rng, root, size * m, plant); return true;
                case "zygopteris": AddZygopteris(b, rng, root, size * 0.09f * m * 1.2f, plant); return true;
                case "ptilophyllum": AddPtilophyllum(b, rng, root, size * 0.8f * m, plant); return true;
                case "lunularia_cruciata": AddLunularia(b, rng, root, size * 0.04f * m, plant); return true;
                case "barinophyton": AddBarinophyton(b, rng, root, size * 0.07f * m * 1.2f, plant); return true;
                case "funaria_hygrometrica": AddBonfireMoss(b, rng, root, size * 0.04f * m, plant); return true;
                case "sphenophyllum": AddSphenophyllum(b, rng, root, size * 0.09f * m * 1.4f, plant); return true;
                case "microcoleus_vaginatus": AddSoilCrust(b, rng, root, size * 0.04f * m * 1.8f, plant); return true;
                case "calluna": AddHeather(b, rng, root, size * 0.045f * m, plant); return true;
                case "nostoc_commune": AddStarJelly(b, rng, root, size * 0.04f * m * 1.8f, plant); return true;
                case "taraxacum_officinale": AddDandelion(b, rng, root, size * m, plant); return true;
                case "knautia_arvensis": AddFieldScabious(b, rng, root, size * m, plant); return true;
                case "anomozamites": AddAnomozamites(b, rng, root, size * 0.8f * m, plant); return true;
                case "rhododendron": AddRhododendron(b, rng, root, size * 0.045f * m, plant); return true;
                case "lupinus": AddLupin(b, rng, root, size * m, plant); return true;
                case "onobrychis_viciifolia": AddSainfoin(b, rng, root, size * m, plant); return true;
                case "neocalamites": AddNeocalamites(b, rng, root, size * 0.09f * m, plant); return true;
                case "dawsonites": AddDawsonites(b, rng, root, size * 0.09f * m, plant); return true;
                case "salvia": AddMeadowSage(b, rng, root, size * m, plant); return true;
                case "botryopteris": AddBotryopteris(b, rng, root, size * 0.09f * m, plant); return true;
                case "schizoneura": AddSchizoneura(b, rng, root, size * 0.09f * m, plant); return true;
                case "dicranophyllum": AddDicranophyllum(b, rng, root, size * 0.045f * m, plant); return true;
                case "euphorbia": AddCandelabraSpurge(b, rng, root, size * 0.42f * m, plant); return true;
                case "hausmannia": AddHausmannia(b, rng, root, size * 0.09f * m, plant); return true;
                case "bouteloua": AddBlueGrama(b, rng, root, size * m * 0.15f, plant); return true;
                case "trifolium": AddRedClover(b, rng, root, size * m, plant); return true;
                case "allium": AddWildOnion(b, rng, root, size * m, plant); return true;
                case "dictyophyllum": AddDictyophyllum(b, rng, root, size * 0.09f * m * 1.2f, plant); return true;
                case "phyllotheca": AddPhyllotheca(b, rng, root, size * 0.09f * m, plant); return true;
                case "alethopteris": AddMedullosan(b, rng, root, size * 0.045f * m, plant, false, true); return true; // (w10)
                case "leonotis": AddLionsEar(b, rng, root, size * m, plant); return true;
                case "angelica": AddWildAngelica(b, rng, root, size * m, plant); return true;
                case "helianthus": AddSunflower(b, rng, root, size * m, plant); return true;
                case "leymus_chinensis": AddSheepgrass(b, rng, root, size * m * 0.14f, plant); return true;
                case "lepidopteris": AddPeltaspermum(b, rng, root, size * 0.045f * m, plant); return true; // (w10) the same plant: Lepidopteris fronds + Peltaspermum seed heads
                case "hylocomium_splendens": AddStairStepMoss(b, rng, root, size * 0.04f * m, plant); return true;
                case "racomitrium_lanuginosum": AddWoollyFringeMoss(b, rng, root, size * 0.04f * m, plant); return true;
                case "ilex": AddHolly(b, rng, root, size * 0.045f * m, plant); return true;
                case "nuphar": AddYellowPondLily(b, rng, root, size * m, plant); return true;
                case "rellimia": AddRellimia(b, rng, root, size * 0.045f * m, plant); return true;
                case "weichselia": AddWeichselia(b, rng, root, size * 0.09f * m * 1.2f, plant); return true;
                case "conocephalum_conicum": AddGreatScentedLiverwort(b, rng, root, size * 0.04f * m, plant); return true;
                case "lotus_corniculatus": AddBirdsfootTrefoil(b, rng, root, size * m, plant); return true; // (w12)
                case "zosterophyllum": AddZosterophyll(b, rng, root, size * 0.07f * m, plant, false); return true; // (w12)
                case "distichophytum": AddZosterophyll(b, rng, root, size * 0.07f * m, plant, true); return true; // (w12)
                case "callistophyton": AddCallistophyton(b, rng, root, size * 0.045f * m, plant); return true; // (w12)
                case "hedeia": AddHedeia(b, rng, root, size * 0.06f * m, plant); return true; // (w12)
                case "aglaophyton": AddAglaophyton(b, rng, root, size * 0.06f * m, plant); return true; // (w12)
                case "leclercqia": AddLeclercqia(b, rng, root, size * 0.07f * m, plant); return true; // (w12)
                case "rhacophyton": AddRhacophyton(b, rng, root, size * 0.09f * m, plant); return true; // (w12)
                case "archaeosigillaria": AddArchaeosigillaria(b, rng, root, size * 0.07f * m, plant); return true; // (w12)
                case "vaccinium": AddBilberry(b, rng, root, size * 0.045f * m, plant); return true; // (w12)
                case "marattiopsis": AddMarattiopsis(b, rng, root, size * 0.09f * m * 2f, plant); return true; // (w11)
                case "autunia": AddCallipterid(b, rng, root, size * 0.045f * m, plant, false); return true; // (w11)
                case "comia": AddCallipterid(b, rng, root, size * 0.045f * m, plant, true); return true; // (w11)
                case "sphenopteridium": AddSphenopteridium(b, rng, root, size * 0.09f * m * 1.3f, plant); return true; // (w11)
                case "pertica": AddPertica(b, rng, root, size * 0.09f * m * 1.6f, plant); return true; // (w11)
                case "triodia": AddSpinifex(b, rng, root, size * m * 0.3f, plant); return true; // (w11)
                case "eriophorum": AddCottongrass(b, rng, root, size * m, plant); return true; // (w11)
                case "strelitzia": AddBirdOfParadise(b, rng, root, size * m, plant); return true; // (w11)
                case "lilium": AddLily(b, rng, root, size * m, plant); return true; // (w11)
                case "kniphofia": AddRedHotPoker(b, rng, root, size * m, plant); return true; // (w11)
                case "supaia": AddSupaia(b, rng, root, size * 0.045f * m, plant); return true; // (w13)
                case "tetraxylopteris": AddAneurophyte(b, rng, root, size * 0.045f * m, plant, true); return true; // (w14)
                case "aneurophyton": AddAneurophyte(b, rng, root, size * 0.045f * m, plant, false); return true; // (w14)
                case "ruffordia": AddRuffordia(b, rng, root, size * 0.09f * m * 1.2f, plant); return true; // (w13)
                case "haskinsia": AddHaskinsia(b, rng, root, size * 0.07f * m, plant); return true; // (w13)
                case "duisbergia": AddDuisbergia(b, rng, root, size * 0.07f * m, plant); return true; // (w13)
                case "chaloneria": AddChaloneria(b, rng, root, size * 0.07f * m, plant); return true; // (w14)
                case "carex_myosuroides": AddKobresia(b, rng, root, size * m * 0.16f, plant); return true; // (w13)
                case "macroneuropteris": AddMedullosan(b, rng, root, size * 0.045f * m, plant, false, false, true); return true; // (w14)
                case "haloxylon": AddSaxaul(b, rng, root, size * 0.045f * m, plant); return true; // (w13)
                case "danaeopsis": AddDanaeopsis(b, rng, root, size * 0.09f * m * 2.3f, plant); return true; // (w14)
                case "cooksonia": AddCooksonia(b, rng, root, size * 0.06f * m, plant); return true; // (w13)
                case "baragwanathia": AddBaragwanathia(b, rng, root, size * 0.07f * m * 1.4f, plant); return true; // (w13)
                case "anthoceros_agrestis": AddHornwort(b, rng, root, size * 0.06f * m * 1.3f, plant, true); return true; // (w14)
                case "senftenbergia": AddSenftenbergia(b, rng, root, size * 0.09f * m * 1.3f, plant); return true; // (w13)
                case "dryas": AddMountainAvens(b, rng, root, size * m * 1.6f, plant); return true; // (w14)
                case "rhynia": AddRhynia(b, rng, root, size * 0.06f * m, plant, size * 0.006f); return true; // (w13)
                case "leucanthemum_vulgare": AddOxeyeDaisy(b, rng, root, size * m, plant); return true; // (w14)
                case "marchantites": AddMarchantites(b, rng, root, size * 0.04f * m, plant); return true; // (w14)
                case "digitalis": AddFoxglove(b, rng, root, size * m, plant); return true; // (w14)
                case "otozamites": AddOtozamites(b, rng, root, size * 0.8f * m, plant); return true; // (w16)
                case "klukia": AddKlukia(b, rng, root, size * 0.09f * m * 1.3f, plant); return true; // (w16)
                case "yarravia": AddG3Early(b, rng, root, size * 0.06f * m, plant, 0); return true; // (mi-g3)
                case "renalia": AddG3Early(b, rng, root, size * 0.068f * m, plant, 1); return true; // (mi-g3; mi-g4: one larger plant per clump, tile budget)
                case "huvenia": AddG3Early(b, rng, root, size * 0.06f * m, plant, 2); return true; // (mi-g3)
                case "stockmansella": AddG3Early(b, rng, root, size * 0.06f * m, plant, 3); return true; // (mi-g3)
                case "lyonophyton": AddG3Early(b, rng, root, size * 0.06f * m, plant, 4); return true; // (mi-g3)
                case "sciadophyton": AddG3Early(b, rng, root, size * 0.06f * m, plant, 5); return true; // (mi-g3)
                case "kidstonophyton": AddG3Early(b, rng, root, size * 0.06f * m, plant, 6); return true; // (mi-g3)
                case "remyophyton": AddG3Early(b, rng, root, size * 0.06f * m, plant, 7); return true; // (mi-g3)
                case "hyenia": AddG3Devonian(b, rng, root, size * 0.09f * m, plant, 0); return true; // (mi-g3)
                case "trimerophyton": AddG3Devonian(b, rng, root, size * 0.09f * m, plant, 1); return true; // (mi-g3)
                case "stauropteris": AddG3Devonian(b, rng, root, size * 0.09f * m, plant, 2); return true; // (mi-g3)
                case "eophyllophyton": AddG3Devonian(b, rng, root, size * 0.09f * m, plant, 3); return true; // (mi-g3)
                case "metzgeriothallus": AddG3Thalloid(b, rng, root, size * 0.04f * m, plant, 0); return true; // (mi-g3)
                case "pallaviciniites": AddG3Thalloid(b, rng, root, size * 0.04f * m, plant, 1); return true; // (mi-g3)
                case "wielandiella": AddG3Wielandiella(b, rng, root, size * 0.8f * m, plant, 0); return true; // (mi-g3)
                case "williamsoniella": AddG3Wielandiella(b, rng, root, size * 0.8f * m, plant, 1); return true; // (mi-g3)
                case "eusphenopteris": AddG3Fern(b, rng, root, size * 0.09f * m, plant, 0); return true; // (mi-g3)
                case "corynepteris": AddG3Fern(b, rng, root, size * 0.09f * m, plant, 1); return true; // (mi-g3)
                case "ankyropteris": AddG3Fern(b, rng, root, size * 0.09f * m, plant, 2); return true; // (mi-g3)
                case "emplectopteris": AddG3Fern(b, rng, root, size * 0.1f * m, plant, 3); return true; // (mi-g3; mi-g4: fewer, larger fronds, tile budget)
                case "eboracia": AddG3Fern(b, rng, root, size * 0.09f * m, plant, 4); return true; // (mi-g3)
                case "onychiopsis": AddG3Fern(b, rng, root, size * 0.09f * m, plant, 5); return true; // (mi-g3)
                case "rhacopteris": AddG3Fern(b, rng, root, size * 0.09f * m, plant, 6); return true; // (mi-g3)
                case "lycopodiopsis": AddG3Lycopsid(b, rng, root, size * 0.07f * m, plant, 0); return true; // (mi-g3)
                case "annalepis": AddG3Lycopsid(b, rng, root, size * 0.07f * m, plant, 1); return true; // (mi-g3)
                case "adoketophyton": AddG3Lycopsid(b, rng, root, size * 0.07f * m, plant, 2); return true; // (mi-g3)
                case "colpodexylon": AddLeclercqia(b, rng, root, size * 0.085f * m, plant, 2, 3); return true; // (mi-g4: 2 larger stems, tile budget) // (mi-g3: forked-leaf protolepidodendralean like Leclercqia)
                case "phylladoderma": AddG3SeedShrub(b, rng, root, size * 0.045f * m, plant, 0); return true; // (mi-g3)
                case "pachypteris": AddG3SeedShrub(b, rng, root, size * 0.045f * m, plant, 1); return true; // (mi-g3)
                case "pentoxylon": AddG3SeedShrub(b, rng, root, size * 0.045f * m, plant, 2); return true; // (mi-g3)
                case "aethophyllum": AddG3SeedShrub(b, rng, root, size * 0.045f * m, plant, 3); return true; // (mi-g3)
                case "leptocycas": AddG3Leptocycas(b, rng, root, size * 0.8f * m, plant); return true; // (mi-g3)
                case "sanmiguelia": AddG3Sanmiguelia(b, rng, root, size * m, plant); return true; // (mi-g3)
                case "sarracenia": AddG4Sarracenia(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "ananas_comosus": AddG4Pineapple(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "barnebyanthus": AddG4PeaHerb(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "guzmania_lingulata": AddG4Tank(b, rng, root, size * m, plant, 0); return true; // (mi-g4)
                case "aechmea_fasciata": AddG4Tank(b, rng, root, size * m, plant, 1); return true; // (mi-g4)
                case "vriesea_splendens": AddG4Tank(b, rng, root, size * m, plant, 2); return true; // (mi-g4)
                case "nepenthes": AddG4Nepenthes(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "triticum_dicoccoides": AddG4Grass(b, rng, root, size * m, plant, 0); return true; // (mi-g4)
                case "spartina_anglica": AddG4Grass(b, rng, root, size * m, plant, 1); return true; // (mi-g4)
                case "lythrum": AddG4Loosestrife(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "gentiana": AddG4Gentian(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "rafflesia": AddG4Rafflesia(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "lavandula": AddG4Lavender(b, rng, root, size * 0.045f * m, plant); return true; // (mi-g4)
                case "yucca": AddG4JoshuaTree(b, rng, root, size * 0.18f * m, plant); return true; // (mi-g4: Yucca brevifolia)
                case "fouquieria": AddG4Ocotillo(b, rng, root, size * 0.045f * m, plant); return true; // (mi-g4)
                case "lithops": AddG4Lithops(b, rng, root, size * 0.18f * m, plant); return true; // (mi-g4)
                case "iris_pseudacorus": AddG4YellowFlag(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "echinocactus": AddG4GoldenBarrel(b, rng, root, size * 0.2f * m, plant); return true; // (mi-g4)
                case "syntrichia_caninervis": AddG4DesertMoss(b, rng, root, size * 0.04f * m); return true; // (mi-g4)
                case "phalaenopsis_amabilis": AddG4Orchid(b, rng, root, size * m, plant, 0); return true; // (mi-g4)
                case "cypripedium_calceolus": AddG4Orchid(b, rng, root, size * m, plant, 1); return true; // (mi-g4)
                case "ophrys_apifera": AddG4Orchid(b, rng, root, size * m, plant, 2); return true; // (mi-g4)
                case "meliorchis": AddG4Orchid(b, rng, root, size * m, plant, 3); return true; // (mi-g4)
                case "succinanthera": AddG4Orchid(b, rng, root, size * m, plant, 4); return true; // (mi-g4)
                case "welwitschiophyllum": AddWelwitschia(b, rng, root, size * 0.18f * m * 1.3f, plant); return true; // (mi-g4: leaves only known; habit after Welwitschia)
                case "monanthesia": AddCycadeoidea(b, rng, root, size * 0.8f * m * 1.4f, plant); return true; // (mi-g4: a cycadeoid trunk with cones among the leaf bases)
                case "azolla": AddG4Azolla(b, rng, root, size * m, plant.Tint, size); return true; // (mi-g4)
                case "cladium": AddG4Sawgrass(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "zingiberopsis": AddG4Zingiberopsis(b, rng, root, size * m, plant); return true; // (mi-g4)
                case "canrightia": AddG4CretHerb(b, rng, root, size * m, plant, 0); return true; // (mi-g4)
                case "leefructus": AddG4CretHerb(b, rng, root, size * m, plant, 1); return true; // (mi-g4)
                case "hyrcantha": AddG4CretHerb(b, rng, root, size * m, plant, 2); return true; // (mi-g4)
                case "callianthus": AddG4CretHerb(b, rng, root, size * m, plant, 3); return true; // (mi-g4)
                case "silvianthemum": AddG4CretHerb(b, rng, root, size * m, plant, 4); return true; // (mi-g4)
                case "teixeiraea": AddG4CretHerb(b, rng, root, size * m, plant, 5); return true; // (mi-g4)
                case "klitzschophyllites": AddG4CretHerb(b, rng, root, size * m, plant, 6); return true; // (mi-g4)
                case "araripia": AddG4MagShrub(b, rng, root, size * 0.045f * m, plant, 0); return true; // (mi-g4)
                case "endressinia": AddG4MagShrub(b, rng, root, size * 0.045f * m, plant, 1); return true; // (mi-g4)
                case "virginianthus": AddG4MagShrub(b, rng, root, size * 0.045f * m, plant, 2); return true; // (mi-g4)
                case "riccardiothallus": AddRiccardiothallus(b, rng, root, size * 0.04f * m, plant); return true; // (mi-g)
                case "horneophyton": AddMiRhynie(b, rng, root, size * 0.06f * m * 1.3f, plant, 0); return true; // (mi-g)
                case "nothia": AddMiRhynie(b, rng, root, size * 0.06f * m * 1.3f, plant, 1); return true; // (mi-g)
                case "ibyka": AddIbyka(b, rng, root, size * 0.09f * m, plant); return true; // (mi-g)
                case "phragmites": AddMiReed(b, rng, root, size * m, plant, 0); return true; // (mi-g)
                case "typha": AddMiReed(b, rng, root, size * m, plant, 1); return true; // (mi-g)
                case "papyrus": AddMiReed(b, rng, root, size * m, plant, 2); return true; // (mi-g)
                case "salopella": AddMiRhyniophyte(b, rng, root, size * 0.06f * m, plant, 0); return true; // (mi-g)
                case "tortilicaulis": AddMiRhyniophyte(b, rng, root, size * 0.06f * m, plant, 1); return true; // (mi-g)
                case "steganotheca": AddMiRhyniophyte(b, rng, root, size * 0.06f * m, plant, 2); return true; // (mi-g)
                case "uskiella": AddMiRhyniophyte(b, rng, root, size * 0.06f * m, plant, 3); return true; // (mi-g)
                case "caia": AddMiRhyniophyte(b, rng, root, size * 0.06f * m, plant, 4); return true; // (mi-g)
                case "aberlemnia": AddMiRhyniophyte(b, rng, root, size * 0.06f * m, plant, 5); return true; // (mi-g)
                case "junggaria": AddMiRhyniophyte(b, rng, root, size * 0.06f * m, plant, 6); return true; // (mi-g)
                case "hicklingia": AddMiRhyniophyte(b, rng, root, size * 0.06f * m, plant, 7); return true; // (mi-g)
                case "cooksonia_barrandei": case "trilete_spore_plant": AddCooksonia(b, rng, root, size * 0.06f * m, plant); return true; // (mi-g: Cooksonia trumpets)
                case "salix_arctica": AddMiDwarfShrub(b, rng, root, size * 0.045f * m, plant, 0); return true; // (mi-g)
                case "betula_nana": AddMiDwarfShrub(b, rng, root, size * 0.045f * m, plant, 1); return true; // (mi-g)
                case "carex_duriuscula": AddMiGrass(b, rng, root, size * m, plant, 0); return true; // (mi-g)
                case "changii_indicum": AddMiGrass(b, rng, root, size * m, plant, 1); return true; // (mi-g)
                case "saguaro": AddSaguaro(b, rng, root, size * 0.42f * m, plant); return true; // (mi-g)
                case "larrea": AddCreosote(b, rng, root, size * 0.045f * m, plant); return true; // (mi-g)
                case "welwitschia": AddWelwitschia(b, rng, root, size * 0.18f * m * 1.3f, plant); return true; // (mi-g)
                case "nymphaea": AddNymphaea(b, rng, root, size * m, plant); return true; // (mi-g)
                case "archaefructus": AddArchaefructus(b, rng, root, size * m * 0.15f, plant); return true; // (mi-g)
                case "yuccites": AddYuccites(b, rng, root, size * 0.18f * m, plant); return true; // (mi-g)
                case "protolepidodendron": AddDrepanophycus(b, rng, root, size * 0.07f * m * 1.25f, plant, true); return true; // (mi-g)
                case "sporogonites": AddSporogonites(b, rng, root, size * 0.04f * m, plant); return true; // (mi-g2)
                case "sawdonia": AddMiSpinyZoster(b, rng, root, size * 0.07f * m, plant, 0); return true; // (mi-g2)
                case "crenaticaulis": AddMiSpinyZoster(b, rng, root, size * 0.07f * m, plant, 1); return true; // (mi-g2)
                case "serrulacaulis": AddMiSpinyZoster(b, rng, root, size * 0.07f * m, plant, 2); return true; // (mi-g2)
                case "discalis": AddMiSpinyZoster(b, rng, root, size * 0.07f * m, plant, 3); return true; // (mi-g2)
                case "gosslingia": AddMiSpinyZoster(b, rng, root, size * 0.07f * m, plant, 4); return true; // (mi-g2)
                case "tingia": AddTingia(b, rng, root, size * 0.8f * m, plant); return true; // (mi-g2)
                case "psygmophyllum": AddPsygmophyllum(b, rng, root, size * 0.045f * m, plant); return true; // (mi-g2)
                case "lobatannularia": AddLobatannularia(b, rng, root, size * 0.09f * m, plant); return true; // (mi-g2)
                case "eohostimella": AddMiSpinyZoster(b, rng, root, size * 0.07f * m, plant, 5); return true; // (mi-g2)
                case "ventarura": AddMiSpinyZoster(b, rng, root, size * 0.07f * m, plant, 6); return true; // (mi-g2)
                case "bathurstia": AddMiSpinyZoster(b, rng, root, size * 0.07f * m, plant, 6); return true; // (mi-g2)
                case "moresnetia": AddElkinsia(b, rng, root, size * 0.09f * m * 3f, plant); return true; // (mi-g2: cupulate seed fern like Elkinsia)
                case "taeniocrada": AddTaeniocrada(b, rng, root, size * m, plant); return true; // (mi-g2)
                case "eviostachya": AddMiWhorledSphen(b, rng, root, size * 0.09f * m, plant, 0); return true; // (mi-g2)
                case "iridopteris": AddMiWhorledSphen(b, rng, root, size * 0.09f * m, plant, 1); return true; // (mi-g2)
                case "trizygia": AddMiWhorledSphen(b, rng, root, size * 0.09f * m, plant, 2); return true; // (mi-g2)
                case "monetianthus": AddMiFloater(b, rng, root, size * m, plant, 0); return true; // (mi-g2)
                case "microvictoria": AddMiFloater(b, rng, root, size * m, plant, 1); return true; // (mi-g2)
                case "pluricarpellatia": AddMiFloater(b, rng, root, size * m, plant, 2); return true; // (mi-g2)
                case "cobbania": AddMiFloater(b, rng, root, size * m, plant, 3); return true; // (mi-g2)
                case "eichhornia": AddMiFloater(b, rng, root, size * m, plant, 4); return true; // (mi-g2)
                case "azolla_arctica": AddAzolla(b, rng, root, size * m, plant.Tint); return true; // (mi-g2: a floating fern, no flowers)
                case "muscites": AddMiLeafyMoss(b, rng, root, size * 0.04f * m, plant, 0); return true; // (mi-g2)
                case "hepaticites": AddMiLeafyMoss(b, rng, root, size * 0.04f * m, plant, 1); return true; // (mi-g2)
                case "protosphagnum": AddMiLeafyMoss(b, rng, root, size * 0.04f * m, plant, 2); return true; // (mi-g2)
                case "naiadita": AddMiLeafyMoss(b, rng, root, size * 0.04f * m, plant, 3); return true; // (mi-g2)
                case "polysporia": AddMiSmallLycopsid(b, rng, root, size * 0.07f * m, plant, 0); return true; // (mi-g2)
                case "paurodendron": AddMiSmallLycopsid(b, rng, root, size * 0.07f * m, plant, 1); return true; // (mi-g2)
                case "oxroadia": AddMiSmallLycopsid(b, rng, root, size * 0.07f * m, plant, 2); return true; // (mi-g2)
                case "runcaria": AddRuncaria(b, rng, root, size * 0.045f * m, plant); return true; // (mi-g2)
                case "elkinsia": AddElkinsia(b, rng, root, size * 0.09f * m * 1.2f, plant); return true; // (mi-g)
                case "drepanophycus": AddDrepanophycus(b, rng, root, size * 0.07f * m * 1.25f, plant); return true; // (mi-g)
                case "frullania_cretacea": AddFrullania(b, rng, root, size * 0.04f * m, plant); return true; // (mi-g)
                case "cryptospore_moss": AddCryptophyte(b, rng, root, size * 0.04f * m, plant, 0); return true; // (mi-g)
                case "tetrad_plant": AddCryptophyte(b, rng, root, size * 0.04f * m, plant, 1); return true; // (mi-g)
                case "dyad_spore_plant": AddCryptophyte(b, rng, root, size * 0.04f * m, plant, 2); return true; // (mi-g)
                case "oman_sporangia": AddCryptophyte(b, rng, root, size * 0.04f * m, plant, 3); return true; // (mi-g)
                default:
                    if (!oldShrub) return false;
                    AddShapedShrub(b, rng, root, size * 0.045f * m, plant.shape); // the form's shape, damped
                    return true;
            }
        }

        // ---- Ground ferns, shared frond (w00: osmunda, cladophlebis, sphenopteris) ----

        // One pinnate frond from `foot`, heading out along `az` (horizontal) at `rise` radians above
        // the horizontal, its tip `arch` (of its length L) below the straight line. The lowest
        // `stipe` is a bare stalk; above it `pairs` pairs of pinnae, the longest `pinna` x L, angled
        // `fwd` radians toward the tip, each with `lobes` leaflets a side `lobe` x its length (0 =
        // one narrow blade); `oblong` leaflets are quads (royal fern), else teeth. The top `fertile`
        // fraction bears shrunken spore-bearing pinnae in `spore` instead.
        static void GFrond(Builder b, Vector3 foot, Vector3 az, float L, float rise, float arch, float stipe, int pairs,
                           float pinna, float fwd, int lobes, float lobe, bool oblong, Color leaf, Color stalk,
                           float fertile, Color spore, float baseShort = 0.65f)
        {
            var d0 = az * Mathf.Cos(rise) + Vector3.up * Mathf.Sin(rise);
            Vector3 P(float t) => foot + d0 * (L * t) + Vector3.down * (arch * L * t * t);
            Vector3 T(float t) => (d0 - Vector3.down * 0f + Vector3.down * (2f * arch * t)).normalized;
            var side = Vector3.Cross(Vector3.up, az).normalized;
            const int seg = 3;
            for (int i = 0; i < seg; i++)
            {
                float t0 = i / (float)seg, t1 = (i + 1) / (float)seg;
                Rod(b, P(t0), P(t1), L * 0.011f * (1f - 0.75f * t0), L * 0.011f * (1f - 0.75f * t1), stalk, stalk, false);
            }
            for (int i = 0; i < pairs; i++)
            {
                float u = (i + 0.35f) / pairs, t = stipe + (1f - stipe) * u;
                float len = pinna * L * Mathf.Lerp(baseShort, 1f, Mathf.Clamp01(u * 3.5f)) * (1f - 0.8f * Mathf.Pow(u, 2.4f));
                bool fert = u > 1f - fertile;
                var at = P(t); var tan = T(t);
                var sd = (side - tan * Vector3.Dot(side, tan)).normalized;
                var face = Vector3.Cross(tan, sd).normalized; if (face.y < 0f) face = -face;
                for (int k = -1; k <= 1; k += 2)
                {
                    var dir = (sd * (k * Mathf.Cos(fwd)) + tan * Mathf.Sin(fwd) - face * 0.12f).normalized;
                    var off = tan * (k * 0.012f * L); // the pinnae alternate a little
                    if (fert) GPinna(b, at + off, dir, face, len * 0.5f, 0, 0.3f, false, spore * (0.9f + 0.1f * k));
                    else GPinna(b, at + off, dir, face, len, lobes, lobe, oblong, leaf * (1f + 0.03f * k));
                }
            }
            // the frond's tip: a last small pinna straight on
            var tt = T(1f);
            var tf = Vector3.Cross(tt, side).normalized; if (tf.y < 0f) tf = -tf;
            GPinna(b, P(1f) - tt * 0.02f * L, tt, tf, pinna * L * 0.3f, lobes > 0 ? Mathf.Max(1, lobes / 2) : 0, lobe, oblong, fertile > 0f ? spore : leaf);
        }

        // One pinna from `at` along `dir`, its upper side `face`: a comb of `lobes` leaflets a side
        // (each `lobe` x len, shorter toward the tip) or, with lobes 0, one narrow blade
        static void GPinna(Builder b, Vector3 at, Vector3 dir, Vector3 face, float len, int lobes, float lobe, bool oblong, Color c)
        {
            var lat = Vector3.Cross(face, dir).normalized;
            var tip = at + dir * len;
            if (lobes <= 0)
            {
                float w = len * lobe;
                Sheet(b, at, at + dir * (len * 0.45f) + lat * w, tip, c);
                Sheet(b, at, tip, at + dir * (len * 0.45f) - lat * w, Tone(c, 0.95f));
                return;
            }
            float span = len * 0.9f, step = span / lobes;
            for (int j = 0; j < lobes; j++)
            {
                float a = j * step, shrink = 1f - 0.55f * j / lobes;
                float ll = lobe * len * shrink;
                for (int s = -1; s <= 1; s += 2)
                {
                    var b0 = at + dir * a;
                    var b1 = at + dir * (a + step * 0.9f);
                    var col = Tone(c, s < 0 ? 1.04f : 0.96f);
                    var droop = -face * (ll * 0.18f);
                    if (oblong)
                    {
                        var t0 = b0 + dir * (step * 0.35f) + lat * (s * ll) + droop;
                        var t1 = b1 + dir * (step * 0.25f) + lat * (s * ll * 0.92f) + droop;
                        Sheet(b, b0, b1, t1, col);
                        Sheet(b, b0, t1, t0, Tone(col, 1.03f));
                    }
                    else Sheet(b, b0, b1, b0 + dir * (step * 0.9f) + lat * (s * ll) + droop, col);
                }
            }
            Sheet(b, at + dir * (span - step * 0.2f) + lat * (lobe * len * 0.2f), tip, at + dir * (span - step * 0.2f) - lat * (lobe * len * 0.2f), c);
        }

        // ---- Royal fern (osmunda) ----

        // Osmunda regalis: a vase-shaped clump, 8-12 bipinnate fronds (stipe ~1/4, 6-7 pinna pairs
        // of oblong, well-spaced pinnules) rising from a dark fibrous crown; the inner fronds
        // steeper, many tipped with a contracted rusty fertile panicle. `s` = frond length.
        static void AddRoyalFern(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.65f, 0.9f)); // pale fresh green
            var stalk = Tone(leaf, 0.85f);
            var spore = TryColor(plant.fruit, out var fc) ? fc : new Color(0.72f, 0.42f, 0.18f);
            AddBlob(b, rng, root + Vector3.up * 0.03f * s, 0.07f * s, 0.6f, 0, new Color(0.24f, 0.18f, 0.12f)); // the fibrous crown
            int n = rng.Next(8, 12);
            int fertileFronds = rng.NextDouble() < 0.7 ? rng.Next(2, 4) : 0;
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                bool inner = i < fertileFronds + 1;
                float a = turn + i * 2.39996f; // golden-angle spiral round the crown
                var az = Around(a);
                float L = s * Range(rng, 0.85f, 1.1f) * (inner ? 1.08f : 1f);
                float rise = inner ? Range(rng, 1.1f, 1.28f) : Range(rng, 0.72f, 1.02f);
                float arch = inner ? Range(rng, 0.06f, 0.14f) : Range(rng, 0.26f, 0.4f);
                var foot = root + az * 0.03f * s + Vector3.up * 0.02f * s;
                GFrond(b, foot, az, L, rise, arch, 0.24f, 6, 0.27f, 0.5f, 0, 0.15f, true, // (pinnae as narrow blades: kept cheap, many clumps a tile)
                       Vary(rng, leaf), stalk, i < fertileFronds ? 0.3f : 0f, Vary(rng, spore));
            }
        }

        // ---- Matonia (matonia) ----

        // Matonia pectinata (and the Mesozoic Phlebopteris): a creeping rhizome sending up single
        // fronds well apart, each a long bare dark stipe (~0.6-1.5 m) topped by a flat pedate fan of
        // 12-26 long, narrow, comb-like segments spread almost round, like a parasol. `s` = old frond
        // scale; one clump = 3-5 fronds along the rhizome.
        static void AddMatonia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.55f, 0.8f));
            var stipeC = new Color(0.30f, 0.21f, 0.15f);
            float turn = Turn(rng);
            var line = Around(turn);
            int n = rng.Next(2, 4);
            for (int i = 0; i < n; i++)
            {
                var foot = root + line * ((i - (n - 1) * 0.5f) * 0.3f * s) + Around(Turn(rng)) * Range(rng, 0f, 0.08f) * s;
                float h = s * Range(rng, 0.65f, 0.95f);
                var top = foot + Vector3.up * h + Around(Turn(rng)) * Range(rng, 0.03f, 0.12f) * h;
                AddLimb(b, foot - Vector3.up * 0.01f * s, top, 0.016f * s, 0.011f * s, Vary(rng, stipeC));
                // the pedate fan: segments radiating round ~320 deg, the gap where the stipe joins
                int segs = rng.Next(11, 15);
                float gap = Turn(rng), span = Range(rng, 5.2f, 5.8f);
                float len = s * Range(rng, 0.55f, 0.68f);
                var c = Vary(rng, leaf);
                for (int k = 0; k < segs; k++)
                {
                    float a = gap + (6.283f - span) * 0.5f + span * (k + 0.5f) / segs + Range(rng, -0.06f, 0.06f);
                    // the middle segments longest, the outer (pedate) ones shorter
                    float mid = 1f - Mathf.Abs((k + 0.5f) / segs - 0.5f) * 2f;
                    float l = len * Mathf.Lerp(0.7f, 1.05f, mid) * Range(rng, 0.9f, 1.05f);
                    AddFrond(b, top, Around(a), l, l * 0.12f, l * Range(rng, 0.08f, 0.16f), l * 0.11f, c * Range(rng, 0.94f, 1.05f), FrondCut.Pinnate, 9);
                }
            }
        }

        // ---- Clubmoss (lycopodium) ----

        // Lycopodium clavatum (staghorn clubmoss): runners creeping over the ground, rooting as they
        // go, sending up forked, bottle-brush shoots (5-15 cm) densely clad in needle leaves; the
        // fertile ones end in a long bare stalk carrying 1-3 slender yellow cones. `h` = the tallest shoot.
        static void AddStaghornClubmoss(Builder b, System.Random rng, Vector3 root, float h)
        {
            var leaf = Shade(rng, L(LycopsidLeaf)) * 1.5f; // bright yellow-green
            var cone = Shade(rng, Sporangium, 0.08f);
            var stalk = Color.Lerp(leaf, cone, 0.45f);
            float a0 = Turn(rng);
            for (int r = 0, nr = rng.Next(2, 4); r < nr; r++)
            {
                // a runner: a low wavy line through the clump, shoots standing up along it
                var dir = Around(a0 + r * Mathf.PI * 2f / nr + Range(rng, -0.3f, 0.3f));
                var side = Vector3.Cross(Vector3.up, dir);
                var pts = new List<Vector3>(); var rad = new List<float>();
                float reach = Range(rng, 0.8f, 1.1f) * h;
                for (int i = 0; i <= 4; i++)
                {
                    float t = i / 4f;
                    pts.Add(root + dir * (reach * t) + side * (Mathf.Sin(t * 5f + r) * 0.08f * h) + Vector3.up * 0.025f * h);
                    rad.Add(0.035f * h);
                }
                Tube(b, pts, rad, leaf * 0.85f, 4, null, null, null, true, 0.4f);
                for (int k = 0, ns = rng.Next(4, 6); k < ns; k++)
                {
                    var foot = Vector3.Lerp(pts[0], pts[4], (k + 0.6f) / ns);
                    bool fertile = showCones && rng.NextDouble() < 0.45;
                    ClubShoot(b, rng, foot, h * Range(rng, 0.45f, 0.7f), Vary(rng, leaf), fertile, stalk, cone);
                }
            }
        }

        // One upright shoot: a bristly stem forking once or twice into upturned branches (the
        // needles as a jagged sleeve), or a fertile shoot's bare stalk with 1-3 cones
        static void ClubShoot(Builder b, System.Random rng, Vector3 foot, float len, Color leaf, bool fertile, Color stalk, Color cone)
        {
            var lean = Around(Turn(rng)) * 0.18f;
            var dir = (Vector3.up + lean).normalized;
            var fork = foot + dir * len * 0.35f;
            Bristle(b, foot, fork, len * 0.085f, leaf);
            var side = Vector3.Cross(dir, Around(Turn(rng))).normalized;
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * 0.32f)).normalized;
                var tip = fork + d * len * 0.45f;
                Bristle(b, fork, tip, len * 0.075f, leaf * 1.06f);
                if (fertile && k < 0)
                {
                    // the peduncle, then the cones (L. clavatum: 2-3 cm, 5 mm thick, often in pairs)
                    var top = tip + Vector3.up * len * 0.45f;
                    Rod(b, tip, top, len * 0.018f, len * 0.014f, stalk, stalk, false);
                    int nc = rng.Next(1, 3);
                    for (int c = 0; c < nc; c++)
                    {
                        var cd = (Vector3.up + side * ((c - (nc - 1) * 0.5f) * 0.5f)).normalized;
                        Bristle(b, top, top + cd * len * 0.42f, len * 0.045f, cone); // (a slim cone: four-sided, tapering)
                    }
                }
                else Bristle(b, tip, tip + (d + Vector3.up).normalized * len * 0.25f, len * 0.06f, leaf * 1.12f); // the upturned tip
            }
        }

        // A short stem clad in needle leaves: a four-sided sleeve whose middle ring is wider and
        // half-turned, so its outline is jagged like the needles' tips (16 triangles)
        static void Bristle(Builder b, Vector3 from, Vector3 to, float r, Color c)
        {
            var pts = new List<Vector3> { from, Vector3.Lerp(from, to, 0.5f), to };
            var rad = new List<float> { r * 0.8f, r * 1.15f, r * 0.5f };
            Tube(b, pts, rad, c, 4, ring => ring == 1 ? 1.1f : 0.85f, null, null, true, 0.45f);
        }

        // ---- Spikemoss (selaginella) ----

        // Creeping spikemoss (Selaginella kraussiana and kin): a low mat of flattened, feathery
        // sprays, each shoot's leaves set in four rows in one plane, branching again and again to
        // the side; the tips lift a little. Small square cones at a few tips. `h` = the clump size.
        static void AddSpikemossMat(Builder b, System.Random rng, Vector3 root, float h)
        {
            var leaf = Shade(rng, L(LycopsidLeaf)) * 1.55f; // bright, fresh green
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(5, 8); i < n; i++)
            {
                var dir = (Around(a0 + i * Mathf.PI * 2f / n + Range(rng, -0.25f, 0.25f)) + Vector3.up * Range(rng, 0.12f, 0.3f)).normalized;
                SelaSpray(b, rng, root + Vector3.up * 0.01f * h, dir, h * Range(rng, 0.42f, 0.55f), h * 0.075f, 2, Vary(rng, leaf, 0.08f));
            }
        }

        // A flat spray: the axis as a narrow leafy ribbon (leaves in its plane), with branches to
        // alternate sides, each of which branches again (`depth` levels)
        static void SelaSpray(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float w, int depth, Color c)
        {
            var flatSide = Vector3.Cross(Vector3.up, dir).normalized;
            var face = Vector3.Cross(dir, flatSide).normalized; if (face.y < 0f) face = -face;
            int segs = depth >= 2 ? 3 : 2;
            var p = at;
            for (int i = 0; i < segs; i++)
            {
                float t = (i + 1f) / segs;
                var d = (dir + Vector3.down * 0.12f * t + face * 0.05f).normalized; // droops, then the tip lifts
                var q = at + dir * (len * t) + Vector3.down * (0.08f * len * t * t);
                float w0 = w * (1f - 0.55f * i / segs), w1 = w * (1f - 0.55f * t);
                // the ribbon with a jagged margin: leaves stand out at the joint
                Sheet(b, p - flatSide * w0, p + flatSide * w0, q + flatSide * w1, Tone(c, 1f + 0.04f * i));
                Sheet(b, p - flatSide * w0, q + flatSide * w1, q - flatSide * w1, Tone(c, 0.96f + 0.04f * i));
                if (depth > 0 && i < segs - 1)
                    for (int k = -1; k <= 1; k += 2)
                    {
                        if (rng.NextDouble() < 0.2) continue;
                        var bd = (d + flatSide * (k * Range(rng, 0.9f, 1.3f))).normalized;
                        SelaSpray(b, rng, Vector3.Lerp(p, q, k < 0 ? 0.3f : 0.75f), bd, len * Range(rng, 0.42f, 0.52f), w * 0.8f, depth - 1, Tone(c, 1.05f));
                    }
                p = q;
            }
            if (depth == 0 && showCones && rng.NextDouble() < 0.06) // a little four-angled cone at the tip
                Strobilus(b, rng, p, (dir + Vector3.up * 0.8f).normalized, len * 0.35f, w * 0.9f, Shade(rng, Sporangium, 0.08f));
        }

        // ---- Sensitive fern (onoclea) ----

        // One flat leaf-part from `at` along `dir` in the plane of `lat`, upper side `face`: a blade
        // `len` long, `width` at its widest (a third of the way out), its margin cut into `lobes`
        // shallow round lobes a side; single-sided, facing up (the map looks down). 4 x lobes tris.
        static void LobedBlade(Builder b, Vector3 at, Vector3 dir, Vector3 lat, Vector3 face, float len, float width, int lobes, float droop, Color c)
        {
            Vector3 Mid(float t) => at + dir * (len * t) - face * (droop * len * t * t);
            float W(float t) => width * (t < 0.3f ? Mathf.Lerp(0.75f, 1f, t / 0.3f) : Mathf.Lerp(1f, 0.12f, (t - 0.3f) / 0.7f));
            for (int k = -1; k <= 1; k += 2)
            {
                var col = Tone(c, k < 0 ? 1.03f : 0.95f);
                for (int j = 0; j < lobes; j++)
                {
                    float t0 = j / (float)lobes, t1 = (j + 1) / (float)lobes, tm = (t0 + t1) * 0.5f;
                    var m0 = Mid(t0); var m1 = Mid(t1);
                    var e0 = m0 + lat * (k * W(t0) * 0.7f);          // the sinus between lobes
                    var em = Mid(tm) + lat * (k * W(tm));             // the lobe's rounded crest
                    var e1 = m1 + lat * (k * W(t1) * 0.7f);
                    var down = Mid(tm) - face * len;
                    b.AddTri(m0, e0, em, Tone(col, 0.96f), down);
                    b.AddTri(m0, em, m1, col, down);
                    b.AddTri(m1, em, e1, Tone(col, 1.02f), down);
                }
            }
        }

        // Onoclea sensibilis: sterile fronds rising singly along a creeping rhizome, each a pale
        // straw stipe (~half its length) under a broad, triangular, deeply pinnatifid blade held
        // aslant, 8-11 pairs of wavy-lobed pinnae joined by a rachis wing that widens upward; and in
        // many clumps 1-2 shorter, erect, dark brown fertile fronds of bead-like pinnules that stand
        // through the winter. `s` = sterile frond length.
        static void AddSensitiveFern(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Tone(Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.8f, 1f)), 1.2f);
            var stipeC = new Color(0.62f, 0.60f, 0.36f);
            var bead = TryColor(plant.fruit, out var fc) ? fc : new Color(0.45f, 0.28f, 0.16f);
            float turn = Turn(rng);
            var line = Around(turn);
            int n = rng.Next(4, 7);
            for (int i = 0; i < n; i++)
            {
                float a = turn + Range(rng, -1.2f, 1.2f) + (i % 2 == 0 ? 0f : Mathf.PI);
                var az = Around(a);
                var foot = root + line * ((i - (n - 1) * 0.5f) * 0.09f * s) + az * 0.03f * s;
                float L = s * Range(rng, 0.8f, 1.1f);
                // the stipe: nearly upright, leaning out a little
                var top = foot + (Vector3.up * 0.93f + az * 0.3f).normalized * (0.48f * L);
                Rod(b, foot - Vector3.up * 0.01f * s, top, 0.012f * L, 0.009f * L, Vary(rng, stipeC), stipeC, false);
                // the blade, tilted out: rachis rising `e` above the horizontal, arching over
                float e = Range(rng, 0.2f, 0.5f), bl = 0.52f * L;
                var d = (az * Mathf.Cos(e) + Vector3.up * Mathf.Sin(e)).normalized;
                var lat = Vector3.Cross(Vector3.up, az).normalized;
                var face = Vector3.Cross(d, lat).normalized; if (face.y < 0f) face = -face;
                Vector3 R(float t) => top + d * (bl * t) - Vector3.up * (0.22f * bl * t * t);
                Rod(b, top, R(0.5f), 0.008f * L, 0.006f * L, stipeC, stipeC, false);
                Rod(b, R(0.5f), R(0.95f), 0.006f * L, 0.003f * L, stipeC, stipeC, false);
                var c = Vary(rng, leaf);
                int pairs = rng.Next(7, 10);
                for (int p = 0; p < pairs; p++)
                {
                    float u = (p + 0.3f) / pairs;
                    var at = R(u);
                    var tan = (R(Mathf.Min(1f, u + 0.05f)) - R(Mathf.Max(0f, u - 0.05f))).normalized;
                    var fc2 = Vector3.Cross(tan, lat).normalized; if (fc2.y < 0f) fc2 = -fc2;
                    float plen = bl * 0.5f * Mathf.Lerp(1f, 0.18f, Mathf.Pow(u, 1.1f));
                    for (int k = -1; k <= 1; k += 2)
                    {
                        var pd = (lat * k * 0.92f + tan * 0.38f).normalized;
                        var pl = Vector3.Cross(fc2, pd).normalized;
                        LobedBlade(b, at, pd, pl, fc2, plen, plen * 0.3f, u < 0.6f ? 3 : 2, 0.12f, c * (1f - 0.08f * u));
                        // the wing along the rachis up to the next pair
                        var nx = R(Mathf.Min(1f, u + 1f / pairs));
                        float w = bl * Mathf.Lerp(0.015f, 0.05f, u);
                        b.AddTri(at, nx, at + lat * (k * w) + tan * w, Tone(c, 0.97f), at - fc2 * bl);
                    }
                }
                LobedBlade(b, R(0.93f), (R(1f) - R(0.9f)).normalized, lat, face, bl * 0.12f, bl * 0.04f, 2, 0f, c * 0.92f);
            }
            // the fertile fronds: erect, shorter, dark brown, clusters of bead-like pinnules
            if (rng.NextDouble() < 0.75)
                for (int f = rng.Next(1, 4); f > 0; f--)
                {
                    var foot = root + Around(Turn(rng)) * Range(rng, 0f, 0.1f) * s;
                    float h = s * Range(rng, 0.55f, 0.75f);
                    var top = foot + (Vector3.up + Around(Turn(rng)) * 0.08f).normalized * h;
                    var brown = Vary(rng, Color.Lerp(bead, new Color(0.30f, 0.20f, 0.13f), 0.4f));
                    Rod(b, foot, top, 0.011f * s, 0.006f * s, brown, brown, false);
                    float a0 = Turn(rng);
                    for (int k = 0, nk = rng.Next(8, 12); k < nk; k++)
                    {
                        float t = Mathf.Lerp(0.45f, 0.97f, k / (float)(nk - 1));
                        var at = Vector3.Lerp(foot, top, t);
                        var dd = (Around(a0 + k * 2.4f) * 0.45f + Vector3.up).normalized;
                        float l = s * Mathf.Lerp(0.11f, 0.04f, (t - 0.45f) / 0.55f);
                        Rod(b, at, at + dd * l, 0.022f * s, 0.016f * s, Tone(brown, 0.9f + 0.05f * (k % 3)), brown, false);
                    }
                }
        }

        // ---- Jujube (ziziphus) ----

        // A small leaf as a two-sided diamond from `foot` along `dir` (4 tris): cheap for shrubs
        // with hundreds of them
        static void SmallLeaf(Builder b, Vector3 foot, Vector3 dir, float len, float width, Color c)
        {
            var side = Vector3.Cross(Vector3.up, dir);
            side = side.sqrMagnitude < 1e-6f ? Vector3.right : side.normalized;
            var mid = foot + dir * (len * 0.42f) + Vector3.up * (len * 0.06f);
            var tip = foot + dir * len - Vector3.up * (len * 0.1f);
            Sheet(b, foot, mid + side * width, tip, c);
            Sheet(b, foot, tip, mid - side * width, Tone(c, 0.93f));
        }

        // Ziziphus as the wild shrub jujubes grow (Z. lotus, Z. nummularia, wild Z. jujuba var.
        // spinosa): a dense, tangled, rounded mound of pale grey, zigzag, spiny branches, many
        // arching out and down to the ground, clothed in small oval, glossy three-veined leaves set
        // in two rows along the twigs. `r` = old clump radius (Shrub 0.045).
        static void AddJujube(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var bark = new Color(0.58f, 0.53f, 0.46f);
            var leaf = Tone(Color.Lerp(L(Shrub), L(FernLight), Range(rng, 0.25f, 0.5f)), 1.05f);
            float turn = Turn(rng);
            int stems = rng.Next(5, 8);
            for (int i = 0; i < stems; i++)
            {
                float a = turn + i * 6.283f / stems + Range(rng, -0.3f, 0.3f);
                float e = Range(rng, 1.0f, 1.4f); // steep in the middle, the outer ones arching out
                var dir = (Around(a) * Mathf.Cos(e) + Vector3.up * Mathf.Sin(e)).normalized;
                JujubeShoot(b, rng, root + Around(a) * 0.05f * r, dir, r * Range(rng, 1.2f, 1.6f), 0.07f * r, 2, bark, leaf, r);
            }
        }

        // A zigzag shoot: `len` in 3 kinks, bending down toward its end; leaves and paired thorns at
        // the kinks, side shoots from them while `depth` > 0
        static void JujubeShoot(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float rad, int depth, Color bark, Color leaf, float r)
        {
            var side = Vector3.Cross(Vector3.up, dir);
            side = side.sqrMagnitude < 1e-6f ? Vector3.right : side.normalized;
            int kinks = 3;
            var at = from;
            for (int k = 0; k < kinks; k++)
            {
                float zig = (k % 2 == 0 ? 1f : -1f) * 0.35f;
                dir = (dir + side * zig + Vector3.down * (depth > 1 ? 0.1f : 0.3f)).normalized; // zigzag, and arching over
                float seg = len / kinks;
                var next = at + dir * seg;
                float r0 = rad * (1f - 0.25f * k), r1 = rad * (1f - 0.25f * (k + 1));
                Rod(b, at, next, Mathf.Max(r0, 0.012f * r), Mathf.Max(r1, 0.01f * r), Vary(rng, bark, 0.05f), bark, false);
                // the thorns at the kink: one straight, one hooked back
                var sp = Vector3.Cross(dir, side).normalized;
                if (depth > 0) Rod(b, next, next + (side * 0.8f + dir * 0.5f).normalized * 0.07f * r, 0.008f * r, 0.001f * r, Tone(bark, 0.85f), bark, false);
                // leaves: two rows along this segment, a few per side
                int nl = depth > 1 ? 2 : 5;
                for (int j = 0; j < nl; j++)
                {
                    float t = (j + 0.6f) / nl;
                    var p = Vector3.Lerp(at, next, t);
                    float s = j % 2 == 0 ? 1f : -1f;
                    var ld = (side * s + dir * 0.5f + Vector3.up * 0.25f + sp * Range(rng, -0.2f, 0.2f)).normalized;
                    float ll = r * Range(rng, 0.2f, 0.27f);
                    SmallLeaf(b, p, ld, ll, ll * 0.4f, leaf * Range(rng, 0.88f, 1.1f));
                }
                if (depth > 0 && k < kinks - 1 && rng.NextDouble() < (depth > 1 ? 0.85 : 0.5)) // one side shoot a kink, to the outside of the zig
                {
                    float s2 = k % 2 == 0 ? -1f : 1f;
                    var sd = (dir * 0.6f + side * s2 * 0.8f + Vector3.up * Range(rng, -0.1f, 0.3f)).normalized;
                    JujubeShoot(b, rng, next, sd, len * Range(rng, 0.45f, 0.6f), r1 * 0.7f, depth - 1, bark, leaf, r);
                }
                at = next;
            }
            SmallLeaf(b, at, dir, r * 0.18f, r * 0.065f, leaf);
        }

        // ---- Horsetails (equisetum, equisetites) ----

        static readonly Color HorseFertile = new(0.80f, 0.66f, 0.48f);  // E. arvense's pale brown spring cone stems

        // A jointed stem from `foot` along `dir`: `nodes` internodes, each a `sides`-sided tube with
        // a dark sheath band at its foot (sheath = its share of the internode), tapering to `r1`;
        // optionally a ring of free sheath teeth at each joint. Adds the joints' positions to `at`.
        static void JointStem(Builder b, Vector3 foot, Vector3 dir, float len, float r0, float r1, int nodes, Color green, Color sheath,
                              float sheathLen, int sides, bool teeth, List<Vector3> at)
        {
            var side = Vector3.Cross(dir, Vector3.up); side = side.sqrMagnitude < 1e-6f ? Vector3.right : side.normalized;
            Vector3 P(float t) => foot + dir * (len * t) + side * (len * 0.03f * t * t); // bowing slightly
            for (int i = 0; i < nodes; i++)
            {
                float t0 = i / (float)nodes, t1 = (i + 1f) / nodes;
                float ra = Mathf.Lerp(r0, r1, t0), rb = Mathf.Lerp(r0, r1, t1);
                var a = P(t0); var c = P(t1);
                var s0 = Vector3.Lerp(a, c, sheathLen); var s1 = Vector3.Lerp(a, c, sheathLen + 0.04f);
                var pts = new List<Vector3> { a, s0, s1, c };
                var rad = new List<float> { ra * 1.12f, ra * 1.08f, ra, rb };
                int from = b.VertexCount;
                Tube(b, pts, rad, Color.white, sides, null, null, null, false, 0f);
                // the first two rings sheath-dark, the rest green, mottled
                for (int v = from; v < b.VertexCount; v++)
                {
                    var col = (v - from) / sides < 2 ? sheath : green * (0.9f + 0.2f * Hash01(b.Vertex(v) * 13f));
                    col.a = 1f;
                    b.SetVertexColor(v, col);
                }
                if (teeth) // the sheath's free teeth: little dark points standing up round the joint
                {
                    var (u, w) = Across(dir);
                    for (int k = 0; k < 5; k++)
                    {
                        float ang = k * Mathf.PI * 0.4f + i;
                        var d = u * Mathf.Cos(ang) + w * Mathf.Sin(ang);
                        var t = Vector3.Cross(dir, d).normalized;
                        var bb = s0 + d * (ra * 1.1f);
                        Sheet(b, bb - t * ra * 0.45f, bb + t * ra * 0.45f, bb + dir * (len / nodes * 0.14f) + d * ra * 0.15f, sheath);
                    }
                }
                at?.Add(a);
            }
            at?.Add(P(1f));
        }

        // Equisetum arvense (field horsetail), the commonest horsetail: sterile shoots 20-60 cm with
        // whorls of slender, jointed green branches at every node (the "horse's tail"), the branches
        // longest low down, rising at ~45 deg; in spring a few unbranched pale fertile stems, each
        // topped by a blunt spore cone. `h` = the tallest shoot.
        static void AddFieldHorsetail(Builder b, System.Random rng, Vector3 root, float h)
        {
            var green = Shade(rng, L(Horsetail)) * 1.35f; // a bright, fresh green
            for (int i = 0, shoots = rng.Next(4, 6); i < shoots; i++)
            {
                var foot = root + Around(Turn(rng)) * Range(rng, 0.05f, 0.4f) * h;
                var dir = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.05f, 0.18f)).normalized;
                float len = h * Range(rng, 0.75f, 1f);
                var at = new List<Vector3>();
                const int nodes = 6;
                JointStem(b, foot, dir, len, h * 0.018f, h * 0.008f, nodes, green, Tone(green, 0.45f), 0.12f, 4, false, at);
                for (int k = 2; k < nodes; k++) // whorls from the third joint up
                {
                    float bl = Mathf.Lerp(0.34f, 0.12f, (k - 2f) / (nodes - 2f)) * h;
                    float a0 = Turn(rng);
                    for (int j = 0, nb = 7; j < nb; j++)
                    {
                        var o = Around(a0 + j * Mathf.PI * 2f / nb);
                        Rod(b, at[k], at[k] + (o + Vector3.up * 1.3f).normalized * bl, h * 0.005f, h * 0.003f, green * 1.08f, green, false);
                    }
                }
            }
            if (showCones && rng.NextDouble() < 0.5) // fertile stems: unbranched, pale brown, a cone on top
                for (int i = 0, n = rng.Next(1, 3); i < n; i++)
                {
                    var foot = root + Around(Turn(rng)) * Range(rng, 0.1f, 0.35f) * h;
                    var dir = (Vector3.up + Around(Turn(rng)) * 0.1f).normalized;
                    float len = h * Range(rng, 0.4f, 0.55f);
                    JointStem(b, foot, dir, len, h * 0.022f, h * 0.02f, 4, HorseFertile, Tone(HorseFertile, 0.4f), 0.3f, 5, false, null);
                    Strobilus(b, rng, foot + dir * len, dir, h * 0.15f, h * 0.035f, Shade(rng, Sporangium, 0.08f));
                }
        }

        // Equisetites arenaceus (Triassic Schilfsandstein): a stand of stout, unbranched jointed
        // stems up to 6 m tall and up to 20 cm thick (height : thickness ~30-40), with dark toothed
        // sheaths at every joint, and spore cones on the tallest. `h` = the tallest stem.
        static void AddGiantHorsetail(Builder b, System.Random rng, Vector3 root, float h)
        {
            var green = Shade(rng, L(Horsetail)) * 1.05f;
            for (int i = 0, stems = rng.Next(2, 5); i < stems; i++)
            {
                var foot = root + Around(Turn(rng)) * Range(rng, 0f, 0.3f) * h;
                var dir = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.02f, 0.1f)).normalized;
                float len = h * Range(rng, 0.6f, 1.05f);
                var top = foot + dir * len + Vector3.Cross(dir, Vector3.up).normalized * (len * 0.03f);
                JointStem(b, foot, dir, len, len * 0.03f, len * 0.022f, rng.Next(6, 8), Vary(rng, green), Tone(green, 0.4f), 0.1f, 5, true, null);
                if (showCones && len > 0.8f * h) Strobilus(b, rng, top, dir, len * 0.12f, len * 0.03f, Shade(rng, Sporangium, 0.08f));
                else AddCone(b, rng, top, len * 0.022f, len * 0.05f, Tone(green, 0.85f)); // the pointed growing tip
            }
        }

        // ---- Coniopteris (coniopteris) ----

        // Coniopteris (Jurassic-Early Cretaceous, Dicksoniaceae-like): known from fronds only, so the
        // habit follows its living relatives' (Dicksonia, Cibotium juveniles, Davallia-like ground
        // ferns): a shuttlecock of 8-11 broad, arching bi- to tripinnate fronds, deltoid-lanceolate,
        // with many close pinnae cut into small toothed pinnules, from a short stout rhizome.
        // Uses the shared GFrond (w00). `s` = frond length.
        static void AddConiopteris(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Tone(Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.6f, 0.8f)), 1.2f);
            var stalk = Tone(Color.Lerp(leaf, new Color(0.35f, 0.27f, 0.18f), 0.5f), 1f);
            AddBlob(b, rng, root + Vector3.up * 0.025f * s, 0.06f * s, 0.6f, 0, new Color(0.27f, 0.2f, 0.13f)); // the rhizome crown
            int n = rng.Next(8, 12);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                bool inner = i < 3;
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.12f) * (inner ? 0.9f : 1f);
                float rise = inner ? Range(rng, 1.05f, 1.25f) : Range(rng, 0.8f, 1.05f);
                float arch = inner ? Range(rng, 0.15f, 0.25f) : Range(rng, 0.28f, 0.4f);
                GFrond(b, root + az * 0.03f * s + Vector3.up * 0.02f * s, az, L, rise, arch, 0.18f, 10, 0.3f, 0.6f, 0, 0.2f, false,
                       Vary(rng, leaf), stalk, 0f, leaf, 0.75f);
            }
        }

        // ---- Archaeocalamites (archaeocalamites) ----

        // Archaeocalamites radiatus (latest Devonian-Mississippian): a stand of slender, jointed,
        // ribbed stems from a creeping rhizome (ribs running straight through the nodes), with a
        // whorl of finely forked, upcurved leaves at every node, a few side branches from the
        // upper nodes, and slender spore cones (Pothocites) on some tips. `h` = tallest stem.
        static void AddArchaeocalamites(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var stem = Tone(L(CalamitesStem), 1.05f);
            var node = Tone(stem, 0.55f);
            var leafC = Tone(L(Horsetail), 1.1f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.86f, 0.67f, 0.28f);
            int n = rng.Next(2, 5);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var foot = root + Around(turn + i * 2.4f) * Range(rng, 0.03f, 0.2f) * h;
                float H = h * Range(rng, 0.72f, 1.05f);
                var lean = Around(Turn(rng)) * Range(rng, 0.02f, 0.1f);
                var axis = (Vector3.up + lean).normalized;
                int nodes = rng.Next(6, 9);
                for (int k = 0; k < nodes; k++)
                {
                    float t0 = k / (float)nodes, t1 = (k + 1) / (float)nodes;
                    var a = foot + axis * (H * t0); var c2 = foot + axis * (H * t1);
                    float r0 = Mathf.Lerp(0.03f, 0.011f, t0) * h, r1 = Mathf.Lerp(0.03f, 0.011f, t1) * h;
                    Rod(b, a - (k == 0 ? axis * 0.01f * h : Vector3.zero), c2, r0, r1, Vary(rng, stem, 0.04f), node, k > 0);
                    if (k < 1) continue;
                    // the whorl: forked leaves, longest low on the stem
                    float ll = Mathf.Lerp(0.2f, 0.09f, t0) * h;
                    ForkedWhorl(b, rng, a, axis, ll, k % 2 == 0 ? 6 : 5, Vary(rng, leafC));
                    // a side branch from some upper nodes
                    if (k >= nodes / 2 && k < nodes - 1 && rng.NextDouble() < 0.35)
                    {
                        var bd = (Around(Turn(rng)) + Vector3.up * 1.1f).normalized;
                        float bl = H * Range(rng, 0.2f, 0.3f);
                        var be = a + bd * bl;
                        Rod(b, a, be, r1 * 0.5f, r1 * 0.3f, stem, node, false);
                        ForkedWhorl(b, rng, Vector3.Lerp(a, be, 0.5f), bd, ll * 0.6f, 5, leafC);
                        ForkedWhorl(b, rng, be, bd, ll * 0.45f, 5, leafC);
                    }
                }
                var tip = foot + axis * H;
                if (rng.NextDouble() < 0.55) Strobilus(b, rng, tip, axis, 0.14f * h, 0.022f * h, Vary(rng, cone, 0.08f));
                else ForkedWhorl(b, rng, tip, axis, 0.06f * h, 5, leafC);
            }
        }

        // `count` leaves round a stem at `at`, each a slender blade forking once into two upcurved
        // tips (4 tris a leaf)
        static void ForkedWhorl(Builder b, System.Random rng, Vector3 at, Vector3 axis, float len, int count, Color c)
        {
            var (u, v) = Across(axis);
            float rot = Turn(rng);
            for (int i = 0; i < count; i++)
            {
                float a = rot + i * 6.283f / count;
                var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var d = (o + axis * 0.75f).normalized;
                var fork = at + d * (len * 0.45f);
                var side = Vector3.Cross(d, axis).normalized * (len * 0.16f);
                var col = c * Range(rng, 0.92f, 1.08f);
                Sheet(b, at, fork + side * 0.25f, fork + side + (d + axis * 0.4f).normalized * (len * 0.55f), col);
                Sheet(b, at, fork - side - side * 0f + (d + axis * 0.4f).normalized * (len * 0.55f) - side * 0.6f, fork - side * 0.25f, Tone(col, 0.95f));
            }
        }

        // ---- Cladophlebis (cladophlebis) ----

        // Cladophlebis (Mesozoic osmundaceous foliage, e.g. Todites): an arching, spreading clump
        // of ~1 m bi- to tripinnate fronds, a short stipe, many close pairs of long, narrow pinnae,
        // each a comb of lanceolate, slightly falcate pinnules attached by their whole base
        // (shown as toothed pinnae); now and then a frond with rusty fertile pinnae (Todites).
        // `s` = frond length.
        static void AddCladophlebis(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernDark), L(FernGreen), Range(rng, 0.6f, 0.95f));
            var stalk = Tone(leaf, 0.8f);
            var spore = TryColor(plant.fruit, out var fc) ? fc : new Color(0.72f, 0.42f, 0.18f);
            AddBlob(b, rng, root + Vector3.up * 0.02f * s, 0.05f * s, 0.6f, 0, new Color(0.26f, 0.2f, 0.13f));
            int n = rng.Next(7, 10);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.1f);
                bool young = i == 0;
                float rise = young ? Range(rng, 1.0f, 1.2f) : Range(rng, 0.55f, 0.9f);
                float arch = young ? 0.12f : Range(rng, 0.3f, 0.45f);
                GFrond(b, root + az * 0.02f * s + Vector3.up * 0.015f * s, az, L, rise, arch, 0.14f, 8, 0.3f, 0.32f, 0, 0.17f, false, // (pinnae as narrow blades: cheap)
                       Vary(rng, leaf), stalk, i == 1 && rng.NextDouble() < 0.4 ? 0.25f : 0f, Vary(rng, spore), 0.8f);
            }
        }

        // ---- Sphenopteris (sphenopteris) ----

        // Sphenopteris (wedge-fern foliage of Carboniferous-Mesozoic ferns and seed ferns): a low,
        // spreading clump of delicate, finely divided fronds up to ~50 cm, broad (ovate-triangular,
        // the lowest pinnae longest), the pinnae cut into small lobed, wedge-based pinnules; pale,
        // soft green. `s` = frond length.
        static void AddSphenopteris(Builder b, System.Random rng, Vector3 root, float s)
        {
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.5f, 0.8f));
            var stalk = Tone(leaf, 0.75f);
            int n = rng.Next(8, 11);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.8f, 1.05f);
                float rise = Range(rng, 0.5f, 0.95f), arch = Range(rng, 0.28f, 0.42f);
                GFrond(b, root + Vector3.up * 0.01f * s, az, L, rise, arch, 0.18f, 6, 0.36f, 0.6f, 1, 0.38f, false, // (three-lobed pinnae: lacy yet cheap)
                       Vary(rng, leaf, 0.08f), stalk, 0f, leaf, 1f);
            }
        }

        // ---- Pseudoctenis (pseudoctenis) ----

        // Pseudoctenis (Permian-Cretaceous cycad leaves): only the leaves are known - long, pinnate,
        // with strap-shaped, parallel-veined leaflets joined by their whole base, set apart, angled
        // forward. Drawn as a low cycad like Dioon/Encephalartos: a squat armoured trunk (mostly a
        // bulb of leaf bases) under a stiff rosette of 12-18 ascending-arching leaves, ~5x as long as
        // the trunk is tall, and (when cones show) one ovoid cone in the centre. Uses the shared
        // CushionTrunk and BluntPinnateFrond (PlantShapesSpecies.cs). `s` = old cycad scale.
        static void AddPseudoctenis(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            float trunkH = s * Range(rng, 0.035f, 0.07f), r = s * Range(rng, 0.022f, 0.028f);
            var top = root + up * trunkH;
            CushionTrunk(b, rng, root - up * 0.01f * s, top, r * 1.15f, r * 0.9f, 8, 6, 0.16f, Shade(rng, CycadTrunk));
            var old = L(CycadStrap); var young = L(Color.Lerp(CycadStrap, LeafLight, 0.5f));
            int n = rng.Next(12, 19);
            float a0 = Turn(rng), len = s * Range(rng, 0.22f, 0.27f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1); // 0 oldest .. 1 youngest
                var dir = Around(a0 + i * 2.39996f);
                float l = len * Mathf.Lerp(1f, 0.8f, t * t) * Range(rng, 0.9f, 1.08f);
                var foot = top + dir * r * 0.5f + up * Mathf.Lerp(-0.3f, 0.3f, t) * r;
                BluntPinnateFrond(b, foot, dir, l, Mathf.Lerp(0.45f, 1.2f, t) + Range(rng, -0.1f, 0.1f), Mathf.Lerp(0.5f, 0.15f, t), l * 0.2f,
                                  rng.Next(12, 16), Color.Lerp(old, young, t * t) * Range(rng, 0.92f, 1.06f));
            }
            if (!showCones && rng.NextDouble() < 0.5) return;
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.56f, 0.18f);
            Bead(b, top + up * r * 1.4f, new Vector3(r * 0.95f, r * 1.6f, r * 0.95f), cone * Range(rng, 0.85f, 1f), up, 1);
        }

        // ---- Chloranthus (early_flowers) ----

        // Chloranthus spicatus (pearl orchid; the yellow-flowered species): an evergreen subshrub
        // 30-60 cm of jointed, swollen-noded green stems with opposite, decussate, broad-elliptic,
        // toothed glossy leaves (5-11 x 2.5-5.5 cm), and at the top a small panicle of slender
        // spikes of tiny petal-less yellow flowers, like strings of beads. `s` as AddHerb's.
        static void AddChloranthus(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var grain = TryColor(plant.blossom, out var bl) ? bl : new Color(0.88f, 0.78f, 0.23f);
            var leaf = Tone(HerbLeaf, 0.95f);
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.03f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.11f, 0.15f) * s, 0.003f * s, 0.1f, HerbStem);
                float a = Turn(rng);
                for (int k = 0; k < 4; k++, a += Mathf.PI * 0.5f) // opposite pairs, each crosswise to the last
                {
                    var at = Vector3.Lerp(foot, top, 0.3f + k * 0.2f);
                    Bead(b, at, 0.0034f * s, HerbStem * 0.9f); // the swollen joint
                    float len = (0.034f + 0.006f * k) * s;
                    for (int side = 0; side < 2; side++)
                        Blade(b, at, Around(a + side * Mathf.PI) + Vector3.up * 0.12f, len, 0.02f * s, 0.006f * s,
                              Vary(rng, leaf * (0.95f + 0.05f * k)), LeafCut.Ovate);
                }
                for (int k = rng.Next(3, 5); k > 0; k--) // the panicle of bead spikes
                {
                    var dir = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.2f, 0.55f)).normalized;
                    var end = top + dir * Range(rng, 0.03f, 0.045f) * s;
                    AddLimb(b, top, end, 0.0012f * s, 0.0007f * s, HerbStem);
                    for (int g = 0; g < 7; g++)
                    {
                        var at = Vector3.Lerp(top, end, 0.3f + 0.7f * g / 6f) + Around(g * 2.4f) * 0.0028f * s;
                        Bead(b, at, Vector3.one * Range(rng, 0.0024f, 0.003f) * s, Vary(rng, grain, 0.08f), Vector3.up);
                    }
                }
            }
        }

        // ---- Big bluestem (andropogon) ----

        // Andropogon gerardi: a tall prairie bunchgrass - a fountain of long, flat, blue-green leaves
        // (about the lower half of its height), and stiff, purple-based flowering culms standing
        // well above them to 1-3 m, each ending in 2-6 (mostly 3) narrow purplish racemes spread
        // like a turkey's foot. `h` = the tallest culm.
        static void AddBigBluestem(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var leaf = Shade(rng, L(Grass) * 1.2f, 0.08f); // (the tint makes it blue-green)
            var culm = Color.Lerp(leaf, new Color(0.45f, 0.30f, 0.38f), 0.35f);
            var head = TryColor(plant.fruit, out var fc) ? fc : new Color(0.6f, 0.25f, 0.35f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(20, 26); i < n; i++) // the leaves, arching out from the tuft
            {
                var dir = Around(a0 + i * 2.39996f) * Range(rng, 0.2f, 0.5f) + Vector3.up;
                Blade(b, Spread(rng, root, 0.03f * h), dir, h * Range(rng, 0.5f, 0.68f), h * 0.02f, h * Range(rng, 0.08f, 0.18f), Vary(rng, leaf), LeafCut.Strap);
            }
            for (int i = 0, n = rng.Next(5, 8); i < n; i++) // the flowering culms
            {
                var foot = Spread(rng, root, 0.035f * h);
                var lean = Around(Turn(rng)) * Range(rng, 0.03f, 0.14f);
                var top = foot + (Vector3.up + lean).normalized * h * Range(rng, 0.8f, 1f);
                var mid = Vector3.Lerp(foot, top, 0.45f);
                Rod(b, foot, mid, h * 0.008f, h * 0.007f, culm * 0.9f, culm, false);
                Rod(b, mid, top, h * 0.007f, h * 0.005f, culm, culm, false);
                Blade(b, mid, Around(Turn(rng)) * 0.6f + Vector3.up, h * 0.22f, h * 0.012f, h * 0.06f, Vary(rng, leaf), LeafCut.Strap); // a stem leaf
                int racemes = rng.NextDouble() < 0.6 ? 3 : rng.Next(2, 5);
                float ra = Turn(rng);
                for (int k = 0; k < racemes; k++) // the turkey foot
                {
                    var d = (Vector3.up * 1.6f + Around(ra + k * Mathf.PI * 2f / racemes)).normalized;
                    var end = top + d * h * Range(rng, 0.09f, 0.12f);
                    Rod(b, top, end, h * 0.007f, h * 0.004f, Vary(rng, head, 0.08f), head, false);
                }
            }
        }

        // ---- Tufted hair-grass (deschampsia_cespitosa) ----

        // Deschampsia cespitosa: a dense, mounded tussock of fine, dark green leaves (about a third
        // of its height), and many slender culms rising and arching out from it to ~1-1.4 m, each
        // ending in a large, airy, open panicle - together a silvery-purple haze over the tussock.
        // `h` = the tallest culm.
        static void AddHairGrass(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var leaf = Shade(rng, L(Grass) * 0.85f, 0.08f);
            var haze = TryColor(plant.fruit, out var fc) ? fc : new Color(0.72f, 0.56f, 0.66f);
            var straw = new Color(0.72f, 0.68f, 0.50f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(26, 32); i < n; i++) // the tussock: fine leaves in a dense mounded fountain
            {
                var dir = Around(a0 + i * 2.39996f) * Range(rng, 0.15f, 0.6f) + Vector3.up;
                Blade(b, Spread(rng, root, 0.04f * h), dir, h * Range(rng, 0.38f, 0.52f), h * 0.008f, h * Range(rng, 0.1f, 0.2f), Vary(rng, leaf), LeafCut.Strap);
            }
            for (int i = 0, n = rng.Next(9, 13); i < n; i++) // culms and their panicles
            {
                var out_ = Around(a0 + i * 2.39996f + 0.7f);
                var foot = Spread(rng, root, 0.03f * h);
                var top = foot + (Vector3.up + out_ * Range(rng, 0.2f, 0.45f)).normalized * h * Range(rng, 0.75f, 1f);
                var mid = Vector3.Lerp(foot, top, 0.5f) - out_ * 0.03f * h; // bowing out
                Rod(b, foot, mid, h * 0.005f, h * 0.004f, Color.Lerp(leaf, straw, 0.5f), leaf, false);
                Rod(b, mid, top, h * 0.004f, h * 0.003f, straw, straw, false);
                // the panicle: a loose cone of fine branches hanging round the top, spikelets at the tips
                var axis = (top - mid).normalized;
                float pa = Turn(rng);
                for (int k = 0; k < 5; k++)
                {
                    var at = top - axis * h * (0.04f + 0.05f * k);
                    var d = (Around(pa + k * 1.9f) + axis * 0.5f + Vector3.down * 0.1f).normalized;
                    float bl = h * (0.14f - 0.018f * k);
                    var end = at + d * bl;
                    Rod(b, at, end, h * 0.0025f, h * 0.0015f, haze * 0.9f, haze, false);
                    var side = Vector3.Cross(d, Vector3.up).normalized;
                    // little spikelets hanging off it in twos (thin slivers, a haze rather than leaves)
                    for (int g = 0; g < 2; g++)
                    {
                        var p0 = Vector3.Lerp(at, end, 0.45f + 0.45f * g);
                        var dn = (Vector3.down * 0.7f + side * (g == 0 ? 0.6f : -0.6f)).normalized;
                        Sheet(b, p0 - d * bl * 0.06f, p0 + d * bl * 0.06f, p0 + dn * bl * 0.3f, Tone(Vary(rng, haze, 0.1f), 1f + 0.08f * g));
                    }
                }
                Rod(b, top, top + axis * 0.06f * h, h * 0.002f, h * 0.001f, haze, haze, false); // the panicle's tip
            }
        }

        // ---- Chain fern (woodwardia) ----

        // Woodwardia (W. fimbriata, W. radicans): a loose crown of 5-8 very long, arching,
        // lanceolate fronds (stipe ~1/4-1/3), once-pinnate with 12-15 pairs of long, narrow,
        // deeply lobed pinnae, the lower pinnae hardly shorter; the fronds bow out and down (W.
        // radicans touching the ground at the tip). Shared GFrond (w00). `s` = frond length.
        static void AddChainFern(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Tone(Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.5f, 0.75f)), 1.12f);
            var stalk = Color.Lerp(leaf, new Color(0.42f, 0.3f, 0.2f), 0.55f);
            AddBlob(b, rng, root + Vector3.up * 0.02f * s, 0.05f * s, 0.6f, 0, new Color(0.3f, 0.22f, 0.14f));
            int n = rng.Next(5, 9);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                bool inner = i < 2;
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 1.15f, 1.45f);
                float rise = inner ? Range(rng, 1.05f, 1.25f) : Range(rng, 0.8f, 1.05f);
                float arch = inner ? Range(rng, 0.3f, 0.42f) : Range(rng, 0.45f, 0.6f);
                GFrond(b, root + az * 0.025f * s + Vector3.up * 0.02f * s, az, L, rise, arch, 0.24f, 15, 0.16f, 0.4f, 0, 0.16f, false,
                       Vary(rng, leaf), stalk, 0f, leaf, 0.85f);
            }
        }

        // ---- Pleuromeia (pleuromeia) ----

        // Pleuromeia sternbergii (Early-Middle Triassic): one unbranched stem 1-2 m, ~1/15-1/20 as
        // thick as tall, grey-green and patterned with spiral leaf scars, on a short rooting base of
        // 2-4 upturned lobes; the top third clothed in long, narrow, grass-like leaves, the lower ones
        // spreading and drooping, round one stout terminal cone. A plant here = 1-3 stems.
        // `h` = old Clubmoss scale (the stem height).
        static void AddPleuromeia(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var up = Vector3.up;
            var stemC = new Color(0.62f, 0.64f, 0.48f);
            var leaf = Tone(Color.Lerp(L(LycopsidLeaf), L(FernLight), 0.45f), 1.1f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.6f, 0.22f);
            int n = rng.NextDouble() < 0.5 ? 1 : rng.Next(2, 4);
            for (int s = 0; s < n; s++)
            {
                var foot = root + (s == 0 ? Vector3.zero : Around(Turn(rng)) * Range(rng, 0.15f, 0.3f) * h);
                float H = h * Range(rng, 0.85f, 1.1f) * (s == 0 ? 1f : 0.8f), r = H / 22f;
                var tip = foot + (up + Around(Turn(rng)) * Range(rng, 0f, 0.05f)).normalized * H;
                // the rooting base: four short lobes, turned up at the ends
                float a0 = Turn(rng);
                for (int k = 0; k < 4; k++)
                {
                    var o = Around(a0 + k * 1.5708f);
                    Rod(b, foot + up * 0.01f * h, foot + o * r * 2.6f + up * r * 0.6f, r * 0.9f, r * 0.45f, Tone(stemC, 0.8f), stemC, false);
                }
                CushionTrunk(b, rng, foot - up * 0.01f * h, tip, r * 1.2f, r * 0.85f, 6, 9, 0.12f, Vary(rng, stemC, 0.05f));
                // the leaf tuft: lowest spreading and drooping, upper ones rising
                int nl = rng.Next(24, 32);
                float t0 = Range(rng, 0.62f, 0.72f), ga = Turn(rng);
                for (int i = 0; i < nl; i++)
                {
                    float u = i / (float)(nl - 1);
                    var at = Vector3.Lerp(foot, tip, Mathf.Lerp(t0, 0.97f, u));
                    var o = Around(ga + i * 2.39996f);
                    float len = H * Range(rng, 0.34f, 0.44f) * Mathf.Lerp(1f, 0.75f, u);
                    var mid = at + (o * Mathf.Lerp(0.85f, 0.45f, u) + up * Mathf.Lerp(0.35f, 0.9f, u)).normalized * len * 0.55f;
                    var end = mid + (o * 0.9f + up * Mathf.Lerp(-0.7f, 0.35f, u)).normalized * len * 0.45f;
                    var c = Color.Lerp(Tone(leaf, 0.8f), leaf, u) * Range(rng, 0.92f, 1.08f);
                    Sliver(b, at, mid, len * 0.15f, c);
                    Sliver(b, mid, end, len * 0.13f, Tone(c, 1.04f));
                }
                Strobilus(b, rng, tip - up * r * 0.5f, up, H * 0.17f, r * 1.25f, Vary(rng, cone, 0.08f));
            }
        }

        // ---- Stinging nettle (urtica) ----

        // Urtica dioica: a dense clonal patch of erect, unbranched, square stems 0.5-1.5 m, set with
        // 7-10 decussate pairs of stalked, ovate-cordate, coarsely toothed leaves with long pointed
        // tips, largest low down, shrinking and crowding toward the top; thin green to purplish
        // flower strands hanging from the upper leaf axils. `s` = Flower scale (cell * m).
        static void AddNettle(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var stemC = Tone(HerbDark, 1.05f);
            var strand = new Color(0.55f, 0.58f, 0.36f);
            int n = rng.Next(5, 9);
            for (int i = 0; i < n; i++)
            {
                var foot = Spread(rng, root, 0.04f * s);
                float H = s * Range(rng, 0.15f, 0.24f);
                var top = Stem(b, rng, foot, H, 0.0028f * s, 0.06f, stemC);
                int pairs = rng.Next(7, 10);
                float a = Turn(rng);
                var leafC = Vary(rng, Tone(HerbDark, 1.1f), 0.08f);
                for (int k = 0; k < pairs; k++, a += Mathf.PI * 0.5f) // decussate: each pair at right angles to the last
                {
                    float t = Mathf.Lerp(0.14f, 0.96f, Mathf.Pow(k / (float)(pairs - 1), 0.85f));
                    var at = Vector3.Lerp(foot, top, t);
                    float len = Mathf.Lerp(0.06f, 0.024f, k / (float)(pairs - 1)) * s;
                    var c = k >= pairs - 2 ? Tone(leafC, 1.15f) : leafC;
                    for (int side = 0; side < 2; side++)
                    {
                        var dir = Around(a + side * Mathf.PI) + Vector3.up * Mathf.Lerp(0.1f, 0.6f, k / (float)(pairs - 1));
                        Blade(b, at, dir, len, len * 0.42f, len * 0.3f, c, LeafCut.Ovate, true);
                        if (k >= pairs / 2 && k < pairs - 1 && rng.NextDouble() < 0.7) // a hanging flower strand from the axil
                        {
                            var d2 = (Around(a + side * Mathf.PI + 0.4f) * 0.8f + Vector3.down * 0.6f).normalized;
                            Rod(b, at, at + d2 * len * 0.7f, 0.0016f * s, 0.0009f * s, Vary(rng, strand), strand, false);
                        }
                    }
                }
            }
        }

        // ---- Red oat grass (themeda) ----

        // Themeda triandra: a loose tussock 0.5-1.5 m - a dense base of fine, arching, folded leaves
        // (green, turning straw to red-brown), and above it slender, leaning culms branching near the
        // top into nodding, fan-like clusters of rusty red-brown spikelets in boat-shaped spathes,
        // with long, dark, bent awns. `s` = Grass scale (cell * m).
        static void AddRedOatGrass(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Vary(rng, L(Grass), 0.08f);
            var culmC = Color.Lerp(leaf, new Color(0.78f, 0.62f, 0.4f), 0.45f);
            var spike = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.38f, 0.16f);
            var awn = new Color(0.25f, 0.16f, 0.1f);
            // the leafy base
            for (int i = 0, n = rng.Next(32, 40); i < n; i++)
            {
                var foot = root + Around(Turn(rng)) * Range(rng, 0f, 0.024f) * s;
                var c = rng.NextDouble() < 0.3 ? Color.Lerp(leaf, culmC, 0.6f) : leaf * Range(rng, 0.9f, 1.1f);
                GrassBlade(b, foot, Around(Turn(rng)), Range(rng, 0.07f, 0.11f) * s, Range(rng, 0.6f, 1.05f), 0.004f * s, c);
            }
            // the flowering culms, leaning out, each with nodding spikelet clusters near the top
            for (int i = 0, n = rng.Next(6, 10); i < n; i++)
            {
                var o = Around(Turn(rng));
                var foot = root + o * Range(rng, 0f, 0.012f) * s;
                float H = s * Range(rng, 0.13f, 0.19f);
                var mid = foot + (Vector3.up + o * 0.25f).normalized * H * 0.6f;
                var top = mid + (Vector3.up + o * 0.75f).normalized * H * 0.4f;
                var cc = Vary(rng, culmC, 0.06f);
                Rod(b, foot, mid, 0.0018f * s, 0.0014f * s, cc, cc, false);
                Rod(b, mid, top, 0.0014f * s, 0.001f * s, cc, cc, false);
                for (int k = 0, m = rng.Next(2, 4); k < m; k++)
                {
                    var at = Vector3.Lerp(mid, top, 0.4f + 0.3f * k);
                    var d = (o + Around(Turn(rng)) * 0.6f + Vector3.down * 0.35f).normalized; // nodding
                    var head = at + d * 0.012f * s;
                    var sc = Vary(rng, spike, 0.1f);
                    for (int j = 0; j < 4; j++) // the fan of spikelets
                    {
                        var dj = (d + Around(Turn(rng)) * 0.45f + Vector3.up * 0.1f).normalized;
                        Sliver(b, head, head + dj * 0.016f * s, 0.004f * s, sc * Range(rng, 0.9f, 1.1f));
                    }
                    Sliver(b, head, head + (d + Vector3.up * 0.6f).normalized * 0.03f * s, 0.0012f * s, awn); // a long awn
                    Rod(b, at, head, 0.0009f * s, 0.0008f * s, cc, cc, false);
                }
            }
        }

        // ---- Medullosan seed ferns (w02: neuropteris, odontopteris) ----

        // Medullosa-type seed fern (the plants that bore Neuropteris and Odontopteris foliage): an
        // upright, tapering stem clad in leaf bases, a skirt of dead, down-bent petioles low on it,
        // and a crown of 6-10 huge arching fronds, each petiole forking near its base into two equal
        // bipinnate halves (M. stellata: stem ~2.5 m x 10 cm, 10 fronds to 3.5 m). Neuropteris: big
        // separate tongue-shaped pinnules (oblong); Odontopteris: broad blunt pinnules joined at the
        // base (toothed comb), a lower, bushier plant. A few large ovoid seeds hang under the crown.
        // `s` = old Shrub scale (crown height ~1.4 s).
        static void AddMedullosan(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, bool odonto, bool aleth = false, bool macro = false)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.25f, 0.5f));
            var stem = new Color(0.33f, 0.27f, 0.19f);
            var dead = new Color(0.42f, 0.32f, 0.2f);
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.47f, 0.17f);
            float h = s * (odonto ? Range(rng, 0.45f, 0.65f) : Range(rng, 0.75f, 0.95f));
            var top = root + up * h + Around(Turn(rng)) * h * 0.05f;
            float r0 = s * (odonto ? 0.055f : 0.075f), r1 = s * (odonto ? 0.038f : 0.05f);
            AddLimb(b, root - up * 0.02f * s, Vector3.Lerp(root, top, 0.5f), r0, (r0 + r1) * 0.5f, stem);
            AddLimb(b, Vector3.Lerp(root, top, 0.5f), top, (r0 + r1) * 0.5f, r1, Tone(stem, 1.08f));
            // the skirt: old petioles bent down round the lower stem
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(4, 7); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var at = Vector3.Lerp(root, top, Range(rng, 0.35f, 0.6f)) + d * r0 * 0.8f;
                var mid = at + d * s * 0.09f + up * s * 0.02f;
                Rod(b, at, mid, s * 0.026f, s * 0.022f, Vary(rng, dead), dead, false);
                Rod(b, mid, mid + d * s * 0.05f - up * s * Range(rng, 0.2f, 0.3f), s * 0.022f, s * 0.01f, Vary(rng, dead), dead, false);
            }
            // the crown of forked fronds
            int fronds = macro ? rng.Next(4, 6) : rng.Next(5, 7);
            float turn = Turn(rng);
            for (int i = 0; i < fronds; i++)
            {
                float t = i / (float)fronds;
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 1.3f, 1.5f) * (odonto ? 0.85f : 1f);
                float rise = Mathf.Lerp(0.65f, 1.1f, t) + Range(rng, -0.08f, 0.08f);
                var d0 = (az * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                var foot = top + az * r1 * 0.6f;
                var fork = foot + d0 * L * 0.16f;
                Rod(b, foot, fork, s * 0.018f, s * 0.014f, Tone(leaf, 0.7f), leaf, false);
                var side = Vector3.Cross(up, az).normalized;
                for (int k = -1; k <= 1; k += 2)
                {
                    var az2 = (az + side * (k * 0.42f)).normalized;
                    float rise2 = rise * 0.9f;
                    float arch = Range(rng, 0.85f, 1.05f);
                    var c = Vary(rng, leaf);
                    if (macro) GFrond(b, fork, az2, L * 0.85f, rise2, arch, 0.06f, 4, 0.34f, 0.66f, 3, 0.44f, true, c, Tone(c, 0.75f), 0f, c, 0.85f); // (w14) Macroneuropteris: few, huge, tongue-shaped pinnules (to 12 x 3 cm)
                    else if (aleth) GFrond(b, fork, az2, L * 0.85f, rise2, arch, 0.06f, 5, 0.24f, 0.72f, 4, 0.3f, false, c, Tone(c, 0.75f), 0f, c, 0.85f); // (w10) Alethopteris: long, narrow, parallel-sided pinnules joined along their whole base
                    else if (odonto) GFrond(b, fork, az2, L * 0.85f, rise2, arch, 0.06f, 5, 0.26f, 0.8f, 4, 0.34f, false, c, Tone(c, 0.75f), 0f, c, 0.85f);
                    else GFrond(b, fork, az2, L * 0.85f, rise2, arch, 0.06f, 5, 0.28f, 0.62f, 2, 0.3f, true, c, Tone(c, 0.75f), 0f, c, 0.85f);
                }
            }
            // large seeds (Trigonocarpus / Pachytesta, 2-11 cm) hanging on the fronds near the crown
            if (!showCones && rng.NextDouble() < 0.4) return;
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                var d = Around(Turn(rng));
                var at = top + d * s * Range(rng, 0.12f, 0.28f) + up * s * Range(rng, -0.02f, 0.06f);
                Rod(b, at + up * s * 0.05f, at, s * 0.004f, s * 0.004f, stem, stem, false);
                Bead(b, at - up * s * 0.03f, new Vector3(0.018f, 0.03f, 0.018f) * s, Vary(rng, seed, 0.08f), up, 0);
            }
        }

        // ---- w03 shared: a lance leaf with an optional toothed margin (clathropteris, aloe ...) ----

        // A flat (or `fold`ed) lance-shaped leaf from `foot` along `dir`, its upper side toward `face`,
        // in `seg` segments; its tip sinks `droop` x len below the straight line. The half-width is
        // `width` x a lanceolate profile (widest at about a third; `strap` 1 = parallel-sided, blunt), never less than `baseW` x width at
        // the foot (a webbed or sheathing base). `fold` > 0 lifts the margins into a channel (aloe), < 0
        // turns them down (a keeled pinna). With `teeth`, each margin segment bears one forward tooth
        // `teeth` x the local half-width long. Two-sided sheets (HerbShapes.Sheet).
        static void W3Lance(Builder b, Vector3 foot, Vector3 dir, Vector3 face, float len, float width, float droop,
                            int seg, Color c, float baseW = 0.15f, float fold = 0f, float teeth = 0f, Color? edge = null, float strap = 0f)
        {
            dir.Normalize();
            var lat = Vector3.Cross(face, dir).normalized;
            face = Vector3.Cross(dir, lat).normalized;
            var ec = edge ?? Tone(c, 0.9f);
            Vector3 P(float t) => foot + dir * (len * t) + Vector3.down * (droop * len * t * t);
            float W(float t) => width * Mathf.Max(baseW * (1f - t), Mathf.Lerp(Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Clamp01(t), 0.62f)),
                Mathf.Min(1f, Mathf.Min(0.25f + t * 6f, Mathf.Sqrt(Mathf.Max(0f, 1f - t) * 4.5f))), strap)); // strap: parallel sides, blunt tip
            Vector3 E(float t, int k) => P(t) + lat * (k * W(t)) + face * (fold * W(t));
            for (int i = 0; i < seg; i++)
            {
                float t0 = i / (float)seg, t1 = (i + 1) / (float)seg;
                var m0 = P(t0); var m1 = P(t1);
                for (int k = -1; k <= 1; k += 2)
                {
                    var e0 = E(t0, k); var e1 = E(t1, k);
                    var col = Tone(c, k < 0 ? 1.03f : 0.97f);
                    Sheet(b, m0, m1, e1, col);
                    if (i < seg - 1 || W(t0) > 1e-5f) Sheet(b, m0, e1, e0, Color.Lerp(col, ec, 0.4f));
                    if (teeth > 0f && t1 < 0.97f)
                    {
                        float tm = Mathf.Lerp(t0, t1, 0.55f);
                        var tip = E(tm, k) + lat * (k * W(tm) * teeth) + dir * (len / seg * 0.55f);
                        Sheet(b, Vector3.Lerp(e0, e1, 0.2f), e1, tip, ec);
                    }
                }
            }
        }

        // ---- Clathropteris (clathropteris) ----

        // Clathropteris meniscioides (Dipteridaceae, Late Triassic-Early Jurassic), drawn like its
        // living relative Dipteris: a creeping rhizome sending up fronds a little apart, each a long,
        // bare, stiff stipe topped by a palmate fan of 6-12 broad lance-shaped pinnae joined by a web at
        // their bases, the margins coarsely toothed toward the tips, the fan held tilted like a half-open
        // umbrella. `s` = old ground-fern scale (the stipe ~0.7 s).
        static void AddClathropteris(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.65f, 0.9f)) * 1.08f;
            var stipeC = new Color(0.33f, 0.27f, 0.17f);
            var line = Around(Turn(rng));
            int n = rng.Next(2, 4);
            for (int i = 0; i < n; i++)
            {
                var foot = root + line * ((i - (n - 1) * 0.5f) * 0.3f * s) + Around(Turn(rng)) * Range(rng, 0f, 0.07f) * s;
                float h = s * Range(rng, 0.45f, 0.7f);
                var lean = Around(Turn(rng));
                var top = foot + Vector3.up * h + lean * Range(rng, 0.08f, 0.2f) * h;
                Rod(b, foot - Vector3.up * 0.01f * s, Vector3.Lerp(foot, top, 0.5f), 0.011f * s, 0.009f * s, Vary(rng, stipeC), stipeC, false);
                Rod(b, Vector3.Lerp(foot, top, 0.5f), top, 0.009f * s, 0.007f * s, Vary(rng, stipeC), stipeC, false);
                // the fan's plane: tilted toward the lean (the light), a little cupped
                var tilt = (Vector3.up + lean * Range(rng, 0.35f, 0.7f)).normalized;
                var u = Vector3.Cross(tilt, Vector3.right).normalized; var v = Vector3.Cross(tilt, u);
                int pinnae = rng.Next(6, 12);
                float span = Range(rng, 3.6f, 4.6f), a0 = Turn(rng); // the fan opens round ~210-260 deg
                float len = s * Range(rng, 0.42f, 0.52f);
                var c = Vary(rng, leaf);
                for (int k = 0; k < pinnae; k++)
                {
                    float f = (k + 0.5f) / pinnae, a = a0 + span * (f - 0.5f) + Range(rng, -0.05f, 0.05f);
                    var d = (u * Mathf.Cos(a) + v * Mathf.Sin(a) - tilt * 0.3f).normalized; // the arms dip like an umbrella's
                    float mid = 1f - Mathf.Abs(f - 0.5f) * 2f;
                    float l = len * Mathf.Lerp(0.72f, 1.05f, mid) * Range(rng, 0.92f, 1.06f);
                    W3Lance(b, top + d * 0.03f * s, d, tilt, l, l * Range(rng, 0.14f, 0.18f), Range(rng, 0.2f, 0.35f), 4,
                            c * Range(rng, 0.94f, 1.06f), 0.55f, -0.08f, 0.35f);
                }
            }
            // the sori: small round brown dots scattered under the lamina - too small for the map
        }

        // ---- Haircap moss (polytrichum_commune) ----

        // Polytrichum commune: a loose turf of stiff, upright, unbranched shoots (5-40 cm), clad all
        // the way up in narrow, pointed leaves (6-12 mm) spreading star-like when moist, so from above
        // the turf is a crowd of little green stars; old leaves below brown. Male shoots end in a
        // reddish splash-cup rosette; female shoots send up long red-brown setae (5-12 cm) with a
        // four-angled capsule under a golden, hairy calyptra (the "haircap"). `r` = old Moss scale
        // (the turf's half-width); shoots ~0.5-0.8 r tall.
        static void AddHaircapMoss(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Moss), L(MossLight), Range(rng, 0.5f, 0.9f)) * 1.4f;
            var brown = new Color(0.36f, 0.27f, 0.15f);
            var seta = new Color(0.55f, 0.25f, 0.14f);
            var cap = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.44f, 0.16f);
            var hair = new Color(0.85f, 0.68f, 0.38f);
            // the turf's floor: a low mat of lower shoots and old leaves between the stems
            {
                var mat = Color.Lerp(green, brown, 0.35f);
                float ma = Turn(rng);
                var c0 = root + up * r * 0.06f;
                for (int k = 0; k < 9; k++)
                {
                    float a1 = ma + k * 0.6981f, a2 = a1 + 0.6981f;
                    Sheet(b, c0, root + Around(a1) * r * Range(rng, 0.85f, 1f) + up * r * 0.02f, root + Around(a2) * r * Range(rng, 0.85f, 1f) + up * r * 0.02f, Vary(rng, mat));
                }
            }
            int n = rng.Next(30, 38);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                // shoots crowded in a rough disc, taller toward the middle
                float rad = Mathf.Sqrt((i + 0.5f) / n) * r * 0.85f;
                var foot = root + Around(a0 + i * 2.39996f) * rad + new Vector3(Range(rng, -0.06f, 0.06f), 0f, Range(rng, -0.06f, 0.06f)) * r;
                float h = r * Range(rng, 0.32f, 0.45f) * (1.15f - 0.4f * rad / r);
                var top = foot + (up + Around(Turn(rng)) * Range(rng, 0f, 0.12f)).normalized * h;
                Rod(b, foot, top, r * 0.018f, r * 0.012f, brown, brown, false);
                var c = Vary(rng, green, 0.1f);
                // leaves in 3 tiers of 5, spreading wider near the top; the lowest tier brownish
                for (int t = 0; t < 4; t++)
                {
                    float u = 0.18f + 0.26f * t;
                    var at = Vector3.Lerp(foot, top, u);
                    var col = t == 0 ? Color.Lerp(c, brown, 0.5f) : Tone(c, 0.9f + 0.05f * t);
                    float len = r * (0.15f + 0.015f * t), spread = 0.8f + 0.15f * t;
                    float ta = Turn(rng);
                    for (int k = 0; k < 4; k++)
                    {
                        var d = (Around(ta + k * 1.5708f + t * 0.785f) * spread + up * (0.9f - 0.15f * t)).normalized;
                        var side = Vector3.Cross(d, up).normalized * (r * 0.028f);
                        Sheet(b, at - side, at + side, at + d * len, Tone(col, k % 2 == 0 ? 1f : 0.93f));
                    }
                }
                // the top: a male splash cup (reddish rosette) on some shoots, else a closed leaf tuft
                bool male = rng.NextDouble() < 0.2;
                var tipC = male ? new Color(0.62f, 0.3f, 0.16f) : Tone(c, 1.08f);
                float tl = r * (male ? 0.08f : 0.1f);
                float tb = Turn(rng);
                for (int k = 0; k < 4; k++)
                {
                    var d = (Around(tb + k * 1.5708f) * (male ? 1.2f : 0.45f) + up).normalized;
                    var side = Vector3.Cross(d, up).normalized * (r * (male ? 0.03f : 0.018f));
                    Sheet(b, top - side, top + side, top + d * tl, tipC);
                }
            }
            // sporophytes: long setae from the female shoots, hairy-capped capsules
            if (!showCones && rng.NextDouble() < 0.35) return;
            for (int i = 0, k = rng.Next(3, 7); i < k; i++)
            {
                var foot = Spread(rng, root, r * 0.6f) + up * r * 0.3f;
                var top = foot + (up + Around(Turn(rng)) * Range(rng, 0.05f, 0.2f)).normalized * r * Range(rng, 0.4f, 0.55f);
                Rod(b, foot, top, r * 0.007f, r * 0.006f, seta, seta, false);
                var tilt = (up * 0.6f + Around(Turn(rng))).normalized; // the capsule leans over
                var cc = top + tilt * r * 0.03f;
                Bead(b, cc, new Vector3(0.022f, 0.04f, 0.022f) * r, Vary(rng, cap, 0.08f), tilt, 0);
                Bead(b, cc + tilt * r * 0.035f, new Vector3(0.026f, 0.03f, 0.026f) * r, Vary(rng, hair, 0.06f), tilt, 0); // the hairy calyptra
            }
        }

        // ---- Psilophyton (psilophyton) ----

        // Psilophyton dawsonii (trimerophyte, Early-Middle Devonian): a tuft of slender, smooth, leafless
        // green axes ~0.5 m tall, about 1/60 as thick as tall, rising from a creeping rhizome. Each main
        // axis grows on in a zigzag while overtopping side branches go off alternately at 30-50 deg;
        // these fork two or three times more (unequal dichotomy) and end either in circinate, coiled
        // tips or, on fertile branches, in drooping clusters of paired spindle-shaped spore sacs
        // (~5 mm). `s` = old horsetail scale.
        static void AddPsilophyton(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var green = Color.Lerp(L(Rhynia), L(Horsetail), 0.35f);
            int axes = rng.Next(2, 4);
            for (int i = 0; i < axes; i++)
            {
                var foot = Spread(rng, root, 0.12f * s);
                float H = s * Range(rng, 0.75f, 1.05f) * (i == 0 ? 1.1f : 1f);
                var dir = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.05f, 0.25f)).normalized;
                PsiloAxis(b, rng, foot, dir, H, 0.021f * s, 0, Vary(rng, green, 0.08f));
            }
        }

        // One main axis: 4-6 internodes zigzagging up, a lateral branch at each bend, alternately
        static void PsiloAxis(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float H, float r, int _, Color c)
        {
            int nodes = rng.Next(3, 5);
            float seg = H / nodes, side = Turn(rng);
            var at = foot;
            for (int k = 0; k < nodes; k++)
            {
                float t = k / (float)nodes;
                var kink = Around(side + k * Mathf.PI) * 0.12f;
                var d = (dir + kink).normalized;
                var to = at + d * seg;
                float r0 = r * (1f - 0.6f * t), r1 = r * (1f - 0.6f * (t + 1f / nodes));
                Rod(b, at, to, r0, r1, c, c, false);
                if (k >= 1)
                {
                    var out_ = (Around(side + (k + 1) * Mathf.PI + Range(rng, -0.5f, 0.5f)) * Range(rng, 0.7f, 1.1f) + Vector3.up * 0.6f).normalized;
                    PsiloFork(b, rng, to, out_, H * Range(rng, 0.2f, 0.27f) * (1f - 0.35f * t), r1 * 0.8f, k == 1 || rng.NextDouble() < 0.5 ? 2 : 1, c);
                }
                at = to;
            }
            PsiloFork(b, rng, at, dir, H * 0.18f, r * 0.4f, 1, c); // the apex forks too
        }

        // A branch that forks `depth` more times (unequal), each end a coil or a sporangial cluster
        static void PsiloFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color c)
        {
            var to = from + dir * len;
            Rod(b, from, to, r, r * 0.75f, c, c, false);
            if (depth > 0)
            {
                var axis = Vector3.Cross(dir, Vector3.up); if (axis.sqrMagnitude < 1e-4f) axis = Vector3.right;
                axis = Quaternion.AngleAxis(Range(rng, 0f, 360f), dir) * axis.normalized;
                float spread = Range(rng, 18f, 30f);
                var d1 = (Quaternion.AngleAxis(spread, axis) * dir + Vector3.up * 0.25f).normalized;
                var d2 = (Quaternion.AngleAxis(-spread * 1.2f, axis) * dir + Vector3.up * 0.1f).normalized;
                PsiloFork(b, rng, to, d1, len * Range(rng, 0.65f, 0.8f), r * 0.75f, depth - 1, c);
                PsiloFork(b, rng, to, d2, len * Range(rng, 0.5f, 0.7f), r * 0.75f, depth - 1, c);
                return;
            }
            bool fertile = rng.NextDouble() < (showCones ? 0.55 : 0.35);
            if (fertile)
            {
                // the fertile tip bends over; 2-3 pairs of spindle sacs hang from it
                var spor = Shade(rng, Sporangium, 0.08f);
                float sl = len * Range(rng, 0.35f, 0.45f);
                for (int p = 0, n = rng.Next(1, 3); p < n; p++)
                {
                    var hub = to + Around(p * 2.1f + Turn(rng) * 0.2f) * sl * 0.25f;
                    Rod(b, to, hub, r * 0.6f, r * 0.5f, c, c, false);
                    for (int q = -1; q <= 1; q += 2)
                    {
                        var hang = (Vector3.down + Around(p * 2.1f) * 0.35f + Vector3.Cross(Vector3.up, Around(p * 2.1f)) * (q * 0.25f)).normalized;
                        Bead(b, hub + hang * sl * 0.5f, new Vector3(sl * 0.13f, sl * 0.5f, sl * 0.13f), spor, -hang, 0);
                    }
                }
                return;
            }
            // a circinate tip: the last bit coiled inward
            var curlAx = Vector3.Cross(dir, Vector3.up); if (curlAx.sqrMagnitude < 1e-4f) curlAx = Vector3.right;
            curlAx.Normalize();
            var p0 = to; var cd = dir; float cl = len * 0.25f;
            for (int k = 0; k < 3; k++)
            {
                cd = Quaternion.AngleAxis(75f, curlAx) * cd;
                var p1 = p0 + cd * cl;
                Rod(b, p0, p1, r * 0.7f, r * 0.6f, c, c, false);
                p0 = p1; cl *= 0.7f;
            }
        }

        // ---- Feather grass (stipa) ----

        // Stipa (S. pennata, S. capillata, the Eurasian steppe feather grasses): a dense tussock of
        // fine, wiry, inrolled grey-green leaves (about half its height), and slender culms (30-100 cm)
        // carrying a few spikelets whose awns are 25-35 cm long: a short twisted bare column, then a
        // silky white plume that arches out and droops, so each clump trails a white feathery spray
        // that ripples silver in the wind. `h` = the tallest culm top.
        static void AddFeatherGrass(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(Grass) * 0.9f, new Color(0.66f, 0.66f, 0.46f), 0.7f);
            var straw = new Color(0.74f, 0.68f, 0.46f);
            var plume = TryColor(plant.fruit, out var fc) ? fc : new Color(0.94f, 0.91f, 0.82f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(32, 40); i < n; i++) // the tussock: fine wiry leaves, some dry
            {
                var dir = Around(a0 + i * 2.39996f) * Range(rng, 0.15f, 0.55f) + up;
                var c = rng.NextDouble() < 0.45 ? Vary(rng, straw) : Vary(rng, leaf);
                Blade(b, Spread(rng, root, 0.03f * h), dir, h * Range(rng, 0.42f, 0.62f), h * 0.006f, h * Range(rng, 0.1f, 0.2f), c, LeafCut.Strap);
            }
            int culms = rng.Next(7, 11);
            for (int i = 0; i < culms; i++)
            {
                var out_ = Around(a0 + i * 2.39996f + 0.9f);
                var foot = Spread(rng, root, 0.025f * h);
                var top = foot + (up + out_ * Range(rng, 0.1f, 0.3f)).normalized * h * Range(rng, 0.55f, 0.72f);
                Rod(b, foot, top, h * 0.005f, h * 0.003f, Color.Lerp(leaf, straw, 0.5f), straw, false);
                for (int k = 0, na = rng.Next(3, 5); k < na; k++) // the awns
                {
                    var d = (out_ + Around(Turn(rng)) * 0.7f).normalized;
                    float len = h * Range(rng, 0.5f, 0.68f);
                    float lift = Range(rng, 0.7f, 1.2f), sag = Range(rng, 1.3f, 1.9f);
                    Vector3 P(float t) => top + (d * t + up * (lift * t - sag * t * t)) * len * 0.62f;
                    var p0 = top;
                    var c = Vary(rng, plume, 0.05f);
                    const int seg = 5;
                    for (int s = 1; s <= seg; s++)
                    {
                        float t = s / (float)seg;
                        var p1 = P(t);
                        var tan = (p1 - p0).normalized;
                        var lat = Vector3.Cross(tan, up); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
                        // the first fifth is the bare, twisted column; then the plume, widest mid-way
                        float w0 = s == 1 ? h * 0.003f : h * 0.012f * Mathf.Sin(Mathf.PI * (t - 0.1f));
                        float w1 = h * 0.012f * Mathf.Sin(Mathf.PI * Mathf.Min(0.95f, t + 0.05f));
                        var col = s == 1 ? straw : c;
                        Sheet(b, p0 - lat * w0, p0 + lat * w0, p1 + lat * w1, col);
                        Sheet(b, p0 - lat * w0, p1 + lat * w1, p1 - lat * w1, Tone(col, 0.97f));
                        p0 = p1;
                    }
                }
            }
        }

        // ---- King protea (protea) ----

        // Protea cynaroides: a low, rounded shrub (0.3-2 m) of several thick stems from a woody
        // rootstock, densely clad in glossy, leathery, spoon-shaped leaves on long reddish stalks;
        // the stems end in huge flower heads (12-30 cm): a deep bowl of pointed pink-red bracts round
        // a silky dome of pale pink-white flowers. `s` = AddHerb's scale (plant ~0.2 s tall).
        static void AddKingProtea(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bract = Color.Lerp(TryColor(plant.blossom, out var bc) ? bc : new Color(0.95f, 0.63f, 0.72f), new Color(0.92f, 0.32f, 0.42f), 0.45f) * 1.1f;
            var leaf = new Color(0.24f, 0.42f, 0.2f);
            var stem = new Color(0.45f, 0.26f, 0.2f);
            int n = rng.Next(4, 7), heads = rng.Next(1, 3);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var out_ = Around(a0 + i * 2.39996f);
                var foot = root + out_ * 0.01f * s;
                bool head = i < heads;
                float h = s * (head ? Range(rng, 0.15f, 0.2f) : Range(rng, 0.09f, 0.14f));
                var top = foot + (up + out_ * Range(rng, 0.2f, 0.45f)).normalized * h;
                var mid = Vector3.Lerp(foot, top, 0.5f) + out_ * 0.01f * s;
                AddLimb(b, foot, mid, 0.006f * s, 0.005f * s, stem);
                AddLimb(b, mid, top, 0.005f * s, 0.004f * s, stem);
                // leaves crowded up the stem, the upper ones rising
                float la = Turn(rng);
                for (int k = 0, nl = rng.Next(6, 9); k < nl; k++)
                {
                    float t = 0.35f + 0.6f * k / nl;
                    var at = t < 0.5f ? Vector3.Lerp(foot, mid, t * 2f) : Vector3.Lerp(mid, top, t * 2f - 1f);
                    var d = Around(la + k * 2.39996f) + up * (0.3f + 0.8f * t);
                    Blade(b, at, d, s * Range(rng, 0.04f, 0.05f), s * 0.016f, s * 0.006f, Vary(rng, leaf * (0.9f + 0.2f * t)), LeafCut.Obovate);
                }
                if (!head)
                {
                    // a leafy tip
                    for (int k = 0; k < 3; k++) Blade(b, top, Around(la + k * 2.1f) + up * 1.6f, s * 0.035f, s * 0.013f, s * 0.003f, Vary(rng, leaf * 1.1f), LeafCut.Obovate);
                    continue;
                }
                // the head: a bowl of pointed bracts (outer short and broad, inner long), then the dome
                var axis = (up * 1.4f + out_ * 0.6f).normalized;
                var (u, w) = Across(axis);
                float R = s * Range(rng, 0.036f, 0.045f);
                var c0 = top + axis * 0.012f * s;
                for (int ring = 0; ring < 2; ring++)
                {
                    int nb = ring == 0 ? 10 : 14;
                    float off = ring * 0.29f + Turn(rng);
                    for (int k = 0; k < nb; k++)
                    {
                        float a = off + k * Mathf.PI * 2f / nb;
                        var radial = u * Mathf.Cos(a) + w * Mathf.Sin(a);
                        var at = c0 + radial * R * (0.45f + 0.15f * ring) - axis * R * (0.45f - 0.3f * ring);
                        var d = (radial * (ring == 0 ? 0.9f : 0.75f) + axis * (ring == 0 ? 0.5f : 1f)).normalized;
                        var col = Tone(Vary(rng, bract, 0.07f), ring == 0 ? 0.92f : 1.08f);
                        Blade(b, at, d, R * (ring == 0 ? 0.9f : 1.45f), R * (ring == 0 ? 0.42f : 0.3f), R * 0.12f, col, LeafCut.Lance);
                    }
                }
                // the dome of silky flowers, pale with a pink tip
                Bead(b, c0 + axis * R * 0.15f, new Vector3(R * 0.7f, R * 0.45f, R * 0.7f), new Color(0.96f, 0.9f, 0.86f), axis, 1);
                Bead(b, c0 + axis * R * 0.45f, new Vector3(R * 0.38f, R * 0.2f, R * 0.38f), Color.Lerp(new Color(0.93f, 0.86f, 0.84f), bract, 0.35f), axis, 0);
            }
        }

        // ---- Todites (todites) ----

        // Todites (Osmundaceae; Triassic-Cretaceous), drawn after its living look-alike Todea barbara
        // (king fern): a dense, upright crown of 12-20 stiff, leathery, lanceolate bipinnate fronds
        // rising from a short, thick, dark fibrous stock (a short trunk in old plants), the inner
        // fronds near vertical, the outer ones arching out. No separate fertile fronds: the sporangia
        // sit in loose clusters under ordinary pinnules (shown as a rusty tinge on a few fronds).
        // Shared GFrond (w00). `s` = frond length.
        static void AddTodites(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Tone(Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.55f, 0.85f)), 1.2f);
            var stalk = Color.Lerp(leaf, new Color(0.4f, 0.3f, 0.18f), 0.4f);
            var spore = TryColor(plant.fruit, out var fc) ? fc : new Color(0.75f, 0.42f, 0.16f);
            var stock = new Color(0.22f, 0.16f, 0.11f);
            float trunk = s * Range(rng, 0.06f, 0.16f);
            AddLimb(b, root - Vector3.up * 0.02f * s, root + Vector3.up * trunk, 0.09f * s, 0.075f * s, stock); // the fibrous stock
            var crown = root + Vector3.up * trunk;
            int n = rng.Next(9, 13);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)n; // 0 inner .. 1 outer
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.1f) * Mathf.Lerp(1.05f, 0.9f, t);
                float rise = Mathf.Lerp(1.4f, 0.95f, t) + Range(rng, -0.06f, 0.06f);
                float arch = Mathf.Lerp(0.06f, 0.32f, t) + Range(rng, 0f, 0.06f);
                var c = Vary(rng, leaf);
                if (rng.NextDouble() < 0.18) c = Color.Lerp(c, spore, 0.35f); // sporangia under the pinnules
                GFrond(b, crown + az * 0.05f * s, az, L, rise, arch, 0.18f, 8, 0.26f, 0.55f, 0, 0.17f, false, c, stalk, 0f, c, 0.75f);
            }
        }

        // ---- Peat moss (sphagnum) ----

        // Sphagnum: no single plants to see, but a soft, waterlogged carpet or low hummock of tightly
        // packed shoots, its surface a mosaic of capitula - the dense, star-like heads (1-2 cm) of
        // short crowded branches at each shoot tip - pale yellow-green in the hollows, often
        // pink, red or rusty on the hummocks (S. capillifolium, S. magellanicum). `r` = old Moss
        // scale; a hummock ~2.2 r across and ~0.35 r high.
        static void AddPeatMoss(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            bool red = rng.NextDouble() < 0.4;
            var green = Color.Lerp(L(MossLight), new Color(0.72f, 0.78f, 0.36f), 0.5f) * 1.15f;
            var pink = new Color(0.82f, 0.4f, 0.4f);
            var baseC = red ? Color.Lerp(green, pink, 0.8f) : green;
            float R = r * Range(rng, 1.0f, 1.2f), H = r * Range(rng, 0.25f, 0.4f);
            // the hummock: a low, soft dome
            AddBlob(b, rng, root + up * (H * 0.1f), R, H / R, 1, Tone(baseC, 0.82f));
            int n = rng.Next(40, 48);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float d = Mathf.Sqrt((i + 0.5f) / n) * R * 0.95f;
                var p = root + Around(a0 + i * 2.39996f) * d;
                float y = H * 0.1f + H * Mathf.Sqrt(Mathf.Max(0f, 1f - (d / R) * (d / R))) + r * 0.01f;
                var at = p + up * y;
                // each capitulum its own shade: greens, with red/pink ones mostly on the crown of a red hummock
                float k = Range(rng, 0f, 1f);
                var c = red && k < 0.75f - 0.4f * d / R ? Vary(rng, pink, 0.12f) : Vary(rng, Color.Lerp(green, baseC, k), 0.1f);
                float cr = r * Range(rng, 0.17f, 0.23f);
                float ta = Turn(rng);
                for (int j = 0; j < 5; j++) // the short crowded branches, spreading from the head
                {
                    var dir = Around(ta + j * 1.2566f);
                    var side = Vector3.Cross(dir, up) * (cr * 0.35f);
                    Sheet(b, at - side + up * cr * 0.25f, at + side + up * cr * 0.25f, at + dir * cr - up * cr * 0.15f, Tone(c, j % 2 == 0 ? 1f : 0.92f));
                }
                Bead(b, at + up * cr * 0.3f, new Vector3(cr * 0.45f, cr * 0.32f, cr * 0.45f), Tone(c, 1.08f), up, 0); // the dense head bud
            }
            // spore capsules are rare and tiny (black, on short pale stalks): a few in summer
            if (!showCones && rng.NextDouble() < 0.7) return;
            var cap = TryColor(plant.fruit, out var fc) ? fc : new Color(0.4f, 0.2f, 0.14f);
            for (int i = 0, k = rng.Next(2, 5); i < k; i++)
            {
                var p = Spread(rng, root, R * 0.4f) + up * (H * 1.1f + r * 0.02f);
                Rod(b, p, p + up * r * 0.08f, r * 0.006f, r * 0.005f, new Color(0.86f, 0.88f, 0.76f), Color.white, false);
                Bead(b, p + up * r * 0.1f, r * 0.025f, Vary(rng, cap, 0.08f));
            }
        }

        // ---- Yarrow (achillea) ----

        // Achillea millefolium: a low rosette of soft, feathery, finely cut leaves (5-20 cm), and
        // 2-4 slender, upright, leafy stems (20-60 cm; to 1 m) with alternate feathery leaves
        // shrinking upward, each topped by a flat-topped or slightly domed corymb (5-10 cm across)
        // of 20-50 small white (or pink) heads. Cheaper than the generic Corymb: comb-like leaves
        // (GPinna) and one gem per head. `s` = AddHerb's scale.
        static void AddYarrow(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var pc) ? pc : new Color(0.96f, 0.95f, 0.9f);
            var leaf = Tone(HerbDark, 1.1f);
            var stemC = Tone(HerbStem, 0.9f);
            float a0 = Turn(rng);
            void Feather(Vector3 at, Vector3 dir, float len, Color c)
            {
                dir.Normalize();
                var lat = Vector3.Cross(up, dir); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
                var face = Vector3.Cross(dir, lat).normalized; if (face.y < 0f) face = -face;
                GPinna(b, at, dir, face, len, 6, 0.24f, false, c);
            }
            for (int k = 0, n = rng.Next(6, 9); k < n; k++) // the basal rosette
                Feather(root + up * 0.002f * s, Around(a0 + k * 2.39996f) + up * Range(rng, 0.25f, 0.6f), s * Range(rng, 0.045f, 0.06f), Vary(rng, leaf));
            for (int i = 0, ns = rng.Next(2, 4); i < ns; i++)
            {
                var foot = Spread(rng, root, 0.025f * s);
                float h = s * Range(rng, 0.13f, 0.18f);
                var top = foot + (up + Around(Turn(rng)) * Range(rng, 0.02f, 0.1f)).normalized * h;
                var mid = Vector3.Lerp(foot, top, 0.5f) + Around(Turn(rng)) * 0.004f * s;
                Rod(b, foot, mid, 0.0028f * s, 0.0024f * s, stemC, stemC, false);
                Rod(b, mid, top, 0.0024f * s, 0.0018f * s, stemC, stemC, false);
                float la = Turn(rng);
                for (int k = 0; k < 5; k++) // alternate stem leaves, shrinking upward
                {
                    float t = 0.15f + 0.15f * k;
                    var at = t < 0.5f ? Vector3.Lerp(foot, mid, t * 2f) : Vector3.Lerp(mid, top, t * 2f - 1f);
                    Feather(at, Around(la + k * 2.39996f) + up * 0.7f, s * Mathf.Lerp(0.045f, 0.022f, k / 4f), Vary(rng, leaf * 1.05f));
                }
                // the corymb: a few short rays to a flat dome of small heads
                float r = s * Range(rng, 0.022f, 0.03f);
                var cap = top + up * 0.012f * s;
                for (int k = 0; k < 4; k++)
                    Rod(b, top, cap + Around(la + k * 1.5708f) * r * 0.5f - up * 0.003f * s, 0.0012f * s, 0.0009f * s, stemC, stemC, false);
                for (int f = 0, nf = rng.Next(20, 28); f < nf; f++)
                {
                    float t = Mathf.Sqrt((f + 0.5f) / nf), fa = f * 2.39996f;
                    var at = cap + Around(fa) * r * t + up * (-r * 0.22f * t * t + Range(rng, -0.001f, 0.001f) * s);
                    var c = Vary(rng, Color.Lerp(petal, new Color(0.9f, 0.86f, 0.72f), Range(rng, 0f, 0.25f)), 0.04f);
                    // one small head: a little white disc (two crossed facets, its centre raised)
                    float hr = 0.0065f * s, ha = Turn(rng);
                    var e0 = Around(ha) * hr; var e1 = Around(ha + 1.5708f) * hr;
                    var hm = at + up * hr * 0.35f;
                    Sheet(b, at + e0, at + e1, hm, c); Sheet(b, at + e1, at - e0, hm, Tone(c, 0.96f));
                    Sheet(b, at - e0, at - e1, hm, c); Sheet(b, at - e1, at + e0, hm, Tone(c, 0.96f));
                }
            }
        }

        // ---- Taeniopteris (taeniopteris) ----

        // Taeniopteris: simple, entire, strap-shaped leaves (parallel sides, blunt tip, a strong
        // midrib with fine veins at right angles) of early cycads (Bjuvia, Permian Crossozamia
        // short shoots) and bennettitaleans. Drawn as a low cycad-like plant: a squat armoured
        // stem under a stiff rosette of 10-16 ascending-arching strap leaves, each ~8-10x as long
        // as wide, keeled at the midrib; sometimes a loose tuft of seed-bearing sporophylls with
        // orange seeds in the centre. `s` = old cycad scale.
        static void AddTaeniopteris(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            float trunkH = s * Range(rng, 0.03f, 0.07f), r = s * Range(rng, 0.02f, 0.026f);
            var top = root + up * trunkH;
            CushionTrunk(b, rng, root - up * 0.01f * s, top, r * 1.15f, r * 0.9f, 8, 5, 0.14f, Shade(rng, CycadTrunk));
            var old = L(CycadStrap) * 1.05f; var young = L(Color.Lerp(CycadStrap, LeafLight, 0.55f));
            int n = rng.Next(10, 17);
            float a0 = Turn(rng), len = s * Range(rng, 0.2f, 0.26f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1); // 0 oldest .. 1 youngest
                var az = Around(a0 + i * 2.39996f);
                float rise = Mathf.Lerp(0.35f, 1.15f, t) + Range(rng, -0.1f, 0.1f);
                var dir = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                float l = len * Mathf.Lerp(1f, 0.75f, t * t) * Range(rng, 0.88f, 1.08f);
                var foot = top + az * r * 0.5f + up * Mathf.Lerp(-0.3f, 0.3f, t) * r;
                var face = Vector3.Cross(dir, Vector3.Cross(up, az)).normalized; if (face.y < 0f) face = -face;
                W3Lance(b, foot, dir, face, l, l * Range(rng, 0.075f, 0.09f), Mathf.Lerp(0.35f, 0.12f, t), 6,
                        Color.Lerp(old, young, t * t) * Range(rng, 0.92f, 1.06f), 0.3f, -0.25f, 0f, null, 1f);
            }
            if (!showCones && rng.NextDouble() < 0.5) return;
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.88f, 0.6f, 0.24f);
            var stalk = new Color(0.55f, 0.45f, 0.3f);
            for (int i = 0, k = rng.Next(5, 8); i < k; i++) // the seed-bearing sporophylls, a loose tuft
            {
                var d = (up * 1.4f + Around(a0 + i * 2.39996f)).normalized;
                var end = top + d * s * 0.05f;
                Rod(b, top, end, s * 0.004f, s * 0.003f, stalk, stalk, false);
                Bead(b, end - up * s * 0.006f + Around(a0 + i * 2.39996f) * s * 0.006f, Vector3.one * s * 0.007f, Vary(rng, seed, 0.08f), up, 0);
            }
        }

        // ---- Sorrel (rumex) ----

        // Rumex (drawn as R. acetosa, common sorrel, the genus' type look): a rosette of long-stalked,
        // arrow-shaped leaves (7-15 cm, two backward-pointing basal lobes), and 1-3 slender, ribbed,
        // often reddish stems (30-100 cm) with a few small clasping leaves, ending in a loose,
        // branched panicle of whorled tiny flowers that ripen into rusty-red winged fruits - a red
        // haze over the meadow. `s` = AddHerb's scale.
        static void AddSorrel(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var red = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.72f, 0.23f, 0.14f)) * 1.3f;
            var leaf = Tone(HerbLeaf, 1.05f);
            var stemC = Color.Lerp(HerbStem, red, 0.35f);
            float a0 = Turn(rng);
            // an arrow leaf: a lance blade with two small backward ears at its foot
            void Arrow(Vector3 foot, Vector3 dir, float len, Color c)
            {
                dir.Normalize();
                Blade(b, foot, dir, len, len * 0.2f, len * 0.12f, c, LeafCut.Lance);
                var lat = Vector3.Cross(up, dir); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
                for (int k = -1; k <= 1; k += 2)
                    Sheet(b, foot + dir * len * 0.1f + lat * k * len * 0.08f, foot + dir * len * 0.22f + lat * k * len * 0.12f,
                          foot - dir * len * 0.12f + lat * k * len * 0.16f, Tone(c, 0.95f));
            }
            for (int k = 0, n = rng.Next(8, 12); k < n; k++) // the rosette: petioles, then the arrow blades
            {
                var d = Around(a0 + k * 2.39996f);
                var foot = root + up * 0.002f * s;
                var pt = foot + (d + up * Range(rng, 0.5f, 0.9f)).normalized * s * Range(rng, 0.025f, 0.035f);
                Rod(b, foot, pt, 0.0016f * s, 0.0012f * s, Color.Lerp(leaf, red, 0.2f), leaf, false);
                Arrow(pt, d + up * Range(rng, 0.1f, 0.35f), s * Range(rng, 0.055f, 0.075f), Vary(rng, leaf));
            }
            for (int i = 0, ns = rng.Next(1, 4); i < ns; i++)
            {
                var foot = Spread(rng, root, 0.015f * s);
                float h = s * Range(rng, 0.2f, 0.27f);
                var top = foot + (up + Around(Turn(rng)) * Range(rng, 0.02f, 0.1f)).normalized * h;
                var pb = Vector3.Lerp(foot, top, 0.55f); // where the panicle starts
                Rod(b, foot, pb, 0.0032f * s, 0.0026f * s, stemC, stemC, false);
                Rod(b, pb, top, 0.0026f * s, 0.0012f * s, stemC, stemC, false);
                float la = Turn(rng);
                for (int k = 0; k < 3; k++) // small clasping stem leaves, the upper ones narrower
                    Arrow(Vector3.Lerp(foot, pb, 0.2f + 0.3f * k), Around(la + k * 2.39996f) + up * 0.9f, s * Mathf.Lerp(0.04f, 0.02f, k / 2f), Vary(rng, leaf));
                // the panicle: the axis and 3-5 ascending branches, each beaded with whorls of tiny red fruits
                void Whorls(Vector3 from, Vector3 to, int n)
                {
                    var ax = (to - from).normalized;
                    var (u, w) = Across(ax);
                    for (int g = 0; g < n; g++)
                    {
                        var at = Vector3.Lerp(from, to, (g + 0.5f) / n);
                        float fr = 0.0085f * s * (1f - 0.35f * g / n);
                        float ga = g * 1.1f;
                        var c = Vary(rng, red, 0.1f);
                        for (int q = 0; q < 3; q++)
                        {
                            float a = ga + q * 2.094f;
                            var rd = u * Mathf.Cos(a) + w * Mathf.Sin(a);
                            Sheet(b, at + ax * fr * 0.5f, at + rd * fr * 1.1f - ax * fr * 0.3f, at + rd * fr * 0.5f - ax * fr * 1.1f, Tone(c, 0.9f + 0.1f * q));
                        }
                    }
                }
                Whorls(pb, top, 11);
                for (int k = 0, nb = rng.Next(3, 6); k < nb; k++)
                {
                    var from = Vector3.Lerp(pb, top, 0.08f + 0.5f * k / nb);
                    var end = from + (Around(la + 1f + k * 2.39996f) * 0.45f + up).normalized * s * Range(rng, 0.04f, 0.06f) * (1f - 0.4f * k / nb);
                    Rod(b, from, end, 0.0012f * s, 0.0008f * s, stemC, stemC, false);
                    Whorls(Vector3.Lerp(from, end, 0.2f), end, 5);
                }
            }
        }

        // ---- Hydrangea (hydrangea) ----

        // Hydrangea macrophylla (bigleaf hydrangea, the familiar mophead): a rounded deciduous shrub
        // 1-2 m, wider than tall, of many stout, little-branched canes from the base, each with 3-4
        // pairs of opposite, broad-ovate, coarsely toothed glossy leaves 10-20 cm, and topped by a
        // globe-shaped head 12-20 cm across of many 4-sepalled sterile florets (blue on acid soil,
        // pink on chalk: plants.json blossom). Lacecaps (a flat disc of tiny fertile flowers ringed
        // by a few big florets) are drawn now and then. `s` = old shrub scale.
        static void AddHydrangea(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(0.24f, 0.46f, 0.18f)), 0.06f);
            var cane = new Color(0.42f, 0.40f, 0.24f);
            var bloom = TryColor(plant.blossom, out var bc) ? bc : new Color(0.48f, 0.56f, 0.88f);
            bool lacecap = rng.NextDouble() < 0.2;
            float H = s * Range(rng, 0.85f, 1.05f);
            int n = rng.Next(9, 14);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float t = (i + 0.5f) / n, az = a0 + i * 2.39996f;
                // the outer canes lean out further and stand lower: a dome
                float lean = Mathf.Lerp(0.2f, 1.1f, Mathf.Sqrt(t));
                var dir = (up + Around(az) * lean).normalized;
                var foot = root + Around(az) * s * 0.04f * Mathf.Sqrt(t);
                float len = H * Mathf.Lerp(1.05f, 0.85f, t) * Range(rng, 0.9f, 1.05f);
                var mid = foot + dir * len * 0.55f;
                var top = mid + (dir + up * 0.5f).normalized * len * 0.45f;
                Rod(b, foot, mid, s * 0.012f, s * 0.009f, cane, cane, false);
                Rod(b, mid, top, s * 0.009f, s * 0.007f, Tone(cane, 1.1f), cane, false);
                float la = az + Range(rng, 0f, 1.5f);
                for (int k = 0; k < 4; k++, la += Mathf.PI * 0.5f) // opposite pairs, crosswise
                {
                    float u = 0.3f + 0.19f * k;
                    var at = u < 0.55f ? Vector3.Lerp(foot, mid, u / 0.55f) : Vector3.Lerp(mid, top, (u - 0.55f) / 0.45f);
                    float ll = s * Range(rng, 0.22f, 0.28f) * (1f - 0.12f * k);
                    for (int side = 0; side < 2; side++)
                        Blade(b, at, Around(la + side * Mathf.PI) + up * 0.25f, ll, ll * 0.62f, ll * 0.25f,
                              Vary(rng, leaf, 0.07f), LeafCut.Ovate, true);
                }
                HydrangeaHead(b, rng, top, (dir + up).normalized, s * Range(rng, 0.09f, 0.115f), Vary(rng, bloom * 1.12f, 0.07f), lacecap);
            }
        }

        // One flower head round `at` (its axis `axis`, radius r): a dome of 4-sepalled florets, or
        // (lacecap) a flat disc of tiny fertile flowers ringed by a few big florets
        static void HydrangeaHead(Builder b, System.Random rng, Vector3 at, Vector3 axis, float r, Color c, bool lacecap)
        {
            if (lacecap)
            {
                Bead(b, at + axis * r * 0.1f, new Vector3(r * 0.7f, r * 0.18f, r * 0.7f), Tone(c, 0.75f), axis, 0);
                for (int k = 0; k < 6; k++)
                    W3Floret(b, at + Around(k * 1.047f + r) * r * 0.85f + axis * r * 0.05f, Vector3.up, r * 0.32f, k * 0.6f, c);
                return;
            }
            Bead(b, at + axis * r * 0.35f, new Vector3(r * 0.95f, r * 0.8f, r * 0.95f), Tone(c, 0.82f), axis, 1);
            var (u, v) = Across(axis);
            for (int k = 0, n = 13; k < n; k++) // florets over the dome (golden-angle spiral)
            {
                float f = (k + 0.5f) / n, el = Mathf.Acos(1f - f * 1.15f), a = k * 2.39996f;
                var nrm = (axis * Mathf.Cos(el) + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * Mathf.Sin(el)).normalized;
                W3Floret(b, at + axis * r * 0.35f + nrm * r * 0.88f, nrm, r * 0.4f, a, Tone(c, Range(rng, 0.95f, 1.1f)));
            }
        }

        // A 4-sepalled floret facing `n`: four rounded sepals as kite sheets round a centre
        static void W3Floret(Builder b, Vector3 c0, Vector3 n, float r, float spin, Color c)
        {
            var (u, v) = Across(n);
            var lift = n * r * 0.12f;
            for (int k = 0; k < 4; k++)
            {
                float a = spin + k * Mathf.PI * 0.5f;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var w = u * Mathf.Cos(a + 1.5708f) + v * Mathf.Sin(a + 1.5708f);
                var tip = c0 + d * r + lift;
                Sheet(b, c0, c0 + d * r * 0.55f + w * r * 0.38f + lift, tip, Tone(c, k % 2 == 0 ? 1f : 0.95f));
                Sheet(b, c0, tip, c0 + d * r * 0.55f - w * r * 0.38f + lift, Tone(c, k % 2 == 0 ? 0.97f : 0.92f));
            }
        }

        // ---- Paracalamites (paracalamites) ----

        // Paracalamites (Late Carboniferous-Permian of Angara and Gondwana): stems of horsetail
        // relatives whose foliage is Phyllotheca / Annulina-type - a dense stand of mostly unbranched,
        // jointed, ribbed stems (ribs straight through the nodes) from a creeping rhizome, at every
        // node a whorl of long, narrow, linear leaves joined at the base into a short sheath cup,
        // spreading and curving up; some stems end in a slender spore cone. Cheap: 3-sided jointed
        // rods and one sheet a leaf (many clumps a tile). `h` = tallest stem.
        static void AddParacalamites(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var stem = Tone(L(CalamitesStem), 1.08f);
            var node = Tone(stem, 0.6f);
            var leafC = Tone(L(Horsetail), 1.15f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.86f, 0.7f, 0.3f);
            int n = rng.Next(3, 5);
            float turn = Turn(rng);
            var line = Around(turn);
            for (int i = 0; i < n; i++)
            {
                // stems in a loose row along the rhizome
                var foot = root + line * ((i - (n - 1) * 0.5f) * 0.12f * h) + Around(Turn(rng)) * Range(rng, 0f, 0.05f) * h;
                float H = h * Range(rng, 0.7f, 1.05f);
                var axis = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.02f, 0.08f)).normalized;
                int nodes = rng.Next(5, 7);
                for (int k = 0; k < nodes; k++)
                {
                    float t0 = k / (float)nodes, t1 = (k + 1) / (float)nodes;
                    var a = foot + axis * (H * t0); var c2 = foot + axis * (H * t1);
                    float r0 = Mathf.Lerp(0.026f, 0.012f, t0) * h, r1 = Mathf.Lerp(0.026f, 0.012f, t1) * h;
                    Rod(b, a - (k == 0 ? axis * 0.01f * h : Vector3.zero), c2, r0, r1, Vary(rng, stem, 0.04f), node, k > 0);
                    if (k < 1) continue;
                    // the leaf whorl: linear leaves from a sheath cup, spreading then curving up
                    var (u, v) = Across(axis);
                    float rot = Turn(rng), ll = Mathf.Lerp(0.2f, 0.11f, t0) * h;
                    var c = Vary(rng, leafC);
                    for (int q = 0, nl = 7; q < nl; q++)
                    {
                        float ang = rot + q * 6.283f / nl;
                        var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                        var d = (o + axis * 0.9f).normalized;
                        var side = Vector3.Cross(d, axis).normalized * (ll * 0.05f);
                        var baseP = a + o * r0 * 1.3f + axis * ll * 0.05f; // the sheath cup's rim
                        Sheet(b, baseP - side, baseP + side, baseP + (d + axis * 0.35f).normalized * ll, Tone(c, q % 2 == 0 ? 1f : 0.93f));
                    }
                }
                var tip = foot + axis * H;
                if (rng.NextDouble() < 0.45) Strobilus(b, rng, tip, axis, 0.13f * h, 0.02f * h, Vary(rng, cone, 0.08f));
                else Rod(b, tip, tip + axis * 0.05f * h, 0.012f * h, 0.003f * h, stem, node, false);
            }
        }

        // ---- Joint pine (ephedra) ----

        // Ephedra (E. distachya / E. nevadensis): a leafless broom-like shrub 0.3-1 m, wider than tall,
        // from a short woody grey base: many slender (1-3 mm), green to yellow-green, finely grooved
        // stems, jointed every 2-6 cm with tiny scale leaves at the dark nodes, branching in whorls
        // of 2-3 at the joints into straight, upright twigs. Female plants carry fleshy red
        // "berries" (seed cones, 6-10 mm) in pairs at the joints; males small yellow pollen cones.
        // `s` = old shrub scale.
        static void AddEphedra(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Shade(rng, L(new Color(0.78f, 0.88f, 0.46f)), 0.06f);
            var wood = new Color(0.42f, 0.38f, 0.32f);
            var node = Tone(green, 0.55f);
            bool female = rng.NextDouble() < 0.6;
            var cone = female ? (TryColor(plant.fruit, out var fc) ? fc : new Color(0.82f, 0.25f, 0.2f)) : new Color(0.86f, 0.72f, 0.3f);
            bool cones = showCones || rng.NextDouble() < 0.85;
            float H = s * Range(rng, 0.6f, 0.75f);
            int n = rng.Next(10, 15);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float az = a0 + i * 2.39996f, lean = Mathf.Lerp(0.2f, 1.3f, (i + 0.5f) / n) * Range(rng, 0.85f, 1.15f); // outer stems splay: a mound
                var dir = (up + Around(az) * lean).normalized;
                // the short woody base, then the green jointed stem
                var b0 = root + dir * H * 0.1f;
                Rod(b, root - up * 0.01f * s, b0, s * 0.012f, s * 0.009f, wood, wood, false);
                EphedraStem(b, rng, b0, (dir + up * 0.25f).normalized, H * Range(rng, 0.8f, 1f), s * 0.0075f, 1, green, node, cones ? cone : (Color?)null, female);
            }
        }

        // A jointed stem: `joints` internodes, at each joint 2 (opposite) or 3 (whorled) twigs that
        // themselves branch once more if `depth` allows; cones at some joints
        static void EphedraStem(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color c, Color node, Color? cone, bool female)
        {
            int joints = depth == 1 ? 5 : 3;
            float seg = len / joints;
            var at = from;
            float spin = Turn(rng);
            for (int k = 0; k < joints; k++)
            {
                var d = (dir + Around(Turn(rng)) * 0.06f).normalized;
                var to = at + d * seg;
                Rod(b, at, to, r, r * 0.92f, c, node, depth > 0); // (the joints shown on the main stems)
                if (depth > 0 && k >= 1 && k < joints - 1)
                {
                    int tw = 2;
                    for (int w = 0; w < tw; w++)
                    {
                        float a = spin + k * 1.57f + w * Mathf.PI * 2f / tw;
                        var td = (dir * 1.4f + Around(a) * 0.55f).normalized; // twigs hug the stem: a broom
                        EphedraStem(b, rng, to, td, len * Range(rng, 0.35f, 0.5f) * (1f - 0.12f * k), r * 0.75f, depth - 1, Tone(c, 1.04f), node, cone, female);
                    }
                }
                if (cone.HasValue && rng.NextDouble() < (depth > 0 ? 0.15 : female ? 0.4 : 0.25))
                {
                    var cc = cone.Value;
                    var side = Vector3.Cross(d, Vector3.up); if (side.sqrMagnitude < 1e-4f) side = Vector3.right;
                    side.Normalize();
                    float cr = female ? r * 2.6f : r * 1.9f;
                    // the pair at the joint, as one two-lobed bead (cheap; they read as one at map size)
                    Bead(b, to + Vector3.down * cr * 0.3f, new Vector3(cr * 1.9f, cr * (female ? 1.15f : 1.5f), cr), Tone(cc, Range(rng, 0.92f, 1.06f)), side, 0);
                }
                at = to;
            }
        }

        // ---- Pterophyllum (pterophyllum) ----

        // Pterophyllum (Late Triassic-Cretaceous bennettitalean leaves; tools/dossiers/plants/pterophyllum.md):
        // a williamsoniacean shrub after the Wielandiella / Williamsoniella reconstructions - a few
        // slender, rough stems forking wide (divaricate) once or twice, each shoot ending in a tuft of
        // 6-9 ascending-arching pinnate leaves; leaflets narrow, parallel-sided, close-set, blunt,
        // nearly at right angles to the rachis. Small flower-like cones (bracts round a cone) sit
        // in the forks. `s` = old Bennettitalean scale (plant ~0.3 s tall).
        static void AddPterophyllum(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = Shade(rng, new Color(0.40f, 0.33f, 0.24f));
            var old = L(new Color(0.20f, 0.40f, 0.17f)); var young = L(Color.Lerp(new Color(0.20f, 0.40f, 0.17f), LeafLight, 0.5f));
            var bract = TryColor(plant.blossom, out var bc) ? bc : new Color(0.91f, 0.72f, 0.47f);
            bool cones = showCones || rng.NextDouble() < 0.5;
            float a0 = Turn(rng);
            void Tuft(Vector3 at, Vector3 shoot, float len)
            {
                int n = rng.Next(6, 9);
                float ta = Turn(rng);
                for (int i = 0; i < n; i++)
                {
                    float t = i / (float)(n - 1);
                    var az = (Around(ta + i * 2.39996f) + new Vector3(shoot.x, 0f, shoot.z) * 0.6f).normalized;
                    float l = len * Mathf.Lerp(1f, 0.75f, t) * Range(rng, 0.9f, 1.08f);
                    BluntPinnateFrond(b, at, az, l, Mathf.Lerp(0.35f, 1.0f, t) + Range(rng, -0.1f, 0.1f), Mathf.Lerp(0.45f, 0.18f, t),
                                      l * 0.17f, rng.Next(13, 17), Color.Lerp(old, young, t * t) * Range(rng, 0.92f, 1.06f));
                }
            }
            void Flower(Vector3 at, Vector3 axis, float r)
            {
                var (u, w) = Across(axis);
                for (int k = 0; k < 8; k++)
                {
                    float a = k * Mathf.PI * 0.25f;
                    var rad = u * Mathf.Cos(a) + w * Mathf.Sin(a);
                    Blade(b, at + rad * r * 0.3f, (rad * 0.8f + axis).normalized, r * 1.6f, r * 0.35f, r * 0.15f, Vary(rng, bract, 0.06f), LeafCut.Lance);
                }
                Bead(b, at + axis * r * 0.5f, new Vector3(r * 0.45f, r * 0.7f, r * 0.45f), Tone(bract, 0.7f), axis, 0);
            }
            void Shoot(Vector3 from, Vector3 dir, float len, float r, int depth)
            {
                var to = from + dir * len;
                AddLimb(b, from, to, r, r * 0.8f, bark);
                if (depth == 0) { Tuft(to, dir, s * Range(rng, 0.11f, 0.14f)); return; }
                float fa = Turn(rng);
                for (int k = 0; k < 2; k++)
                {
                    var d = (dir * 0.9f + Around(fa + k * Mathf.PI) * Range(rng, 0.55f, 0.8f)).normalized;
                    Shoot(to, d, len * Range(rng, 0.65f, 0.8f), r * 0.75f, depth - 1);
                }
                if (cones && rng.NextDouble() < 0.75) { var fd = (up * 1.5f - dir * 0.4f).normalized; var fe = to + fd * s * 0.035f; AddLimb(b, to, fe, r * 0.45f, r * 0.4f, bark); Flower(fe, fd, s * 0.018f); }
            }
            int stems = rng.Next(1, 4);
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Around(a0 + i * 2.39996f) * 0.012f * s;
                var d = (up + Around(a0 + i * 2.39996f) * (stems > 1 ? 0.3f : 0.08f)).normalized;
                Shoot(foot, d, s * Range(rng, 0.1f, 0.14f), s * 0.009f, rng.NextDouble() < 0.4 ? 2 : 1);
            }
        }

        // ---- Meadow grass (poa) ----

        // Poa pratensis (smooth meadow grass / Kentucky bluegrass): a soft, bright green turf spread
        // by rhizomes - a few close tufts of many narrow, flat, folded leaves with boat-shaped tips,
        // about a third of the height - and slender culms to 30-90 cm, each ending in an open,
        // pyramid-shaped panicle: whorls of 3-5 fine branches at 3-4 nodes, spreading then rising,
        // with small green-to-purplish spikelets clustered toward their tips. `h` = the tallest culm.
        static void AddMeadowGrass(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var leaf = Shade(rng, L(Grass) * 1.3f, 0.07f);
            var spike = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, leaf, 0.45f) : new Color(0.55f, 0.55f, 0.42f);
            var culmC = Color.Lerp(leaf, new Color(0.7f, 0.72f, 0.5f), 0.3f);
            int tufts = rng.Next(2, 4);
            float a0 = Turn(rng);
            for (int t = 0; t < tufts; t++)
            {
                var c0 = root + (t == 0 ? Vector3.zero : Around(a0 + t * 2.1f) * h * Range(rng, 0.12f, 0.2f));
                for (int i = 0, n = rng.Next(16, 22); i < n; i++) // the soft leaves, arching
                {
                    var dir = Around(a0 + i * 2.39996f) * Range(rng, 0.25f, 0.8f) + Vector3.up;
                    Blade(b, Spread(rng, c0, 0.025f * h), dir, h * Range(rng, 0.3f, 0.45f), h * 0.011f, h * Range(rng, 0.08f, 0.16f), Vary(rng, leaf), LeafCut.Strap);
                }
            }
            for (int i = 0, n = rng.Next(4, 7); i < n; i++) // culms with their pyramid panicles
            {
                var out_ = Around(a0 + i * 2.39996f + 0.5f);
                var foot = Spread(rng, root, 0.05f * h);
                var top = foot + (Vector3.up + out_ * Range(rng, 0.05f, 0.25f)).normalized * h * Range(rng, 0.8f, 1f);
                var mid = Vector3.Lerp(foot, top, 0.5f);
                Rod(b, foot, mid, h * 0.0045f, h * 0.0038f, culmC, culmC, false);
                Rod(b, mid, top, h * 0.0038f, h * 0.003f, culmC, culmC, false);
                Blade(b, Vector3.Lerp(foot, top, 0.3f), out_ * 0.5f + Vector3.up, h * 0.12f, h * 0.008f, h * 0.04f, Vary(rng, leaf), LeafCut.Strap); // a culm leaf
                var axis = (top - mid).normalized;
                float pl = h * Range(rng, 0.2f, 0.26f), pa = Turn(rng); // the panicle's length
                for (int k = 0; k < 4; k++) // the whorls, longest at the bottom
                {
                    var at = top - axis * pl * (0.9f - 0.25f * k);
                    int arms = k < 2 ? rng.Next(3, 6) : 2;
                    for (int a = 0; a < arms; a++)
                    {
                        var d = (Around(pa + k * 0.9f + a * 6.283f / arms) * 0.9f + axis * (0.55f + 0.2f * k)).normalized;
                        float bl = pl * (0.48f - 0.1f * k) * Range(rng, 0.85f, 1.1f);
                        var end = at + d * bl;
                        Rod(b, at, end, h * 0.0018f, h * 0.0012f, culmC, culmC, false);
                        var side = Vector3.Cross(d, Vector3.up).normalized;
                        for (int g = 0; g < 2; g++) // spikelets toward the tip, small slivers
                        {
                            var p0 = Vector3.Lerp(at, end, 0.6f + 0.35f * g);
                            var dn = (d + side * (g == 0 ? 0.6f : -0.6f) + Vector3.up * 0.2f).normalized;
                            Sheet(b, p0 - side * pl * 0.025f, p0 + side * pl * 0.025f, p0 + dn * pl * 0.11f, Tone(Vary(rng, spike, 0.1f), 1f + 0.06f * g));
                        }
                    }
                }
                Sheet(b, top - Vector3.Cross(axis, Vector3.right).normalized * pl * 0.02f, top + Vector3.Cross(axis, Vector3.right).normalized * pl * 0.02f, top + axis * pl * 0.12f, spike);
            }
        }

        // ---- Sagebrush (artemisia) ----

        // Artemisia tridentata (big sagebrush): an evergreen, aromatic, silver-grey shrub 0.5-2 m,
        // a little wider than tall, from one to a few gnarled, twisted trunks with shredding grey
        // bark that fork into many ascending branches; the crown is an irregular, fine-textured
        // rounded mass of crowded short shoots of small wedge-shaped, three-toothed, hairy leaves
        // (1-4 cm). In autumn slender upright panicles of tiny yellowish heads stand above it.
        // `s` = old shrub scale.
        static void AddSagebrush(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = new Color(0.40f, 0.36f, 0.31f);
            var leaf = Shade(rng, L(new Color(0.90f, 0.95f, 0.88f)), 0.05f);
            var head = TryColor(plant.blossom, out var bc) ? Color.Lerp(bc, leaf, 0.4f) : new Color(0.8f, 0.78f, 0.5f);
            bool flowering = rng.NextDouble() < 0.45;
            float H = s * Range(rng, 0.85f, 1.05f);
            int trunks = rng.Next(1, 4);
            float a0 = Turn(rng);
            for (int i = 0; i < trunks; i++)
            {
                var dir = (up + Around(a0 + i * 2.2f) * Range(rng, 0.25f, 0.6f)).normalized;
                SageBranch(b, rng, root + Around(a0 + i * 2.2f) * s * 0.02f, dir, H * Range(rng, 0.24f, 0.3f), s * 0.03f, 3, bark, leaf, head, flowering, H);
            }
        }

        // A twisted woody branch that forks `depth` more times; leafy tufts along the last two
        // orders, so the grey crown is a deep rounded mass, not a flat top on bare sticks
        static void SageBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color bark, Color leaf, Color head, bool flowering, float H)
        {
            var kink = (dir + Around(Turn(rng)) * 0.35f).normalized; // gnarled: a bend halfway
            var mid = from + kink * len * 0.5f;
            var to = mid + dir * len * 0.5f;
            Rod(b, from, mid, r, r * 0.88f, bark, bark, false);
            Rod(b, mid, to, r * 0.88f, r * 0.72f, Tone(bark, 1.06f), bark, false);
            if (depth == 1) SageTuft(b, rng, to, H * Range(rng, 0.17f, 0.21f), leaf);
            if (depth > 0)
            {
                int n = depth == 3 ? rng.Next(2, 4) : 2;
                float a = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    var d = (dir * 1.3f + Vector3.up * 0.8f + Around(a + k * 6.283f / n) * Range(rng, 0.5f, 0.85f)).normalized;
                    SageBranch(b, rng, to, d, len * Range(rng, 0.7f, 0.85f), r * 0.62f, depth - 1, bark, leaf, head, flowering, H);
                }
                return;
            }
            SageTuft(b, rng, mid, H * Range(rng, 0.15f, 0.18f), leaf);
            SageTuft(b, rng, to, H * Range(rng, 0.18f, 0.22f), leaf);
            if (flowering && rng.NextDouble() < 0.5) // a slender panicle of tiny heads above the tuft
            {
                var top = to + (Vector3.up + Around(Turn(rng)) * 0.15f).normalized * H * Range(rng, 0.25f, 0.32f);
                Rod(b, to, top, H * 0.004f, H * 0.002f, Tone(bark, 1.3f), bark, false);
                var sd = Vector3.Cross(top - to, Vector3.right).normalized;
                for (int g = 0; g < 4; g++)
                {
                    var p = Vector3.Lerp(to, top, 0.45f + 0.15f * g);
                    var o = Quaternion.AngleAxis(g * 95f, Vector3.up) * sd * H * 0.035f * (1.2f - 0.2f * g);
                    Sheet(b, p, p + o + Vector3.up * H * 0.03f, p + o * 0.4f + Vector3.up * H * 0.05f, Vary(rng, head, 0.06f));
                }
            }
        }

        // A tuft of crowded short shoots of small grey leaves round `cen`, standing up and out
        static void SageTuft(Builder b, System.Random rng, Vector3 cen, float tr, Color leaf)
        {
            for (int k = 0, n = 13; k < n; k++)
            {
                float f = (k + 0.5f) / n, a = k * 2.39996f + Range(rng, -0.3f, 0.3f);
                var d = (Vector3.up * (0.6f + f) + Around(a) * (1.1f - f)).normalized;
                var p0 = cen + Around(a) * tr * 0.3f * (1f - f) - Vector3.up * tr * 0.4f * (1f - f);
                var side = Vector3.Cross(d, Vector3.up); if (side.sqrMagnitude < 1e-4f) side = Vector3.right;
                side = side.normalized * tr * 0.12f;
                var tip = p0 + d * tr * Range(rng, 0.7f, 1f);
                var c = Tone(leaf, Range(rng, 0.92f, 1.12f));
                Sheet(b, p0 - side * 0.3f, p0 + side * 0.3f + d * tr * 0.5f, tip, c);
                Sheet(b, p0 + side * 0.3f, tip, p0 - side + d * tr * 0.55f, Tone(c, 0.95f));
            }
        }

        // ---- Sagenopteris (sagenopteris) ----

        // Sagenopteris / Caytonia (Caytoniales; tools/dossiers/plants/sagenopteris.md): a woody shrub
        // (inferred, Harris 1964 / Retallack & Dilcher 1988) of a few ascending stems with short
        // spur shoots, each with 2-3 long-stalked palmate leaves of four (2 longer middle, 2 shorter
        // outer) lance-shaped, entire leaflets held flat; Caytonia fruit: a stalk bearing two rows of
        // small, round, red-brown recurved cupules, hanging below some spurs. `r` = old Shrub scale.
        static void AddSagenopteris(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = Shade(rng, new Color(0.45f, 0.38f, 0.30f));
            var leaf = L(new Color(0.24f, 0.42f, 0.20f));
            var cup = TryColor(plant.fruit, out var fc) ? fc : new Color(0.72f, 0.25f, 0.18f);
            bool fruit = showCones || rng.NextDouble() < 0.6;
            float a0 = Turn(rng);
            void PalmLeaf(Vector3 at, Vector3 az)
            {
                float pl = r * Range(rng, 0.35f, 0.5f);
                var tip = at + (az * 0.8f + up * 0.6f).normalized * pl;
                Rod(b, at, tip, r * 0.012f, r * 0.009f, leaf * 0.8f, leaf, false);
                var lat = Vector3.Cross(up, az).normalized;
                var c = Vary(rng, leaf, 0.08f);
                for (int k = 0; k < 4; k++)
                {
                    float ang = (k - 1.5f) * 0.42f + Range(rng, -0.06f, 0.06f);
                    bool middle = k == 1 || k == 2;
                    var d = (az * Mathf.Cos(ang) + lat * Mathf.Sin(ang) + up * 0.08f).normalized;
                    Blade(b, tip, d, r * (middle ? 0.62f : 0.46f) * Range(rng, 0.9f, 1.1f), r * 0.11f, r * 0.08f, c, LeafCut.Lance);
                }
            }
            void Fruit(Vector3 at, Vector3 az)
            {
                var end = at + (az * 0.5f - up).normalized * r * 0.3f + az * r * 0.08f;
                Rod(b, at, end, r * 0.008f, r * 0.006f, bark, bark, false);
                var lat = Vector3.Cross(up, az).normalized;
                for (int k = 0; k < 8; k++)
                {
                    float t = 0.25f + 0.75f * k / 7f;
                    var p = Vector3.Lerp(at, end, t) + lat * ((k % 2 == 0 ? 1f : -1f) * r * 0.035f);
                    Bead(b, p, Vector3.one * r * 0.04f, Vary(rng, cup, 0.08f), up, 0);
                }
            }
            int stems = rng.Next(3, 5);
            for (int i = 0; i < stems; i++)
            {
                float a = a0 + i * 6.283f / stems + Range(rng, -0.3f, 0.3f);
                float e = Range(rng, 0.85f, 1.25f);
                var dir = (Around(a) * Mathf.Cos(e) + up * Mathf.Sin(e)).normalized;
                var foot = root + Around(a) * 0.04f * r;
                float len = r * Range(rng, 1.3f, 1.7f);
                var bend = Around(a) * len * 0.15f;
                Vector3 P(float t) => foot + dir * len * t + bend * t * t;
                AddLimb(b, P(0f), P(0.5f), r * 0.05f, r * 0.04f, bark);
                AddLimb(b, P(0.5f), P(1f), r * 0.04f, r * 0.025f, bark);
                int spurs = rng.Next(3, 5);
                for (int k = 0; k < spurs; k++)
                {
                    float t = 0.3f + 0.7f * k / (spurs - 1);
                    float sa = a + (k % 2 == 0 ? 1.1f : -1.1f) + Range(rng, -0.3f, 0.3f);
                    var at = P(t);
                    int nl = k == spurs - 1 ? 4 : 3;
                    for (int j = 0; j < nl; j++) PalmLeaf(at, Around(sa + (j - (nl - 1) * 0.5f) * 6.283f / nl));
                    if (fruit && k < spurs - 1 && rng.NextDouble() < 0.4) Fruit(at, Around(sa + Mathf.PI));
                }
            }
        }

        // ---- Prickly pear (opuntia) ----

        // Opuntia engelmannii / ficus-indica type prickly pear: a sprawling clump 1-1.5 m tall and
        // wider (to 3 m), of many flat, broadly obovate pads 15-30 cm long (L:W ~1.2-1.4), glaucous
        // blue-green, set with areoles in diagonal rows, each a tuft of glochids and 1-6 pale yellow
        // spines. Pads bud 1-3 more from their upper rim, at varied angles; the old basal ones lie
        // over and get woody. Cup-shaped yellow flowers and red-purple barrel-shaped fruit (tunas)
        // stand on the rims of the top pads. `h` = old prickly-pear scale (the height).
        static void AddOpuntia(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var flower = TryColor(plant.blossom, out var fl) ? fl : new Color(0.95f, 0.82f, 0.25f);
            var fruit = TryColor(plant.fruit, out var fr) ? fr : new Color(0.72f, 0.13f, 0.31f);
            var green = Shade(rng, L(new Color(0.64f, 0.80f, 0.66f)), 0.06f); // glaucous blue-green
            int n = rng.Next(3, 5);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var d = (Vector3.up + Around(a0 + i * 2.1f) * Range(rng, 0.2f, 0.55f)).normalized;
                OpuntiaPad(b, rng, root + Around(a0 + i * 2.1f) * h * 0.08f, d, h * Range(rng, 0.3f, 0.36f), 0, green, flower, fruit);
            }
        }

        static void OpuntiaPad(Builder b, System.Random rng, Vector3 foot, Vector3 up, float len, int depth, Color green, Color flower, Color fruit)
        {
            var face = Vector3.Cross(up, Around(Turn(rng)));
            face = face.sqrMagnitude < 1e-4f ? Vector3.forward : face.normalized;
            var rot = Quaternion.LookRotation(face, up);
            var radii = new Vector3(len * 0.4f, len * 0.5f, len * 0.065f);
            var center = foot + up * len * 0.47f;
            var c = Tone(green, Range(rng, 0.93f, 1.07f) * (depth == 0 ? 0.9f : 1f));
            Bead(b, center, radii, c, rot, 1);
            var spine = new Color(0.9f, 0.84f, 0.55f);
            for (int k = 0; k < 8; k++) // areoles in diagonal rows, both faces: a tiny pale spine star
            {
                float x = ((k % 4) - 1.5f) / 2.2f + ((k / 4) % 2) * 0.18f, y = (k / 4) * 0.6f - 0.3f + x * 0.2f;
                var dz = (k % 2 == 0 ? 1f : -1f) * Mathf.Sqrt(Mathf.Max(0.05f, 1f - x * x - y * y));
                var at = center + rot * Vector3.Scale(new Vector3(x, y, dz), radii);
                var nrm = rot * new Vector3(0f, 0f, Mathf.Sign(dz));
                var sx = rot * Vector3.right * len * 0.05f; var sy = rot * Vector3.up * len * 0.05f;
                Sheet(b, at - sx, at + sx, at + nrm * len * 0.06f + sy * 0.4f, spine);
            }
            bool top = depth >= 3 || (depth >= 1 && rng.NextDouble() < 0.2);
            if (!top)
            {
                for (int k = rng.Next(1, depth == 0 ? 4 : 3); k > 0; k--)
                {
                    float x = Range(rng, -0.75f, 0.75f);
                    var rim = center + rot * new Vector3(x * radii.x, radii.y * Mathf.Sqrt(1f - x * x) * 0.92f, 0f);
                    // the new pad turns on its joint: often a quarter-turn, splaying out and up
                    var dir = (up * 1.2f + rot * Vector3.right * x * 1.0f + Around(Turn(rng)) * 0.2f + Vector3.up * 0.3f).normalized;
                    OpuntiaPad(b, rng, rim - dir * len * 0.08f, dir, len * Range(rng, 0.82f, 0.98f), depth + 1, green, flower, fruit);
                }
                return;
            }
            for (int k = rng.Next(2, 6); k > 0; k--) // flowers and tunas along the top rim
            {
                float x = Range(rng, -0.8f, 0.8f);
                var rim = center + rot * new Vector3(x * radii.x, radii.y * Mathf.Sqrt(1f - x * x), 0f);
                var outward = (rim - center).normalized;
                if (rng.NextDouble() < 0.45)
                {
                    var (u, v) = Across(outward);
                    for (int p = 0; p < 6; p++)
                    {
                        float a = p * Mathf.PI / 3f;
                        Petal(b, rim + outward * len * 0.06f, u * Mathf.Cos(a) + v * Mathf.Sin(a), outward, len * 0.15f, len * 0.08f, 0.9f, flower * 0.92f, flower, rows: 2);
                    }
                }
                else Bead(b, rim + outward * len * 0.08f, new Vector3(0.075f, 0.11f, 0.075f) * len, fruit * Range(rng, 0.9f, 1.05f), outward, 0);
            }
        }

        // ---- Aloe (aloe) ----

        // Aloe (A. ferox / A. marlothii type, the classic African aloe; A. vera is a smaller,
        // clumping version): a dense rosette of 30-60 thick, lance-shaped, channelled grey-green
        // leaves (50-100 cm) with red-brown teeth along the margins, the inner ones ascending, the
        // outer spreading and recurved; on older plants a short stem clothed in a skirt of dead,
        // hanging leaves. In winter a branched stalk lifts 2-5 erect, candle-like racemes of
        // tubular red-orange (or yellow) flowers well above the rosette. `s` = old succulent scale.
        static void AddAloe(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(0.68f, 0.80f, 0.64f)), 0.05f);
            var tip = Color.Lerp(leaf, new Color(0.70f, 0.48f, 0.38f), 0.35f);
            var teeth = new Color(0.55f, 0.28f, 0.2f);
            var dead = new Color(0.45f, 0.36f, 0.26f);
            var bloom = (TryColor(plant.fruit, out var fc) ? fc : new Color(0.92f, 0.38f, 0.18f)) * 1.15f;
            float stemH = rng.NextDouble() < 0.35 ? s * Range(rng, 0.25f, 0.45f) : 0f;
            var top = root + up * stemH;
            if (stemH > 0f) // the stem and its skirt of dead leaves
            {
                Rod(b, root - up * 0.02f * s, top, s * 0.07f, s * 0.06f, dead, dead, false);
                for (int i = 0; i < 9; i++)
                {
                    var d = Around(i * 2.39996f);
                    var at = Vector3.Lerp(root, top, Range(rng, 0.45f, 0.95f)) + d * s * 0.05f;
                    var dd = (d * 0.35f + Vector3.down).normalized;
                    var face = Vector3.Cross(dd, Vector3.Cross(up, d)).normalized;
                    W3Lance(b, at, dd, face, s * Range(rng, 0.3f, 0.4f), s * 0.03f, 0f, 3, Vary(rng, dead, 0.1f), 0.5f);
                }
            }
            int n = rng.Next(20, 26);
            float a0 = Turn(rng), L0 = s * Range(rng, 1.2f, 1.4f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1); // 0 outer (oldest) .. 1 inner
                var az = Around(a0 + i * 2.39996f);
                float rise = Mathf.Lerp(0.5f, 1.35f, t) + Range(rng, -0.08f, 0.08f);
                var dir = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                var face = Vector3.Cross(dir, Vector3.Cross(up, az)).normalized; if (face.y < 0f) face = -face;
                float l = L0 * Mathf.Lerp(1f, 0.7f, t * t) * Range(rng, 0.9f, 1.06f);
                var c = Color.Lerp(Color.Lerp(tip, leaf, 0.6f), leaf, t) * Range(rng, 0.94f, 1.05f);
                W3Lance(b, top + az * s * 0.03f * (1f - t) + up * s * 0.03f * t, dir, face, l, l * 0.135f,
                        Mathf.Lerp(0.38f, 0.05f, t), 4, c, 0.75f, 0.35f, 0.3f, Color.Lerp(c, teeth, 0.45f));
            }
            if (!showCones && rng.NextDouble() < 0.4) return; // in flower about half the year
            // the branched flower stalk and its candles
            var peak = top + up * L0 * Range(rng, 0.75f, 0.9f);
            Rod(b, top, peak, s * 0.012f, s * 0.009f, Tone(tip, 0.9f), tip, false);
            int candles = rng.Next(2, 6);
            float ca = Turn(rng);
            for (int k = 0; k < candles; k++)
            {
                var d = (up * 0.8f + Around(ca + k * 6.283f / candles) * (candles > 1 ? 1f : 0f)).normalized;
                var fork = peak + d * L0 * 0.2f;
                Rod(b, peak, fork, s * 0.008f, s * 0.007f, Tone(tip, 0.9f), tip, false);
                float cl = L0 * Range(rng, 0.35f, 0.45f);
                // the raceme: a tapering candle, buds at the tip paler (opening from the bottom)
                Bead(b, fork + up * cl * 0.45f, new Vector3(s * 0.042f, cl * 0.5f, s * 0.042f), Vary(rng, bloom, 0.05f), up, 1);
                Bead(b, fork + up * cl * 0.9f, new Vector3(s * 0.018f, cl * 0.12f, s * 0.018f), Color.Lerp(bloom, new Color(0.9f, 0.75f, 0.45f), 0.3f), up, 0);
            }
        }

        // ---- Banksia (banksia) ----

        // Banksia (B. serrata / B. integrifolia / B. ericifolia shrub habit): a gnarled, open shrub
        // 1-3 m (some species small trees) of a few crooked grey trunks with rough bark, forking into
        // stout branches; the stiff, leathery leaves (B. serrata 8-20 cm, narrow, saw-toothed, dark
        // olive above, pale below) crowded in whorl-like clusters at the branch tips; at the tips
        // stand erect cylindrical flower spikes 7-15 cm (golden-yellow to orange: plants.json
        // blossom) of hundreds of wiry flowers, and old spikes turn into grey woody "cones" studded
        // with lipped follicles that stay on the plant for years. `s` = old shrub scale.
        static void AddBanksia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = new Color(0.36f, 0.32f, 0.28f);
            var leaf = Shade(rng, L(new Color(0.40f, 0.52f, 0.30f)), 0.05f);
            var spike = TryColor(plant.blossom, out var bc) ? bc : new Color(0.95f, 0.65f, 0.15f);
            float H = s * Range(rng, 0.9f, 1.1f);
            int trunks = rng.Next(1, 3);
            float a0 = Turn(rng);
            for (int i = 0; i < trunks; i++)
            {
                var dir = (up + Around(a0 + i * 2.6f) * Range(rng, 0.15f, 0.4f)).normalized;
                BanksiaBranch(b, rng, root, dir, H * Range(rng, 0.3f, 0.36f), s * 0.035f, 2, bark, leaf, spike, H);
            }
        }

        static void BanksiaBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color bark, Color leaf, Color spike, float H)
        {
            var kink = (dir + Around(Turn(rng)) * 0.3f).normalized; // crooked
            var mid = from + kink * len * 0.5f;
            var to = mid + dir * len * 0.5f;
            Rod(b, from, mid, r, r * 0.85f, bark, bark, false);
            Rod(b, mid, to, r * 0.85f, r * 0.7f, Tone(bark, 1.05f), bark, false);
            if (depth > 0)
            {
                int n = rng.Next(2, 4);
                float a = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    var d = (dir + Vector3.up * 0.4f + Around(a + k * 6.283f / n) * Range(rng, 0.6f, 0.95f)).normalized;
                    BanksiaBranch(b, rng, to, d, len * Range(rng, 0.7f, 0.85f), r * 0.62f, depth - 1, bark, leaf, spike, H);
                }
                return;
            }
            // the leaf whorls (one halfway, one at the tip): stiff, saw-toothed straps radiating, upswept
            float ll = H * Range(rng, 0.17f, 0.21f), sa = Turn(rng);
            for (int w = 0; w < 2; w++)
            {
                var at = w == 0 ? mid : to;
                for (int k = 0, n = w == 0 ? 5 : rng.Next(7, 9); k < n; k++)
                {
                    var d = (Around(sa + w + k * 2.39996f) + dir * Range(rng, 0.4f, 0.9f) + Vector3.up * 0.15f).normalized;
                    var face = Vector3.Cross(d, Vector3.Cross(Vector3.up, d)).normalized; if (face.y < 0f) face = -face;
                    W3Lance(b, at - dir * ll * 0.1f * (k % 3), d, face, ll * Range(rng, 0.85f, 1.05f) * (w == 0 ? 0.9f : 1f), ll * 0.075f, 0.12f, 3,
                            Tone(leaf, Range(rng, 0.92f, 1.08f)), 0.35f, -0.1f, w == 0 ? 0f : 0.5f, null, 0.6f); // (teeth on the outer whorl only: cheaper)
                }
            }
            double roll = rng.NextDouble();
            if (roll < 0.55) // a flower spike, standing straight up from the whorl
            {
                float sl = H * Range(rng, 0.19f, 0.23f);
                Bead(b, to + Vector3.up * sl * 0.5f, new Vector3(sl * 0.19f, sl * 0.55f, sl * 0.19f), Vary(rng, spike, 0.06f), Vector3.up, 1);
                Bead(b, to + Vector3.up * sl * 1.02f, new Vector3(sl * 0.13f, sl * 0.07f, sl * 0.13f), Color.Lerp(spike, new Color(0.9f, 0.85f, 0.6f), 0.4f), Vector3.up, 0);
            }
            else if (roll < 0.75) // an old woody cone with its open follicles
            {
                float sl = H * Range(rng, 0.11f, 0.14f);
                var cone = new Color(0.45f, 0.40f, 0.34f);
                Bead(b, to + Vector3.up * sl * 0.45f, new Vector3(sl * 0.22f, sl * 0.5f, sl * 0.22f), cone, Vector3.up, 1);
                for (int f = 0; f < 4; f++) // the follicles' dark lips
                {
                    var o = Around(f * 1.9f + sa) * sl * 0.22f + Vector3.up * sl * (0.2f + 0.17f * f);
                    Bead(b, to + o, new Vector3(sl * 0.08f, sl * 0.06f, sl * 0.08f), new Color(0.25f, 0.20f, 0.16f), o.normalized, 0);
                }
            }
        }

        // ---- Fescue (festuca) ----

        // Festuca (sheep's / blue fescue; tools/dossiers/plants/festuca.md): a dense, domed tussock
        // (a "pincushion") of many very fine, bristle-like, rolled leaves radiating every way from the
        // crown, the outer ones arching over to the ground, blue- to grey-green with some dry straw
        // ones; above it, slender culms ~1.5-2x the tussock height with narrow, few-branched,
        // spike-like panicles. Leaves are two-segment slivers (8 tris), so 70 of them stay cheap.
        // `h` = culm height.
        static void AddFescue(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(Grass) * 0.85f, new Color(0.62f, 0.76f, 0.74f), 0.7f);
            var straw = new Color(0.74f, 0.70f, 0.52f);
            var seed = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, leaf, 0.35f) : new Color(0.7f, 0.68f, 0.5f);
            float a0 = Turn(rng), tuft = h * Range(rng, 0.6f, 0.7f);
            void Bristle2(Vector3 foot, Vector3 d, float len, float droop, float w, Color c)
            {
                Vector3 P(float t) => foot + d * (len * t) + Vector3.down * (droop * len * t * t);
                var lat = Vector3.Cross(up, d); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
                var p0 = P(0f); var p1 = P(0.55f); var p2 = P(1f);
                Sheet(b, p0 - lat * w, p0 + lat * w, p1 + lat * w * 0.7f, c);
                Sheet(b, p0 - lat * w, p1 + lat * w * 0.7f, p1 - lat * w * 0.7f, Tone(c, 0.95f));
                Sheet(b, p1 - lat * w * 0.7f, p1 + lat * w * 0.7f, p2, Tone(c, 1.05f));
            }
            for (int i = 0, n = rng.Next(130, 150); i < n; i++) // the tussock
            {
                float u = (i + 0.5f) / n;
                float el = Mathf.Lerp(1.5f, 0.55f, Mathf.Sqrt(u)) + Range(rng, -0.12f, 0.12f); // steep centre, arching rim
                var az = Around(a0 + i * 2.39996f);
                var d = az * Mathf.Cos(el) + up * Mathf.Sin(el);
                var c = rng.NextDouble() < 0.18 ? Vary(rng, straw) : Vary(rng, leaf, 0.09f);
                Bristle2(root + az * h * 0.07f * Mathf.Sqrt(u), d, tuft * Range(rng, 0.85f, 1.15f), Mathf.Lerp(0.1f, 0.45f, u * u), h * 0.012f, c);
            }
            for (int i = 0, n = rng.Next(5, 9); i < n; i++) // culms with narrow, spike-like panicles
            {
                var out_ = Around(a0 + i * 2.39996f + 0.5f);
                var foot = root + out_ * h * 0.02f;
                var top = foot + (up + out_ * Range(rng, 0.12f, 0.35f)).normalized * h * Range(rng, 0.85f, 1.05f);
                Rod(b, foot, top, h * 0.005f, h * 0.003f, Color.Lerp(leaf, straw, 0.6f), straw, false);
                var axis = (top - foot).normalized;
                float pa = Turn(rng);
                for (int k = 0; k < 6; k++) // spikelets pressed to the axis
                {
                    var at = top - axis * h * (0.02f + 0.03f * k);
                    var d = (axis * 1.6f + Around(pa + k * 2.4f)).normalized;
                    var side = Vector3.Cross(d, up).normalized;
                    float sl = h * 0.05f;
                    Sheet(b, at - side * sl * 0.14f, at + side * sl * 0.14f, at + d * sl, Vary(rng, seed, 0.08f));
                }
            }
        }

        // ---- Great mullein (verbascum) ----

        // A flat open flower of five broad petals (two facets each) round `c0`, facing `n` (w04).
        static void W4Flower5(Builder b, Vector3 c0, Vector3 n, float r, float spin, Color c)
        {
            var (u, v) = Across(n);
            var lift = n * r * 0.1f;
            for (int k = 0; k < 5; k++)
            {
                float a = spin + k * Mathf.PI * 0.4f;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var w = u * Mathf.Cos(a + 1.5708f) + v * Mathf.Sin(a + 1.5708f);
                var tip = c0 + d * r + lift;
                var col = Tone(c, k % 2 == 0 ? 1f : 0.95f);
                Sheet(b, c0, c0 + d * r * 0.6f + w * r * 0.42f + lift, tip, col);
                Sheet(b, c0, tip, c0 + d * r * 0.6f - w * r * 0.42f + lift, Tone(col, 0.96f));
            }
        }

        // Verbascum thapsus (tools/dossiers/plants/verbascum.md), in its flowering second year: a
        // basal rosette of big, felted, grey-green oblong leaves (to ~50 cm), one stout erect stem
        // (1-2 m) densely clad in alternate leaves that shrink upward and clasp it, and a long, thick,
        // woolly spike (~1/3-1/2 the height) of grey-green buds with scattered open, flat, five-petalled
        // yellow flowers (1.5-3 cm); now and then one or two short side spikes near the top.
        // `s` = AddHerb's scale (plant ~0.35 s tall).
        static void AddMullein(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var wool = Tone(HerbWoolly, 0.95f);
            var petal = TryColor(plant.blossom, out var pc) ? pc : new Color(0.96f, 0.83f, 0.16f);
            float a0 = Turn(rng);
            for (int k = 0, n = rng.Next(7, 10); k < n; k++) // the rosette, lying almost flat
                Blade(b, root + up * 0.003f * s, Around(a0 + k * 2.39996f) + up * Range(rng, 0.08f, 0.25f), s * Range(rng, 0.085f, 0.11f),
                      s * 0.036f, s * 0.01f, Vary(rng, Tone(wool, 0.9f)), LeafCut.Obovate);
            float H = s * Range(rng, 0.3f, 0.4f);
            var top = root + (up + Around(Turn(rng)) * 0.04f).normalized * H;
            float spikeAt = Range(rng, 0.48f, 0.58f);
            var sp = Vector3.Lerp(root, top, spikeAt);
            AddLimb(b, root, sp, 0.009f * s, 0.007f * s, wool);
            for (int k = 0, n = rng.Next(10, 14); k < n; k++) // stem leaves, ascending, shrinking upward
            {
                float t = (k + 0.5f) / n;
                var at = Vector3.Lerp(root, sp, 0.05f + 0.95f * t);
                Blade(b, at, Around(a0 + 0.6f + k * 2.39996f) * Mathf.Lerp(0.9f, 0.45f, t) + up * Mathf.Lerp(0.6f, 1.1f, t),
                      s * Mathf.Lerp(0.1f, 0.03f, Mathf.Sqrt(t)), s * Mathf.Lerp(0.034f, 0.011f, Mathf.Sqrt(t)), s * 0.012f, Vary(rng, wool), LeafCut.Lance);
            }
            void Spike(Vector3 from, Vector3 to, float r, int flowers)
            {
                var axis = (to - from).normalized;
                var mid = Vector3.Lerp(from, to, 0.6f);
                AddLimb(b, from, mid, r, r * 0.85f, Color.Lerp(wool, petal, 0.18f));
                AddLimb(b, mid, to, r * 0.85f, r * 0.25f, Color.Lerp(wool, petal, 0.12f));
                float fa = Turn(rng), len = (to - from).magnitude;
                var (u, v) = Across(axis);
                for (int f = 0; f < flowers; f++)
                {
                    float t = Mathf.Pow((f + 0.5f) / flowers, 0.8f) * 0.85f;
                    float a = fa + f * 2.39996f;
                    var rad = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    float rr = r * Mathf.Lerp(1f, 0.6f, t);
                    var at = from + axis * (len * t) + rad * rr;
                    W4Flower5(b, at, (rad + axis * 0.25f).normalized, s * 0.014f * Range(rng, 0.85f, 1.1f), Turn(rng), Vary(rng, petal, 0.05f));
                }
            }
            Spike(sp, top, 0.017f * s, rng.Next(26, 34));
            for (int k = 0, n = rng.NextDouble() < 0.35 ? rng.Next(1, 3) : 0; k < n; k++) // side spikes
            {
                var from = Vector3.Lerp(sp, top, Range(rng, 0.05f, 0.25f));
                var d = (up * 1.6f + Around(a0 + k * 3.1f)).normalized;
                Spike(from, from + d * (top - sp).magnitude * Range(rng, 0.4f, 0.6f), 0.011f * s, rng.Next(8, 12));
            }
        }

        // ---- Aninga (montrichardia) ----

        // Montrichardia (M. arborescens / M. linifera): a giant riverside arum growing in dense
        // stands of erect, unbranched, bamboo-like stems 2-3 (to 5) m tall and 5-10 cm thick, grey-
        // green above, tan and corky toward the swollen foot, ringed by leaf-scar nodes (and, in
        // M. arborescens, prickly). Only the top carries a loose crown of 4-8 large sagittate leaves
        // (blade 15-40 cm, two flaring basal lobes) on long sheathing petioles, held out and drooping;
        // in the axils a boat-shaped spathe 12-18 cm, pale green outside and cream inside, or a heavy
        // green-yellow infructescence. `s` = AddHerb's scale (a stand ~0.35 s tall).
        static void AddAninga(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.30f, 0.54f, 0.22f), 0.06f);
            var stemTop = new Color(0.46f, 0.58f, 0.36f);
            var stemFoot = new Color(0.56f, 0.48f, 0.32f);
            var ring = new Color(0.40f, 0.36f, 0.28f);
            var spathe = TryColor(plant.blossom, out var bc) ? bc : new Color(0.94f, 0.91f, 0.78f);
            var fruit = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.69f, 0.25f);
            float H = s * 0.36f;
            int n = rng.Next(4, 7);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var foot = root + Around(a0 + i * 2.39996f) * s * 0.055f * Mathf.Sqrt((i + 0.5f) / n);
                float h = H * (i == 0 ? 1f : Range(rng, 0.55f, 0.95f));
                var lean = (up + Around(Turn(rng)) * Range(rng, 0.02f, 0.09f)).normalized;
                var top = foot + lean * h;
                float r = s * Range(rng, 0.0075f, 0.0095f);
                // the stem: a swollen corky foot, then ringed internodes fading from tan to grey-green
                TubeG(b, foot - up * 0.01f * s, foot + lean * h * 0.08f, r * 1.6f, r * 1.15f, stemFoot, 5);
                int nodes = 4;
                var prev = foot + lean * h * 0.08f;
                for (int k = 1; k <= nodes; k++)
                {
                    float t = 0.08f + 0.92f * k / nodes;
                    var p = foot + lean * h * t;
                    var c = Color.Lerp(stemFoot, stemTop, t * 1.2f);
                    TubeG(b, prev, p, r * (1.15f - 0.25f * (t - 0.08f)), r * (1.12f - 0.25f * t), c, 5);
                    if (k < nodes) TubeG(b, p - lean * r * 0.5f, p + lean * r * 0.5f, r * 1.12f, r * 1.12f, ring, 5);
                    prev = p;
                }
                // the crown: leaves on long petioles from the top, spiralled, held out and up
                int nl = rng.Next(3, 6);
                float la = Turn(rng);
                for (int j = 0; j < nl; j++)
                {
                    var az = Around(la + j * 2.39996f);
                    float rise = Range(rng, 0.5f, 1.0f) - 0.12f * j / nl;
                    var pd = (az * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                    float pl = H * Range(rng, 0.2f, 0.28f);
                    var at = top - lean * h * 0.03f * j;
                    var pe = at + pd * pl;
                    TubeG(b, at, pe, r * 0.42f, r * 0.3f, Tone(stemTop, 1.05f), 3);
                    // the blade hangs from the petiole's tip, pointing out and down
                    float bl = H * Range(rng, 0.2f, 0.25f);
                    var bd = (az * 0.85f + Vector3.down * Range(rng, 0.05f, 0.3f)).normalized;
                    ArumBlade(b, pe, bd, bl, bl * Range(rng, 0.78f, 0.9f), Vary(rng, leaf, 0.07f));
                }
                // a spathe or an infructescence in the crown of about half the stems
                double roll = rng.NextDouble();
                if (roll < 0.55)
                {
                    var d = (up + Around(Turn(rng)) * 0.35f).normalized;
                    var sb = top + d * H * 0.03f;
                    if (roll < 0.35)
                    {
                        Bead(b, sb + d * H * 0.06f, new Vector3(H * 0.022f, H * 0.065f, H * 0.022f), new Color(0.62f, 0.72f, 0.48f), d, 1);
                        Cup(b, rng, sb + d * H * 0.05f, d, H * 0.022f, H * 0.07f, 2, 0.35f, Tone(spathe, 1.05f));
                    }
                    else Bead(b, sb + d * H * 0.05f, new Vector3(H * 0.038f, H * 0.06f, H * 0.038f), Vary(rng, fruit, 0.05f), d, 1);
                }
            }
        }

        // An arum's sagittate leaf from its sinus `at` (where the petiole joins) along `dir`: an
        // ovate-triangular front lobe to the tip, two rounded basal lobes flaring back beside the
        // petiole, the blade arched down along its midrib and dished a little. Two-sided sheets.
        static void ArumBlade(Builder b, Vector3 at, Vector3 dir, float len, float wid, Color c)
        {
            dir.Normalize();
            var lat = Vector3.Cross(Vector3.up, dir).normalized;
            var face = Vector3.Cross(dir, lat).normalized; if (face.y < 0f) face = -face;
            // outline (x along the midrib in len, y across in wid), half a side, sinus to tip
            var xs = new[] { -0.02f, -0.30f, -0.26f, 0.02f, 0.25f, 0.52f, 0.78f, 1f };
            var ys = new[] {  0.02f,  0.30f,  0.47f, 0.52f, 0.49f, 0.36f, 0.18f, 0f };
            Vector3 P(float x, float y) => at + dir * (x * len) + lat * (y * wid)
                + Vector3.down * (0.18f * len * Mathf.Max(0f, x) * Mathf.Max(0f, x)) + face * (0.06f * wid * Mathf.Abs(y) * 2f);
            for (int k = -1; k <= 1; k += 2)
            {
                var col = Tone(c, k < 0 ? 1.04f : 0.96f);
                for (int i = 0; i < xs.Length - 1; i++)
                {
                    // each margin step and the stretch of midrib opposite it (the basal lobes meet it at the sinus)
                    float x0 = Mathf.Clamp01(xs[i]), x1 = Mathf.Clamp01(xs[i + 1]);
                    var cc = Color.Lerp(col, Tone(col, 1.08f), x1);
                    Sheet(b, P(x0, 0f), P(xs[i], k * ys[i]), P(xs[i + 1], k * ys[i + 1]), cc);
                    if (x1 > x0 + 1e-4f) Sheet(b, P(x0, 0f), P(xs[i + 1], k * ys[i + 1]), P(x1, 0f), cc);
                }
            }
            Rod(b, at, P(0.5f, 0f), len * 0.012f, len * 0.008f, Tone(c, 1.25f), c, false); // the pale midrib
            Rod(b, P(0.5f, 0f), P(0.95f, 0f), len * 0.008f, len * 0.003f, Tone(c, 1.25f), c, false);
        }

        // ---- Common liverwort (marchantia_polymorpha) ----

        // Marchantia polymorpha: overlapping rosettes of a flat, leathery thallus that forks again
        // and again into strap lobes 1-2 cm wide and 2-10 cm long, widening toward a notched, heart-
        // shaped apex, the margins wavy and a little upturned, a dark groove along the midline, the
        // surface pale green dotted with air pores, the edges often purplish-brown. Scattered on top
        // sit gemma cups (2-4 mm, fringed). Plants are male or female: females raise umbrella-like
        // archegoniophores (a 2-5 cm stalk, a head of 9-11 drooping finger rays, yellow-green to tan),
        // males flat, scalloped, disc-headed antheridiophores (1-2 cm). `r` = old Moss scale (radius).
        static void AddLiverwort(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Shade(rng, L(new Color(0.98f, 0.96f, 0.88f)), 0.05f);
            var rim = Color.Lerp(green, new Color(0.40f, 0.30f, 0.24f), 0.45f);
            var ray = Color.Lerp(TryColor(plant.fruit, out var fc) ? fc : new Color(0.66f, 0.35f, 0.16f), new Color(0.90f, 0.84f, 0.58f), 0.85f) * 1.15f;
            int sex = rng.Next(0, 4); // 0-1 female, 2 male, 3 sterile (gemma cups only)
            int rosettes = 3;
            float a0 = Turn(rng);
            for (int i = 0; i < rosettes; i++)
            {
                var c = root + Around(a0 + i * 2.39996f) * r * (i == 0 ? 0f : Range(rng, 0.55f, 0.85f)) + up * 0.004f * r * i;
                int n = rng.Next(3, 5);
                float a = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    var d = Around(a + (k + Range(rng, -0.15f, 0.15f)) * Mathf.PI * 2f / n);
                    W5Lobe(b, rng, c, d, r * Range(rng, 0.3f, 0.36f), r * Range(rng, 0.3f, 0.36f), 1,
                           Tone(green, Range(rng, 0.93f, 1.07f)), rim, sex, ray, true);
                }
            }
        }

        // One forking thallus lobe from `foot` along `dir` (flat on the ground, the tip lifting a
        // little), `width` at its foot widening toward the tip, forking `levels` more times; the last
        // forks end in a notched, heart-shaped apex. `groove` draws Marchantia's dark midline groove.
        // Liverwort extras by `sex` (0-1 female umbrella, 2 male disc, 3 none) plus gemma cups; any
        // other sex value draws a plain lobe (hornworts).
        static void W5Lobe(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float width, int levels,
                           Color c, Color rim, int sex, Color ray, bool groove)
        {
            var up = Vector3.up;
            dir.y = 0f; dir.Normalize();
            var side = new Vector3(-dir.z, 0f, dir.x);
            float lift = levels == 0 ? 0.22f : 0.06f;
            Vector3 C(float t) => foot + dir * (len * t) + up * (len * lift * t * t + width * 0.08f);
            float W(float t) => width * (0.42f + 0.16f * t);
            var below = foot + dir * len * 0.5f - up * width;
            const int seg = 2;
            for (int i = 0; i < seg; i++)
            {
                float t0 = i / (float)seg, t1 = (i + 1) / (float)seg;
                var m0 = C(t0); var m1 = C(t1);
                var g0 = m0 - up * width * 0.05f; var g1 = m1 - up * width * 0.05f; // the midline groove
                for (int k = -1; k <= 1; k += 2)
                {
                    var e0 = m0 + side * (k * W(t0)) + up * width * (0.1f + 0.08f * Mathf.Sin(t0 * 11f + k * 2f));
                    var e1 = m1 + side * (k * W(t1)) + up * width * (0.1f + 0.08f * Mathf.Sin(t1 * 11f + k * 2f));
                    var h0 = Vector3.Lerp(g0, e0, 0.12f) + up * width * 0.06f; var h1 = Vector3.Lerp(g1, e1, 0.12f) + up * width * 0.06f;
                    var cc = Tone(c, k < 0 ? 1.04f : 0.97f);
                    if (groove) b.AddQuad(g0, h0, h1, g1, Tone(c, 0.84f), below);
                    b.AddQuad(groove ? h0 : m0, e0, e1, groove ? h1 : m1, cc, below);
                    b.AddQuad(e0, e0 - up * width * 0.12f, e1 - up * width * 0.12f, e1, rim, m0 - up * width * 0.3f); // the edge
                }
            }
            var end = C(1f);
            if (levels > 0)
            {
                float spread = Range(rng, 0.38f, 0.55f);
                for (int k = -1; k <= 1; k += 2)
                    W5Lobe(b, rng, end - dir * len * 0.08f, Quaternion.AngleAxis(k * spread * Mathf.Rad2Deg, up) * dir, len * Range(rng, 0.7f, 0.9f),
                           width * 0.82f, levels - 1, Tone(c, Range(rng, 1f, 1.05f)), rim, sex, ray, groove);
            }
            else
            {
                // the apex: two rounded shoulders either side of the notch
                float w = W(1f);
                var notch = end + dir * w * 0.12f;
                for (int k = -1; k <= 1; k += 2)
                {
                    var e = end + side * (k * w);
                    var sh = end + side * (k * w * 0.7f) + dir * w * 0.55f + up * w * 0.1f;
                    var nb = end + side * (k * w * 0.2f) + dir * w * 0.4f;
                    b.AddTri(end, e, sh, Tone(c, 1.04f), below);
                    b.AddTri(end, sh, nb, Tone(c, 1.06f), below);
                    b.AddTri(end, nb, notch, Tone(c, 1.06f), below);
                    b.AddTri(e, e - up * w * 0.12f, sh, rim, end - up * w);
                }
            }
            if (sex < 0 || sex > 3) return;
            var top = C(0.55f) + up * width * 0.02f;
            double roll = rng.NextDouble();
            if (levels == 0 && sex <= 2 && roll < (sex == 2 ? 0.3 : 0.22))
            {
                // the gametophore at the notch: a slender stalk and its head
                var foot2 = end + dir * W(1f) * 0.1f;
                float h = len * (sex == 2 ? Range(rng, 0.55f, 0.75f) : Range(rng, 1.1f, 1.5f));
                var head = foot2 + (up + dir * 0.12f).normalized * h;
                Rod(b, foot2, head, width * 0.06f, width * 0.05f, Tone(rim, 1.1f), rim, false);
                float hr = width * (sex == 2 ? 0.6f : 0.75f);
                if (sex == 2) // the male disc: flat, scalloped, dark-rimmed
                {
                    var ring = new Vector3[8];
                    for (int k = 0; k < 8; k++) ring[k] = head + Around(k * Mathf.PI / 4f) * hr * (k % 2 == 0 ? 1f : 0.82f);
                    for (int k = 0; k < 8; k++)
                    {
                        b.AddTri(head + up * hr * 0.12f, ring[k], ring[(k + 1) % 8], Tone(c, 0.85f), head - up * hr);
                        b.AddTri(head - up * hr * 0.1f, ring[(k + 1) % 8], ring[k], Tone(rim, 0.9f), head + up * hr);
                    }
                }
                else // the female umbrella: a small cap and 9 drooping finger rays
                {
                    Bead(b, head + up * hr * 0.12f, new Vector3(hr * 0.35f, hr * 0.22f, hr * 0.35f), ray, up, 0);
                    float sa = Turn(rng);
                    for (int k = 0; k < 9; k++)
                    {
                        var d = Around(sa + k * Mathf.PI * 2f / 9f);
                        var tip = head + d * hr * 1.25f - up * hr * 0.75f;
                        var kn = head + d * hr * 0.75f;
                        var s = Vector3.Cross(up, d).normalized * hr * 0.12f;
                        Sheet(b, head - s, head + s, kn, Tone(ray, 1.05f));
                        Sheet(b, kn - s, kn + s, tip, ray);
                        Sheet(b, kn - s, tip, head - s, Tone(ray, 0.95f));
                    }
                }
            }
            else if (roll < 0.6)
            {
                // a gemma cup on the midline: a fringed green rim round a hollow
                float cr = width * 0.32f;
                var cen = top + up * cr * 0.5f;
                var lip = new Vector3[6];
                for (int k = 0; k < 6; k++) lip[k] = cen + Around(k * Mathf.PI / 3f + 0.3f) * cr + up * (k % 2) * cr * 0.25f;
                for (int k = 0; k < 6; k++)
                {
                    b.AddTri(lip[k], top + Around(k * Mathf.PI / 3f + 0.3f) * cr * 0.6f, lip[(k + 1) % 6], Tone(c, 1.15f), cen);
                    b.AddTri(cen - up * cr * 0.45f, lip[k], lip[(k + 1) % 6], Tone(c, 0.7f), cen - up * cr * 2f);
                }
            }
        }

        // ---- Smooth hornwort (phaeoceros_laevis) ----

        // Phaeoceros laevis: a small, dark green, rather glossy thallus rosette 1-3 cm across of
        // rounded, overlapping, crisped lobes with no midrib, from which rise many slender, erect
        // horn-shaped sporophytes 1-3 (to 4) cm tall and ~1 mm thick, each from a small tubular
        // collar (involucre); they grow from the base, so the lower part stays green while the tip
        // turns yellow-brown and splits into two valves that twist apart, shedding yellow spores.
        // `h` = old Cooksonia scale.
        static void AddHornwort(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant, bool tuft = false)
        {
            var up = Vector3.up;
            var green = Shade(rng, L(new Color(0.64f, 0.70f, 0.60f)), 0.05f);
            var rim = Tone(green, 0.75f);
            var horn = tuft ? Tone(L(new Color(0.5f, 0.78f, 0.28f)), 1f) : Tone(L(new Color(0.80f, 0.84f, 0.66f)), 1f); // (w14) tuft: Anthoceros' bright green horns
            var ripe = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.60f, 0.19f);
            int rosettes = rng.Next(1, 3);
            for (int i = 0; i < rosettes; i++)
            {
                var c = root + (i == 0 ? Vector3.zero : Around(Turn(rng)) * h * Range(rng, 0.45f, 0.6f)) + up * 0.003f * h * i;
                int n = rng.Next(6, 8);
                float a = Turn(rng);
                float rr = h * (i == 0 ? 0.5f : 0.38f);
                for (int k = 0; k < n; k++)
                {
                    var d = Around(a + (k + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / n);
                    W5Lobe(b, rng, c + d * rr * 0.1f, d, rr * Range(rng, 0.6f, 0.8f), rr * Range(rng, 0.45f, 0.55f), 0,
                           Tone(green, Range(rng, 0.92f, 1.08f)), rim, -1, ripe, false);
                }
                // the horns, standing nearly upright from the middle of the rosette
                int horns = tuft ? rng.Next(i == 0 ? 18 : 10, i == 0 ? 26 : 15) : rng.Next(i == 0 ? 9 : 5, i == 0 ? 14 : 8);
                for (int k = 0; k < horns; k++)
                {
                    var foot = c + Around(Turn(rng)) * rr * Range(rng, 0.05f, 0.5f) + up * 0.04f * h;
                    float len = h * Range(rng, 0.55f, 1.0f) * (tuft ? 1.5f : 1f);
                    var lean = (up + Around(Turn(rng)) * Range(rng, 0.05f, tuft ? 0.4f : 0.25f)).normalized;
                    var bend = (lean + Around(Turn(rng)) * 0.12f).normalized;
                    var mid = foot + lean * len * 0.55f;
                    var tip = mid + bend * len * 0.45f;
                    float r = h * 0.016f;
                    Bead(b, foot + up * h * 0.02f, new Vector3(r * 2f, h * 0.035f, r * 2f), rim, up, 0); // the involucre
                    float ripeT = tuft ? Range(rng, 0.05f, 0.45f) : Range(rng, 0.2f, 0.55f); // how much of the tip has turned
                    var turn = Vector3.Lerp(mid, tip, 1f - ripeT * 1.6f > 0f ? 1f - ripeT * 1.6f : 0f);
                    Rod(b, foot, mid, r, r * 0.9f, horn, horn, false);
                    Rod(b, mid, turn, r * 0.9f, r * 0.75f, horn, horn, false);
                    var rc = Color.Lerp(horn, ripe, 0.55f + ripeT);
                    if (ripeT > 0.4f) // split: two valves twisting apart
                    {
                        var s = Vector3.Cross(bend, up).normalized * len * 0.05f;
                        Rod(b, turn, tip + s, r * 0.6f, r * 0.2f, rc, rc, false);
                        Rod(b, turn, tip - s, r * 0.6f, r * 0.2f, Tone(rc, 0.9f), rc, false);
                    }
                    else Rod(b, turn, tip, r * 0.75f, r * 0.25f, rc, rc, false);
                }
            }
        }

        // ---- Pincushion moss (leucobryum_glaucum) ----

        // Leucobryum glaucum: firm, rounded, high-domed cushions 5-30 cm (to 1 m) across and about
        // half as high, often several crowded together into a lumpy mound, made of densely packed
        // upright shoots whose short, thick, lance-shaped leaves give a fine bristly surface; the
        // colour is the genus's whitish to glaucous grey-green (dead hyaline leaf cells), paler and
        // greyer when dry, browner near the base. `r` = old Moss scale (cushion radius).
        static void AddPincushion(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var pale = Shade(rng, L(new Color(0.96f, 1.0f, 0.78f)), 0.05f);
            var foot = Color.Lerp(pale, new Color(0.45f, 0.42f, 0.30f), 0.4f);
            int n = rng.Next(1, 4);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float R = r * (i == 0 ? Range(rng, 0.85f, 1.05f) : Range(rng, 0.5f, 0.75f));
                var c = root + (i == 0 ? Vector3.zero : Around(a0 + i * 2.4f) * r * Range(rng, 0.75f, 0.95f));
                float hk = Range(rng, 0.55f, 0.7f);
                W5Dome(b, rng, c, R, R * hk, Tone(pale, Range(rng, 0.95f, 1.05f)), foot, 0.05f);
                // the bristly surface: tufts of short shoot tips standing out of the dome
                for (int k = 0, m = 18 + (int)(18 * R / r); k < m; k++)
                {
                    float az = Turn(rng), el = Mathf.Acos(Range(rng, 0.15f, 1f));
                    var d = Around(az) * Mathf.Sin(el) + Vector3.up * Mathf.Cos(el);
                    var p = c + new Vector3(d.x * R, d.y * R * hk, d.z * R) * 0.97f;
                    var nrm = new Vector3(d.x, d.y / hk, d.z).normalized;
                    Rod(b, p, p + nrm * R * Range(rng, 0.04f, 0.07f), R * 0.03f, R * 0.004f, Tone(pale, Range(rng, 0.92f, 1.15f)), pale, false);
                }
            }
        }

        // A smooth dome (half an ellipsoid) of radius R and height H on the ground at `c`, its outline
        // wavy by `wobble`, shaded from `col` on top to `foot` at the rim; smooth normals.
        static void W5Dome(Builder b, System.Random rng, Vector3 c, float R, float H, Color col, Color foot, float wobble)
        {
            const int segs = 12, rings = 4;
            var pts = new Vector3[rings + 1, segs];
            var nrm = new Vector3[rings + 1, segs];
            var wob = new float[segs];
            for (int s = 0; s < segs; s++) wob[s] = 1f + Range(rng, -wobble, wobble) * 2f;
            for (int j = 0; j <= rings; j++)
            {
                float el = j / (float)rings * Mathf.PI * 0.5f; // 0 at the rim, pi/2 at the top
                for (int s = 0; s < segs; s++)
                {
                    float az = s * Mathf.PI * 2f / segs;
                    var d = Around(az) * Mathf.Cos(el) * wob[s] + Vector3.up * Mathf.Sin(el);
                    pts[j, s] = c + new Vector3(d.x * R, d.y * H, d.z * R) - Vector3.up * H * 0.04f;
                    nrm[j, s] = new Vector3(d.x / R, d.y / H, d.z / R).normalized;
                }
            }
            var inside = c + Vector3.up * H * 0.3f;
            var jit = new float[rings + 1, segs];
            for (int j = 0; j <= rings; j++) for (int s = 0; s < segs; s++) jit[j, s] = Range(rng, 0.9f, 1.1f);
            Color Col(int j) => Color.Lerp(foot, col, Mathf.Clamp01(j / (float)rings * 2.2f));
            for (int j = 0; j < rings; j++)
                for (int s = 0; s < segs; s++)
                {
                    int s1 = (s + 1) % segs;
                    if (j == rings - 1) // the top: a fan to the apex
                    {
                        b.AddSmoothTri(pts[j, s], pts[j, s1], c + Vector3.up * H * 0.96f, nrm[j, s], nrm[j, s1], Vector3.up, Col(j) * jit[j, s], Col(j) * jit[j, s1], Col(rings), inside);
                        continue;
                    }
                    b.AddSmoothTri(pts[j, s], pts[j, s1], pts[j + 1, s1], nrm[j, s], nrm[j, s1], nrm[j + 1, s1], Col(j) * jit[j, s], Col(j) * jit[j, s1], Col(j + 1) * jit[j + 1, s1], inside);
                    b.AddSmoothTri(pts[j, s], pts[j + 1, s1], pts[j + 1, s], nrm[j, s], nrm[j + 1, s1], nrm[j + 1, s], Col(j) * jit[j, s], Col(j + 1) * jit[j + 1, s1], Col(j + 1) * jit[j + 1, s], inside);
                }
        }

        // ---- Viburnum (viburnum) ----

        // Viburnum opulus type (guelder rose; tools/dossiers/plants/viburnum.md): an upright, open,
        // many-stemmed shrub (2-4 m, a little taller than wide), the stems rising in a vase and
        // forking in the upper half; leaves in opposite pairs, broad, 3-lobed, held flat; at the shoot
        // tips flat-topped cymes (5-11 cm) - a ring of big white sterile flowers round a disc of small
        // cream fertile ones - or, later, hanging bunches of glossy red berries. `r` = old Shrub scale.
        static void AddViburnum(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = Shade(rng, new Color(0.50f, 0.44f, 0.36f));
            var leaf = Tone(L(new Color(0.24f, 0.44f, 0.18f)), Range(rng, 0.95f, 1.08f));
            var white = TryColor(plant.blossom, out var bc) ? bc : new Color(0.97f, 0.96f, 0.92f);
            var berry = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.12f, 0.16f);
            bool fruiting = rng.NextDouble() < 0.45;
            float a0 = Turn(rng);
            void Head(Vector3 at, Vector3 dir)
            {
                if (fruiting)
                {
                    var hang = at + Vector3.down * r * 0.06f + dir * r * 0.03f;
                    Rod(b, at, hang, r * 0.008f, r * 0.006f, bark, bark, false);
                    for (int k = 0, n = rng.Next(9, 13); k < n; k++)
                    {
                        float t = Mathf.Sqrt((k + 0.5f) / n), a = k * 2.39996f;
                        var p = hang + Around(a) * r * 0.09f * t + Vector3.down * r * 0.05f * (1f - t);
                        Bead(b, p, Vector3.one * r * 0.034f, Vary(rng, berry, 0.08f), up, 0);
                    }
                    return;
                }
                var c = at + up * r * 0.03f;
                float R = r * Range(rng, 0.11f, 0.13f), sp = Turn(rng);
                for (int k = 0; k < 7; k++) // the ring of big sterile flowers
                    W4Flower5(b, c + Around(sp + k * 0.8976f) * R, (up * 3f + Around(sp + k * 0.8976f)).normalized, R * 0.42f, Turn(rng), Vary(rng, white, 0.03f));
                var cream = Color.Lerp(white, new Color(0.86f, 0.84f, 0.62f), 0.55f);
                Bead(b, c + up * r * 0.005f, new Vector3(R * 0.75f, R * 0.18f, R * 0.75f), cream, up, 0);
            }
            void Shoot(Vector3 from, Vector3 dir, float len, float rad, int depth)
            {
                var bend = Vector3.ProjectOnPlane(dir, up).normalized * len * 0.12f;
                var mid = from + dir * len * 0.5f + bend * 0.25f;
                var to = from + dir * len + bend;
                AddLimb(b, from, mid, rad, rad * 0.8f, bark);
                AddLimb(b, mid, to, rad * 0.8f, rad * 0.55f, bark);
                float pa = Turn(rng);
                int pairs = depth > 0 ? 2 : 5;
                for (int k = 0; k < pairs; k++) // opposite leaf pairs, decussate
                {
                    float t = (depth > 0 ? 0.55f : 0.35f) + (depth > 0 ? 0.35f : 0.6f) * k / pairs;
                    var at = t < 0.5f ? Vector3.Lerp(from, mid, t * 2f) : Vector3.Lerp(mid, to, t * 2f - 1f);
                    for (int s = -1; s <= 1; s += 2)
                    {
                        var d = Around(pa + k * 1.5708f + (s < 0 ? Mathf.PI : 0f)) + up * Range(rng, -0.1f, 0.25f);
                        Blade(b, at, d, r * Range(rng, 0.36f, 0.42f), r * 0.24f, r * 0.07f, Vary(rng, leaf), LeafCut.Ovate);
                    }
                }
                if (depth > 0)
                {
                    for (int k = 0, n = rng.Next(2, 4); k < n; k++)
                    {
                        float t = Range(rng, 0.45f, 0.8f);
                        var at = t < 0.5f ? Vector3.Lerp(from, mid, t * 2f) : Vector3.Lerp(mid, to, t * 2f - 1f);
                        var d = (dir + Around(pa + k * 2.4f) * Range(rng, 0.8f, 1.2f)).normalized;
                        Shoot(at, d, len * Range(rng, 0.4f, 0.55f), rad * 0.55f, depth - 1);
                    }
                }
                Head(to, dir);
            }
            int stems = rng.Next(5, 8);
            for (int i = 0; i < stems; i++)
            {
                float a = a0 + i * 6.283f / stems + Range(rng, -0.25f, 0.25f);
                float e = Range(rng, 0.95f, 1.3f);
                var dir = (Around(a) * Mathf.Cos(e) + up * Mathf.Sin(e)).normalized;
                Shoot(root + Around(a) * 0.05f * r, dir, r * Range(rng, 1.9f, 2.4f), r * 0.045f, 1);
            }
        }

        // ---- Greater knapweed (centaurea_scabiosa) ----

        // Centaurea scabiosa: a perennial 30-100 (to 120) cm, from a rosette of deeply pinnately
        // divided, rough, dark grey-green leaves; a few stiff, grooved stems branch above into long,
        // bare, ascending peduncles, each ending in one head 3-5 cm across: a globose involucre
        // 1.5-2.5 cm of overlapping green bracts with black-brown, comb-fringed tips (it reads as a
        // little dark pine cone), topped by a dense tuft of magenta-purple disc florets and a ragged,
        // spreading fringe of much larger, deeply slit, sterile outer florets. Buds are plain cones;
        // after flowering the bracts close round the seeds. `s` = AddHerb's scale (plant ~0.3 s).
        static void AddKnapweed(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.30f, 0.42f, 0.24f), 0.05f);
            var stem = new Color(0.36f, 0.46f, 0.28f);
            var bract = new Color(0.50f, 0.50f, 0.34f);
            var petal = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.69f, 0.25f, 0.63f)) * 1.15f;
            float H = s * Range(rng, 0.26f, 0.32f);
            // the basal rosette of pinnately cut leaves
            int nl = rng.Next(5, 8);
            float a0 = Turn(rng);
            for (int i = 0; i < nl; i++)
            {
                var d = (Around(a0 + i * 2.39996f) + up * Range(rng, 0.25f, 0.55f)).normalized;
                var face = Vector3.Cross(d, Vector3.Cross(up, d)).normalized; if (face.y < 0f) face = -face;
                GPinna(b, root + up * 0.005f * s, d, face, H * Range(rng, 0.28f, 0.36f), 4, 0.22f, false, Vary(rng, leaf, 0.06f));
            }
            int stems = rng.Next(2, 4);
            for (int i = 0; i < stems; i++)
            {
                var lean = (up + Around(a0 + 1f + i * 2.1f) * Range(rng, 0.05f, 0.2f)).normalized;
                float h = H * (i == 0 ? 1f : Range(rng, 0.7f, 0.92f));
                var fork = root + lean * h * Range(rng, 0.5f, 0.6f);
                Rod(b, root, fork, s * 0.0035f, s * 0.003f, stem, stem, false);
                // a cut leaf or two on the lower stem
                for (int k = 0; k < 2; k++)
                {
                    var at = Vector3.Lerp(root, fork, 0.3f + 0.35f * k);
                    var d = (Around(Turn(rng)) + up * 0.6f).normalized;
                    var face = Vector3.Cross(d, Vector3.Cross(up, d)).normalized; if (face.y < 0f) face = -face;
                    GPinna(b, at, d, face, H * Range(rng, 0.14f, 0.2f), 3, 0.25f, false, Vary(rng, leaf, 0.06f));
                }
                // the peduncles: long, bare, ascending, each with one head
                int heads = rng.Next(2, 4);
                float pa = Turn(rng);
                for (int k = 0; k < heads; k++)
                {
                    var d = (up * (k == 0 ? 1f : 0.85f) + Around(pa + k * 2.3f) * (k == 0 ? 0.05f : Range(rng, 0.3f, 0.45f))).normalized;
                    float pl = (root.y + h - fork.y) * (k == 0 ? 1f : Range(rng, 0.7f, 0.95f));
                    var head = fork + d * pl;
                    Rod(b, fork, head, s * 0.003f, s * 0.0022f, stem, stem, false);
                    double roll = rng.NextDouble();
                    KnapweedHead(b, rng, head, H * 0.034f, roll < 0.68 ? 0 : roll < 0.88 ? 1 : 2, bract, petal);
                }
            }
        }

        // One knapweed head at `at` (the top of its peduncle), involucre radius r: stage 0 in flower,
        // 1 a bud, 2 gone over (bracts closed, a brown tuft)
        static void KnapweedHead(Builder b, System.Random rng, Vector3 at, float r, int stage, Color bract, Color petal)
        {
            var up = Vector3.up;
            var cen = at + up * r * 0.9f;
            // the involucre: a cone-like ball of overlapping bracts, the dark fringed tips as a darker band
            Bead(b, cen, new Vector3(r, r * (stage == 1 ? 1.25f : 1.05f), r), Vary(rng, bract, 0.06f), up, 1);
            Bead(b, cen + up * r * 0.35f, new Vector3(r * 0.93f, r * 0.6f, r * 0.93f), Tone(bract, 0.72f), up, 0);
            if (stage == 1) return;
            var top = cen + up * r * 0.85f;
            if (stage == 2) { Bead(b, top, new Vector3(r * 0.5f, r * 0.35f, r * 0.5f), new Color(0.55f, 0.42f, 0.30f), up, 0); return; }
            // the disc florets: a dense domed tuft
            Bead(b, top + up * r * 0.25f, new Vector3(r * 0.85f, r * 0.6f, r * 0.85f), Tone(petal, 0.9f), up, 0);
            // the ragged fringe: big slit outer florets spreading out and down, a few shorter ones upright
            float a = Turn(rng);
            int n = 15;
            for (int k = 0; k < n; k++)
            {
                var d = Around(a + k * Mathf.PI * 2f / n + Range(rng, -0.12f, 0.12f));
                float len = r * Range(rng, 2.5f, 3.1f);
                var foot = top + d * r * 0.55f;
                var mid = foot + (d * 0.6f + up * Range(rng, 0.5f, 0.9f)).normalized * len * 0.5f;
                var tip = mid + (d - up * Range(rng, -0.2f, 0.45f)).normalized * len * 0.55f;
                var lat = Vector3.Cross(up, d).normalized * r * 0.22f;
                var c = Vary(rng, petal, 0.08f);
                Sheet(b, foot - lat * 0.5f, mid + lat, mid - lat, c);
                Sheet(b, mid - lat, mid + lat, tip + lat * 1.3f, Tone(c, 1.05f)); // the slit tip, forked
                Sheet(b, mid - lat, tip - lat * 1.3f, mid + lat * 0.2f, Tone(c, 1.08f));
            }
            for (int k = 0; k < 7; k++)
            {
                var d = Around(a + 0.4f + k * Mathf.PI * 2f / 7f);
                var foot = top + d * r * 0.4f;
                var tip = foot + (up + d * 0.6f).normalized * r * Range(rng, 1.2f, 1.7f);
                var lat = Vector3.Cross(up, d).normalized * r * 0.12f;
                Sheet(b, foot - lat, foot + lat, tip, Tone(petal, 1.1f));
            }
        }

        // ---- Williamsonia (williamsonia) ----

        // A Zamites-type pinnate leaf (w04): a rachis from `foot` heading `az`, `rise` radians up, its tip
        // sinking `droop` x L; `pairs` pairs of lance-shaped leaflets (narrow base, widest at a third,
        // pointed), each `leaflet` long, angled forward, set close on the upper side of the rachis.
        static void W4ZamitesLeaf(Builder b, Vector3 foot, Vector3 az, float L, float rise, float droop, int pairs, float leaflet, Color c)
        {
            var up = Vector3.up;
            var d0 = (az * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
            Vector3 P(float t) => foot + d0 * (L * t) + Vector3.down * (droop * L * t * t);
            var side = Vector3.Cross(up, az).normalized;
            Rod(b, P(0f), P(0.5f), L * 0.012f, L * 0.009f, c * 0.8f, c, false);
            Rod(b, P(0.5f), P(1f), L * 0.009f, L * 0.004f, c * 0.8f, c, false);
            for (int i = 0; i < pairs; i++)
            {
                float u = (i + 0.5f) / pairs, t = 0.14f + 0.84f * u;
                float len = leaflet * Mathf.Lerp(0.55f, 1f, Mathf.Clamp01(u * 3f)) * (1f - 0.6f * u * u);
                var at = P(t);
                var tan = (P(Mathf.Min(1f, t + 0.02f)) - P(Mathf.Max(0f, t - 0.02f))).normalized;
                var face = Vector3.Cross(tan, side).normalized; if (face.y < 0f) face = -face;
                var col = c * Mathf.Lerp(1.04f, 0.92f, u);
                for (int k = -1; k <= 1; k += 2)
                {
                    var dir = (side * k * 0.78f + tan * 0.62f - face * 0.12f).normalized;
                    var lat = Vector3.Cross(face, dir).normalized;
                    float w = len * 0.13f;
                    var mid = at + dir * (len * 0.35f);
                    var tip = at + dir * len - face * len * 0.08f;
                    Sheet(b, at, mid + lat * w, tip, Tone(col, 1.03f));
                    Sheet(b, at, tip, mid - lat * w, Tone(col, 0.96f));
                }
            }
        }

        // Williamsonia gigas (Middle Jurassic, Yorkshire; tools/dossiers/plants/williamsonia.md): the
        // Williamson / Harris plant - a slender stem (Bucklandia, 4-5 cm thick) armoured in persistent leaf
        // bases, often forked once, each head crowned by a rosette of long, arching Zamites gigas
        // leaves (lance-shaped, pointed leaflets set close on the rachis); among the leaves, on stout
        // stalks, one to three "flowers": a cup of long, narrow, pointed, hairy bracts round a domed
        // seed-bearing receptacle (to ~15 cm across). `s` = old Bennettitalean scale.
        static void AddWilliamsonia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var old = L(new Color(0.21f, 0.40f, 0.17f)); var young = L(Color.Lerp(new Color(0.21f, 0.40f, 0.17f), LeafLight, 0.45f));
            var bract = TryColor(plant.blossom, out var bc) ? bc : new Color(0.91f, 0.63f, 0.38f);
            float H = s * Range(rng, 0.15f, 0.21f), r = s * Range(rng, 0.012f, 0.014f);
            bool fork = rng.NextDouble() < 0.6;
            var trunkTop = root + up * H * (fork ? 0.7f : 1f);
            CushionTrunk(b, rng, root - up * 0.01f * s, trunkTop, r * 1.15f, r * 0.9f, 8, 7, 0.15f, Shade(rng, CycadTrunk));
            var heads = new List<Vector3>();
            if (fork)
            {
                float fa = Turn(rng);
                for (int k = 0; k < 2; k++)
                {
                    var d = (up * 1.3f + Around(fa + k * Mathf.PI)).normalized;
                    var t2 = trunkTop + d * H * Range(rng, 0.35f, 0.5f);
                    CushionTrunk(b, rng, trunkTop - d * r * 0.3f, t2, r * 0.8f, r * 0.7f, 7, 4, 0.15f, Shade(rng, CycadTrunk));
                    heads.Add(t2);
                }
            }
            else heads.Add(trunkTop);
            bool flowers = showCones || rng.NextDouble() < 0.6;
            foreach (var top in heads)
            {
                float rr = fork ? r * 0.75f : r;
                int n = rng.Next(fork ? 10 : 14, fork ? 13 : 18);
                float a0 = Turn(rng), len = s * Range(rng, 0.17f, 0.21f) * (fork ? 0.85f : 1f);
                for (int i = 0; i < n; i++)
                {
                    float t = i / (float)(n - 1);
                    var az = Around(a0 + i * 2.39996f);
                    float l = len * Mathf.Lerp(1f, 0.8f, t * t) * Range(rng, 0.9f, 1.08f);
                    W4ZamitesLeaf(b, top + az * rr * 0.5f + up * Mathf.Lerp(-0.3f, 0.3f, t) * rr, az, l,
                                  Mathf.Lerp(0.45f, 1.15f, t) + Range(rng, -0.1f, 0.1f), Mathf.Lerp(0.5f, 0.15f, t),
                                  rng.Next(14, 17), l * 0.2f, Color.Lerp(old, young, t * t) * Range(rng, 0.92f, 1.06f));
                }
                if (!flowers) continue;
                for (int f = 0, nf = rng.Next(1, 3); f < nf; f++)
                {
                    var az = Around(a0 + 1.2f + f * 2.5f);
                    var axis = (up * 1.5f + az).normalized;
                    var fc = top + axis * s * Range(rng, 0.045f, 0.06f);
                    AddLimb(b, top, fc, rr * 0.4f, rr * 0.32f, Tone(CycadTrunk, 1.1f));
                    var (u, w) = Across(axis);
                    float R = s * Range(rng, 0.03f, 0.036f);
                    for (int k = 0; k < 12; k++) // the bract cup, long and pointed, curving out at the tips
                    {
                        float a = k * Mathf.PI / 6f + Range(rng, -0.1f, 0.1f);
                        var rad = u * Mathf.Cos(a) + w * Mathf.Sin(a);
                        Blade(b, fc + rad * R * 0.25f, (rad * 0.55f + axis).normalized, R * 2.1f, R * 0.28f, R * 0.35f, Vary(rng, bract, 0.06f), LeafCut.Lance);
                    }
                    Bead(b, fc + axis * R * 0.45f, new Vector3(R * 0.6f, R * 0.55f, R * 0.6f), Tone(bract, 0.78f), axis, 1);
                }
            }
        }

        // ---- Thistle (cirsium) ----

        // Cirsium vulgare type (spear thistle; tools/dossiers/plants/cirsium.md): a rosette of long,
        // deeply lobed, spine-tipped leaves, then a stout, spiny-winged stem (0.3-1.5 m) branching in its
        // upper half, clad in alternate lobed spiny leaves shrinking upward; at each branch tip an
        // egg- to urn-shaped head (2-4 cm) of spreading, spine-tipped green bracts, crowned by a wide
        // brush of purple florets; buds and an odd white thistledown head among them. `s` = AddHerb's scale.
        static void AddThistle(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(HerbGrey, new Color(0.30f, 0.45f, 0.24f), 0.6f);
            var spine = new Color(0.86f, 0.84f, 0.62f);
            var petal = TryColor(plant.blossom, out var pc) ? pc : new Color(0.66f, 0.25f, 0.72f);
            var bractC = new Color(0.38f, 0.48f, 0.30f);
            float a0 = Turn(rng);
            void Spiny(Vector3 at, Vector3 dir, float len, float w, float droop, Color c)
            {
                dir.Normalize();
                var lat = Vector3.Cross(up, dir); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
                var face = Vector3.Cross(dir, lat).normalized; if (face.y < 0f) face = -face;
                W3Lance(b, at, dir, face, len, w, droop, 5, c, 0.1f, -0.15f, 1.3f, Color.Lerp(c, spine, 0.35f));
            }
            for (int k = 0, n = rng.Next(7, 10); k < n; k++) // the rosette
                Spiny(root + up * 0.003f * s, Around(a0 + k * 2.39996f) + up * Range(rng, 0.1f, 0.3f), s * Range(rng, 0.075f, 0.095f), s * 0.016f, 0.15f, Vary(rng, leaf));
            float H = s * Range(rng, 0.22f, 0.3f);
            var top = root + (up + Around(Turn(rng)) * 0.05f).normalized * H;
            AddLimb(b, root, top, 0.006f * s, 0.004f * s, leaf);
            for (int k = 0, n = rng.Next(6, 9); k < n; k++) // stem leaves
            {
                float t = 0.1f + 0.6f * k / n;
                Spiny(Vector3.Lerp(root, top, t), Around(a0 + 0.5f + k * 2.39996f) + up * Mathf.Lerp(0.4f, 0.9f, t),
                      s * Mathf.Lerp(0.07f, 0.035f, t), s * Mathf.Lerp(0.013f, 0.008f, t), 0.2f, Vary(rng, leaf));
            }
            void Head(Vector3 at, Vector3 axis, float r, int stage) // 0 bud, 1 flower, 2 seed
            {
                Bead(b, at, new Vector3(r, r * 1.25f, r), Vary(rng, bractC, 0.06f), axis, 1);
                var (u, w) = Across(axis);
                for (int k = 0; k < 10; k++) // spreading spine-tipped bracts
                {
                    float a = k * 0.6283f + (k % 2) * 0.3f;
                    var rad = u * Mathf.Cos(a) + w * Mathf.Sin(a);
                    var p = at + rad * r * 0.9f + axis * r * ((k % 2) * 0.6f - 0.3f);
                    var d = (rad + axis * 0.35f).normalized;
                    Sheet(b, p - axis * r * 0.15f, p + axis * r * 0.15f, p + d * r * 0.7f, Tone(spine, 0.9f));
                }
                if (stage == 0) return;
                var c0 = at + axis * r * 1.05f;
                var col = stage == 1 ? petal : new Color(0.93f, 0.91f, 0.86f);
                float br = r * (stage == 1 ? 1.35f : 1.8f), bh = r * (stage == 1 ? 1.5f : 1.4f);
                for (int k = 0; k < 16; k++) // the brush of florets (or the pappus ball)
                {
                    float a = k * 0.3927f + Range(rng, -0.12f, 0.12f);
                    var rad = u * Mathf.Cos(a) + w * Mathf.Sin(a);
                    var tip = c0 + rad * br + axis * bh;
                    var side = Vector3.Cross(rad, axis).normalized;
                    Sheet(b, c0 - side * r * 0.3f, c0 + side * r * 0.3f, tip, Vary(rng, col, 0.08f));
                }
                Bead(b, c0 + axis * bh * 0.6f, new Vector3(br * 0.75f, bh * 0.35f, br * 0.75f), Vary(rng, col, 0.05f), axis, 0);
            }
            float r0 = s * Range(rng, 0.014f, 0.016f);
            Head(top + up * r0, up, r0, 1);
            for (int k = 0, n = rng.Next(2, 5); k < n; k++) // upper branches
            {
                var from = Vector3.Lerp(root, top, Range(rng, 0.55f, 0.85f));
                var d = (up * 1.4f + Around(a0 + 1.3f + k * 2.39996f)).normalized;
                var end = from + d * s * Range(rng, 0.05f, 0.08f);
                AddLimb(b, from, end, 0.003f * s, 0.0025f * s, leaf);
                Spiny(Vector3.Lerp(from, end, 0.4f), Around(a0 + k * 2.1f) + up * 0.8f, s * 0.03f, s * 0.007f, 0.2f, Vary(rng, leaf));
                int stage = rng.NextDouble() < 0.55 ? 1 : rng.NextDouble() < 0.7 ? 0 : 2;
                Head(end + d * r0 * 0.8f, d, r0 * (stage == 0 ? 0.75f : 0.95f), stage);
            }
        }

        // ---- Gleichenites (gleichenites) ----

        // Gleichenites, fossil fronds of the forking ferns (Gleicheniaceae), drawn after the living
        // Gleichenia and Dicranopteris: a mounded thicket 0.5-2 m tall and several metres across of
        // wiry, brown, scrambling fronds that fork again and again (pseudo-dichotomy), a dormant
        // hairy bud in each fork, each branch level spreading almost flat so the thicket builds up in
        // tiers; the last branches are combs of small rounded leaflets (pectinate segments),
        // yellow-green, with croziers unrolling at the tips. `s` = old GroundFern scale.
        static void AddGleichenites(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(0.92f, 1.0f, 0.62f)), 0.06f);
            var stipe = new Color(0.50f, 0.36f, 0.22f);
            var bud = new Color(0.55f, 0.38f, 0.22f);
            int fronds = rng.Next(3, 6);
            float a0 = Turn(rng);
            for (int i = 0; i < fronds; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                var foot = root + az * s * Range(rng, 0f, 0.2f);
                float h = s * Range(rng, 0.22f, 0.5f);
                var fork = foot + (up + az * Range(rng, 0.15f, 0.4f)).normalized * h;
                Rod(b, foot, fork, s * 0.012f, s * 0.009f, stipe, stipe, false);
                GleichFork(b, rng, fork, az, s * Range(rng, 0.32f, 0.4f), 1, Vary(rng, leaf, 0.05f), stipe, bud, s);
            }
        }

        // A fork at `at`: a bud, and two branches spreading either side of `az`, nearly flat; each
        // forks again `levels` more times, the last ones being comb-like leafy segments
        static void GleichFork(Builder b, System.Random rng, Vector3 at, Vector3 az, float len, int levels, Color leaf, Color stalk, Color bud, float s)
        {
            var up = Vector3.up;
            Bead(b, at + up * s * 0.008f, new Vector3(s * 0.016f, s * 0.02f, s * 0.016f), bud, up, 0);
            float spread = levels >= 1 ? Range(rng, 0.65f, 0.85f) : Range(rng, 0.4f, 0.55f);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = Quaternion.AngleAxis(k * spread * Mathf.Rad2Deg, up) * az;
                var dir = (d + up * (levels > 0 ? Range(rng, 0.2f, 0.45f) : Range(rng, -0.25f, 0.05f))).normalized;
                if (levels > 0)
                {
                    var end = at + dir * len;
                    Rod(b, at, end, s * 0.007f, s * 0.006f, stalk, stalk, false);
                    // a pair of comb segments flanking the fork, as in Dicranopteris and Gleichenia
                    if (levels == 1)
                    {
                        var face = Vector3.Cross(dir, Vector3.Cross(up, dir)).normalized; if (face.y < 0f) face = -face;
                        GPinna(b, Vector3.Lerp(at, end, 0.5f), (Vector3.Cross(up, dir) * -k + dir * 0.5f - up * 0.15f).normalized, face, len * 0.6f, 5, 0.32f, false, Tone(leaf, 0.95f));
                    }
                    GleichFork(b, rng, end, d, len * Range(rng, 0.7f, 0.85f), levels - 1, leaf, stalk, bud, s);
                }
                else
                {
                    var face = Vector3.Cross(dir, Vector3.Cross(up, dir)).normalized; if (face.y < 0f) face = -face;
                    GPinna(b, at, dir, face, len * 1.2f, 6, 0.32f, true, Vary(rng, leaf, 0.05f));
                    if (rng.NextDouble() < 0.2) // an unrolling crozier at the tip
                        Bead(b, at + dir * len * 1.12f + up * s * 0.015f, new Vector3(s * 0.018f, s * 0.018f, s * 0.018f), Tone(leaf, 1.1f), up, 0);
                }
            }
        }

        // ---- Wild rose (rosa) ----

        // An odd-pinnate leaf (w04): a stalk from `at` along `dir`, `pairs` pairs of ovate leaflets plus
        // one at the tip, each a cheap diamond (two two-sided facets), `leaflet` long, held flat.
        static void W4PinnateLeaf(Builder b, Vector3 at, Vector3 dir, float len, int pairs, float leaflet, Color c)
        {
            dir.Normalize();
            var lat = Vector3.Cross(Vector3.up, dir); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
            var face = Vector3.Cross(dir, lat).normalized; if (face.y < 0f) face = -face;
            void Leaflet(Vector3 p, Vector3 d, float l, Color col)
            {
                var w = Vector3.Cross(face, d).normalized * l * 0.32f;
                var mid = p + d * l * 0.45f + face * l * 0.05f;
                var tip = p + d * l - face * l * 0.08f;
                Sheet(b, p, mid + w, tip, col);
                Sheet(b, p, tip, mid - w, Tone(col, 0.95f));
            }
            for (int i = 0; i < pairs; i++)
            {
                var p = at + dir * (len * (0.25f + 0.65f * i / Mathf.Max(1, pairs)));
                for (int k = -1; k <= 1; k += 2)
                    Leaflet(p, (lat * k + dir * 0.45f).normalized, leaflet * (1f - 0.12f * i), Tone(c, 1f + 0.03f * k));
            }
            Leaflet(at + dir * len * 0.9f, dir, leaflet * 1.05f, c);
        }

        // Rosa canina type (dog rose; tools/dossiers/plants/rosa.md): a loose mound of long, prickly
        // canes rising from the base and arching over (1-3 m, wider than tall), with short side shoots
        // of pinnate leaves (5-7 toothed leaflets); five-petalled pale pink flowers (4-6 cm) with a
        // yellow boss, singly or in twos and threes along the canes - or, later, glossy scarlet ovoid
        // hips. `r` = old Shrub scale.
        static void AddWildRose(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var cane = Shade(rng, new Color(0.42f, 0.40f, 0.22f));
            var leaf = Tone(L(new Color(0.24f, 0.44f, 0.20f)), Range(rng, 0.95f, 1.08f));
            var petal = TryColor(plant.blossom, out var bc) ? bc : new Color(0.96f, 0.66f, 0.74f);
            var hip = TryColor(plant.fruit, out var fc) ? fc : new Color(0.82f, 0.16f, 0.12f);
            var boss = new Color(0.95f, 0.80f, 0.25f);
            bool fruiting = rng.NextDouble() < 0.45;
            float a0 = Turn(rng);
            int canes = rng.Next(5, 8);
            for (int i = 0; i < canes; i++)
            {
                float a = a0 + i * 6.283f / canes + Range(rng, -0.3f, 0.3f);
                var out_ = Around(a);
                float L = r * Range(rng, 3f, 3.7f), rise = Range(rng, 1.9f, 2.2f), sag = Range(rng, 1.15f, 1.35f);
                Vector3 P(float t) => root + out_ * (0.04f * r + L * 0.38f * t) + up * (L * (rise * t - sag * t * t));
                const int seg = 4;
                for (int k = 0; k < seg; k++)
                {
                    float t0 = k / (float)seg, t1 = (k + 1) / (float)seg;
                    AddLimb(b, P(t0), P(t1), r * 0.045f * (1f - 0.6f * t0), r * 0.045f * (1f - 0.6f * t1), cane);
                    // a few hooked prickles
                    var pm = P((t0 + t1) * 0.5f); var td = (P(t1) - P(t0)).normalized;
                    var sd = Vector3.Cross(td, up).normalized;
                    Sheet(b, pm - td * r * 0.02f, pm, pm + sd * r * 0.035f - td * r * 0.015f, new Color(0.62f, 0.38f, 0.26f));
                }
                for (int k = 0, n = rng.Next(8, 11); k < n; k++) // side shoots: leaves, flowers or hips
                {
                    float t = 0.2f + 0.8f * (k + 0.5f) / n;
                    var at = P(t);
                    var sd = Vector3.Cross(out_, up).normalized * (k % 2 == 0 ? 1f : -1f);
                    var shoot = (sd + up * 0.6f + out_ * 0.3f).normalized;
                    var end = at + shoot * r * 0.16f;
                    AddLimb(b, at, end, r * 0.014f, r * 0.01f, cane);
                    W4PinnateLeaf(b, at + shoot * r * 0.03f, sd + up * 0.15f + out_ * 0.4f, r * 0.44f, 3, r * 0.2f, Vary(rng, leaf));
                    W4PinnateLeaf(b, end, shoot + out_ * 0.3f, r * 0.4f, rng.Next(2, 4), r * 0.19f, Vary(rng, leaf));
                    if (rng.NextDouble() < 0.6)
                    {
                        if (fruiting)
                            for (int h = 0, nh = rng.Next(1, 3); h < nh; h++)
                            {
                                var hd = (Vector3.down * 0.6f + sd * 0.5f + Around(Turn(rng)) * 0.4f).normalized;
                                Bead(b, end + hd * r * 0.06f, new Vector3(r * 0.045f, r * 0.065f, r * 0.045f), Vary(rng, hip, 0.06f), hd, 0);
                            }
                        else
                        {
                            var fn = (up * 1.3f + sd * 0.6f + out_ * 0.3f).normalized;
                            var c0 = end + fn * r * 0.03f;
                            W4Flower5(b, c0, fn, r * Range(rng, 0.15f, 0.17f), Turn(rng), Vary(rng, petal, 0.05f));
                            Bead(b, c0 + fn * r * 0.012f, Vector3.one * r * 0.034f, boss, fn, 0);
                        }
                    }
                }
            }
        }

        // ---- Agave (agave) ----

        // Agave (A. americana as the type; A. parryi-like compact species are smaller): a stemless,
        // dense, symmetrical rosette 1-2 m tall and 2-3 m across of 20-40 thick, rigid, glaucous
        // blue-grey leaves 1-2 m long and 15-25 cm wide (L:W ~6), broadly lanceolate and channelled,
        // the margins set with dark hooked teeth and each tip ending in a stout dark spine 3-5 cm; the
        // inner leaves stand erect in a central cone, the outer spread and often bend back at the
        // tip. Once, after 10-30 years, a single asparagus-like mast shoots up 5-8 m, branching above
        // in horizontal arms that hold up flat clusters of yellow flowers, and the rosette dies.
        // `s` = old Succulent scale.
        static void AddAgave(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(1.0f, 0.98f, 1.06f)), 0.05f) * 1.45f; // glaucous: paler than the map tint
            var teeth = new Color(0.32f, 0.24f, 0.2f);
            var flower = TryColor(plant.blossom, out var bc) ? bc : new Color(0.91f, 0.82f, 0.38f);
            int n = rng.Next(20, 25);
            float a0 = Turn(rng), L0 = s * Range(rng, 1.15f, 1.35f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1); // 0 outer .. 1 inner
                var az = Around(a0 + i * 2.39996f);
                float rise = Mathf.Lerp(0.55f, 1.42f, t * t * 0.5f + t * 0.5f) + Range(rng, -0.07f, 0.07f);
                var dir = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                var face = Vector3.Cross(dir, Vector3.Cross(up, az)).normalized; if (face.y < 0f) face = -face;
                float l = L0 * Mathf.Lerp(1f, 0.6f, t * t) * Range(rng, 0.92f, 1.05f);
                float droop = Mathf.Lerp(0.3f, 0.02f, t) * Range(rng, 0.6f, 1.2f);
                var c = Tone(leaf, Mathf.Lerp(0.92f, 1.05f, t) * Range(rng, 0.95f, 1.04f));
                var foot = root + az * s * 0.05f * (1f - t) + up * s * 0.06f * t;
                W3Lance(b, foot, dir, face, l, l * 0.16f, droop, 4, c, 0.85f, 0.14f, 0.2f, Color.Lerp(c, teeth, 0.6f));
                // the terminal spine
                var tip = foot + dir * l + Vector3.down * (droop * l);
                var tdir = (dir + Vector3.down * 2f * droop).normalized;
                Rod(b, tip - tdir * l * 0.02f, tip + tdir * l * 0.06f, l * 0.008f, l * 0.002f, teeth, teeth, false);
            }
            if (!showCones && rng.NextDouble() > 0.12) return; // the mast: once in a lifetime
            float mh = L0 * Range(rng, 2.5f, 3f);
            var top = root + up * mh;
            var stalk = new Color(0.55f, 0.58f, 0.40f);
            Rod(b, root + up * L0 * 0.3f, top, s * 0.05f, s * 0.015f, stalk, stalk, false);
            int arms = rng.Next(8, 12);
            float aa = Turn(rng);
            for (int k = 0; k < arms; k++)
            {
                float h = Mathf.Lerp(0.5f, 0.97f, k / (float)(arms - 1));
                var at = root + up * mh * h;
                float al = L0 * Mathf.Lerp(0.42f, 0.15f, k / (float)(arms - 1));
                var d = (Around(aa + k * 2.39996f) + up * 0.35f).normalized;
                var end = at + d * al;
                Rod(b, at, end, s * 0.012f, s * 0.008f, stalk, stalk, false);
                Bead(b, end + up * L0 * 0.06f, new Vector3(L0 * 0.13f, L0 * 0.09f, L0 * 0.13f), Vary(rng, flower, 0.06f), up, 1);
            }
        }

        // ---- Bird's-nest fern (rainforest_fern) ----

        // Asplenium nidus (tools/dossiers/plants/rainforest_fern.md): a vase-shaped rosette ("nest") of
        // 12-20 simple, undivided, strap- to lance-shaped fronds (50-150 cm x 10-20 cm, ~8:1), glossy
        // apple-green with a dark midrib and a slightly wavy margin, rising steeply from a central
        // crown of brown felted scales and leaf litter, the older outer ones arching outward; brown
        // sori in long lines under the upper fronds. `s` = frond length.
        static void AddBirdsNestFern(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = L(new Color(0.52f, 0.74f, 0.28f));
            var rib = new Color(0.16f, 0.12f, 0.08f);
            var crown = root + up * s * 0.06f;
            Bead(b, crown - up * s * 0.03f, new Vector3(s * 0.09f, s * 0.07f, s * 0.09f), new Color(0.30f, 0.21f, 0.13f), up, 1); // the nest
            int n = rng.Next(16, 22);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1); // 0 outer, old .. 1 inner, young
                var az = Around(a0 + i * 2.39996f);
                float rise = Mathf.Lerp(0.8f, 1.4f, t) + Range(rng, -0.12f, 0.12f);
                var dir = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                float l = s * Mathf.Lerp(1f, 0.7f, t * t) * Range(rng, 0.88f, 1.08f);
                var foot = crown + az * s * 0.03f;
                var face = Vector3.Cross(dir, Vector3.Cross(up, az)).normalized; if (face.y < 0f) face = -face;
                float droop = Mathf.Lerp(0.55f, 0.12f, t);
                var c = Vary(rng, green * Mathf.Lerp(0.88f, 1.12f, t), 0.05f);
                W3Lance(b, foot, dir, face, l, l * Range(rng, 0.07f, 0.085f), droop, 6, c, 0.1f, 0.15f, 0f, null, 0.75f);
                // the dark midrib, along the lower two thirds
                Vector3 P(float u) => foot + dir * (l * u) + Vector3.down * (droop * l * u * u) + face * l * 0.004f;
                Rod(b, P(0f), P(0.35f), l * 0.006f, l * 0.005f, rib, rib, false);
                Rod(b, P(0.35f), P(0.7f), l * 0.005f, l * 0.003f, rib, rib, false);
            }
        }

        // ---- Mangrove fern (acrostichum) ----

        // Acrostichum aureum (tools/dossiers/plants/acrostichum.md): a coarse clump of 8-12 erect,
        // arching, once-pinnate fronds (1-3 m) from a stout rhizome; the lower third a bare stalk, then
        // 8-15 pairs of well-spaced, alternate, leathery, oblong-strap pinnae (15-30 x 2-5 cm, blunt),
        // glossy green; on fertile fronds the top 4-8 pinnae smaller and rusty brown (their undersides
        // covered with sporangia). `s` = frond length.
        static void AddMangroveFern(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = L(new Color(0.38f, 0.58f, 0.22f));
            var rust = TryColor(plant.fruit, out var fc) ? fc : new Color(0.75f, 0.31f, 0.12f);
            var stalk = new Color(0.40f, 0.42f, 0.22f);
            int n = rng.Next(6, 10);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1);
                var az = Around(a0 + i * 2.39996f);
                float rise = Mathf.Lerp(0.95f, 1.4f, t) + Range(rng, -0.1f, 0.1f);
                var d0 = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                float L = s * Mathf.Lerp(1f, 0.8f, t) * Range(rng, 0.88f, 1.08f), arch = Mathf.Lerp(0.42f, 0.18f, t);
                var foot = root + az * s * 0.03f;
                Vector3 P(float u) => foot + d0 * (L * u) + Vector3.down * (arch * L * u * u);
                for (int k = 0; k < 3; k++)
                    Rod(b, P(k / 3f), P((k + 1) / 3f), L * 0.012f * (1f - 0.25f * k), L * 0.012f * (1f - 0.25f * (k + 1)), stalk, stalk, false);
                bool fertile = rng.NextDouble() < 0.55;
                int pairs = rng.Next(6, 9);
                var side = Vector3.Cross(up, az).normalized;
                var leaf = Vary(rng, green * Mathf.Lerp(0.9f, 1.1f, t), 0.06f);
                for (int p = 0; p < pairs * 2; p++)
                {
                    float u = 0.3f + 0.68f * (p + 0.5f) / (pairs * 2);
                    int k = p % 2 == 0 ? 1 : -1; // alternate
                    var at = P(u);
                    var tan = (P(Mathf.Min(1f, u + 0.02f)) - P(u - 0.02f)).normalized;
                    var sd = (side - tan * Vector3.Dot(side, tan)).normalized;
                    var face = Vector3.Cross(tan, sd).normalized; if (face.y < 0f) face = -face;
                    bool fert = fertile && u > 0.75f;
                    float len = L * 0.23f * (1f - 0.55f * Mathf.Pow((u - 0.3f) / 0.7f, 2f)) * (fert ? 0.75f : 1f);
                    var dir = (sd * k * 0.8f + tan * 0.6f - face * 0.1f).normalized;
                    W3Lance(b, at, dir, face, len, len * (fert ? 0.1f : 0.13f), 0.12f, 3, fert ? Vary(rng, rust, 0.08f) : leaf, 0.35f, 0f, 0f, null, 0.7f);
                }
            }
        }

        // ---- Tamarisk (tamarix) ----

        // Tamarix (T. ramosissima / T. chinensis / T. gallica): a shrub or small tree 1-6 m, several
        // slender, reddish-brown to purplish stems rising from the base in a loose vase and forking
        // into long, whippy, arching branches; the foliage is a haze of thin green branchlets clothed
        // in tiny scale leaves, so the crown reads as soft, feathery, grey-green plumes drooping at the
        // tips; in late spring-summer dense racemes of tiny pink (to white) flowers turn the branch
        // ends into fluffy pink plumes. `s` = old Shrub scale (plant ~s tall).
        static void AddTamarisk(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = TryColor(plant.accent, out var ac) ? ac : new Color(0.43f, 0.27f, 0.21f);
            var leaf = Shade(rng, L(new Color(0.80f, 0.88f, 0.74f)), 0.05f);
            var pink = TryColor(plant.blossom, out var bc) ? bc : new Color(0.94f, 0.63f, 0.75f);
            bool flowering = showCones || rng.NextDouble() < 0.55;
            float H = s * Range(rng, 1.35f, 1.6f);
            int stems = rng.Next(3, 6);
            float a0 = Turn(rng);
            for (int i = 0; i < stems; i++)
            {
                var dir = (up + Around(a0 + i * 2.39996f) * Range(rng, 0.12f, 0.3f)).normalized;
                TamarBranch(b, rng, root, dir, H * Range(rng, 0.32f, 0.4f), s * 0.03f, 2, bark, leaf, pink, flowering, H);
            }
        }

        static void TamarBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color bark, Color leaf, Color pink, bool flowering, float H)
        {
            var up = Vector3.up;
            var to = from + dir * len;
            Rod(b, from, to, r, r * 0.72f, bark, bark, false);
            if (depth > 0)
            {
                int n = depth == 2 ? 2 : rng.Next(2, 4);
                float a = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    var d = (dir * 1.3f + Around(a + k * 6.283f / n) * Range(rng, 0.35f, 0.6f)).normalized;
                    TamarBranch(b, rng, to - dir * len * 0.1f * k, d, len * Range(rng, 0.8f, 0.95f), r * 0.65f, depth - 1, bark, leaf, pink, flowering, H);
                }
                for (int k = 0; k < (depth == 2 ? 1 : 2); k++) // sprays hanging from the branches' upper parts
                    TamarPlume(b, rng, Vector3.Lerp(from, to, Range(rng, 0.55f, 0.9f)), (dir * 0.2f + Around(Turn(rng))).normalized, H * Range(rng, 0.28f, 0.36f), leaf, leaf);
                return;
            }
            // the branch end: two or three feathery plumes arching out and drooping, pink in flower
            for (int k = 0, n = rng.Next(3, 5); k < n; k++)
            {
                var d = (dir * 0.6f + Around(Turn(rng)) * 0.8f).normalized;
                bool bloom = flowering && rng.NextDouble() < 0.6;
                TamarPlume(b, rng, to, d, H * Range(rng, 0.3f, 0.4f), bloom ? Vary(rng, pink, 0.06f) : Vary(rng, leaf, 0.06f), leaf);
            }
        }

        // One feathery plume: a slender drooping axis with short side branchlets either side, all as
        // thin two-sided strands; `tipC` colours the outer half (pink flower racemes), `c` the rest
        static void TamarPlume(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, Color tipC, Color c)
        {
            var up = Vector3.up;
            dir = (dir + up * 0.45f).normalized;
            var lat = Quaternion.AngleAxis(Range(rng, -70f, 70f), dir) * Vector3.Cross(up, dir).normalized; // the spray's plane, tilted
            Vector3 P(float t) => at + dir * (len * t) + Vector3.down * (len * 0.85f * t * t); // weeping
            float w = len * 0.035f;
            for (int i = 0; i < 3; i++) // the axis
            {
                float t0 = i / 3f, t1 = (i + 1) / 3f;
                var col = t0 >= 0.33f ? tipC : c;
                Sheet(b, P(t0) - lat * w, P(t0) + lat * w, P(t1), col);
            }
            for (int j = 0; j < 5; j++) // side branchlets, shorter toward the tip
            {
                float t = 0.18f + j * 0.16f;
                var p = P(t);
                var tan = (P(t + 0.05f) - p).normalized;
                float bl = len * 0.32f * (1f - t * 0.6f);
                var col = t > 0.4f ? Tone(tipC, Range(rng, 0.95f, 1.08f)) : Tone(c, Range(rng, 0.95f, 1.08f));
                for (int k = -1; k <= 1; k += 2)
                {
                    var e = p + (tan * 0.7f + lat * k + Vector3.down * 0.2f).normalized * bl;
                    Sheet(b, p - tan * w * 2f, p + tan * w * 2f, e, col);
                }
            }
        }

        // ---- Goldenrod (solidago) ----

        // Solidago (S. canadensis / S. gigantea / S. altissima, the prairie and old-field
        // goldenrods): clonal clumps of many erect, unbranched, leafy stems 0.5-1.5 (2) m from
        // creeping rhizomes; leaves alternate, crowded, lanceolate, 5-15 cm, three-veined, shorter
        // upward; the top quarter of each stem is a pyramidal panicle of arching, one-sided
        // (secund) racemes packed along their upper side with hundreds of tiny golden-yellow flower
        // heads, so each stem ends in a nodding golden plume. `s` = AddHerb's scale (plant ~0.3 s).
        static void AddGoldenrod(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.34f, 0.50f, 0.22f), 0.05f);
            var stem = new Color(0.40f, 0.48f, 0.26f);
            var gold = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.94f, 0.77f, 0.09f)) * 1.12f;
            float H = s * Range(rng, 0.27f, 0.33f);
            int stems = rng.Next(4, 7);
            float a0 = Turn(rng);
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Around(a0 + i * 2.39996f) * s * 0.025f * Mathf.Sqrt(i);
                float h = H * (i == 0 ? 1f : Range(rng, 0.75f, 0.98f));
                var lean = (up + Around(Turn(rng)) * Range(rng, 0.03f, 0.12f)).normalized;
                var top = foot + lean * h * 0.64f;
                Rod(b, foot, top, s * 0.0032f, s * 0.0026f, stem, stem, false);
                // the leaves, alternate, shrinking upward
                int nl = rng.Next(7, 10);
                float la = Turn(rng);
                for (int k = 0; k < nl; k++)
                {
                    float t = (k + 0.5f) / nl;
                    var at = Vector3.Lerp(foot + lean * h * 0.08f, top, t);
                    var az = Around(la + k * 2.39996f);
                    var d = (az + up * Range(rng, 0.5f, 0.9f)).normalized;
                    var face = Vector3.Cross(d, Vector3.Cross(up, az)).normalized; if (face.y < 0f) face = -face;
                    float ll = H * Mathf.Lerp(0.17f, 0.08f, t);
                    W3Lance(b, at, d, face, ll, ll * 0.13f, 0.3f, 2, Vary(rng, leaf, 0.06f));
                }
                // the plume: the axis nodding to one side, arching racemes spreading from it
                var nod = Around(Turn(rng));
                var tip = top + (lean + nod * 0.35f).normalized * h * 0.36f;
                Rod(b, top, tip, s * 0.0026f, s * 0.0015f, stem, stem, false);
                GoldRaceme(b, top + (tip - top) * 0.4f, (tip - top).normalized, h * 0.2f, h * 0.032f, gold, 0.3f);
                int nr = rng.Next(7, 10);
                for (int k = 0; k < nr; k++)
                {
                    float t = k / (float)nr;
                    var at = Vector3.Lerp(top, tip, t * 0.85f);
                    var d = (Around(k * 2.39996f + la) * 0.9f + nod * 0.35f + up * 0.4f).normalized;
                    GoldRaceme(b, at, d, h * Mathf.Lerp(0.26f, 0.1f, t), h * 0.03f, Vary(rng, gold, 0.06f), 0.7f);
                }
            }
        }

        // One arching, one-sided goldenrod raceme from `at` along `dir`, bending down by `arch`: a
        // golden band of tiny heads riding on its upper side, as two crossed strips (seen from above
        // and from the side), widest near the base
        static void GoldRaceme(Builder b, Vector3 at, Vector3 dir, float len, float w, Color c, float arch)
        {
            var up = Vector3.up;
            var lat = Vector3.Cross(up, dir).normalized;
            if (lat.sqrMagnitude < 1e-6f) lat = Vector3.right;
            Vector3 P(float t) => at + dir * (len * t) + Vector3.down * (arch * len * t * t);
            const int seg = 3;
            for (int i = 0; i < seg; i++)
            {
                float t0 = i / (float)seg, t1 = (i + 1) / (float)seg;
                float w0 = w * (1f - 0.6f * t0), w1 = w * (1f - 0.6f * t1);
                var p0 = P(t0) + up * w0 * 0.6f; var p1 = P(t1) + up * w1 * 0.6f;
                var col = Tone(c, 1f + 0.06f * i);
                Sheet(b, p0 - lat * w0, p0 + lat * w0, p1 + lat * w1, col);
                Sheet(b, p0 - lat * w0, p1 + lat * w1, p1 - lat * w1, col);
                Sheet(b, p0 - up * w0 * 0.6f, p0 + up * w0, p1 + up * w1, Tone(col, 0.95f));
                Sheet(b, p0 - up * w0 * 0.6f, p1 + up * w1, p1 - up * w1 * 0.6f, Tone(col, 0.95f));
            }
        }

        // ---- Peltaspermum (peltaspermum) ----

        // A peltasperm seed-fern shrub (Lepidopteris foliage + Peltaspermum seed organs): a few
        // woody, slightly leaning stems, each with a spiral of arching bipinnate fronds whose
        // pinnae carry small toothed pinnules (Lepidopteris: pinnatifid pinnae, fronds ~20-50 cm);
        // 1-2 upright fertile axes stand above the foliage, each with a raceme of 4-7 stalked
        // peltate shields (Peltaspermum: umbrella-like heads ~1-1.5 cm, seeds hanging under the
        // rim), orange-brown when ripe. `s` = old Shrub scale.
        static void AddPeltaspermum(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.45f, 0.7f));
            var bark = new Color(0.45f, 0.43f, 0.4f); // pale grey stems in the L. ottonis reconstruction
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.38f, 0.18f);
            int stems = rng.Next(2, 4) == 3 ? 3 : 2;
            float a0 = Turn(rng);
            for (int i = 0; i < stems; i++)
            {
                var lean = Around(a0 + i * 2.39996f);
                float h = s * Range(rng, 0.45f, 0.6f) * (i == 0 ? 1f : 0.85f);
                var foot = root + lean * s * 0.03f * i;
                var top = foot + up * h + lean * h * Range(rng, 0.2f, 0.35f);
                float r0 = s * 0.032f;
                AddLimb(b, foot - up * 0.02f * s, Vector3.Lerp(foot, top, 0.55f), r0, r0 * 0.7f, bark);
                Rod(b, Vector3.Lerp(foot, top, 0.55f), top, r0 * 0.7f, r0 * 0.35f, Tone(bark, 1.1f), bark, false);
                // fronds spiral up the upper stem, lower ones spreading, upper ones rising
                int fr = i == 0 ? 4 : 3 - (i >> 1);
                float ft = Turn(rng);
                for (int j = 0; j < fr; j++)
                {
                    float t = Mathf.Lerp(0.4f, 1f, j / (float)(fr - 1));
                    var at = Vector3.Lerp(foot, top, t);
                    var az = Around(ft + j * 2.39996f);
                    float L = s * Range(rng, 0.95f, 1.1f) * (1.1f - 0.3f * t);
                    float rise = Mathf.Lerp(0.3f, 0.85f, t) + Range(rng, -0.1f, 0.1f);
                    var c = Vary(rng, leaf);
                    GFrond(b, at, az, L, rise, Range(rng, 0.22f, 0.35f), 0.08f, 8, 0.27f, 0.55f, 3, 0.3f, false, c, Tone(c, 0.72f), 0f, c, 0.8f);
                }
                // the fertile axis: a raceme of stalked peltate shields above the crown
                if (i >= 2 || (!showCones && rng.NextDouble() < 0.35)) continue;
                var fa = top + lean * s * 0.02f;
                var fd = (up + lean * 0.6f + Around(Turn(rng)) * 0.12f).normalized;
                float fl = s * Range(rng, 0.2f, 0.26f);
                Rod(b, top, fa + fd * fl, s * 0.009f, s * 0.006f, Tone(leaf, 0.75f), bark, false);
                int heads = rng.Next(4, 8);
                float ht = Turn(rng);
                for (int k = 0; k < heads; k++)
                {
                    float u = 0.3f + 0.7f * k / (float)heads;
                    var hp = fa + fd * fl * u;
                    var hd = (Around(ht + k * 2.39996f) + up * 0.5f).normalized;
                    var hc = hp + hd * s * 0.045f;
                    Rod(b, hp, hc, s * 0.004f, s * 0.004f, Tone(leaf, 0.75f), bark, false);
                    PeltaShield(b, hc, hd, s * Range(rng, 0.03f, 0.04f), Vary(rng, seed, 0.1f));
                }
            }
        }

        // An umbrella-like peltate head facing `axis`: a low cone of 7 lobed segments, its rim bent
        // back toward the stalk (where the seeds hang)
        static void PeltaShield(Builder b, Vector3 at, Vector3 axis, float r, Color c)
        {
            var (u, v) = Across(axis);
            var crown = at + axis * (r * 0.35f);
            const int n = 7;
            for (int k = 0; k < n; k++)
            {
                float a0 = k * Mathf.PI * 2f / n, a1 = (k + 1) * Mathf.PI * 2f / n;
                var p0 = at + (u * Mathf.Cos(a0) + v * Mathf.Sin(a0)) * r - axis * (r * 0.25f);
                var p1 = at + (u * Mathf.Cos(a1) + v * Mathf.Sin(a1)) * r - axis * (r * 0.25f);
                Sheet(b, crown, p0, p1, Tone(c, (k & 1) == 0 ? 1.05f : 0.92f));
            }
        }

        // ---- Hostinella (hostinella) ----

        // Hostinella (form genus, late Silurian-Devonian): bare, smooth, leafless green axes that fork
        // again and again (equal or slightly unequal dichotomies at ~30-45 deg), ~1-5 mm thick, with
        // no spore sacs (that is the definition: sterile axes of plants that can't be told apart).
        // Drawn as a low tuft of 4-6 slender axes off a creeping base, each forking 3-4 times into a
        // fan of thin tips, some tips bent over. `s` = old horsetail scale.
        static void AddHostinella(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var green = Color.Lerp(L(Rhynia), L(Horsetail), 0.45f);
            int axes = rng.Next(4, 7);
            float a0 = Turn(rng);
            for (int i = 0; i < axes; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0.02f, 0.16f);
                // the creeping base: a short prostrate piece turning up
                var bend = foot + d * s * 0.05f + Vector3.up * s * 0.01f;
                var c = Vary(rng, green, 0.08f);
                Rod(b, foot, bend, s * 0.012f, s * 0.012f, Tone(c, 0.85f), c, false);
                var dir = (Vector3.up + d * Range(rng, 0.1f, 0.35f)).normalized;
                float H = s * Range(rng, 0.55f, 0.8f) * (i == 0 ? 1.12f : 1f);
                HostFork(b, rng, bend, dir, H * 0.36f, s * 0.012f, rng.NextDouble() < 0.7 ? 3 : 4, c);
            }
        }

        // An axis that forks `depth` more times, the two arms nearly equal, in alternating planes
        static void HostFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color c)
        {
            var to = from + dir * len + Around(Turn(rng)) * (len * 0.05f);
            Rod(b, from, to, r, r * 0.85f, c, c, false);
            if (depth <= 0)
            {
                // a plain blunt tip, sometimes nodding over
                if (rng.NextDouble() < 0.35)
                {
                    var nd = (dir + Around(Turn(rng)) * 0.9f + Vector3.down * 0.3f).normalized;
                    Rod(b, to, to + nd * len * 0.35f, r * 0.85f, r * 0.6f, c, c, false);
                }
                return;
            }
            var axis = Vector3.Cross(dir, Vector3.up); if (axis.sqrMagnitude < 1e-4f) axis = Vector3.right;
            axis = Quaternion.AngleAxis(90f * (depth & 1) + Range(rng, -30f, 30f), dir) * axis.normalized;
            float spread = Range(rng, 15f, 24f), k = Range(rng, 0.8f, 1f);
            var d1 = (Quaternion.AngleAxis(spread, axis) * dir + Vector3.up * 0.15f).normalized;
            var d2 = (Quaternion.AngleAxis(-spread, axis) * dir + Vector3.up * 0.15f).normalized;
            HostFork(b, rng, to, d1, len * Range(rng, 0.72f, 0.82f), r * 0.8f, depth - 1, c);
            HostFork(b, rng, to, d2, len * Range(rng, 0.72f, 0.82f) * k, r * 0.8f, depth - 1, c);
        }

        // ---- Noeggerathia (noeggerathia) ----

        // Noeggerathia foliosa (Noeggerathiales, Late Carboniferous-Early Permian, Bohemia): a plant
        // ~1 m tall with a short, unbranched trunk clad in old leaf bases, crowned by once-pinnate
        // fronds ~30 cm long with two rows of broad, wedge-shaped (obovate) leaflets, fan-veined
        // with a finely toothed tip, alternate and overlapping. Erect cones (Noeggerathiostrobus,
        // ~10 cm) rise from the crown, yellow-brown. `s` = old Shrub scale.
        static void AddNoeggerathia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.25f, 0.5f));
            var bark = new Color(0.34f, 0.28f, 0.2f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.82f, 0.63f, 0.25f);
            float h = s * Range(rng, 0.22f, 0.35f);
            var top = root + up * h + Around(Turn(rng)) * h * 0.08f;
            float r0 = s * 0.07f;
            AddLimb(b, root - up * 0.02f * s, top, r0, r0 * 0.8f, bark);
            int fronds = rng.Next(7, 10);
            float turn = Turn(rng);
            for (int i = 0; i < fronds; i++)
            {
                float t = i / (float)fronds;
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.0f) * (1f - 0.2f * t);
                float rise = Mathf.Lerp(0.35f, 1.05f, t) + Range(rng, -0.08f, 0.08f);
                NoegFrond(b, rng, top + az * r0 * 0.5f, az, L, rise, Range(rng, 0.25f, 0.4f), Vary(rng, leaf));
            }
            if (!showCones && rng.NextDouble() < 0.4) return;
            for (int k = 0, n = rng.Next(1, 3); k < n; k++)
            {
                var d = (up + Around(Turn(rng)) * Range(rng, 0.1f, 0.3f)).normalized;
                var at = top + d * s * 0.08f;
                Rod(b, top, at, s * 0.012f, s * 0.012f, Tone(leaf, 0.7f), bark, false);
                var c = Vary(rng, cone, 0.08f);
                Bead(b, at + d * s * 0.13f, new Vector3(0.035f, 0.13f, 0.035f) * s, c, d, 1);
            }
        }

        // One pinnate frond: a rachis arching out from `foot`, 7-9 alternate pairs of obovate
        // leaflets, the largest near the middle, and an end leaflet
        static void NoegFrond(Builder b, System.Random rng, Vector3 foot, Vector3 az, float L, float rise, float arch, Color c)
        {
            var d0 = az * Mathf.Cos(rise) + Vector3.up * Mathf.Sin(rise);
            Vector3 P(float t) => foot + d0 * (L * t) + Vector3.down * (arch * L * t * t);
            Vector3 T(float t) => (d0 + Vector3.down * (2f * arch * t)).normalized;
            var side = Vector3.Cross(Vector3.up, az).normalized;
            Rod(b, P(0f), P(0.5f), L * 0.014f, L * 0.01f, Tone(c, 0.7f), c, false);
            Rod(b, P(0.5f), P(1f), L * 0.01f, L * 0.005f, Tone(c, 0.7f), c, false);
            int pairs = rng.Next(5, 7);
            for (int i = 0; i < pairs; i++)
            {
                float u = (i + 0.6f) / (pairs + 0.6f), t = 0.15f + 0.85f * u;
                float len = L * 0.21f * Mathf.Lerp(0.6f, 1f, Mathf.Clamp01(u * 3f)) * (1f - 0.45f * u * u);
                var at = P(t); var tan = T(t);
                var sd = (side - tan * Vector3.Dot(side, tan)).normalized;
                var face = Vector3.Cross(tan, sd).normalized; if (face.y < 0f) face = -face;
                for (int k = -1; k <= 1; k += 2)
                {
                    var dir = (sd * k + tan * 0.55f - face * 0.1f).normalized;
                    NoegLeaflet(b, at + tan * (k * 0.02f * L), dir, face, len, len * 0.9f, Tone(c, 1f + 0.04f * k));
                }
            }
            var tt = T(1f);
            var tf = Vector3.Cross(tt, side).normalized; if (tf.y < 0f) tf = -tf;
            NoegLeaflet(b, P(1f) - tt * 0.03f * L, tt, tf, L * 0.13f, L * 0.09f, c);
        }

        // A wedge-shaped leaflet: narrow at the foot, widest near the squarish, toothed tip
        static void NoegLeaflet(Builder b, Vector3 foot, Vector3 dir, Vector3 face, float len, float w, Color c)
        {
            var lat = Vector3.Cross(face, dir).normalized;
            var sag = -face * (len * 0.08f);
            var l1 = foot + dir * (len * 0.45f) + lat * (w * 0.3f) + sag;
            var l2 = foot + dir * (len * 0.8f) + lat * (w * 0.5f) + sag * 1.5f;
            var l3 = foot + dir * (len * 0.98f) + lat * (w * 0.28f) + sag * 1.4f;
            var tp = foot + dir * len + sag;
            var r3 = foot + dir * (len * 0.97f) - lat * (w * 0.28f) + sag * 1.4f;
            var r2 = foot + dir * (len * 0.78f) - lat * (w * 0.5f) + sag * 1.5f;
            var r1 = foot + dir * (len * 0.45f) - lat * (w * 0.3f) + sag;
            Sheet(b, foot, l1, l2, c);
            Sheet(b, foot, l2, l3, Tone(c, 1.03f));
            Sheet(b, foot, l3, tp, Tone(c, 1.05f));
            Sheet(b, foot, tp, r3, Tone(c, 1f));
            Sheet(b, foot, r3, r2, Tone(c, 0.97f));
            Sheet(b, foot, r2, r1, Tone(c, 0.94f));
        }

        // ---- Jaragua grass (hyparrhenia_rufa) ----

        // Hyparrhenia rufa: a tall, loose tussock 1-2.5 m - a fountain of long, narrow, arching leaves
        // (to 60 cm x 2-8 mm) in the lower half, and many slender, straw-to-reddish culms standing
        // well above them; the top third of each carries a sparse, open false panicle: at each node
        // a short branch with a boat-shaped reddish spatheole and a pair of short rusty racemes
        // (~2 cm) with dark bent awns, turning rusty brown in the dry season. `h` = tallest culm.
        static void AddJaragua(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var leaf = Shade(rng, Color.Lerp(L(Grass), new Color(0.72f, 0.7f, 0.45f), 0.3f), 0.08f);
            var straw = new Color(0.78f, 0.62f, 0.4f);
            var culm = Color.Lerp(leaf, new Color(0.62f, 0.36f, 0.22f), 0.55f);
            var head = TryColor(plant.fruit, out var fc) ? fc : new Color(0.72f, 0.35f, 0.19f);
            var awn = new Color(0.28f, 0.17f, 0.1f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(40, 48); i < n; i++) // the fine leaves, arching out of the tuft
            {
                var c = rng.NextDouble() < 0.35 ? Color.Lerp(leaf, straw, 0.6f) : Vary(rng, leaf);
                GrassBlade(b, Spread(rng, root, 0.06f * h), Around(a0 + i * 2.39996f), h * Range(rng, 0.42f, 0.6f), Range(rng, 0.8f, 1.35f), h * 0.011f, c);
            }
            for (int i = 0, n = rng.Next(8, 12); i < n; i++) // the flowering culms
            {
                var foot = Spread(rng, root, 0.03f * h);
                var o = Around(Turn(rng));
                var lean = o * Range(rng, 0.18f, 0.55f);
                var top = foot + (Vector3.up + lean).normalized * h * Range(rng, 0.7f, 0.95f);
                var mid = Vector3.Lerp(foot, top, 0.5f) - o * h * 0.03f; // the culm bows outward toward the top
                var cc = Vary(rng, culm, 0.08f);
                Rod(b, foot, mid, h * 0.005f, h * 0.004f, cc, cc, false);
                Rod(b, mid, top, h * 0.004f, h * 0.0025f, cc, cc, false);
                GrassBlade(b, Vector3.Lerp(foot, mid, 0.6f), o, h * 0.22f, 0.9f, h * 0.007f, Vary(rng, leaf)); // a stem leaf
                float sa = Turn(rng);
                for (int k = 0, m = rng.Next(3, 6); k < m; k++) // the false panicle: spatheoles with paired racemes
                {
                    float t = 0.66f + 0.33f * k / m;
                    var at = Vector3.Lerp(foot, top, t);
                    var d = (Around(sa + k * 2.6f) + Vector3.up * 0.9f + Vector3.down * 0.25f * (1f - t)).normalized;
                    var node = at + d * h * 0.035f;
                    Rod(b, at, node, h * 0.0016f, h * 0.0012f, cc, cc, false);
                    var hc = Vary(rng, head, 0.12f);
                    Sliver(b, node - d * h * 0.015f, node + d * h * 0.03f, h * 0.007f, Tone(hc, 0.85f)); // the spatheole
                    var side = Vector3.Cross(d, Vector3.up).normalized;
                    for (int q = -1; q <= 1; q += 2)
                    {
                        var rd = (d + side * (q * 0.55f) + Vector3.down * 0.15f).normalized;
                        Sliver(b, node, node + rd * h * 0.05f, h * 0.009f, hc);
                        Sliver(b, node + rd * h * 0.035f, node + rd * h * 0.035f + (rd + Vector3.up * 0.6f).normalized * h * 0.045f, h * 0.0012f, awn);
                    }
                }
            }
        }

        // ---- Selaginellites (selaginellites) ----

        // Selaginellites (S. crassicinctus, a Pennsylvanian cone with Selaginella-type megaspores and
        // microspores): drawn as a creeping Selaginella - a low mat of flattened, forking sprays of
        // tiny four-ranked scale leaves (SelaSpray, as the spikemoss) - since the cones prove it a
        // heterosporous spikemoss; the fossils are mostly cones, so most plants carry erect, slender
        // four-angled strobili, pale yellow-green with the megasporangia's paler bulges, at the tips
        // of the main sprays. Colour of the living genus (inferred). `h` = old Clubmoss scale.
        static void AddSelaginellites(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var leaf = Shade(rng, L(LycopsidLeaf)) * 1.4f;
            var cone = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, leaf, 0.35f) : Shade(rng, Sporangium, 0.08f);
            float a0 = Turn(rng);
            int n = rng.Next(5, 8), cones = rng.NextDouble() < 0.8 ? rng.Next(2, 5) : 0;
            for (int i = 0; i < n; i++)
            {
                var dir = (Around(a0 + i * Mathf.PI * 2f / n + Range(rng, -0.25f, 0.25f)) + Vector3.up * Range(rng, 0.12f, 0.3f)).normalized;
                float len = h * Range(rng, 0.42f, 0.55f);
                var at = root + Vector3.up * 0.01f * h;
                SelaSpray(b, rng, at, dir, len, h * 0.075f, 2, Vary(rng, leaf, 0.08f));
                if (i < cones) // an erect cone at the main spray's tip
                {
                    var tip = at + dir * len + Vector3.down * (0.08f * len);
                    Strobilus(b, rng, tip, (dir * 0.25f + Vector3.up).normalized, h * Range(rng, 0.22f, 0.3f), h * 0.035f, Vary(rng, cone, 0.06f));
                }
            }
        }

        // ---- Elephant grass (cenchrus) ----

        // Cenchrus purpureus (Napier grass): a giant clump 3-7 m tall - many cane-like, jointed culms
        // (to 2-3 cm thick), clothed to well up with long, broad, arching leaves (30-120 cm x 1-5 cm,
        // a pale midrib) that droop over at the tips, so the clump reads as a dense green fountain
        // or haystack; a few culms end in a stiff, cylindrical, bristly yellow-brown spike (8-30 cm).
        // `h` = the tallest culm.
        static void AddElephantGrass(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var leaf = Shade(rng, Color.Lerp(L(Grass), new Color(0.55f, 0.8f, 0.32f), 0.4f), 0.07f);
            var cane = Color.Lerp(leaf, new Color(0.7f, 0.68f, 0.42f), 0.4f);
            var spike = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.56f, 0.28f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(14, 18); i < n; i++) // the basal leaves
            {
                var dir = Around(a0 + i * 2.39996f) * Range(rng, 0.5f, 1.0f) + Vector3.up;
                Blade(b, Spread(rng, root, 0.05f * h), dir, h * Range(rng, 0.4f, 0.55f), h * 0.012f, h * Range(rng, 0.3f, 0.45f), Vary(rng, leaf), LeafCut.Strap);
            }
            int canes = rng.Next(10, 13), spiked = 0;
            for (int i = 0; i < canes; i++)
            {
                var o = Around(a0 + 1.3f + i * 2.39996f);
                var foot = root + o * h * Range(rng, 0f, 0.12f);
                float H = h * Range(rng, 0.6f, 1f);
                var top = foot + (Vector3.up + o * Range(rng, 0.15f, 0.5f)).normalized * H;
                var cc = Vary(rng, cane, 0.06f);
                Rod(b, foot, Vector3.Lerp(foot, top, 0.5f), h * 0.009f, h * 0.008f, cc, Tone(cc, 0.8f), true);
                Rod(b, Vector3.Lerp(foot, top, 0.5f), top, h * 0.008f, h * 0.005f, cc, Tone(cc, 0.8f), true);
                // leaves alternate up the cane, longest at mid-height, arching out and drooping
                int lv = rng.Next(6, 9);
                float la = Turn(rng);
                for (int k = 0; k < lv; k++)
                {
                    float t = 0.25f + 0.72f * k / lv;
                    var at = Vector3.Lerp(foot, top, t);
                    var d = Around(la + k * Mathf.PI + Range(rng, -0.4f, 0.4f)) * Range(rng, 0.7f, 1.2f) + o * 0.6f + Vector3.up;
                    float len = h * Range(rng, 0.45f, 0.6f) * (1f - 0.35f * t * t);
                    Blade(b, at, d, len, h * 0.011f, len * Range(rng, 0.7f, 1.0f), Vary(rng, leaf), LeafCut.Strap);
                }
                bool sp = i < 4 && (showCones || rng.NextDouble() < 0.6);
                if (!sp) { Blade(b, top, Vector3.up + o * 0.3f, h * 0.18f, h * 0.012f, h * 0.05f, Vary(rng, leaf), LeafCut.Lance); continue; }
                spiked++;
                var sd = (top - foot).normalized;
                Rod(b, top, top + sd * h * 0.05f, h * 0.004f, h * 0.004f, cc, cc, false);
                Bead(b, top + sd * h * 0.11f, new Vector3(0.012f, 0.055f, 0.012f) * h, Vary(rng, spike, 0.08f), sd, 1);
            }
        }

        // ---- Tedelea (tedelea) ----

        // Tedelea glabra (fertile foliage of the coal-ball fern Ankyropteris, Tedeleaceae): a low fern
        // of the coal-swamp floor, its slender rhizome creeping and scrambling, sending up loose
        // groups of broad, arching bi- to tripinnate fronds; pinnae long and close-set, cut into
        // small, smooth-edged pecopterid pinnules joined by their whole base (Senftenbergia-like).
        // Sori sit under the pinnules, so none show from above. `s` = frond length.
        static void AddTedelea(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernDark), L(FernGreen), Range(rng, 0.45f, 0.8f));
            var stalk = Color.Lerp(Tone(leaf, 0.7f), new Color(0.32f, 0.24f, 0.14f), 0.4f);
            var rhiz = new Color(0.27f, 0.2f, 0.12f);
            // the creeping rhizome: a crooked run along the ground with 2-3 crowns on it
            float a0 = Turn(rng);
            var dir = Around(a0);
            int crowns = 2;
            var p = root - dir * (0.2f * s);
            for (int c = 0; c < crowns; c++)
            {
                if (c > 0)
                {
                    var nd = (dir + Around(a0 + Range(rng, -1.2f, 1.2f)) * 0.5f).normalized;
                    var q = p + nd * (0.5f * s * Range(rng, 0.8f, 1.1f));
                    Rod(b, p + Vector3.up * 0.012f * s, q + Vector3.up * 0.012f * s, 0.012f * s, 0.011f * s, rhiz, rhiz, false);
                    p = q;
                }
                int n = c == 0 ? rng.Next(3, 5) : 2;
                float turn = Turn(rng);
                for (int i = 0; i < n; i++)
                {
                    var az = Around(turn + i * 2.39996f);
                    float L = s * Range(rng, 0.85f, 1.15f) * (c == 0 ? 1f : 0.85f);
                    bool young = i == 0 && rng.NextDouble() < 0.5;
                    float rise = young ? Range(rng, 0.95f, 1.15f) : Range(rng, 0.6f, 0.9f);
                    float arch = young ? 0.12f : Range(rng, 0.34f, 0.44f);
                    GFrond(b, p + az * 0.015f * s + Vector3.up * 0.012f * s, az, L, rise, arch, 0.16f, 8, 0.25f, 0.2f, 2, 0.32f, false, // (toothed pinnae: pecopterid comb, cheap)
                          
                           Vary(rng, leaf, 0.06f), stalk, 0f, leaf, 0.85f);
                }
            }
        }

        // ---- Bramble (rubus) ----

        // Rubus (blackberry type, R. fruticosus agg.): a sprawling mound 1-3 m tall and wider, of
        // long, prickly, angled canes that arch up and over and root where the tips touch the ground;
        // leaves palmately compound, 3-5 ovate, toothed leaflets (each 5-10 cm) on prickly stalks,
        // dark green above; short side shoots end in clusters of white to pale pink five-petalled
        // flowers (2-3 cm) or of aggregate berries (1-2 cm) ripening green -> red -> glossy black,
        // all stages together. `r` = old Shrub scale.
        static void AddBramble(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var cane = Shade(rng, new Color(0.42f, 0.24f, 0.24f)); // reddish-purple canes
            var leaf = Tone(L(new Color(0.2f, 0.4f, 0.17f)), Range(rng, 0.95f, 1.08f));
            var petal = TryColor(plant.blossom, out var bc) ? bc : new Color(0.96f, 0.94f, 0.94f);
            var berry = TryColor(plant.fruit, out var fc) ? fc : new Color(0.16f, 0.1f, 0.22f);
            var red = new Color(0.72f, 0.12f, 0.14f);
            bool fruiting = rng.NextDouble() < 0.6;
            float a0 = Turn(rng);
            int canes = rng.Next(5, 8);
            for (int i = 0; i < canes; i++)
            {
                float a = a0 + i * 6.283f / canes + Range(rng, -0.35f, 0.35f);
                var out_ = Around(a);
                float L = r * Range(rng, 2.6f, 3.4f), rise = Range(rng, 2.4f, 2.9f), sag = Range(rng, 2.3f, 2.7f);
                // the cane arches up and comes back down to the ground (sag > rise reaches below 0 at the tip)
                Vector3 P(float t) => root + out_ * (0.05f * r + L * 0.42f * t) + up * Mathf.Max(0.01f * r, L * 0.8f * (rise * t - sag * t * t));
                const int seg = 4;
                for (int k = 0; k < seg; k++)
                {
                    float t0 = k / (float)seg, t1 = (k + 1) / (float)seg;
                    Rod(b, P(t0), P(t1), r * 0.035f * (1f - 0.55f * t0), r * 0.035f * (1f - 0.55f * t1), cane, cane, false);
                    var pm = P((t0 + t1) * 0.5f); var td = (P(t1) - P(t0)).normalized;
                    var sd = Vector3.Cross(td, up).normalized;
                    Sheet(b, pm - td * r * 0.018f, pm, pm + sd * r * 0.03f - td * r * 0.015f, new Color(0.62f, 0.4f, 0.3f));
                    Sheet(b, pm + td * r * 0.03f, pm + td * r * 0.048f, pm + up * r * 0.03f, new Color(0.62f, 0.4f, 0.3f));
                }
                for (int k = 0, n = rng.Next(10, 13); k < n; k++) // leaves along the cane, alternate
                {
                    float t = 0.12f + 0.85f * (k + 0.5f) / n;
                    var at = P(t);
                    var sd = Vector3.Cross(out_, up).normalized * (k % 2 == 0 ? 1f : -1f);
                    var pd = (sd * Range(rng, 0.5f, 1f) + up * 0.6f + out_ * Range(rng, -0.3f, 0.4f)).normalized;
                    var tip = at + pd * r * 0.14f;
                    Rod(b, at, tip, r * 0.008f, r * 0.006f, cane, cane, false);
                    BramLeaf(b, tip, (sd + out_ * 0.3f).normalized, r * Range(rng, 0.26f, 0.32f), rng.NextDouble() < 0.6 ? 5 : 3, Vary(rng, leaf));
                }
                // a flowering / fruiting side shoot near the top of the arch
                for (int k = 0, n = rng.Next(1, 3); k < n; k++)
                {
                    var at = P(Range(rng, 0.35f, 0.6f));
                    var sh = (up + Around(Turn(rng)) * 0.5f).normalized;
                    var end = at + sh * r * Range(rng, 0.25f, 0.35f);
                    Rod(b, at, end, r * 0.012f, r * 0.008f, cane, cane, false);
                    BramLeaf(b, Vector3.Lerp(at, end, 0.5f), Vector3.Cross(sh, up).normalized + up * 0.2f, r * 0.17f, 3, Vary(rng, leaf));
                    for (int f = 0, nf = rng.Next(4, 7); f < nf; f++)
                    {
                        var fd = (sh + Around(Turn(rng)) * 0.9f).normalized;
                        var fp = end + fd * r * Range(rng, 0.04f, 0.09f);
                        Rod(b, end, fp, r * 0.004f, r * 0.004f, cane, cane, false);
                        if (fruiting)
                        {
                            float ripe = (float)rng.NextDouble();
                            var bc2 = ripe < 0.3f ? red : (ripe < 0.4f ? new Color(0.55f, 0.62f, 0.3f) : berry);
                            Bead(b, fp + Vector3.down * r * 0.02f, new Vector3(0.05f, 0.065f, 0.05f) * r, Vary(rng, bc2, 0.08f), Vector3.up, 0);
                        }
                        else
                        {
                            var fn = (fd + up).normalized;
                            W4Flower5(b, fp, fn, r * 0.075f, Turn(rng), Vary(rng, petal, 0.04f));
                            Bead(b, fp + fn * r * 0.008f, Vector3.one * r * 0.018f, new Color(0.85f, 0.85f, 0.55f), fn, 0);
                        }
                    }
                }
            }
        }

        // A palmately compound bramble leaf at `at`, facing `dir` (mostly horizontal): 3 or 5 ovate,
        // pointed leaflets fanned out, the middle one longest, each a two-facet diamond tilted to
        // show its midrib fold
        static void BramLeaf(Builder b, Vector3 at, Vector3 dir, float len, int n, Color c)
        {
            dir = new Vector3(dir.x, 0f, dir.z).normalized;
            var lat = Vector3.Cross(Vector3.up, dir).normalized;
            for (int i = 0; i < n; i++)
            {
                float u = n == 1 ? 0f : (i / (float)(n - 1)) * 2f - 1f; // -1..1
                var d = (dir * Mathf.Cos(u * 1.2f) + lat * Mathf.Sin(u * 1.2f) + Vector3.down * 0.15f).normalized;
                float l = len * (1f - 0.3f * Mathf.Abs(u));
                var p = at + d * len * 0.04f;
                var w = Vector3.Cross(Vector3.up, d).normalized * l * 0.4f;
                var mid = p + d * l * 0.42f + Vector3.up * l * 0.06f;
                var tip = p + d * l + Vector3.down * l * 0.08f;
                Sheet(b, p, mid + w, tip, Tone(c, 1.03f));
                Sheet(b, p, tip, mid - w, Tone(c, 0.94f));
            }
        }

        // ---- Cycadeoidea (cycadeoidea) ----

        // Cycadeoidea (Black Hills / Maryland silicified trunks): a squat, barrel- or dome-shaped trunk
        // 30-50 cm high and as wide, sometimes branched into two or three fused domes, armoured all
        // over with a diamond mesh of persistent leaf bases and hairy scales; dozens of small,
        // never-opening cones sit sunk among the leaf bases, showing as round knobs; a crown of
        // stiff, arching, cycad-like pinnate leaves (often ~1 m, up to 3 m) with narrow, close-set
        // leaflets. `s` = old Bennettitalean scale.
        static void AddCycadeoidea(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var bark = new Color(0.58f, 0.46f, 0.3f);
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.15f, 0.4f));
            var cone = TryColor(plant.blossom, out var bc) ? Color.Lerp(bc, bark, 0.35f) : new Color(0.78f, 0.6f, 0.38f);
            float H = s * Range(rng, 0.36f, 0.44f), R = H * Range(rng, 0.4f, 0.48f);
            CycBarrel(b, rng, root, H, R, bark, cone, leaf, true);
            if (rng.NextDouble() < 0.4) // a second, smaller dome budded off the side
            {
                var d = Around(Turn(rng));
                CycBarrel(b, rng, root + d * R * 1.05f, H * 0.7f, R * 0.7f, Tone(bark, 0.95f), cone, leaf, false);
            }
        }

        // One barrel: a lathe of rings whose vertex colours alternate in a staggered checker, so the
        // surface reads as a diamond mesh of leaf bases; a few cone knobs; with `crown`, the leaves
        static void CycBarrel(Builder b, System.Random rng, Vector3 foot, float H, float R, Color bark, Color cone, Color leaf, bool crown)
        {
            const int sides = 14, rings = 10;
            var idx = new int[rings + 1, sides];
            var dark = Tone(bark, 0.62f);
            for (int j = 0; j <= rings; j++)
            {
                float t = j / (float)rings;
                float rr = R * (0.9f + 0.18f * Mathf.Sin(Mathf.PI * Mathf.Min(1f, t * 1.25f))) * (t > 0.75f ? Mathf.Sqrt(Mathf.Max(0.05f, 1f - (t - 0.75f) / 0.25f * 0.92f)) : 1f);
                float y = H * t + (t > 0.75f ? 0f : 0f);
                for (int k = 0; k < sides; k++)
                {
                    float a = (k + 0.5f * (j & 1)) * Mathf.PI * 2f / sides;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var c = ((j + k) & 1) == 0 ? bark : dark;
                    idx[j, k] = b.AddVertex(foot + d * rr + Vector3.up * y, (d + Vector3.up * (t - 0.4f)).normalized, c);
                }
            }
            var inside = foot + Vector3.up * H * 0.4f;
            for (int j = 0; j < rings; j++)
                for (int k = 0; k < sides; k++)
                {
                    int k1 = (k + 1) % sides;
                    b.AddSharedTri(idx[j, k], idx[j, k1], idx[j + 1, k1], inside);
                    b.AddSharedTri(idx[j, k], idx[j + 1, k1], idx[j + 1, k], inside);
                }
            var apex = b.AddVertex(foot + Vector3.up * H * 1.03f, Vector3.up, Tone(bark, 0.85f));
            for (int k = 0; k < sides; k++) b.AddSharedTri(idx[rings, k], apex, idx[rings, (k + 1) % sides], inside);
            // the sunken cones: knobs set into the armour
            for (int i = 0, n = rng.Next(4, 8); i < n; i++)
            {
                float a = Turn(rng), t = Range(rng, 0.2f, 0.7f);
                var d = Around(a);
                var at = foot + Vector3.up * H * t + d * R * 1.02f;
                Bead(b, at, new Vector3(R * 0.16f, R * 0.16f, R * 0.1f), Vary(rng, cone, 0.06f), d, 0);
            }
            if (!crown) { leaf = Tone(leaf, 0.95f); }
            // the crown of pinnate leaves
            var top = foot + Vector3.up * H * 0.95f;
            int nl = crown ? rng.Next(11, 15) : rng.Next(6, 9);
            float a0 = Turn(rng);
            for (int i = 0; i < nl; i++)
            {
                float t = i / (float)nl;
                var az = Around(a0 + i * 2.39996f);
                float L = H * Range(rng, 2.0f, 2.5f) * (crown ? 1f : 0.75f);
                W4ZamitesLeaf(b, top + az * R * 0.25f, az, L, Mathf.Lerp(0.55f, 1.15f, t) + Range(rng, -0.08f, 0.08f), Range(rng, 0.22f, 0.35f), 13, L * 0.15f, Vary(rng, leaf));
            }
        }

        // ---- Meadow buttercup (ranunculus_acris) ----

        // Ranunculus acris: a tall (30-100 cm), loosely branched buttercup. A basal clump of long-stalked,
        // palmately deeply cut leaves (3-5 toothed segments); erect hairy stems forking above the
        // middle into a loose cyme of long-stalked flowers 1.5-2.5 cm across: five broad, glossy,
        // golden-yellow petals in an open saucer round a yellow boss of stamens, with a few round buds
        // and green achene heads. The upper stem leaves are small, sessile, cut into narrow strips.
        // `s` = size * m (Flower form scale).
        static void AddMeadowButtercup(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.26f, 0.46f, 0.18f), 0.05f);
            var stem = new Color(0.34f, 0.50f, 0.22f);
            var petal = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.97f, 0.85f, 0.12f)) * 1.05f;
            float H = s * Range(rng, 0.28f, 0.34f);
            float a0 = Turn(rng);
            // the basal leaves: long petioles, palmate blades held flat-ish
            int nl = rng.Next(5, 8);
            for (int i = 0; i < nl; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                float pl = H * Range(rng, 0.14f, 0.24f);
                var tip = root + (d + up * Range(rng, 0.7f, 1.2f)).normalized * pl;
                Rod(b, root, tip, s * 0.0018f, s * 0.0015f, stem, stem, false);
                W7PalmLeaf(b, rng, tip, d, H * Range(rng, 0.09f, 0.11f), 5, 0.32f, Vary(rng, leaf, 0.06f));
            }
            int stems = rng.Next(2, 4);
            for (int i = 0; i < stems; i++)
            {
                var lean = (up + Around(a0 + 1f + i * 2.1f) * Range(rng, 0.06f, 0.22f)).normalized;
                float h = H * (i == 0 ? 1f : Range(rng, 0.75f, 0.92f));
                var fork = root + lean * h * Range(rng, 0.55f, 0.66f);
                Rod(b, root, fork, s * 0.0028f, s * 0.0023f, stem, stem, false);
                // one small stem leaf of narrow strips at the fork
                W7PalmLeaf(b, rng, Vector3.Lerp(root, fork, Range(rng, 0.55f, 0.9f)), Around(Turn(rng)), H * 0.06f, 3, 0.12f, Vary(rng, leaf, 0.06f));
                // the cyme: 2-3 branches, each ending in a flower and some forking once more
                int br = rng.Next(3, 5);
                float pa = Turn(rng);
                for (int k = 0; k < br; k++)
                {
                    var d = (up * (k == 0 ? 1f : 0.8f) + Around(pa + k * 2.3f) * (k == 0 ? 0.08f : Range(rng, 0.35f, 0.55f))).normalized;
                    float len = (root.y + h - fork.y) * (k == 0 ? 1f : Range(rng, 0.75f, 0.95f));
                    var end = fork + d * len;
                    Rod(b, fork, end, s * 0.002f, s * 0.0016f, stem, stem, false);
                    W7ButtercupHead(b, rng, end, d, H, petal, k == 0 ? 0 : rng.NextDouble() < 0.75 ? 0 : rng.NextDouble() < 0.6 ? 1 : 2);
                    if (k > 0 && rng.NextDouble() < 0.6)
                    {
                        var mid = Vector3.Lerp(fork, end, 0.55f);
                        var d2 = (up + Around(pa + k * 2.3f + 1.2f) * 0.6f).normalized;
                        var e2 = mid + d2 * len * 0.4f;
                        Rod(b, mid, e2, s * 0.0015f, s * 0.0013f, stem, stem, false);
                        W7ButtercupHead(b, rng, e2, d2, H, petal, rng.NextDouble() < 0.5 ? 0 : 1);
                    }
                }
            }
        }

        // One buttercup flower at the top of its stalk: stage 0 open saucer, 1 a round bud, 2 a green
        // achene head (petals fallen)
        static void W7ButtercupHead(Builder b, System.Random rng, Vector3 at, Vector3 dir, float H, Color petal, int stage)
        {
            var green = new Color(0.40f, 0.55f, 0.22f);
            if (stage == 1) { Bead(b, at + dir * H * 0.008f, Vector3.one * H * 0.011f, Color.Lerp(green, petal, 0.35f), dir, 0); return; }
            if (stage == 2) { Bead(b, at + dir * H * 0.008f, new Vector3(1f, 1.1f, 1f) * H * 0.012f, green, dir, 0); return; }
            var n = (Vector3.up * 1.4f + dir).normalized;
            n = (n + Around(Turn(rng)) * 0.3f).normalized;
            float r = H * Range(rng, 0.05f, 0.058f);
            var (u, v) = Across(n);
            float spin = Turn(rng);
            var c0 = at + n * r * 0.1f;
            for (int k = 0; k < 5; k++)
            {
                float a = spin + k * Mathf.PI * 0.4f;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var w = u * Mathf.Cos(a + 1.5708f) + v * Mathf.Sin(a + 1.5708f);
                var lift = n * r * 0.32f; // a shallow saucer
                var p1 = c0 + d * r * 0.45f + w * r * 0.36f + lift * 0.5f;
                var p2 = c0 + d * r * 0.88f + w * r * 0.38f + lift;
                var tip = c0 + d * r * 1.02f + lift * 1.05f;
                var p3 = c0 + d * r * 0.88f - w * r * 0.38f + lift;
                var p4 = c0 + d * r * 0.45f - w * r * 0.36f + lift * 0.5f;
                var col = Vary(rng, petal, 0.04f);
                Sheet(b, c0, p1, p2, Tone(col, 0.96f));
                Sheet(b, c0, p2, tip, Tone(col, 1.06f)); // the glossy middle
                Sheet(b, c0, tip, p3, Tone(col, 1.06f));
                Sheet(b, c0, p3, p4, Tone(col, 0.96f));
            }
            Bead(b, c0 + n * r * 0.15f, new Vector3(r * 0.32f, r * 0.2f, r * 0.32f), Tone(petal, 0.82f), n, 0); // stamens
        }

        // A palmately cut leaf at `at`, facing mostly up and leaning out along `d`: `lobes` narrow,
        // toothed segments fanned over ~270 deg, each `w` x len wide (buttercup, crowfoot)
        static void W7PalmLeaf(Builder b, System.Random rng, Vector3 at, Vector3 d, float len, int lobes, float w, Color c)
        {
            var face = (Vector3.up * 2f + d).normalized;
            var (u, v) = Across(face);
            float a0 = Mathf.Atan2(Vector3.Dot(d, v), Vector3.Dot(d, u));
            float fan = lobes <= 3 ? 1.6f : 4.6f;
            for (int k = 0; k < lobes; k++)
            {
                float a = a0 + (k - (lobes - 1) * 0.5f) * fan / Mathf.Max(1, lobes - 1) + Range(rng, -0.1f, 0.1f);
                var sd = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var lat = Vector3.Cross(face, sd).normalized;
                float L = len * (k == (lobes - 1) / 2 ? 1f : Range(rng, 0.8f, 0.95f));
                var droop = -face * L * 0.15f;
                var m = at + sd * L * 0.5f;
                var tip = at + sd * L + droop;
                var col = Tone(c, k % 2 == 0 ? 1f : 0.95f);
                // a segment widening to two side teeth and a pointed tip
                Sheet(b, at, m + lat * L * w, tip, col);
                Sheet(b, at, tip, m - lat * L * w, Tone(col, 0.97f));
                Sheet(b, m + lat * L * w * 0.8f, m + sd * L * 0.12f + lat * L * w * 1.8f + droop * 0.5f, m + sd * L * 0.25f + lat * L * w * 0.6f, Tone(col, 1.03f));
                Sheet(b, m - lat * L * w * 0.8f, m + sd * L * 0.25f - lat * L * w * 0.6f, m + sd * L * 0.12f - lat * L * w * 1.8f + droop * 0.5f, Tone(col, 1.03f));
            }
        }

        // ---- Zygopteris (zygopteris) ----

        // Zygopteris (zygopterid fern, Late Carboniferous-Early Permian coal balls): a creeping rhizome
        // with a few large, erect fronds; each frond stalk (phyllophore) bears its pinnae in FOUR rows
        // (Etapteris type: at each node two pairs at right angles), so the frond is a 3-D bottlebrush,
        // not a flat blade; pinnules small, lobed. Fertile fronds carry clusters of elongate, orange-
        // brown sporangia in place of pinnules. `s` = old GroundFern scale.
        static void AddZygopteris(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.2f, 0.45f));
            var stalk = Tone(leaf, 0.7f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.8f, 0.48f, 0.19f);
            float a0 = Turn(rng);
            var rhiz = Around(a0);
            Rod(b, root - rhiz * s * 0.15f, root + rhiz * s * 0.15f, s * 0.014f, s * 0.012f, new Color(0.3f, 0.24f, 0.17f), stalk, false);
            int fronds = rng.Next(2, 5);
            for (int i = 0; i < fronds; i++)
            {
                var foot = root + rhiz * s * Range(rng, -0.13f, 0.13f);
                var az = Around(a0 + Mathf.PI * 0.5f + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.1f) * (i == 0 ? 1.1f : 1f);
                float rise = Range(rng, 1.05f, 1.3f), arch = Range(rng, 0.12f, 0.22f);
                bool fertile = i == fronds - 1 && (showCones || rng.NextDouble() < 0.6);
                ZygoFrond(b, rng, foot, az, L, rise, arch, Vary(rng, leaf), stalk, fertile, spor);
            }
        }

        static void ZygoFrond(Builder b, System.Random rng, Vector3 foot, Vector3 az, float L, float rise, float arch, Color leaf, Color stalk, bool fertile, Color spor)
        {
            var d0 = az * Mathf.Cos(rise) + Vector3.up * Mathf.Sin(rise);
            Vector3 P(float t) => foot + d0 * (L * t) + Vector3.down * (arch * L * t * t);
            Vector3 T(float t) => (d0 + Vector3.down * (2f * arch * t)).normalized;
            Rod(b, P(0f), P(0.5f), L * 0.016f, L * 0.012f, stalk, stalk, false);
            Rod(b, P(0.5f), P(1f), L * 0.012f, L * 0.005f, stalk, stalk, false);
            const int nodes = 4;
            float spin = Range(rng, 0f, 90f);
            for (int n = 0; n < nodes; n++)
            {
                float u = (n + 0.5f) / nodes, t = 0.3f + 0.68f * u;
                var at = P(t); var tan = T(t);
                var (x, y) = Across(tan);
                var q = Quaternion.AngleAxis(spin + 45f * n, tan);
                x = q * x; y = q * y;
                float len = L * 0.34f * (1f - 0.6f * u);
                for (int k = 0; k < 4; k++) // the four ranks
                {
                    var side = k switch { 0 => x, 1 => -x, 2 => y, _ => -y };
                    var dir = (side + tan * 0.55f).normalized;
                    var face = Vector3.Cross(dir, Vector3.Cross(Vector3.up, dir)).normalized; if (face.y < 0f) face = -face;
                    if (face.sqrMagnitude < 0.5f) face = Vector3.up;
                    if (fertile && n >= 1)
                    {
                        // a cluster of elongate sporangia hanging from a short bare pinna
                        var end = at + dir * len * 0.5f;
                        Rod(b, at, end, L * 0.004f, L * 0.003f, stalk, stalk, false);
                        for (int m = 0; m < 3; m++)
                        {
                            var hd = (Vector3.down + Around(m * 2.1f + k) * 0.5f).normalized;
                            Bead(b, end + hd * L * 0.03f, new Vector3(L * 0.012f, L * 0.035f, L * 0.012f), Vary(rng, spor, 0.08f), -hd, 0);
                        }
                    }
                    else GPinna(b, at, dir, face, len, 2, 0.3f, true, Tone(leaf, 1f + 0.03f * (k - 1.5f)));
                }
            }
            var tt = T(1f);
            GPinna(b, P(1f), tt, Vector3.Cross(tt, Vector3.Cross(Vector3.up, tt)).normalized, L * 0.08f, 0, 0.3f, false, leaf);
        }

        // ---- Ptilophyllum (ptilophyllum) ----

        // A Ptilophyllum-bearing bennettite, after Sahni's Williamsonia sewardiana (Rajmahal Hills,
        // Early Cretaceous): a slender, unbranched, columnar trunk (Bucklandia, ~1-2 m) clad in
        // diamond leaf-base cushions, crowned by a dense rosette of stiff, narrow pinnate leaves
        // (Ptilophyllum cutchense, ~10-30 cm) whose linear leaflets are set close, angled forward and
        // attached by their whole base on the upper side of the rachis; among the leaves, on short
        // stalks, one or two small Williamsonia "flowers" (a cup of pointed bracts round a domed
        // receptacle). `s` = old Bennettitalean scale.
        static void AddPtilophyllum(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var old = L(new Color(0.22f, 0.40f, 0.18f)); var young = L(Color.Lerp(new Color(0.22f, 0.40f, 0.18f), LeafLight, 0.4f));
            var bract = TryColor(plant.blossom, out var bc) ? bc : new Color(0.9f, 0.66f, 0.41f);
            float H = s * Range(rng, 0.17f, 0.23f), r = s * Range(rng, 0.014f, 0.017f);
            var top = root + up * H + Around(Turn(rng)) * H * 0.04f;
            CushionTrunk(b, rng, root - up * 0.01f * s, top, r * 1.2f, r * 0.85f, 7, 8, 0.15f, Shade(rng, CycadTrunk));
            int n = rng.Next(13, 16);
            float a0 = Turn(rng), len = s * Range(rng, 0.19f, 0.23f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1);
                var az = Around(a0 + i * 2.39996f);
                float l = len * Mathf.Lerp(1f, 0.75f, t * t) * Range(rng, 0.92f, 1.06f);
                // stiff: little droop, mostly ascending; narrow close-set leaflets (pinna ~0.12 x leaf)
                W4ZamitesLeaf(b, top + az * r * 0.5f + up * Mathf.Lerp(-0.3f, 0.3f, t) * r, az, l,
                              Mathf.Lerp(0.6f, 1.25f, t) + Range(rng, -0.08f, 0.08f), Mathf.Lerp(0.25f, 0.06f, t),
                              15, l * 0.15f, Color.Lerp(old, young, t * t) * Range(rng, 0.92f, 1.06f));
            }
            if (!showCones && rng.NextDouble() < 0.4) return;
            for (int f = 0, nf = rng.Next(1, 3); f < nf; f++)
            {
                var az = Around(a0 + 1.2f + f * 2.5f);
                var axis = (up * 1.6f + az).normalized;
                var fc = top + axis * s * Range(rng, 0.035f, 0.045f);
                AddLimb(b, top, fc, r * 0.35f, r * 0.3f, Tone(CycadTrunk, 1.1f));
                var (u, w) = Across(axis);
                float R = s * Range(rng, 0.018f, 0.022f);
                for (int k = 0; k < 10; k++) // the bract cup
                {
                    float a = k * Mathf.PI / 5f + Range(rng, -0.1f, 0.1f);
                    var rad = u * Mathf.Cos(a) + w * Mathf.Sin(a);
                    Blade(b, fc + rad * R * 0.25f, (rad * 0.5f + axis).normalized, R * 2f, R * 0.3f, R * 0.3f, Vary(rng, bract, 0.06f), LeafCut.Lance);
                }
                Bead(b, fc + axis * R * 0.45f, new Vector3(R * 0.6f, R * 0.55f, R * 0.6f), Tone(bract, 0.78f), axis, 0);
            }
        }

        // ---- Crescent-cup liverwort (lunularia_cruciata) ----

        // Lunularia cruciata: overlapping rosettes of flat, bright yellow-green, glossy thallus lobes
        // 5-15 mm wide and 2-5 cm long, forking, with thin wavy margins and no dark midline groove;
        // its mark is the crescent-shaped (half-moon) gemma cup on the upper side, the lip a raised
        // semicircle open toward the lobe tip, full of pale gemmae. Rarely (spring, female plants)
        // a colourless stalk 2-4 cm raises a head of four tubular arms set cross-wise. Uses W5Lobe
        // (plain lobes). `r` = old Moss scale.
        static void AddLunularia(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Shade(rng, L(new Color(1f, 1f, 0.9f)), 0.05f);
            var rim = Color.Lerp(green, new Color(0.55f, 0.6f, 0.35f), 0.4f);
            bool female = rng.NextDouble() < 0.3;
            int rosettes = 3;
            float a0 = Turn(rng);
            for (int i = 0; i < rosettes; i++)
            {
                var c = root + Around(a0 + i * 2.39996f) * r * (i == 0 ? 0f : Range(rng, 0.55f, 0.85f)) + up * 0.004f * r * i;
                int n = rng.Next(3, 5);
                float a = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    var d = Around(a + (k + Range(rng, -0.15f, 0.15f)) * Mathf.PI * 2f / n);
                    float len = r * Range(rng, 0.3f, 0.36f), w = r * Range(rng, 0.32f, 0.38f);
                    var col = Tone(green, Range(rng, 0.94f, 1.06f));
                    W5Lobe(b, rng, c, d, len, w, 1, col, rim, 4, col, false);
                    // crescent gemma cups on the lobe's upper side, behind the fork and on the branches
                    if (rng.NextDouble() < 0.75)
                        W7CrescentCup(b, c + d * len * 0.55f + up * (w * 0.2f), d, w * 0.44f, col);
                    if (rng.NextDouble() < 0.4)
                    {
                        var d2 = Quaternion.AngleAxis((rng.NextDouble() < 0.5 ? -1f : 1f) * 26f, up) * d;
                        W7CrescentCup(b, c + d * len * 0.92f + d2 * len * 0.45f + up * (w * 0.24f), d2, w * 0.34f, col);
                    }
                    if (female && i == 0 && k == 0)
                    {
                        // the cruciate female receptacle: a pale, slender stalk and four short tubular arms
                        var foot = c + d * len * 0.9f + up * w * 0.15f;
                        var head = foot + (up + d * 0.1f).normalized * len * Range(rng, 1.6f, 2.1f);
                        var stalk = Color.Lerp(col, new Color(0.92f, 0.92f, 0.82f), 0.5f);
                        Rod(b, foot, head, w * 0.05f, w * 0.04f, stalk, stalk, false);
                        Bead(b, head, Vector3.one * w * 0.09f, Tone(col, 0.9f), up, 0);
                        float sa = Turn(rng);
                        for (int q = 0; q < 4; q++)
                        {
                            var ad = Around(sa + q * Mathf.PI * 0.5f);
                            Rod(b, head, head + ad * w * 0.32f - up * w * 0.12f, w * 0.06f, w * 0.045f, Tone(col, 0.95f), col, false);
                        }
                    }
                }
            }
        }

        // A half-moon gemma cup at `at` on a thallus heading `dir`: a raised semicircular lip on the
        // side away from the tip, its floor a pale hollow of gemmae, open toward the tip
        static void W7CrescentCup(Builder b, Vector3 at, Vector3 dir, float cr, Color c)
        {
            var up = Vector3.up;
            dir.y = 0f; dir.Normalize();
            var side = new Vector3(-dir.z, 0f, dir.x);
            const int seg = 5;
            var lip = new Vector3[seg + 1]; var foot = new Vector3[seg + 1];
            for (int k = 0; k <= seg; k++)
            {
                float a = Mathf.PI * (0.5f + k / (float)seg); // from +side round the back to -side
                var o = side * Mathf.Sin(a) * -1f + dir * Mathf.Cos(a);
                float h = cr * (0.55f - 0.25f * Mathf.Abs(k / (float)seg - 0.5f) * 2f); // highest at the back
                foot[k] = at + o * cr * 0.85f;
                lip[k] = at + o * cr + up * h;
            }
            var floor = Color.Lerp(c, new Color(0.95f, 1f, 0.55f), 0.5f) * 1.1f;
            for (int k = 0; k < seg; k++)
            {
                b.AddTri(foot[k], lip[k], lip[k + 1], Tone(c, 1.25f), at - up * cr * 0.2f);           // the outer face, catching light
                b.AddTri(foot[k], lip[k + 1], foot[k + 1], Tone(c, 1.2f), at - up * cr * 0.2f);
                b.AddTri(at - dir * cr * 0.1f, foot[k + 1], foot[k], floor, at - up * cr); // the hollow
            }
        }

        // ---- Barinophyton (barinophyton) ----

        // Barinophyton citrulliforme (Late Devonian, Pennsylvania/New York): leafless, smooth axes
        // that fork; the upper part of a fertile axis (~3 mm wide) bends over and bears, spirally at
        // ~7 mm intervals, up to seven slender strobili (4.5-5.5 cm x 0.7-1 cm), each with flattened
        // spore sacs on small bracts packed in two crowded rows along one side, so a fertile tip reads
        // as a curved comb. `s` = old Clubmoss scale.
        static void AddBarinophyton(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var green = Color.Lerp(L(Rhynia), L(Horsetail), 0.4f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.64f, 0.25f);
            int axes = rng.Next(2, 4);
            float a0 = Turn(rng);
            for (int i = 0; i < axes; i++)
            {
                var o = Around(a0 + i * 2.39996f);
                var foot = root + o * s * Range(rng, 0.02f, 0.12f);
                float H = s * Range(rng, 0.8f, 1.1f);
                var c = Vary(rng, green, 0.07f);
                var mid = foot + (Vector3.up + o * 0.12f).normalized * H * 0.55f;
                Rod(b, foot, mid, s * 0.012f, s * 0.011f, c, c, false);
                // one fork; each arm rises, then its fertile tip arches over
                float fa = Turn(rng);
                for (int k = 0; k < 2; k++)
                {
                    var side = Around(fa + k * Mathf.PI);
                    var d1 = (Vector3.up + side * 0.35f).normalized;
                    var p1 = mid + d1 * H * Range(rng, 0.25f, 0.32f);
                    Rod(b, mid, p1, s * 0.01f, s * 0.009f, c, c, false);
                    bool fertile = k == 0 || rng.NextDouble() < 0.5;
                    var d2 = (side * 0.9f + Vector3.up * 0.3f).normalized; // bending over
                    var p2 = p1 + d2 * H * 0.22f;
                    Rod(b, p1, p2, s * 0.009f, s * 0.006f, c, c, false);
                    if (!fertile) continue;
                    // strobili spirally along the bent fertile segment
                    int n = rng.Next(3, 5);
                    for (int m = 0; m < n; m++)
                    {
                        float t = (m + 0.5f) / n;
                        var at = Vector3.Lerp(p1, p2, t);
                        var (u, v) = Across(d2);
                        float ang = m * 2.4f;
                        var out_ = (u * Mathf.Cos(ang) + v * Mathf.Sin(ang));
                        var sd = (out_ * 0.6f + Vector3.down * 0.7f + d2 * 0.3f).normalized; // strobili hang from the bent axis
                        BarinoStrobilus(b, at, sd, s * Range(rng, 0.18f, 0.22f), s, Vary(rng, spor, 0.08f), c);
                    }
                }
            }
        }

        // A slender strobilus from `at` along `dir`: a thin axis with two crowded rows of flattened
        // spore sacs on one side
        static void BarinoStrobilus(Builder b, Vector3 at, Vector3 dir, float len, float s, Color spor, Color axis)
        {
            var end = at + dir * len;
            Rod(b, at, end, s * 0.006f, s * 0.004f, axis, axis, false);
            var (u, v) = Across(dir);
            const int n = 5;
            for (int i = 0; i < n; i++)
            {
                var p = Vector3.Lerp(at, end, 0.15f + 0.85f * i / n);
                for (int r = -1; r <= 1; r += 2)
                {
                    var off = (u * 0.8f + v * (0.5f * r)).normalized;
                    // a flattened sac: a small rhomb standing out from the axis
                    var c0 = p + off * s * 0.004f;
                    var tip = p + off * s * 0.034f + dir * len * 0.07f;
                    var w = Vector3.Cross(off, dir).normalized * s * 0.016f;
                    var mid = (c0 + tip) * 0.5f;
                    Sheet(b, c0, mid + w, tip, Tone(spor, r < 0 ? 1f : 0.9f));
                    Sheet(b, c0, tip, mid - w, Tone(spor, r < 0 ? 0.95f : 0.85f));
                }
            }
        }

        // ---- Bonfire moss (funaria_hygrometrica) ----

        // Funaria hygrometrica: a loose turf of tiny pale-green shoots, bud-like rosettes of broad,
        // pointed, concave leaves only 3-10 mm tall, from which rise crowds of long (2-5 cm), slender,
        // flexuous setae, reddish-orange below and yellow above, hooked over at the top so each
        // pear-shaped, curved, furrowed capsule nods or hangs; capsules green when young, ripening
        // orange-brown with a small paler lid. The setae, 4-8 x the shoots, make the plant's look.
        // `r` = old Moss scale (turf radius).
        static void AddBonfireMoss(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Shade(rng, new Color(0.56f, 0.72f, 0.30f), 0.06f);
            var setaLo = new Color(0.80f, 0.40f, 0.16f);
            var setaHi = new Color(0.92f, 0.80f, 0.36f);
            var ripe = TryColor(plant.fruit, out var fc) ? fc : new Color(0.88f, 0.48f, 0.13f);
            var young = new Color(0.62f, 0.72f, 0.26f);
            float a0 = Turn(rng);
            // the shoots: little leafy buds, crowded in a rough disc
            int ns = rng.Next(20, 26);
            var feet = new Vector3[ns];
            for (int i = 0; i < ns; i++)
            {
                float rad = Mathf.Sqrt((i + 0.5f) / ns) * r * 0.75f;
                var foot = root + Around(a0 + i * 2.39996f) * rad;
                feet[i] = foot;
                float h = r * Range(rng, 0.17f, 0.24f);
                var c = Vary(rng, green, 0.1f);
                float ta = Turn(rng);
                for (int k = 0; k < 5; k++)
                {
                    var d = (Around(ta + k * 1.2566f) * Range(rng, 0.35f, 0.55f) + up).normalized;
                    var side = Vector3.Cross(d, up).normalized * (h * 0.32f);
                    var mid = foot + d * h * 0.45f;
                    Sheet(b, foot, mid + side, foot + d * h, Tone(c, k % 2 == 0 ? 1.05f : 0.95f));
                    Sheet(b, foot, foot + d * h, mid - side, Tone(c, k % 2 == 0 ? 0.98f : 0.9f));
                }
            }
            // the setae and capsules
            int n = rng.Next(16, 22);
            for (int i = 0; i < n; i++)
            {
                var foot = feet[rng.Next(ns)] + up * r * 0.08f;
                float H = r * Range(rng, 0.75f, 1.2f);
                var lean = Around(Turn(rng));
                float sway = Range(rng, 0.08f, 0.3f);
                // a gently curving stalk that hooks over at the top
                var p0 = foot;
                var p1 = foot + (up + lean * sway * 0.5f).normalized * H * 0.45f;
                var p2 = p1 + (up + lean * sway * 1.2f).normalized * H * 0.4f;
                var hook = (lean * Range(rng, 0.9f, 1.4f) + up * Range(rng, 0.1f, 0.6f)).normalized;
                var p3 = p2 + hook * H * 0.13f;
                float rs = r * 0.016f;
                Rod(b, p0, p1, rs * 1.15f, rs, setaLo, setaLo, false);
                Rod(b, p1, p2, rs, rs * 0.9f, Color.Lerp(setaLo, setaHi, 0.6f), setaLo, false);
                Rod(b, p2, p3, rs * 0.9f, rs * 0.8f, setaHi, setaHi, false);
                // the capsule: pear-shaped, nodding below the hook
                var cd = (hook - up * Range(rng, 0.6f, 1.3f)).normalized;
                float cl = r * Range(rng, 0.1f, 0.13f);
                var cap = Vary(rng, Color.Lerp(young, ripe, (float)rng.NextDouble() < 0.6f ? Range(rng, 0.7f, 1f) : Range(rng, 0f, 0.3f)), 0.06f);
                Bead(b, p3 + cd * cl * 0.55f, new Vector3(cl * 0.32f, cl * 0.55f, cl * 0.32f), cap, cd, 0);
                Bead(b, p3 + cd * cl * 1.05f, new Vector3(cl * 0.2f, cl * 0.12f, cl * 0.2f), Tone(cap, 0.75f), cd, 0); // the lid / mouth
            }
        }


        // ---- Sphenophyllum (sphenophyllum) ----

        // Sphenophyllum emarginatum: a slender, scrambling sphenopsid. Thin (2-5 mm) jointed, ribbed
        // stems lean and sprawl, branching at the nodes; every node bears a whorl of six wedge-shaped
        // leaves ~1-1.5 cm long, narrow at the base and broad, truncate and finely toothed or notched
        // at the tip, so each whorl reads as a little six-parted star or hexagonal rosette about as wide
        // as an internode is long. Slender cones (Bowmanites) end some branch tips. `s` = old Horsetail scale.
        static void AddSphenophyllum(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.40f, 0.58f, 0.26f), 0.06f);
            var stem = Color.Lerp(leaf, new Color(0.42f, 0.40f, 0.22f), 0.45f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.68f, 0.27f);
            float a0 = Turn(rng);
            int stems = rng.Next(2, 4);
            for (int i = 0; i < stems; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                var dir = (az * Range(rng, 0.35f, 0.7f) + up).normalized;
                W7SphenoShoot(b, rng, root + az * s * 0.02f, dir, s * Range(rng, 0.11f, 0.13f), rng.Next(5, 7), 1, s, leaf, stem, cone);
            }
        }

        // One leaning shoot from `foot` along `dir`, `nodes` internodes of `seg`, a leaf whorl at every
        // node, arching down a little toward the tip; with depth > 0 a few nodes put out a shorter
        // side branch. Some tips end in a slender cone.
        static void W7SphenoShoot(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float seg, int nodes, int depth, float s,
                                  Color leaf, Color stem, Color cone)
        {
            var up = Vector3.up;
            var p = foot;
            var d = dir;
            var flat = new Vector3(dir.x, 0f, dir.z).normalized;
            for (int k = 0; k < nodes; k++)
            {
                // sag toward the horizontal as the shoot grows out, then a little uplift at the tip
                d = (d + flat * 0.1f - up * (k > nodes - 2 ? -0.1f : 0.03f)).normalized;
                var q = p + d * seg * Range(rng, 0.9f, 1.1f);
                Rod(b, p, q, s * 0.006f, s * 0.005f, stem, Tone(stem, 0.8f), false);
                W7SphenoWhorl(b, rng, q, d, seg * Range(rng, 0.72f, 0.82f) * (1f - 0.2f * k / nodes), Vary(rng, leaf, 0.07f), k * 0.5f);
                if (depth > 0 && k >= 1 && k < nodes - 1 && rng.NextDouble() < 0.3)
                {
                    var side = Vector3.Cross(d, up).normalized * (rng.NextDouble() < 0.5 ? -1f : 1f);
                    var bd = (d * 0.6f + side + up * 0.25f).normalized;
                    W7SphenoShoot(b, rng, q, bd, seg * 0.85f, rng.Next(2, 4), depth - 1, s, leaf, stem, cone);
                }
                p = q;
            }
            if (rng.NextDouble() < 0.6)
            {
                var cd = (d + up * 0.8f).normalized;
                Rod(b, p, p + cd * seg * 0.25f, s * 0.004f, s * 0.004f, stem, stem, false);
                Bead(b, p + cd * seg * 1.05f, new Vector3(seg * 0.13f, seg * 0.8f, seg * 0.13f), Vary(rng, cone, 0.06f), cd, 0);
            }
        }

        // A whorl of six wedge-shaped leaves round the stem at `at` (axis `ax`), each `len` long: a narrow
        // foot widening to a broad, notched tip; spread nearly flat, ascending a little
        static void W7SphenoWhorl(Builder b, System.Random rng, Vector3 at, Vector3 ax, float len, Color c, float spin)
        {
            var (u, v) = Across(ax);
            for (int k = 0; k < 6; k++)
            {
                float a = spin + k * Mathf.PI / 3f;
                var d = (u * Mathf.Cos(a) + v * Mathf.Sin(a) + ax * 0.18f).normalized;
                var w = Vector3.Cross(ax, d).normalized;
                var tipL = at + d * len + w * len * 0.48f;
                var tipR = at + d * len - w * len * 0.48f;
                var notch = at + d * len * 0.9f;
                var col = Tone(c, k % 2 == 0 ? 1.04f : 0.95f);
                Sheet(b, at + w * len * 0.04f, tipL, notch, col);
                Sheet(b, at - w * len * 0.04f, notch, tipR, Tone(col, 0.97f));
            }
        }

        // ---- Microcoleus soil crust (microcoleus_vaginatus) ----

        // Microcoleus vaginatus builds biological soil crust: a dark (scytonemin) skin a few mm to
        // cm thick binding the top of the soil, cracked into polygonal plates (5-30 cm) with paler,
        // reddish-tan soil showing in the cracks; the plate tops rough, rugose to pinnacled (frost-
        // heaved crusts to 15 cm). Drawn as a patch of low, raised polygon plates on a jittered hex
        // grid, their sides pale soil, tops dark and studded with small pinnacles. `r` = patch radius.
        static void AddSoilCrust(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var dark = TryColor(plant.tint, out var tc) ? Color.Lerp(tc, new Color(0.16f, 0.13f, 0.10f), 0.55f) : new Color(0.22f, 0.20f, 0.14f);
            var soil = new Color(0.66f, 0.50f, 0.36f);
            float d = r * 0.62f; // plate spacing
            float a0 = Turn(rng);
            var cells = new List<Vector3> { root };
            for (int k = 0; k < 6; k++) cells.Add(root + Around(a0 + k * Mathf.PI / 3f) * d);
            for (int k = 0; k < 6; k++) if (rng.NextDouble() < 0.8) cells.Add(root + Around(a0 + (k + 0.5f) * Mathf.PI / 3f) * d * 1.73f);
            foreach (var c0 in cells)
            {
                var c = c0 + new Vector3(Range(rng, -0.08f, 0.08f), 0f, Range(rng, -0.08f, 0.08f)) * d;
                float h = d * Range(rng, 0.04f, 0.07f);
                const int n = 7;
                var rim = Ring(rng, c, d * 0.53f, n, 0.1f);
                var top = c + up * h * 1.25f;
                var col = Vary(rng, dark, 0.12f);
                for (int k = 0; k < n; k++)
                {
                    var p = rim[k]; var q = rim[(k + 1) % n];
                    var pt = Vector3.Lerp(p, c, 0.1f) + up * h; var qt = Vector3.Lerp(q, c, 0.1f) + up * h;
                    b.AddTri(top, pt, qt, Tone(col, Range(rng, 0.88f, 1.1f)), c - up);
                    b.AddQuad(p, q, qt, pt, Color.Lerp(soil, col, 0.45f), c + up * h * 0.5f); // the crack wall
                }
                // pinnacles: small dark knobs on the plate
                int pins = rng.Next(3, 6);
                for (int i = 0; i < pins; i++)
                {
                    var at = c + Around(Turn(rng)) * d * Range(rng, 0.05f, 0.3f) + up * h * 1.1f;
                    float pr = d * Range(rng, 0.08f, 0.13f), ph = d * Range(rng, 0.05f, 0.09f);
                    var t = at + up * ph + Around(Turn(rng)) * pr * 0.3f;
                    float pa = Turn(rng);
                    var b0 = at + Around(pa) * pr; var b1 = at + Around(pa + 2.09f) * pr; var b2 = at + Around(pa + 4.19f) * pr;
                    var pc = Tone(col, Range(rng, 0.7f, 0.95f));
                    b.AddTri(b0, b1, t, pc, at); b.AddTri(b1, b2, t, Tone(pc, 1.1f), at); b.AddTri(b2, b0, t, Tone(pc, 0.9f), at);
                }
            }
        }

        // ---- Heather (calluna) ----

        // Calluna vulgaris: a low, rounded, densely twiggy evergreen dwarf shrub 20-60 cm tall and
        // about as wide (old plants open in the middle). Countless wiry, upright, brown twigs are
        // clothed in tiny scale-like, overlapping dark green leaves, so the foliage is a fine-textured
        // mass; in late summer the top 5-15 cm of most twigs is a dense one-sided spike of small
        // mauve-pink bell flowers, turning the whole dome purple-pink. Each twig is drawn as a wiry
        // rod with a crossed pair of fringed green sprays and a crossed pair of pink spikes on top.
        // `s` = old Shrub scale.
        static void AddHeather(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var wood = TryColor(plant.accent, out var ac) ? ac : new Color(0.35f, 0.27f, 0.21f);
            var leaf = Shade(rng, new Color(0.22f, 0.34f, 0.18f), 0.06f);
            var bloom = TryColor(plant.blossom, out var bc) ? bc : new Color(0.75f, 0.5f, 0.82f);
            bool flowering = showCones || rng.NextDouble() < 0.8;
            float H = s * Range(rng, 0.9f, 1.1f), R = H * Range(rng, 0.85f, 1.05f);
            float a0 = Turn(rng);
            // the dense dark inner mass of older shoots
            Bead(b, root + up * H * 0.25f, new Vector3(R * 0.6f, H * 0.45f, R * 0.6f), flowering ? Color.Lerp(Tone(leaf, 0.8f), bloom, 0.3f) : Tone(leaf, 0.8f), up, 1);
            // the outer twigs: their tips spread evenly over the dome, each pointing out along the dome's normal
            int n = rng.Next(56, 64);
            for (int i = 0; i < n; i++)
            {
                float y = 0.12f + 0.86f * Mathf.Sqrt((i + 0.5f) / n), xz = Mathf.Sqrt(1f - y * y);
                var o = Around(a0 + i * 2.39996f);
                var nrm = (o * xz / R + up * y / H).normalized; // the dome's normal
                var tip = root + o * xz * R * Range(rng, 0.92f, 1.06f) + up * (y * H * Range(rng, 0.9f, 1.05f));
                float h = H * Range(rng, 0.38f, 0.5f);
                var foot = tip - (nrm * 0.75f + up * 0.25f).normalized * h;
                if (i % 4 == 0) Rod(b, root + o * R * 0.1f, foot, H * 0.014f, H * 0.009f, wood, wood, false);
                var c = Vary(rng, leaf, 0.1f);
                bool fl = flowering && y > 0.25f && rng.NextDouble() < 0.9;
                var dir = (tip - foot).normalized;
                W7Spray(b, foot, fl ? Vector3.Lerp(foot, tip, 0.65f) : tip, H * 0.08f, Turn(rng), c, Tone(c, 0.85f));
                if (fl) W7Spray(b, Vector3.Lerp(foot, tip, 0.5f), tip + dir * h * 0.15f, H * 0.065f, Turn(rng), Vary(rng, bloom * 1.12f, 0.08f), Tone(bloom, 0.9f));
            }
        }

        // A crossed pair of fringed, spindle-shaped sprays from `a` to `b2`, `w` at the widest: reads
        // as a twig densely clothed in tiny leaves or flowers from any side
        static void W7Spray(Builder b, Vector3 a, Vector3 b2, float w, float spin, Color c, Color dark)
        {
            var ax = b2 - a;
            var (u, v) = Across(ax.normalized);
            for (int k = 0; k < 2; k++)
            {
                float ang = spin + k * 1.5708f;
                var s = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                var m1 = a + ax * 0.35f; var m2 = a + ax * 0.7f;
                Sheet(b, a, m1 + s * w, b2, k == 0 ? c : Tone(c, 0.94f));
                Sheet(b, m1 + s * w * 0.4f, m2 - s * w, b2, Tone(c, 1.05f)); // a fringed, zig-zag outline
                Sheet(b, a, b2, m1 - s * w * 0.6f, k == 0 ? dark : Tone(dark, 1.06f));
            }
        }


        // ---- Star jelly (nostoc_commune) ----

        // Nostoc commune: colonies of a gelatinous, rubbery sheet 1-10 cm (to 20) across lying loose on
        // bare soil and gravel, swollen when wet into crinkled, folded, ear- or lettuce-like lobes with
        // wavy upturned margins, olive-green to olive-brown, darker and blackish at the edges; dry, they
        // shrink to thin black flakes. Drawn wet: a cluster of ruffled lobes round a heaped centre, plus a
        // few small loose fragments. `r` = colony radius.
        static void AddStarJelly(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var olive = TryColor(plant.tint, out var tc) ? Color.Lerp(tc, new Color(0.40f, 0.44f, 0.16f), 0.4f) : new Color(0.40f, 0.44f, 0.16f);
            olive = Shade(rng, olive, 0.08f);
            int lobes = rng.Next(4, 7);
            float a0 = Turn(rng);
            for (int i = 0; i < lobes; i++)
            {
                var dir = Around(a0 + i * Mathf.PI * 2f / lobes + Range(rng, -0.3f, 0.3f));
                var foot = root + dir * r * Range(rng, 0.05f, 0.25f);
                W8JellyLobe(b, rng, foot, dir, r * Range(rng, 0.6f, 0.95f), Range(rng, 2.2f, 2.9f), Vary(rng, olive, 0.1f));
            }
            // the heaped, folded centre: a swollen mound with 2-4 ear-like folds standing up from it
            Bead(b, root + Vector3.up * r * 0.08f, new Vector3(r * 0.42f, r * 0.2f, r * 0.36f), Tone(olive, 0.9f), Vector3.up, 1);
            for (int i = 0, n = rng.Next(5, 8); i < n; i++)
            {
                var d = Around(a0 + 0.5f + i * 2.39996f);
                W8JellyLobe(b, rng, root + d * r * (i < 3 ? 0.08f : Range(rng, 0.3f, 0.6f)) + Vector3.up * r * (i < 3 ? 0.1f : 0.04f), d, r * Range(rng, 0.32f, 0.45f), Range(rng, 1.4f, 2f), Vary(rng, Tone(olive, 1.08f), 0.08f), Range(rng, 3.5f, 5f));
            }
            // loose fragments round the colony
            for (int i = 0, n = rng.Next(1, 4); i < n; i++)
            {
                var at = root + Around(Turn(rng)) * r * Range(rng, 1.2f, 1.8f);
                W8JellyLobe(b, rng, at, Around(Turn(rng)), r * Range(rng, 0.2f, 0.32f), Range(rng, 3.5f, 5f), Vary(rng, olive, 0.12f), 0.4f);
            }
        }

        // One crinkled jelly lobe: a fan from `foot` over `span` radians round `dir`, rising from the
        // ground to a wavy, upturned, darker margin `len` out.
        static void W8JellyLobe(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float span, Color c, float lift = 1f)
        {
            var up = Vector3.up;
            float ad = Mathf.Atan2(dir.x, dir.z);
            const int seg = 9;
            float freq = Range(rng, 1.1f, 1.6f), ph = Turn(rng), amp = Range(rng, 0.05f, 0.09f);
            var edge = Color.Lerp(c, new Color(0.18f, 0.16f, 0.07f), 0.45f);
            Vector3 P(int k, float t)
            {
                float a = ad + (k / (float)seg - 0.5f) * span;
                float w = Mathf.Sin(k * freq + ph);
                float rr = len * t * (1f + 0.06f * w * t);
                return foot + Around(a) * rr + up * len * (0.05f + (0.06f * t + t * t * (0.05f + amp * w)) * lift);
            }
            for (int k = 0; k < seg; k++)
            {
                var c0 = P(k, 0f); var m0 = P(k, 0.55f); var m1 = P(k + 1, 0.55f); var e0 = P(k, 1f); var e1 = P(k + 1, 1f);
                var col = Tone(c, k % 2 == 0 ? 1.05f : 0.92f); // the folds catch the light
                Sheet(b, c0, m0, m1, col);
                Sheet(b, m0, e0, e1, Color.Lerp(col, edge, 0.5f));
                Sheet(b, m0, e1, m1, Color.Lerp(col, edge, 0.3f));
            }
        }

        // ---- Dandelion (taraxacum_officinale) ----

        // Taraxacum officinale: a flat basal rosette of 5-25 cm, runcinate leaves (deep, backward-
        // pointing triangular lobes, a large triangular end lobe, a pale midrib) and several leafless,
        // hollow, pale or reddish scapes 5-40 cm, each with one head 2-5 cm across that is all ligules
        // (no disc): a dense golden pompon over a cup of green bracts, the outer ones bent back. Closed
        // buds nod; ripe heads become the white seed "clock" (a sphere 3-4 cm) on a taller scape.
        // `s` = size * m (Flower form scale).
        static void AddDandelion(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.32f, 0.54f, 0.20f), 0.06f);
            var rib = new Color(0.62f, 0.70f, 0.40f);
            var scape = Color.Lerp(new Color(0.55f, 0.62f, 0.30f), new Color(0.55f, 0.35f, 0.28f), Range(rng, 0f, 0.5f));
            var gold = TryColor(plant.blossom, out var bc) ? bc : new Color(0.96f, 0.80f, 0.12f);
            float H = s * Range(rng, 0.2f, 0.26f);
            float a0 = Turn(rng);
            int nl = rng.Next(7, 11);
            for (int i = 0; i < nl; i++)
            {
                var d = Around(a0 + i * 2.39996f + Range(rng, -0.1f, 0.1f));
                W8RuncinateLeaf(b, rng, root + up * H * 0.01f, d, H * Range(rng, 0.5f, 0.8f), Range(rng, 0.12f, 0.4f), Vary(rng, leaf, 0.07f), rib);
            }
            int heads = rng.Next(2, 5);
            for (int i = 0; i < heads; i++)
            {
                int stage = i == 0 ? 0 : rng.NextDouble() < 0.55 ? 0 : rng.NextDouble() < 0.5 ? 1 : 2; // flower, bud, clock
                float h = H * (stage == 2 ? Range(rng, 1.1f, 1.35f) : stage == 1 ? Range(rng, 0.45f, 0.7f) : Range(rng, 0.75f, 1f));
                var lean = Around(a0 + 0.7f + i * 2.2f) * Range(rng, 0.12f, 0.3f);
                var foot = root + lean * H * 0.05f;
                var mid = foot + (up + lean * 0.6f).normalized * h * 0.55f;
                var top = mid + (up + lean * (stage == 1 ? 2.2f : 0.9f)).normalized * h * 0.45f;
                Rod(b, foot, mid, H * 0.012f, H * 0.011f, scape, scape, false);
                Rod(b, mid, top, H * 0.011f, H * 0.01f, scape, scape, false);
                var dir = (top - mid).normalized;
                if (stage == 0) W8DandelionHead(b, rng, top, H * Range(rng, 0.12f, 0.15f), gold);
                else if (stage == 1)
                {
                    Bead(b, top + dir * H * 0.025f, new Vector3(H * 0.022f, H * 0.04f, H * 0.022f), new Color(0.34f, 0.50f, 0.20f), dir, 0);
                    Bead(b, top + dir * H * 0.058f, Vector3.one * H * 0.012f, Tone(gold, 0.9f), dir, 0);
                }
                else
                {
                    float cr = H * Range(rng, 0.15f, 0.18f);
                    Bead(b, top + up * cr * 0.95f, Vector3.one * cr, new Color(0.95f, 0.95f, 0.91f), up, 1);
                    Bead(b, top + up * cr * 0.1f, new Vector3(cr * 0.2f, cr * 0.15f, cr * 0.2f), new Color(0.50f, 0.42f, 0.28f), up, 0); // the bare receptacle
                }
            }
        }

        // A runcinate dandelion leaf lying out along `d` from `foot`, its tip `rise` radians up: a
        // narrow winged midrib with 4-5 pairs of backward-pointing triangular lobes and a big end lobe.
        static void W8RuncinateLeaf(Builder b, System.Random rng, Vector3 foot, Vector3 d, float L, float rise, Color c, Color rib)
        {
            var up = Vector3.up;
            var dir = (d * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
            var lat = Vector3.Cross(up, d).normalized;
            Vector3 M(float t) => foot + dir * L * t - up * L * 0.12f * t * t * Mathf.Cos(rise); // arching down to the tip
            float wing = L * 0.06f;
            const int seg = 5;
            for (int i = 0; i < seg; i++)
            {
                float t0 = i * 0.78f / seg, t1 = (i + 1) * 0.78f / seg;
                var p0 = M(t0); var p1 = M(t1);
                for (int k = -1; k <= 1; k += 2)
                {
                    var side = lat * k;
                    Sheet(b, p0, p1, p1 + side * wing, Tone(c, 0.97f));
                    Sheet(b, p0, p1 + side * wing, p0 + side * wing, Tone(c, 0.97f));
                    if (i == 0) continue;
                    // a lobe: wide where it joins the wing, its point aimed out and back toward the base
                    float lw = L * (0.07f + 0.03f * i) * Range(rng, 0.85f, 1.15f);
                    var tip = M(t0 + 0.03f) + side * (wing + lw) - dir * L * 0.035f;
                    Sheet(b, p0 + side * wing, p1 + side * wing, tip, Vary(rng, c, 0.05f));
                }
            }
            // the big triangular end lobe
            var e0 = M(0.78f); var tipE = M(1f);
            for (int k = -1; k <= 1; k += 2)
            {
                var corner = M(0.8f) + lat * k * L * 0.14f - dir * L * 0.03f;
                Sheet(b, e0, corner, tipE, Tone(c, k < 0 ? 1.03f : 0.96f));
            }
            Rod(b, foot, M(0.85f), L * 0.012f, L * 0.006f, rib, rib, false); // the pale midrib
        }

        // An open dandelion head facing up: green bract cup (outer bracts bent back) under a dense,
        // domed pompon of golden ligules in three rings.
        static void W8DandelionHead(Builder b, System.Random rng, Vector3 at, float r, Color gold)
        {
            var up = Vector3.up;
            var green = new Color(0.30f, 0.46f, 0.18f);
            Bead(b, at + up * r * 0.12f, new Vector3(r * 0.32f, r * 0.25f, r * 0.32f), green, up, 0);
            float spin = Turn(rng);
            for (int k = 0; k < 8; k++) // reflexed outer bracts
            {
                var d = Around(spin + k * Mathf.PI / 4f);
                Sheet(b, at + up * r * 0.2f + d * r * 0.2f, at + up * r * 0.2f + d * r * 0.28f + Vector3.Cross(up, d) * r * 0.08f, at + d * r * 0.42f - up * r * 0.15f, green);
            }
            var c0 = at + up * r * 0.32f;
            for (int ring = 0; ring < 3; ring++)
            {
                int n = 16 - ring * 4;
                float len = r * (1f - ring * 0.27f), lift = r * (0.12f + ring * 0.26f);
                var col = Color.Lerp(gold, new Color(0.95f, 0.62f, 0.08f), ring * 0.22f);
                for (int k = 0; k < n; k++)
                {
                    float a = spin + (k + ring * 0.5f) * Mathf.PI * 2f / n;
                    var d = Around(a); var w = Vector3.Cross(up, d) * len * 0.21f;
                    var p = c0 + up * lift * 0.5f;
                    var tip = c0 + d * len + up * lift;
                    Sheet(b, p + w * 0.5f, tip + w, tip - w, Vary(rng, col, 0.05f));
                }
            }
            Bead(b, c0 + up * r * 0.42f, new Vector3(r * 0.36f, r * 0.2f, r * 0.36f), Tone(gold, 0.92f), up, 0);
        }

        // ---- Field scabious (knautia_arvensis) ----

        // Knautia arvensis: a perennial 30-100 cm tall. A basal rosette of grey-green, hairy leaves,
        // undivided to deeply pinnatifid (lyrate); erect, bristly stems with a few pairs of opposite,
        // pinnately cut leaves, forking above into long, bare peduncles, each ending in one flat,
        // pincushion-like head 3-4 cm across of lilac-blue florets, the outer ones larger, 4-lobed and
        // spreading in a ring, the inner ones small and crowded in a low dome studded with pale
        // anthers. A few heads are still green buds. `s` = size * m (Flower form scale).
        static void AddFieldScabious(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.33f, 0.45f, 0.26f), 0.05f);
            var stem = new Color(0.38f, 0.48f, 0.28f);
            var petal = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.66f, 0.56f, 0.82f)) * 1.1f;
            float H = s * Range(rng, 0.28f, 0.34f);
            float a0 = Turn(rng);
            // the basal rosette: lyrate, pinnately cut leaves
            int nl = rng.Next(6, 9);
            for (int i = 0; i < nl; i++)
            {
                var d = (Around(a0 + i * 2.39996f) + up * Range(rng, 0.2f, 0.5f)).normalized;
                var face = Vector3.Cross(d, Vector3.Cross(up, d)).normalized; if (face.y < 0f) face = -face;
                GPinna(b, root + up * 0.004f * s, d, face, H * Range(rng, 0.26f, 0.34f), 3, 0.2f, false, Vary(rng, leaf, 0.06f));
            }
            int stems = rng.Next(2, 4);
            for (int i = 0; i < stems; i++)
            {
                var lean = (up + Around(a0 + 1f + i * 2.1f) * Range(rng, 0.05f, 0.18f)).normalized;
                float h = H * (i == 0 ? 1f : Range(rng, 0.75f, 0.92f));
                var fork = root + lean * h * Range(rng, 0.5f, 0.6f);
                Rod(b, root, fork, s * 0.0032f, s * 0.0027f, stem, stem, false);
                // a pair of opposite, pinnately cut stem leaves
                {
                    var at = Vector3.Lerp(root, fork, Range(rng, 0.4f, 0.6f));
                    var o = Around(Turn(rng));
                    for (int k = -1; k <= 1; k += 2)
                    {
                        var d = (o * k + up * 0.7f).normalized;
                        var face = Vector3.Cross(d, Vector3.Cross(up, d)).normalized; if (face.y < 0f) face = -face;
                        GPinna(b, at, d, face, H * Range(rng, 0.15f, 0.2f), 3, 0.24f, false, Vary(rng, leaf, 0.06f));
                    }
                }
                // the peduncles: long, bare, forking from a pair of small bracts, one head each
                int heads = rng.Next(2, 4);
                float pa = Turn(rng);
                for (int k = 0; k < heads; k++)
                {
                    var d = (up * (k == 0 ? 1f : 0.85f) + Around(pa + k * 2.3f) * (k == 0 ? 0.06f : Range(rng, 0.3f, 0.45f))).normalized;
                    float pl = (root.y + h - fork.y) * (k == 0 ? 1f : Range(rng, 0.72f, 0.95f));
                    var head = fork + d * pl;
                    Rod(b, fork, head, s * 0.0025f, s * 0.002f, stem, stem, false);
                    W7ScabiousHead(b, rng, head, (d + up * 2f).normalized, H * Range(rng, 0.068f, 0.078f), rng.NextDouble() < 0.82, petal, leaf);
                }
            }
        }

        // One flat scabious head at `at` facing `n`, radius r: a ring of large, 4-lobed outer florets,
        // a low dome of small inner florets with pale anthers; or (open false) a green, bristly bud
        static void W7ScabiousHead(Builder b, System.Random rng, Vector3 at, Vector3 n, float r, bool open, Color petal, Color green)
        {
            if (!open) { Bead(b, at + n * r * 0.3f, new Vector3(r * 0.45f, r * 0.4f, r * 0.45f), Tone(green, 1.1f), n, 0); return; }
            var (u, v) = Across(n);
            var c0 = at + n * r * 0.1f;
            int outer = 14;
            float spin = Turn(rng);
            for (int k = 0; k < outer; k++)
            {
                float a = spin + k * Mathf.PI * 2f / outer;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var w = u * Mathf.Cos(a + 1.5708f) + v * Mathf.Sin(a + 1.5708f);
                var foot = c0 + d * r * 0.4f;
                var tipL = c0 + d * r * 1.02f + w * r * 0.24f - n * r * 0.06f;
                var tipR = c0 + d * r * 1.02f - w * r * 0.24f - n * r * 0.06f;
                var notch = c0 + d * r * 0.9f - n * r * 0.04f;
                var col = Vary(rng, petal, 0.05f);
                Sheet(b, foot - w * r * 0.1f, tipL, notch, col);
                Sheet(b, foot + w * r * 0.1f, notch, tipR, Tone(col, 0.95f));
            }
            Bead(b, c0 + n * r * 0.12f, new Vector3(r * 0.62f, r * 0.28f, r * 0.62f), Tone(petal, 0.95f), n, 0);
            // the pincushion: a paler, pinkish-white crown of inner florets and anthers
            Bead(b, c0 + n * r * 0.3f, new Vector3(r * 0.36f, r * 0.2f, r * 0.36f), Color.Lerp(petal, new Color(0.95f, 0.88f, 0.95f), 0.55f), n, 0);
        }


        // ---- Anomozamites (anomozamites) ----

        // Anomozamites leaves on a Wielandiella-type plant (Nathorst 1909, Rhaetian of Scania): a slender,
        // repeatedly forking bennettitalean shrub; at every fork a small, stalked "flower" (a cup of
        // narrow bracts round a seed cone) sits between the two branches, and a tuft of narrow, linear,
        // ascending pinnate leaves; Anomozamites blades are cut to the rachis into short, square-ended
        // segments of unequal width (the "irregular Zamites"), so each leaf reads as a narrow comb.
        // `s` = old Bennettitalean scale.
        static void AddAnomozamites(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = new Color(0.40f, 0.33f, 0.24f);
            var leaf = L(Shade(rng, new Color(0.30f, 0.46f, 0.22f), 0.05f));
            var bract = TryColor(plant.blossom, out var bc) ? bc : new Color(0.91f, 0.78f, 0.56f);
            bool flowers = showCones || rng.NextDouble() < 0.7;
            float H = s * Range(rng, 0.16f, 0.2f);
            var top = root + (up + Around(Turn(rng)) * 0.08f).normalized * H * 0.38f;
            Rod(b, root, top, H * 0.035f, H * 0.028f, bark, bark, false);
            W7WielFork(b, rng, top, up, H * 0.3f, H * 0.026f, 2, H, Turn(rng), bark, leaf, bract, flowers);
        }

        static void W7WielFork(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float r, int depth, float H, float spin,
                               Color bark, Color leaf, Color bract, bool flowers)
        {
            var up = Vector3.up;
            // the leaf tuft at the node
            int nl = depth == 0 ? rng.Next(7, 10) : rng.Next(3, 5);
            for (int i = 0; i < nl; i++)
            {
                var az = Around(spin + i * 2.39996f);
                var d = (az * Range(rng, 0.25f, 0.5f) + up + dir * 0.5f).normalized;
                W7AnomoLeaf(b, rng, at, d, H * Range(rng, 0.36f, 0.46f) * (depth == 0 ? 1f : 0.8f), Vary(rng, leaf, 0.07f));
            }
            if (depth == 0)
            {
                if (flowers && rng.NextDouble() < 0.35) W7WielFlower(b, rng, at, (dir + up).normalized, H, bark, bract);
                return;
            }
            // the flower in the fork, then the two branches
            if (flowers) W7WielFlower(b, rng, at, (dir + up * 0.5f).normalized, H, bark, bract);
            var side = Around(spin + 1.3f);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * k * 1.1f).normalized;
                var to = at + d * len * Range(rng, 0.85f, 1.1f);
                Rod(b, at, to, r, r * 0.8f, bark, bark, false);
                W7WielFork(b, rng, to, d, len * 0.78f, r * 0.75f, depth - 1, H, spin + 1.6f * k, bark, leaf, bract, flowers);
            }
        }

        // The small bennettitalean "flower": a short stalk, a cup of ~8 narrow bracts round an ovoid cone
        static void W7WielFlower(Builder b, System.Random rng, Vector3 at, Vector3 dir, float H, Color stalk, Color bract)
        {
            var c = at + dir * H * 0.05f;
            Rod(b, at, c, H * 0.008f, H * 0.007f, stalk, stalk, false);
            float R = H * 0.032f;
            var (u, v) = Across(dir);
            for (int k = 0; k < 8; k++)
            {
                float a = k * Mathf.PI * 0.25f;
                var rad = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var w = Vector3.Cross(dir, rad).normalized * R * 0.22f;
                var tip = c + (rad * 0.55f + dir).normalized * R * 2.2f;
                Sheet(b, c - w, c + w, tip, Vary(rng, bract, 0.06f));
            }
            Bead(b, c + dir * R * 0.7f, new Vector3(R * 0.6f, R * 0.9f, R * 0.6f), Tone(bract, 0.8f), dir, 0);
        }

        // An Anomozamites leaf: a narrow, linear blade from `foot` along `dir`, bending outward a little,
        // cut into short, square-ended segments of unequal width each side of the rachis
        static void W7AnomoLeaf(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, Color c)
        {
            var up = Vector3.up;
            var side = Vector3.Cross(dir, up); side = side.sqrMagnitude < 1e-6f ? Vector3.right : side.normalized;
            var face = Vector3.Cross(side, dir).normalized;
            var bend = Vector3.ProjectOnPlane(dir, up).normalized * 0.12f - up * 0.06f;
            Vector3 P(float t) => foot + dir * (len * t) + bend * (len * t * t);
            float w = len * 0.065f;
            float t0 = 0.12f;
            Rod(b, P(0f), P(t0), len * 0.012f, len * 0.01f, Tone(c, 0.85f), c, false);
            int segs = 8;
            for (int i = 0; i < segs && t0 < 0.98f; i++)
            {
                float sl = Range(rng, 0.08f, 0.16f); // unequal segment widths
                float t1 = Mathf.Min(1f, t0 + sl);
                float ww = w * (1f - 0.45f * t0 * t0);
                var a0 = P(t0 + 0.012f); var a1 = P(t1 - 0.012f);
                var col = Tone(c, i % 2 == 0 ? 1.04f : 0.95f);
                // one segment pair: a square-ended strip across the rachis
                Sheet(b, a0 - side * ww, a0 + side * ww, a1 + side * ww - face * ww * 0.15f, col);
                Sheet(b, a0 - side * ww, a1 + side * ww - face * ww * 0.15f, a1 - side * ww - face * ww * 0.15f, Tone(col, 0.97f));
                t0 = t1;
            }
        }

        // ---- Rhododendron (rhododendron) ----

        // Rhododendron (R. ponticum / catawbiense type, tools/dossiers/plants/rhododendron.md): a broad,
        // dense, dome-shaped evergreen shrub 1.5-4 m tall and as wide or wider, many crooked grey-brown
        // stems forking from the base; leathery, dark glossy elliptic leaves 6-18 cm held in whorl-like
        // rosettes at the shoot tips (older ones drooping); in late spring each tip carries a rounded
        // truss 10-15 cm across of 8-15 funnel-shaped mauve-pink flowers sitting on its rosette.
        // `r` = old Shrub scale.
        static void AddRhododendron(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = Shade(rng, new Color(0.42f, 0.38f, 0.33f));
            var leaf = Tone(L(new Color(0.22f, 0.40f, 0.17f)), Range(rng, 0.95f, 1.08f));
            var pink = TryColor(plant.blossom, out var bc) ? bc : new Color(0.80f, 0.45f, 0.72f);
            float bloom = Range(rng, 0.65f, 0.9f); // share of tips in flower
            float a0 = Turn(rng);
            void Tip(Vector3 at, Vector3 dir)
            {
                // the leaf rosette: 6-8 leaves spreading round the tip, the lower ones drooping
                float sp = Turn(rng);
                int n = rng.Next(5, 8);
                for (int k = 0; k < n; k++)
                {
                    var d = (Around(sp + k * Mathf.PI * 2f / n) + up * Range(rng, -0.35f, 0.3f) + dir * 0.35f).normalized;
                    Blade(b, at, d, r * Range(rng, 0.45f, 0.55f), r * 0.16f, r * 0.07f, Vary(rng, leaf, 0.07f), LeafCut.Ovate);
                }
                if (rng.NextDouble() > bloom) { Bead(b, at + up * r * 0.03f, new Vector3(r * 0.025f, r * 0.045f, r * 0.025f), Tone(leaf, 1.3f), up, 0); return; }
                // the truss: a dome of funnel flowers facing out from its centre
                var c = at + up * r * 0.09f;
                float R = r * Range(rng, 0.24f, 0.28f);
                int m = rng.Next(7, 10);
                for (int k = 0; k < m; k++)
                {
                    float t = (k + 0.5f) / m;
                    var o = (Around(k * 2.39996f + sp) * Mathf.Sqrt(1f - t * t * 0.6f) + up * (0.25f + t * 0.75f)).normalized;
                    var col = Vary(rng, pink * 1.12f, 0.06f);
                    W4Flower5(b, c + o * R * 0.7f, (o + up * 0.6f).normalized, R * 0.55f, Turn(rng), col);
                }
            }
            // a dense dome: a dark core hides the inside, crooked stems fork out to ~20 tips set on
            // the dome's surface (wider than tall), each with its leaf rosette and truss
            float W = r * Range(rng, 1.9f, 2.3f), Hh = r * Range(rng, 1.3f, 1.55f);
            Bead(b, root + up * Hh * 0.36f, new Vector3(W * 0.72f, Hh * 0.42f, W * 0.72f), Tone(leaf, 0.8f), up, 1);
            int stems = rng.Next(5, 7), tips = rng.Next(20, 25);
            var forks = new Vector3[stems];
            for (int i = 0; i < stems; i++)
            {
                var d = Around(a0 + i * 6.283f / stems + Range(rng, -0.3f, 0.3f));
                var f = root + d * W * Range(rng, 0.3f, 0.45f) + up * Hh * Range(rng, 0.3f, 0.45f);
                AddLimb(b, root + d * r * 0.05f, Vector3.Lerp(root, f, 0.5f) + Around(Turn(rng)) * r * 0.08f, r * 0.06f, r * 0.045f, bark);
                AddLimb(b, Vector3.Lerp(root, f, 0.5f), f, r * 0.045f, r * 0.035f, bark);
                forks[i] = f;
            }
            for (int k = 0; k < tips; k++)
            {
                float t = (k + 0.5f) / tips; // fibonacci points spread evenly over the dome seen from above
                float rho = Mathf.Sqrt(t) * 0.97f;
                var d = Around(a0 + k * 2.39996f);
                var at = root + d * W * rho * Range(rng, 0.92f, 1.03f) + up * (Hh * Mathf.Sqrt(1f - rho * rho) * Range(rng, 0.92f, 1.02f) + Hh * 0.08f);
                var from = forks[k % stems];
                AddLimb(b, from, at, r * 0.025f, r * 0.016f, bark);
                Tip(at, ((at - root - up * Hh * 0.2f).normalized + up * 0.5f).normalized);
            }
        }

        // ---- Lupin (lupinus) ----

        // Lupinus (drawn as the familiar large perennial lupins, L. polyphyllus / L. perennis type): a
        // leafy clump 50-120 cm tall of long-stalked, palmately compound leaves, 7-15 narrow leaflets
        // radiating like the spokes of an umbrella; from it rise several stout, erect stems, each
        // ending in a long, dense, tapering spike (to ~40 cm, half the stem) of pea flowers in whorls:
        // the lower open and blue-violet with a paler banner, the upper ones crowded buds narrowing to
        // a green-tinged point. `s` = size * m (Flower form scale).
        static void AddLupin(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.30f, 0.46f, 0.22f), 0.05f);
            var stem = new Color(0.32f, 0.44f, 0.22f);
            var petal = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.42f, 0.38f, 0.82f)) * 1.1f;
            float H = s * Range(rng, 0.3f, 0.36f);
            float a0 = Turn(rng);
            // the leaf clump: palmate leaves on long petioles, in a mound up to ~40% of the height
            int nl = rng.Next(9, 12);
            for (int i = 0; i < nl; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var tip = root + (d * Range(rng, 0.5f, 0.9f) + up).normalized * H * Range(rng, 0.2f, 0.36f);
                Rod(b, root, tip, s * 0.002f, s * 0.0016f, stem, stem, false);
                W7Palmate(b, rng, tip, H * Range(rng, 0.11f, 0.13f), rng.Next(8, 11), Vary(rng, leaf, 0.06f));
            }
            int spikes = rng.Next(2, 4);
            for (int i = 0; i < spikes; i++)
            {
                var lean = (up + Around(a0 + 0.8f + i * 2.4f) * Range(rng, 0.05f, 0.2f) * (i == 0 ? 0.3f : 1f)).normalized;
                float h = H * (i == 0 ? 1f : Range(rng, 0.78f, 0.92f));
                var foot = root + Around(a0 + 0.8f + i * 2.4f) * H * 0.03f;
                var sb = foot + lean * h * 0.5f;
                Rod(b, foot, sb, s * 0.0045f, s * 0.004f, stem, stem, false);
                // a leaf or two on the stem
                W7Palmate(b, rng, Vector3.Lerp(foot, sb, 0.7f) + Around(Turn(rng)) * H * 0.05f, H * 0.075f, 8, Vary(rng, leaf, 0.06f));
                W7PeaSpike(b, rng, sb, lean, h * 0.5f, H * 0.095f, petal, new Color(0.92f, 0.9f, 0.95f), 0.25f, 12);
            }
        }

        // A palmate leaf seen from above: `n` narrow, lance-shaped leaflets radiating from `at`, held
        // nearly flat, their tips drooping a little
        static void W7Palmate(Builder b, System.Random rng, Vector3 at, float len, int n, Color c)
        {
            float a = Turn(rng);
            for (int k = 0; k < n; k++)
            {
                var d = Around(a + k * Mathf.PI * 2f / n);
                var w = Vector3.Cross(Vector3.up, d).normalized * len * 0.13f;
                var mid = at + d * len * 0.55f + Vector3.up * len * 0.06f;
                var tip = at + d * len - Vector3.up * len * 0.12f;
                var col = Tone(c, k % 2 == 0 ? 1.04f : 0.95f);
                Sheet(b, at, mid + w, tip, col);
                Sheet(b, at, tip, mid - w, Tone(col, 0.97f));
            }
        }

        // A dense, tapering raceme of pea flowers from `foot` up `dir`, `len` long and `r` across at the
        // base: whorls of flowers (a banner and a pair of wings, the banner paler at the centre), the top
        // `budFrac` closed buds narrowing to a green-tinged tip (lupin, sainfoin)
        static void W7PeaSpike(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float r, Color petal, Color pale, float budFrac, int tiers)
        {
            Rod(b, foot, foot + dir * len, r * 0.1f, r * 0.05f, Tone(petal, 0.6f), petal, false);
            var (u, v) = Across(dir);
            float spin = Turn(rng);
            for (int t = 0; t < tiers; t++)
            {
                float f = (t + 0.5f) / tiers;
                var at = foot + dir * len * f;
                float rr = r * (1f - 0.6f * f * f);
                bool bud = f > 1f - budFrac;
                int per = bud ? 3 : 5;
                for (int k = 0; k < per; k++)
                {
                    float a = spin + t * 0.6f + k * Mathf.PI * 2f / per;
                    var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    var c = at + o * rr * 0.4f;
                    if (bud) { Bead(b, c, new Vector3(rr * 0.35f, rr * 0.5f, rr * 0.35f), Color.Lerp(petal, new Color(0.5f, 0.6f, 0.4f), f - 0.6f), dir, 0); continue; }
                    var w = Vector3.Cross(dir, o).normalized;
                    var col = Vary(rng, petal, 0.06f);
                    // the banner: an upright rounded flag behind the flower, pale at its heart
                    var b0 = c + dir * rr * 0.05f;
                    Sheet(b, b0 - w * rr * 0.5f, b0 + w * rr * 0.5f, b0 + dir * rr * 0.95f + o * rr * 0.25f, Color.Lerp(col, pale, 0.25f));
                    // the wings and keel: a boat pointing out and a little down
                    var tip = c + o * rr * 0.85f - dir * rr * 0.1f;
                    Sheet(b, c - w * rr * 0.42f + dir * rr * 0.25f, c + w * rr * 0.42f + dir * rr * 0.25f, tip, Tone(col, 0.9f));
                }
            }
        }


        // ---- Sainfoin (onobrychis_viciifolia) ----

        // Onobrychis viciifolia: a perennial with several ascending, then erect stems 30-80 cm, clothed
        // in alternate pinnate leaves of 6-14 pairs of narrow oblong leaflets; from the upper leaf
        // axils rise long, bare peduncles carrying dense, conical spikes 5-10 cm long of pink pea
        // flowers, the banner striped with deeper crimson veins, the top of each spike buds narrowing
        // to a point. Uses W7PeaSpike (lupinus) and W4PinnateLeaf. `s` = size * m (Flower form scale).
        static void AddSainfoin(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.32f, 0.47f, 0.24f), 0.05f);
            var stem = new Color(0.36f, 0.48f, 0.26f);
            var petal = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.91f, 0.56f, 0.66f)) * 1.15f;
            var vein = new Color(0.86f, 0.42f, 0.56f);
            float H = s * Range(rng, 0.27f, 0.33f);
            float a0 = Turn(rng);
            // a few basal leaves
            for (int k = 0; k < 4; k++)
            {
                var d = (Around(a0 + 0.5f + k * 1.5708f) + up * 0.35f).normalized;
                float len = H * Range(rng, 0.3f, 0.36f);
                W4PinnateLeaf(b, root + up * H * 0.01f, d, len, 6, len * 0.2f, Vary(rng, leaf, 0.06f));
            }
            int stems = rng.Next(3, 5);
            for (int i = 0; i < stems; i++)
            {
                var o = Around(a0 + i * 2.39996f);
                float h = H * (i == 0 ? 1f : Range(rng, 0.75f, 0.95f));
                // ascending at the foot, then erect
                var p0 = root + o * H * 0.02f;
                var p1 = p0 + (o * 0.8f + up).normalized * h * 0.3f;
                var p2 = p1 + (o * 0.25f + up).normalized * h * 0.35f;
                Rod(b, p0, p1, s * 0.003f, s * 0.0027f, stem, stem, false);
                Rod(b, p1, p2, s * 0.0027f, s * 0.0022f, stem, stem, false);
                // alternate pinnate leaves up the stem
                float la = Turn(rng);
                for (int k = 0; k < 3; k++)
                {
                    float t = 0.15f + 0.8f * k / 3f;
                    var at = t < 0.46f ? Vector3.Lerp(p0, p1, t / 0.46f) : Vector3.Lerp(p1, p2, (t - 0.46f) / 0.54f);
                    var d = (Around(la + k * Mathf.PI * 0.9f) + up * 0.5f).normalized;
                    float len = H * Range(rng, 0.28f, 0.34f) * (1f - 0.3f * t);
                    W4PinnateLeaf(b, at, d, len, 6, len * 0.2f, Vary(rng, leaf, 0.06f));
                }
                // the flower spike on a long, bare peduncle, held above the leaves
                var pd = (up + o * Range(rng, 0.05f, 0.2f)).normalized;
                var sb = p2 + pd * h * 0.2f;
                Rod(b, p2, sb, s * 0.0022f, s * 0.002f, stem, stem, false);
                W7PeaSpike(b, rng, sb, pd, h * Range(rng, 0.22f, 0.28f), H * 0.07f, petal, vein, 0.2f, 10);
            }
        }

        // ---- Neocalamites (neocalamites) ----

        // Neocalamites carrerei (Late Triassic-Early Jurassic): a dense riverside stand of erect,
        // jointed stems 3-5 cm thick, finely ribbed with the ribs running straight across the nodes
        // (no sheaths, only a thin node line), and at every node a whorl of many long, narrow
        // (~2 mm), free leaves held steeply upward; compact spore cones on some tips. `h` = tallest stem.
        static void AddNeocalamites(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var green = Tone(L(CalamitesStem), 1.12f);
            var node = Tone(green, 0.55f);
            var leafC = Tone(L(Horsetail), 1.5f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.7f, 0.33f);
            int n = rng.Next(3, 5);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var foot = root + Around(turn + i * 2.39996f) * Range(rng, 0.02f, 0.2f) * h;
                float H = h * (i == 0 ? 1f : Range(rng, 0.6f, 0.97f));
                var axis = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.02f, 0.08f)).normalized;
                int nodes = Mathf.Clamp(Mathf.RoundToInt(8f * H / h), 5, 8);
                var at = new List<Vector3>();
                for (int k = 0; k <= nodes; k++) at.Add(foot + axis * (H * k / nodes));
                var sc = Vary(rng, green, 0.05f);
                for (int k = 0; k < nodes; k++) // ribbed internodes, a dark line at each joint
                    Rod(b, at[k], at[k + 1], h * Mathf.Lerp(0.022f, 0.014f, k / (float)nodes), h * Mathf.Lerp(0.022f, 0.014f, (k + 1f) / nodes), sc, node, k > 0);
                for (int k = 1; k < nodes; k++) // a whorl of free, long, narrow leaves at every node above the lowest
                {
                    float t = k / (float)nodes;
                    float ll = H / nodes * Mathf.Lerp(1.9f, 1.2f, t);
                    NeoWhorl(b, rng, at[k], axis, ll, h * 0.009f, 8, Vary(rng, leafC, 0.05f));
                }
                var tip = at[nodes];
                if (showCones && rng.NextDouble() < 0.45) Strobilus(b, rng, tip, axis, 0.07f * h, 0.022f * h, Vary(rng, cone, 0.08f));
                else NeoWhorl(b, rng, tip, axis, H / nodes * 0.6f, h * 0.005f, 7, leafC); // the young tip's tuft
            }
        }

        // `count` free, narrow leaves round a stem at `at`: each leaves the node at ~40 deg and curves up
        // towards the stem, a slim kinked lens (2 double-sided tris)
        static void NeoWhorl(Builder b, System.Random rng, Vector3 at, Vector3 axis, float len, float w, int count, Color c)
        {
            var (u, v) = Across(axis);
            float rot = Turn(rng);
            for (int i = 0; i < count; i++)
            {
                float a = rot + i * 6.283f / count + Range(rng, -0.15f, 0.15f);
                var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var side = Vector3.Cross(o, axis).normalized * w;
                float L = len * Range(rng, 0.85f, 1.12f);
                var m = at + (o * 0.95f + axis * 0.6f).normalized * (L * 0.45f);
                var e = m + (o * 0.55f + axis).normalized * (L * 0.55f);
                var col = c * Range(rng, 0.9f, 1.08f); col.a = 1f;
                Sheet(b, at, m + side, m - side, col);
                Sheet(b, m - side, m + side, e, col);
            }
        }

        // ---- Dawsonites (dawsonites) ----

        // Dawsonites arcuatus (Early Devonian, Roragen, Norway; Halle 1916): the fertile branch systems
        // of a Psilophyton-like trimerophyte. Drawn as the whole plant: a tuft of 2-4 slender, smooth,
        // leafless green axes growing on in a zigzag (sympodial), with alternate lateral branches that
        // fork two or three times; the upper laterals are fertile, their slender ultimate branchlets
        // curving over and down (arcuate), each ending in a paired, drooping spindle-shaped spore sac
        // (3-5 mm, drawn larger), so the plant carries nodding yellow-brown bunches near the top.
        // The lower laterals end in plain or inrolled tips. `s` = the tallest axis.
        static void AddDawsonites(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var green = Color.Lerp(L(Rhynia), L(Horsetail), 0.4f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.92f, 0.69f, 0.22f);
            int axes = rng.Next(2, 4);
            for (int i = 0; i < axes; i++)
            {
                var foot = Spread(rng, root, 0.14f * s);
                float H = s * (i == 0 ? 1f : Range(rng, 0.7f, 0.95f));
                var dir = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.04f, 0.2f)).normalized;
                var c = Vary(rng, green, 0.07f);
                int nodes = rng.Next(4, 6);
                float seg = H / nodes, side = Turn(rng), r = 0.024f * s;
                var at = foot;
                for (int k = 0; k < nodes; k++)
                {
                    float t = k / (float)nodes;
                    var d = (dir + Around(side + k * Mathf.PI) * 0.1f).normalized;
                    var to = at + d * seg;
                    float r0 = r * (1f - 0.55f * t), r1 = r * (1f - 0.55f * (t + 1f / nodes));
                    Rod(b, at, to, r0, r1, c, c, false);
                    if (k >= 1)
                    {
                        bool fertile = k >= nodes / 2 || rng.NextDouble() < 0.25;
                        var o = (Around(side + (k + 1) * Mathf.PI + Range(rng, -0.5f, 0.5f)) + Vector3.up * Range(rng, 0.55f, 0.85f)).normalized;
                        DawsFork(b, rng, to, o, H * Range(rng, 0.22f, 0.28f) * (1f - 0.3f * t), Mathf.Max(r1 * 0.8f, 0.012f * s), fertile ? 1 : 2, c, fertile, spor);
                    }
                    at = to;
                }
                DawsFork(b, rng, at, dir, H * 0.15f, r * 0.4f, 1, c, true, spor); // the apex forks and bears too
            }
        }

        // A lateral that forks `depth` more times; on a fertile branch the forks bend further down each
        // time and every ultimate branchlet ends in a nodding pair of spindle-shaped sacs
        static void DawsFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color c,
                             bool fertile, Color spor)
        {
            var to = from + dir * len;
            Rod(b, from, to, r, r * 0.75f, c, c, false);
            if (depth > 0)
            {
                var ax = Vector3.Cross(dir, Vector3.up); if (ax.sqrMagnitude < 1e-4f) ax = Vector3.right;
                ax = Quaternion.AngleAxis(Range(rng, 0f, 360f), dir) * ax.normalized;
                float spread = Range(rng, 20f, 32f);
                var down = Vector3.down * (fertile ? 0.35f : -0.15f);
                var d1 = (Quaternion.AngleAxis(spread, ax) * dir + down).normalized;
                var d2 = (Quaternion.AngleAxis(-spread * 1.15f, ax) * dir + down).normalized;
                DawsFork(b, rng, to, d1, len * Range(rng, 0.7f, 0.85f), r * 0.8f, depth - 1, c, fertile, spor);
                DawsFork(b, rng, to, d2, len * Range(rng, 0.6f, 0.78f), r * 0.8f, depth - 1, c, fertile, spor);
                return;
            }
            if (!fertile) return;
            // the arcuate ultimate branchlets: a pair curving over and down, a fusiform sac on each
            float sl = len * 0.6f;
            var o = new Vector3(dir.x, 0f, dir.z); o = o.sqrMagnitude < 1e-4f ? Around(Turn(rng)) : o.normalized;
            var sideV = Vector3.Cross(Vector3.up, o).normalized;
            for (int q = -1; q <= 1; q += 2)
            {
                var bend = to + (o * 0.7f + sideV * (q * 0.35f) + Vector3.up * 0.15f).normalized * (sl * 0.45f);
                var hang = (Vector3.down + o * 0.35f + sideV * (q * 0.2f)).normalized;
                Rod(b, to, bend, r * 0.6f, r * 0.45f, c, c, false);
                var sp = Vary(rng, spor, 0.08f); sp.a = 1f;
                Bead(b, bend + hang * sl * 0.4f, new Vector3(sl * 0.16f, sl * 0.4f, sl * 0.16f), sp, -hang, 0);
            }
        }

        // ---- Meadow sage (salvia) ----

        // Salvia pratensis: a basal rosette of long-stalked, oblong-ovate, crinkled leaves (7-15 cm)
        // lying low, from which 1-3 erect, square, sparsely leafy stems rise 30-60 cm; the upper half
        // is a loose spike, often with 2-3 side spikes from its lowest nodes (a candelabra), of whorls
        // ~2.5 cm apart, each of 4-6 flowers held out level. Each flower is 2-3 cm, violet-blue, with
        // a tall, laterally pressed, sickle-shaped hood (upper lip) and a short spreading lower lip,
        // from a dark purplish-brown calyx; flowers open from the bottom up, so the tip holds buds and
        // the lower whorls only empty calyces. `s` = the plant scale (size * m).
        static void AddMeadowSage(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.33f, 0.45f, 0.24f), 0.05f);
            var stem = new Color(0.36f, 0.42f, 0.24f);
            var petal = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.35f, 0.28f, 0.82f)) * 1.05f; petal.a = 1f;
            var calyx = new Color(0.36f, 0.24f, 0.30f);
            float H = s * Range(rng, 0.27f, 0.33f);
            float a0 = Turn(rng);
            // the rosette: oblong-ovate crinkled leaves on short stalks, lying almost flat
            LeafRosette(b, rng, root + up * H * 0.01f, rng.Next(6, 9), H * 0.3f, H * 0.12f, 0.18f, H * 0.04f, leaf, LeafCut.Ovate, true);
            int stems = rng.Next(1, 3);
            for (int i = 0; i < stems; i++)
            {
                var o = Around(a0 + i * 2.39996f);
                float h = H * (i == 0 ? 1f : Range(rng, 0.75f, 0.92f));
                var dir = (up + o * Range(rng, 0.04f, 0.16f)).normalized;
                var foot = root + o * H * 0.04f;
                var sb = foot + dir * h * 0.45f; // where the inflorescence starts
                Rod(b, foot, sb, s * 0.0035f, s * 0.003f, stem, stem, false);
                // one pair of small sessile stem leaves
                var lp = Vector3.Lerp(foot, sb, 0.55f);
                for (int q = 0; q < 2; q++)
                    Blade(b, lp, Around(a0 + i + q * Mathf.PI) + up * 0.5f, H * 0.13f, H * 0.05f, H * 0.015f, Vary(rng, leaf, 0.05f), LeafCut.Lance, true);
                SageSpike(b, rng, sb, dir, h * 0.55f, s, petal, calyx, stem, 7);
                // side spikes from the lowest inflorescence node of the main stem
                if (i < 1)
                    for (int k = 0, ns = rng.Next(1, 3); k < ns; k++)
                    {
                        var sd = (dir + Around(a0 + i + k * Mathf.PI + 0.6f) * 0.75f).normalized;
                        SageSpike(b, rng, sb + dir * h * 0.04f, sd, h * Range(rng, 0.3f, 0.38f), s, petal, calyx, stem, 4);
                    }
            }
        }

        // One spike: `whorls` whorls up a slender axis that bends gently upright; the lowest third
        // are empty calyces, the middle open flowers, the top buds
        static void SageSpike(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float s, Color petal, Color calyx, Color stem, int whorls)
        {
            Vector3 P(float t) => foot + dir * (len * t) + Vector3.up * (len * 0.12f * t * t);
            Rod(b, foot, P(0.5f), s * 0.0028f, s * 0.0022f, stem, stem, false);
            Rod(b, P(0.5f), P(1f), s * 0.0022f, s * 0.0012f, stem, stem, false);
            float rot = Turn(rng), fl = s * 0.028f; // flower length ~2.5 cm, drawn a little large
            for (int k = 0; k < whorls; k++)
            {
                float t = (k + 0.5f) / whorls;
                var at = P(t);
                int stage = t < 0.2f ? 0 : t < 0.84f ? 1 : 2; // spent, open, bud
                for (int j = 0, nf = stage == 1 ? 4 : 2; j < nf; j++)
                {
                    var o = Around(rot + k * 0.785f + j * Mathf.PI * 2f / nf + Range(rng, -0.2f, 0.2f));
                    float sz = fl * (stage == 2 ? Mathf.Lerp(0.5f, 0.3f, (t - 0.84f) / 0.16f) : 1f);
                    SageFlower(b, at, o, sz, stage, Vary(rng, petal, 0.05f), Vary(rng, calyx, 0.06f));
                }
            }
        }

        // One flower pointing out along `o`: the calyx (a small V), then for an open flower the hood,
        // a ridged sickle arching up and over with a down-hooked tip (12 double-sided tris), and the
        // lower lip; a bud is a calyx with a short violet point
        static void SageFlower(Builder b, Vector3 at, Vector3 o, float sz, int stage, Color petal, Color calyx)
        {
            var up = Vector3.up;
            var side = Vector3.Cross(up, o).normalized;
            var c0 = at + o * sz * 0.08f;
            var c1 = c0 + (o + up * 0.35f).normalized * sz * 0.32f;
            Sheet(b, c0, c1 + side * sz * 0.1f + up * sz * 0.05f, c1 - side * sz * 0.1f - up * sz * 0.02f, calyx);
            if (stage == 0) return;
            if (stage == 2)
            {
                var pt = Color.Lerp(petal, calyx, 0.4f);
                Sheet(b, c1 + side * sz * 0.07f, c1 - side * sz * 0.07f, c1 + (o + up * 0.9f).normalized * sz * 0.5f, pt);
                return;
            }
            // the hood: a spine of 4 points arching up and out, the tip hooked down
            var p = new Vector3[4];
            p[0] = c1;
            p[1] = p[0] + (o * 0.55f + up).normalized * sz * 0.38f;
            p[2] = p[1] + (o + up * 0.35f).normalized * sz * 0.36f;
            p[3] = p[2] + (o * 0.7f - up).normalized * sz * 0.22f;
            float[] w = { 0.08f, 0.15f, 0.14f, 0.03f };
            for (int i = 0; i < 3; i++)
            {
                var r0 = p[i] + up * sz * w[i] * 0.6f; var r1 = p[i + 1] + up * sz * w[i + 1] * 0.6f; // the ridge
                var l0 = p[i] + side * sz * w[i]; var l1 = p[i + 1] + side * sz * w[i + 1];
                var q0 = p[i] - side * sz * w[i]; var q1 = p[i + 1] - side * sz * w[i + 1];
                Sheet(b, r0, l0, l1, petal); Sheet(b, r0, l1, r1, petal);
                Sheet(b, r0, q1, q0, petal); Sheet(b, r0, r1, q1, petal);
            }
            // the lower lip: a short broad flap spreading out and down from the throat
            var th = c1 + o * sz * 0.12f;
            var lipC = Tone(petal, 1.12f);
            Sheet(b, th + side * sz * 0.05f, th + (o - up * 0.5f).normalized * sz * 0.34f + side * sz * 0.17f, th + (o - up * 0.7f).normalized * sz * 0.36f - side * sz * 0.17f, lipC);
        }

        // ---- Botryopteris (botryopteris) ----

        // Botryopteris forensis (Pennsylvanian-Permian, coal balls; Rothwell 1991: an epiphyte in the
        // root mantle of the tree fern Psaronius): a small, delicate fern from a slender rhizome, with
        // a loose tuft of thin-stalked, finely divided (bi- to tripinnate) fronds of small lobed
        // pinnules, and fertile fronds whose upper pinnae are replaced by dense grape-like bunches of
        // pear-shaped sporangia (the "botrys"). Drawn on the ground as a low, lacy clump with 1-3
        // fertile fronds standing up through it. `s` = frond length.
        static void AddBotryopteris(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Tone(Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.55f, 0.8f)), 1.1f);
            var stalk = Tone(Color.Lerp(leaf, new Color(0.38f, 0.3f, 0.2f), 0.45f), 1f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.82f, 0.48f, 0.17f);
            AddBlob(b, rng, root + Vector3.up * 0.02f * s, 0.05f * s, 0.5f, 0, new Color(0.3f, 0.22f, 0.14f)); // the rhizome tip
            int n = rng.Next(5, 7);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.75f, 1.05f);
                GFrond(b, root + az * 0.03f * s + Vector3.up * 0.015f * s, az, L, Range(rng, 0.85f, 1.2f), Range(rng, 0.22f, 0.34f), 0.3f, 5,
                       0.34f, 0.55f, 2, 0.32f, false, Vary(rng, leaf, 0.07f), stalk, 0f, leaf, 0.8f);
            }
            for (int i = 0, nf = rng.Next(1, 3); i < nf; i++) // fertile fronds: a thin erect axis hung with sporangial bunches
            {
                var az = Around(turn + 1.2f + i * 2.1f);
                float L = s * Range(rng, 0.8f, 1.05f);
                var d = (az * 0.35f + Vector3.up).normalized;
                var foot = root + az * 0.02f * s;
                var mid = foot + d * L * 0.5f;
                var tip = mid + (d + az * 0.3f).normalized * L * 0.45f;
                Rod(b, foot, mid, L * 0.01f, L * 0.008f, stalk, stalk, false);
                Rod(b, mid, tip, L * 0.008f, L * 0.004f, stalk, stalk, false);
                for (int k = 0; k < 4; k++)
                {
                    float t = 0.4f + 0.6f * k / 3f;
                    var at = t < 0.5f ? Vector3.Lerp(foot, mid, t / 0.5f) : Vector3.Lerp(mid, tip, (t - 0.5f) / 0.5f);
                    var o = Around(Turn(rng) + k * 2.4f);
                    var hub = at + (o + Vector3.down * 0.25f).normalized * L * 0.06f * (1.2f - 0.5f * t);
                    Rod(b, at, hub, L * 0.004f, L * 0.003f, stalk, stalk, false);
                    BotryBunch(b, rng, hub, L * 0.1f * (1.25f - 0.5f * t), Vary(rng, spor, 0.08f));
                }
            }
        }

        // A grape-like bunch: `r` across, 6 pear-shaped sporangia hanging round a short stalk tip
        static void BotryBunch(Builder b, System.Random rng, Vector3 at, float r, Color c)
        {
            for (int j = 0; j < 6; j++)
            {
                var o = j == 0 ? Vector3.zero : Around(j * 1.2566f + Range(rng, -0.3f, 0.3f));
                var hang = (Vector3.down * 1.2f + o * 0.7f).normalized;
                var cc = at + o * r * 0.45f + Vector3.down * r * (j == 0 ? 0.75f : 0.35f);
                var col = c * Range(rng, 0.88f, 1.1f); col.a = 1f;
                Bead(b, cc, new Vector3(r * 0.26f, r * 0.4f, r * 0.26f), col, -hang, 0);
            }
        }

        // ---- Schizoneura (schizoneura) ----

        // Schizoneura (Permian-Triassic Gondwana; S. paradoxa type plate, Schimper & Mougeot 1844):
        // a clump of slender, jointed, rarely branched stems; at every node the leaf sheath splits
        // into two long, broad, strap-shaped lobes (each many fused leaves, finely veined) held
        // opposite each other at ~40 deg up from the stem, each lobe ~2.5 internodes long and
        // 2-3 x the stem width; successive pairs turned ~90 deg. Small cones on a few tips. `h` = tallest stem.
        static void AddSchizoneura(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var green = Tone(L(Horsetail), 1.25f);
            var node = Tone(green, 0.6f);
            var leafC = Tone(L(Horsetail), 1.45f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.86f, 0.69f, 0.28f);
            int n = rng.Next(3, 5);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var foot = root + Around(turn + i * 2.39996f) * Range(rng, 0.03f, 0.22f) * h;
                float H = h * (i == 0 ? 1f : Range(rng, 0.55f, 0.95f));
                var axis = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.03f, 0.12f)).normalized;
                int nodes = Mathf.Clamp(Mathf.RoundToInt(7f * H / h), 4, 7);
                SchizoStem(b, rng, foot, axis, H, h, nodes, Vary(rng, green, 0.05f), node, leafC, cone, i == 0 && rng.NextDouble() < 0.5);
            }
        }

        // one strap lobe: narrow at the node, parallel-sided, a pointed tip, arching slightly outward (6 tris)
        static void SchizoLobe(Builder b, Vector3 foot, Vector3 dir, Vector3 lat, float len, float w, Color c)
        {
            var bend = Vector3.ProjectOnPlane(dir, Vector3.up).normalized * (len * 0.06f) + Vector3.down * (len * 0.03f);
            var m0 = foot + dir * (len * 0.2f); var m1 = foot + dir * (len * 0.75f) + bend;
            var tip = foot + dir * len + bend * 2.2f;
            Sheet(b, foot, m0 + lat * w, m0 - lat * w, c);
            Sheet(b, m0 - lat * w, m0 + lat * w, m1 + lat * w * 0.9f, c);
            Sheet(b, m0 - lat * w, m1 + lat * w * 0.9f, m1 - lat * w * 0.9f, Tone(c, 0.94f));
            Sheet(b, m1 - lat * w * 0.9f, m1 + lat * w * 0.9f, tip, c);
        }

        static void SchizoStem(Builder b, System.Random rng, Vector3 foot, Vector3 axis, float H, float h, int nodes, Color sc, Color node,
                               Color leafC, Color cone, bool branch)
        {
            var at = new List<Vector3>();
            for (int k = 0; k <= nodes; k++) at.Add(foot + axis * (H * k / nodes) + Vector3.Cross(axis, Vector3.up).normalized * (H * 0.03f * k * k / (nodes * nodes)));
            float r0 = h * 0.012f, r1 = h * 0.007f;
            for (int k = 0; k < nodes; k++)
                Rod(b, at[k], at[k + 1], Mathf.Lerp(r0, r1, k / (float)nodes), Mathf.Lerp(r0, r1, (k + 1f) / nodes), sc, node, k > 0);
            var (u, v) = Across(axis);
            float rot = Turn(rng), inter = H / nodes;
            for (int k = 1; k <= nodes; k++) // a pair of opposite strap lobes at every node, pairs crossing
            {
                float t = k / (float)nodes;
                float a = rot + k * 1.5708f + Range(rng, -0.25f, 0.25f);
                float len = inter * Mathf.Lerp(2.7f, 1.6f, t) * Range(rng, 0.9f, 1.1f);
                float w = len * 0.085f;
                for (int s = -1; s <= 1; s += 2)
                {
                    var o = (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * s;
                    float up = Mathf.Lerp(1.15f, 1.6f, t) * Range(rng, 0.85f, 1.15f); // ~40 deg off the stem, steeper near the tip
                    var dir = (o + axis * up).normalized;
                    var c = Vary(rng, leafC, 0.06f);
                    var lat = Vector3.Cross(axis, o).normalized;
                    if (rng.NextDouble() < 0.25) // the lobe split again into two narrower straps
                    {
                        SchizoLobe(b, at[k], (dir + lat * 0.12f).normalized, lat, len * 0.95f, w * 0.6f, c);
                        SchizoLobe(b, at[k], (dir - lat * 0.12f).normalized, lat, len * 0.9f, w * 0.6f, c);
                    }
                    else SchizoLobe(b, at[k], dir, lat, len, w, c);
                }
            }
            var tip = at[nodes];
            if (showCones && rng.NextDouble() < 0.35) Strobilus(b, rng, tip, axis, 0.06f * h, 0.016f * h, Vary(rng, cone, 0.08f));
            else AddCone(b, rng, tip, r1, inter * 0.5f, Tone(sc, 1.1f)); // the pointed growing tip
            if (branch) // an occasional side shoot from a middle node
            {
                int k = nodes / 2;
                var o = (u * Mathf.Cos(rot) + v * Mathf.Sin(rot));
                var d = (o * 0.6f + axis).normalized;
                SchizoStem(b, rng, at[k], d, H * 0.45f, h * 0.6f, 4, sc, node, leafC, cone, false);
            }
        }

        // ---- Dicranophyllum (dicranophyllum) ----

        // Dicranophyllum gallicum (Late Carboniferous-Permian, France): a shallow-rooted bush of a few
        // slender, unbranched or once-forked upright axes (to 1.5-2 m in D. hallei), clothed in spirally
        // set rhombic leaf cushions; the leafy upper part carries long, stiff, narrow needle leaves that
        // fork once or twice near the tip (a "Y"), held steeply up and out, so each shoot ends in a
        // bristly brush; lower down the stem is bare, with a few old leaves hanging brown; small seed
        // cones sit among the leaves near the tips. `s` = the old shrub scale (size * 0.045 * m).
        static void AddDicranophyllum(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            float H = s * 2.6f;
            var leaf = Shade(rng, new Color(0.42f, 0.58f, 0.32f), 0.05f);
            var stem = new Color(0.42f, 0.38f, 0.26f);
            var dead = new Color(0.45f, 0.36f, 0.22f);
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.72f, 0.54f, 0.24f);
            int n = rng.Next(3, 6);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var o = Around(turn + i * 2.39996f);
                var foot = root + o * H * Range(rng, 0.02f, 0.1f);
                float h = H * (i == 0 ? 1f : Range(rng, 0.55f, 0.92f));
                var dir = (Vector3.up + o * Range(rng, 0.08f, 0.25f)).normalized;
                bool fork = h > 0.7f * H && rng.NextDouble() < 0.4;
                float trunk = fork ? 0.55f : 1f;
                var top = foot + dir * h * trunk;
                Rod(b, foot, Vector3.Lerp(foot, top, 0.5f), H * 0.016f, H * 0.013f, Vary(rng, stem, 0.05f), stem, false);
                Rod(b, Vector3.Lerp(foot, top, 0.5f), top, H * 0.013f, H * 0.01f, Vary(rng, stem, 0.05f), stem, false);
                if (!fork) { DicraShoot(b, rng, foot, top, h, H, leaf, dead, seed, 0.3f); continue; }
                DicraShoot(b, rng, foot, top, h, H, leaf, dead, seed, 0.75f); // leaves below the fork too
                var side = Vector3.Cross(dir, Vector3.up).normalized;
                for (int k = -1; k <= 1; k += 2)
                {
                    var bd = (dir + side * (k * 0.35f)).normalized;
                    var bt = top + bd * h * 0.45f;
                    Rod(b, top, bt, H * 0.013f, H * 0.01f, Vary(rng, stem, 0.05f), stem, false);
                    DicraShoot(b, rng, top, bt, h * 0.45f, H, leaf, dead, seed, 0f);
                }
            }
        }

        // The leaves of one shoot from `a` to `t`: spirally set forked needles from `from` (of the
        // shoot) to the tip, rising more steeply toward the tip (a terminal brush), with a few dead
        // ones hanging below; sometimes a small seed cone among the top leaves
        static void DicraShoot(Builder b, System.Random rng, Vector3 a, Vector3 t, float len, float H, Color leaf, Color dead, Color seed, float from)
        {
            var ax = (t - a).normalized;
            var (u, v) = Across(ax);
            int nl = Mathf.Max(12, Mathf.RoundToInt(44 * (1f - from) * len / H + 8));
            for (int k = 0; k < nl; k++)
            {
                float f = Mathf.Lerp(from, 1f, (k + 0.5f) / nl);
                float ang = k * 2.39996f;
                var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                var at = Vector3.Lerp(a, t, f);
                float L = H * Range(rng, 0.2f, 0.28f) * Mathf.Lerp(1f, 0.75f, f);
                var d = (o * Mathf.Lerp(1.25f, 0.6f, f) + ax * Mathf.Lerp(0.45f, 1f, f)).normalized;
                DicraLeaf(b, rng, at, d, L, H * 0.018f, Vary(rng, leaf, 0.06f));
            }
            if (from > 0.3f) // a few dead leaves hanging on the bare part
                for (int k = 0; k < 3; k++)
                {
                    float ang = Turn(rng);
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    var at = Vector3.Lerp(a, t, from * Range(rng, 0.6f, 0.95f));
                    DicraLeaf(b, rng, at, (o + Vector3.down * 0.8f).normalized, H * Range(rng, 0.12f, 0.18f), H * 0.01f, Vary(rng, dead, 0.06f));
                }
            if (showCones || rng.NextDouble() < 0.3) // a small seed cone among the top leaves
            {
                float ang = Turn(rng);
                var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                var at = Vector3.Lerp(a, t, 0.88f) + o * H * 0.02f;
                Bead(b, at + (o + ax).normalized * H * 0.035f, new Vector3(H * 0.018f, H * 0.035f, H * 0.018f), Vary(rng, seed, 0.06f), (o + ax).normalized, 0);
            }
        }

        // A stiff needle leaf forking once near its tip into a narrow "Y" (3 thin double-sided tris)
        static void DicraLeaf(Builder b, System.Random rng, Vector3 at, Vector3 d, float L, float w, Color c)
        {
            var side = Vector3.Cross(d, Vector3.up); side = side.sqrMagnitude < 1e-6f ? Vector3.right : side.normalized;
            var fk = at + d * L * Range(rng, 0.55f, 0.7f);
            Sheet(b, at - side * w, at + side * w, fk, c);
            var tine = L * Range(rng, 0.3f, 0.42f);
            var s2 = side * Range(rng, 0.22f, 0.32f);
            Sheet(b, fk - side * w * 0.8f, fk, fk + (d + s2).normalized * tine, c);
            Sheet(b, fk, fk + side * w * 0.8f, fk + (d - s2).normalized * tine, Tone(c, 0.96f));
        }

        // ---- Candelabra spurge (euphorbia) ----

        // Euphorbia candelabrum (E and NE Africa): a succulent tree to ~10-12 m with a short, thick,
        // grey woody trunk (~1/4-1/3 of the height) topped by a dense, rounded dome of many upright,
        // 4-winged, jointed green branches: the main arms leave the trunk top, curve out and turn
        // straight up, and fork again into more upright branches, all ending near one dome
        // surface (crown ~1-1.3 x as wide as tall). Wings edged with a horny brown margin; clusters
        // of small yellow-green cyathia along the wings near the tips. `h` = total height.
        static void AddCandelabraSpurge(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var green = Vary(rng, L(new Color(0.64f, 0.78f, 0.36f)), 0.05f);
            var edge = new Color(0.46f, 0.36f, 0.22f);
            var bark = new Color(0.52f, 0.50f, 0.44f);
            var flower = TryColor(plant.blossom, out var fl) ? fl : new Color(0.91f, 0.88f, 0.38f);
            float th = h * Range(rng, 0.2f, 0.28f), R = h * Range(rng, 0.6f, 0.75f);
            float r = h * 0.04f; // branch half-width at the wings
            var top = root + Vector3.up * th;
            Rod(b, root - Vector3.up * 0.02f * h, top, h * 0.055f, h * 0.045f, bark, bark, false); // the woody trunk
            float domeTop = h - th;
            float Dome(float x) => th + domeTop * Mathf.Sqrt(Mathf.Max(0.04f, 1f - x * x / (R * R))); // tip height at radius x
            int arms = rng.Next(9, 12);
            float a0 = Turn(rng);
            for (int i = 0; i < arms; i++)
            {
                var o = Around(a0 + i * 6.283f / arms + Range(rng, -0.2f, 0.2f));
                float reach = R * Range(rng, 0.45f, 0.8f);
                // out and up from the trunk top: an elbow, then straight up to the dome
                var p0 = top + Vector3.up * h * 0.01f;
                var p1 = top + o * reach * 0.45f + Vector3.up * reach * 0.12f;
                var p2 = top + o * reach * 0.85f + Vector3.up * reach * 0.42f;
                var pTop = root + o * reach + Vector3.up * Dome(reach) * Range(rng, 0.93f, 1f);
                SpurgeSeg(b, p0, p1, r * 1.05f, green, edge);
                SpurgeSeg(b, p1, p2, r, green, edge);
                SpurgeColumn(b, rng, p2, pTop, r * 0.95f, green, edge, flower);
                // fork: one or two upright side branches from the elbow, farther out or to the side
                for (int k = 0, nk = rng.Next(3, 5); k < nk; k++)
                {
                    var o2 = (o + Around(Turn(rng)) * 0.9f).normalized;
                    float x2 = Mathf.Min(R * 0.97f, reach * Range(rng, 0.7f, 1.45f));
                    var q0 = k < 2 ? Vector3.Lerp(p1, p2, Range(rng, 0.4f, 0.9f)) : Vector3.Lerp(p2, pTop, Range(rng, 0.1f, 0.35f)); // from the elbow, or low on the upright
                    var q1 = root + o * (reach * 0.85f) + o2 * (x2 - reach * 0.85f) + Vector3.up * (th + reach * 0.55f);
                    q1.y = Mathf.Max(q1.y, q0.y + Vector3.Distance(q0, q1) * 0.5f); // always rising out of the fork
                    var qTop = new Vector3(q1.x, root.y + Dome(Vector3.Distance(new Vector3(q1.x, root.y, q1.z), root)) * Range(rng, 0.9f, 1f), q1.z);
                    SpurgeSeg(b, q0, q1, r * 0.85f, green, edge);
                    SpurgeColumn(b, rng, q1, qTop, r * 0.85f, green, edge, flower);
                }
            }
            for (int i = 0, n = rng.Next(4, 7); i < n; i++) // a few short central uprights fill the dome's middle
            {
                var o = Around(Turn(rng));
                float xr = R * Range(rng, 0.05f, 0.3f);
                var q0 = top + o * xr * 0.5f + Vector3.up * h * 0.03f;
                SpurgeColumn(b, rng, q0, new Vector3(q0.x + o.x * xr * 0.5f, root.y + Dome(xr) * Range(rng, 0.95f, 1f), q0.z + o.z * xr * 0.5f), r, green, edge, flower);
            }
        }

        // An upright run of 2-3 jointed winged segments from `a` to `c`, ending in a blunt tip with cyathia
        static void SpurgeColumn(Builder b, System.Random rng, Vector3 a, Vector3 c, float r, Color green, Color edge, Color flower)
        {
            int segs = Vector3.Distance(a, c) > r * 14f ? 3 : 2;
            var prev = a;
            for (int s = 1; s <= segs; s++)
            {
                var nx = Vector3.Lerp(a, c, s / (float)segs);
                SpurgeSeg(b, prev, nx, r * Mathf.Lerp(1f, 0.85f, s / (float)segs), Vary(rng, green, 0.04f), edge);
                prev = nx;
            }
            var d = (c - a).normalized;
            var (u, v) = Across(d);
            AddCone(b, rng, c, r * 0.6f, r * 0.9f, green); // the rounded growing tip
            for (int w = 0; w < 4; w += 2) // cyathia in small clusters on the wing crests just below the tip
            {
                var o = w switch { 0 => u, 1 => v, 2 => -u, _ => -v };
                for (int k = 0; k < 2; k++)
                {
                    var p = c - d * (r * (0.8f + 1.6f * k)) + o * (r * 0.95f);
                    var t = Vector3.Cross(o, d) * (r * 0.35f);
                    var fc = Vary(rng, flower, 0.06f);
                    Sheet(b, p - t, p + t, p + o * (r * 0.5f) + d * (r * 0.25f), fc);
                    Sheet(b, p - d * (r * 0.3f), p + d * (r * 0.3f), p + o * (r * 0.5f), fc);
                }
            }
        }

        // One stem joint: a 4-winged (square-starred) column from `a` to `c`, pinched at both joints and
        // fullest at mid-length; the wing crests take the horny brown margin colour.
        static void SpurgeSeg(Builder b, Vector3 a, Vector3 c, float r, Color green, Color edge)
        {
            var d = (c - a).normalized;
            var (u, v) = Across(Vector3.Dot(d, Vector3.up) > 0.3f ? Vector3.up : d);
            u = Vector3.ProjectOnPlane(u, d).normalized; v = Vector3.Cross(d, u);
            float[] at = { 0f, 1f };
            float[] rs = { 0.8f, 1f };
            var ring = new Vector3[2, 8];
            for (int k = 0; k < 2; k++)
            {
                var p = Vector3.Lerp(a, c, at[k]);
                for (int j = 0; j < 8; j++)
                {
                    float ang = j * Mathf.PI / 4f;
                    float rr = r * rs[k] * (j % 2 == 0 ? 1f : 0.42f); // wing crest / furrow between wings
                    ring[k, j] = p + (u * Mathf.Cos(ang) + v * Mathf.Sin(ang)) * rr;
                }
            }
            for (int k = 0; k < 1; k++)
            {
                var mid = Vector3.Lerp(a, c, (at[k] + at[k + 1]) * 0.5f);
                for (int j = 0; j < 8; j++)
                {
                    int jn = (j + 1) % 8;
                    var col = Color.Lerp(green, edge, 0.08f) * (j % 2 == 0 ? 1.02f : 0.95f); col.a = 1f;
                    b.AddQuad(ring[k, j], ring[k, jn], ring[k + 1, jn], ring[k + 1, j], col, mid);
                }
            }
        }

        // ---- Hausmannia (hausmannia) ----

        // Hausmannia (Late Triassic-Cretaceous, Dipteridaceae; habit after the living Dipteris): leaves
        // scattered along a creeping rhizome, each a long, thin, upright stalk ending in a small fan-
        // or kidney-shaped blade split down the middle into two halves, each with a few shallow
        // rounded lobes at the rim, held tilted up like a little umbrella. `s` = leaf length.
        static void AddHausmannia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Tone(Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.5f, 0.75f)), 1.1f);
            var stalk = new Color(0.33f, 0.28f, 0.18f);
            // the creeping rhizome: a low, crooked run across the ground
            var dir = Around(Turn(rng));
            var a = root - dir * s * 0.3f + Vector3.up * s * 0.01f;
            var pts = new List<Vector3> { a };
            for (int k = 0; k < 3; k++)
            {
                dir = (dir + Around(Turn(rng)) * 0.5f); dir.y = 0f; dir.Normalize();
                pts.Add(pts[k] + dir * s * 0.22f);
            }
            for (int k = 0; k < 3; k++) Rod(b, pts[k], pts[k + 1], s * 0.018f, s * 0.016f, stalk, stalk, false);
            int n = rng.Next(5, 9);
            for (int i = 0; i < n; i++)
            {
                float f = (i + Range(rng, 0.2f, 0.8f)) / n * 3f;
                int k = Mathf.Min(2, (int)f);
                var foot = Vector3.Lerp(pts[k], pts[k + 1], f - k);
                float Lp = s * Range(rng, 0.55f, 1f);
                var o = Around(Turn(rng));
                var mid = foot + (Vector3.up + o * 0.15f).normalized * Lp * 0.5f;
                var tip = mid + (Vector3.up + o * 0.35f).normalized * Lp * 0.5f;
                Rod(b, foot, mid, s * 0.009f, s * 0.008f, stalk, stalk, false);
                Rod(b, mid, tip, s * 0.008f, s * 0.006f, Color.Lerp(stalk, leaf, 0.4f), stalk, false);
                var face = (Vector3.up + o * Range(rng, 0.25f, 0.55f)).normalized; // the blade tilts outward
                HausBlade(b, rng, tip, face, o, s * Range(rng, 0.26f, 0.36f), Vary(rng, leaf, 0.07f));
            }
        }

        // A fan blade at `at` facing `face`, opening away from the stalk toward `o`: two halves of
        // ~95 deg each, split by a deep middle notch, the rim with 2-3 shallow lobes a half; rim
        // cupped up slightly (32 double-sided tris)
        static void HausBlade(Builder b, System.Random rng, Vector3 at, Vector3 face, Vector3 o, float R, Color c)
        {
            var fwd = (o - face * Vector3.Dot(o, face)).normalized;
            var lat = Vector3.Cross(face, fwd).normalized;
            const int steps = 8;
            for (int h = -1; h <= 1; h += 2)
            {
                int lobes = rng.Next(2, 4);
                Vector3 Rim(int j)
                {
                    float u = j / (float)steps;                      // 0 at the notch, 1 at the side
                    float ang = h * Mathf.Lerp(0.05f, 1.35f, u);
                    float r = R * (u < 0.12f ? Mathf.Lerp(0.6f, 1f, u / 0.12f) : 0.88f + 0.12f * Mathf.Abs(Mathf.Cos((u - 0.12f) * lobes * Mathf.PI)));
                    r *= 1f - 0.35f * Mathf.Pow(u, 3f);              // rounding into the wedge base at the sides
                    var d = fwd * Mathf.Cos(ang) + lat * Mathf.Sin(ang);
                    return at + d * r + face * (r * 0.15f);
                }
                for (int j = 0; j < steps; j++)
                {
                    var col = c * (1f + 0.04f * h + 0.03f * (j % 2)); col.a = 1f;
                    Sheet(b, at, Rim(j), Rim(j + 1), col);
                }
            }
        }

        // ---- Blue grama (bouteloua) ----

        // Bouteloua gracilis (shortgrass prairie): a low, dense basal tuft of fine (1-2 mm), curling,
        // grey-green leaves 5-15 cm long; above it slender culms 20-50 cm, each carrying near its
        // tip 1-3 (mostly 2) one-sided comb spikes 2-5 cm long, held out at a wide angle and curled
        // like an eyebrow, the spikelets in two close rows hanging from the underside, purplish when
        // fresh, straw when ripe. `h` = culm height.
        static void AddBlueGrama(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(Grass), new Color(0.66f, 0.76f, 0.62f), 0.7f);
            var straw = new Color(0.80f, 0.72f, 0.52f);
            var fresh = TryColor(plant.fruit, out var fc) ? fc : new Color(0.63f, 0.28f, 0.47f);
            float a0 = Turn(rng), tuft = h * Range(rng, 0.38f, 0.46f);
            for (int i = 0, n = rng.Next(70, 85); i < n; i++) // the curly leaf tuft
            {
                float u = (i + 0.5f) / n;
                float el = Mathf.Lerp(1.4f, 0.7f, Mathf.Sqrt(u)) + Range(rng, -0.15f, 0.15f);
                var az = Around(a0 + i * 2.39996f);
                var d = az * Mathf.Cos(el) + up * Mathf.Sin(el);
                var c = rng.NextDouble() < 0.25 ? Vary(rng, straw) : Vary(rng, leaf, 0.08f);
                GramaBlade(b, root + az * h * 0.05f * Mathf.Sqrt(u), d, tuft * Range(rng, 0.7f, 1.2f), Mathf.Lerp(0.15f, 0.5f, u), h * 0.013f, c);
            }
            for (int i = 0, n = rng.Next(7, 12); i < n; i++) // culms with eyebrow spikes
            {
                var out_ = Around(a0 + i * 2.39996f + 0.7f);
                var foot = root + out_ * h * 0.03f;
                var axis = (up + out_ * Range(rng, 0.1f, 0.35f)).normalized;
                var top = foot + axis * h * Range(rng, 0.75f, 1.05f);
                var stalk = Color.Lerp(leaf, straw, 0.5f);
                Rod(b, foot, top, h * 0.005f, h * 0.003f, stalk, stalk, false);
                var sc = Color.Lerp(fresh, straw, Range(rng, 0.15f, 0.75f));
                float sa = Turn(rng);
                for (int k = 0, ns = rng.Next(1, 4) == 1 ? 1 : 2; k < ns; k++)
                {
                    var at = top - axis * h * 0.07f * k;
                    var o = Around(sa + k * 2.6f);
                    GramaSpike(b, rng, at, axis, o, h * Range(rng, 0.11f, 0.15f), Vary(rng, sc, 0.06f));
                }
            }
        }

        // a fine leaf curling over and down (3 segments, 6 sheets)
        static void GramaBlade(Builder b, Vector3 foot, Vector3 d, float len, float curl, float w, Color c)
        {
            var lat = Vector3.Cross(Vector3.up, d); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
            Vector3 P(float t) => foot + d * (len * t) + Vector3.down * (curl * len * t * t) + lat * (curl * 0.25f * len * t * t);
            var p0 = P(0f); var p1 = P(0.4f); var p2 = P(0.75f); var p3 = P(1f);
            Sheet(b, p0 - lat * w, p0 + lat * w, p1 + lat * w * 0.8f, c);
            Sheet(b, p0 - lat * w, p1 + lat * w * 0.8f, p1 - lat * w * 0.8f, Tone(c, 0.95f));
            Sheet(b, p1 - lat * w * 0.8f, p1 + lat * w * 0.8f, p2 + lat * w * 0.5f, c);
            Sheet(b, p1 - lat * w * 0.8f, p2 + lat * w * 0.5f, p2 - lat * w * 0.5f, Tone(c, 0.95f));
            Sheet(b, p2 - lat * w * 0.5f, p2 + lat * w * 0.5f, p3, Tone(c, 1.05f));
        }

        // one comb spike leaving the culm at `at` toward `o`: a crescent rachis curling up at the end,
        // a dense comb of spikelets hanging from its underside
        static void GramaSpike(Builder b, System.Random rng, Vector3 at, Vector3 axis, Vector3 o, float len, Color c)
        {
            var d0 = (o * 2f + axis * 0.25f).normalized; // ~80 deg off the culm
            var lat = Vector3.Cross(d0, Vector3.up).normalized;
            var down = Vector3.Cross(lat, d0).normalized * -1f; if (down.y > 0f) down = -down;
            const int seg = 5;
            var pts = new Vector3[seg + 1];
            var dir = d0;
            pts[0] = at;
            for (int k = 1; k <= seg; k++) // the rachis bends up into an eyebrow
            {
                dir = (dir - down * 0.16f).normalized;
                pts[k] = pts[k - 1] + dir * (len / seg);
            }
            float w = len * 0.035f;
            for (int k = 0; k < seg; k++)
            {
                var a = pts[k]; var e = pts[k + 1];
                float t = (k + 0.5f) / seg, comb = len * 0.22f * Mathf.Sin(Mathf.PI * Mathf.Lerp(0.18f, 0.95f, t));
                Sheet(b, a + lat * w, e + lat * w, e - lat * w, Tone(c, 0.85f)); // rachis
                // the comb: two rows of spikelets as a fringe hanging below, slightly splayed
                var hang = (down + (e - a).normalized * 0.25f).normalized;
                Sheet(b, a + lat * w, e + lat * w, Vector3.Lerp(a, e, 0.5f) + hang * comb + lat * comb * 0.25f, c);
                Sheet(b, a - lat * w, e - lat * w, Vector3.Lerp(a, e, 0.5f) + hang * comb - lat * comb * 0.25f, Tone(c, 0.92f));
            }
        }

        // ---- Red clover (trifolium) ----

        // Trifolium pratense: a loose clump 20-60 cm of several ascending, leafy stems from a crown,
        // a few long-stalked basal leaves; leaves trifoliate, leaflets elliptic 1.5-3 cm with a pale
        // chevron; each stem ends in a globose-ovoid head 2-3 cm across of 50-200 erect, tubular,
        // pink-purple florets (paler at the base), cupped by a sessile pair of trifoliate leaves.
        // `s` = size * m (Flower form scale).
        static void AddRedClover(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.30f, 0.50f, 0.22f), 0.05f);
            var stemC = new Color(0.40f, 0.52f, 0.26f);
            var petal = Color.Lerp(TryColor(plant.blossom, out var bc) ? bc : new Color(0.85f, 0.31f, 0.56f), new Color(0.96f, 0.58f, 0.82f), 0.5f);
            float H = s * Range(rng, 0.19f, 0.24f);
            float a0 = Turn(rng);
            for (int i = 0, nl = rng.Next(3, 6); i < nl; i++) // long-stalked basal leaves
            {
                var d = Around(a0 + i * 2.39996f);
                var tip = root + (d + up * Range(rng, 0.8f, 1.3f)).normalized * H * Range(rng, 0.22f, 0.32f);
                Rod(b, root, tip, s * 0.0016f, s * 0.0013f, stemC, stemC, false);
                Trefoil(b, rng, tip, d, H * 0.14f, Vary(rng, leaf, 0.06f));
            }
            for (int i = 0, n = rng.Next(4, 6); i < n; i++) // ascending leafy stems, one head each
            {
                var o = Around(a0 + 0.9f + i * 2.39996f);
                float h = H * (i == 0 ? 1f : Range(rng, 0.65f, 0.95f));
                var foot = root + o * H * 0.04f;
                var mid = foot + (o * Range(rng, 0.25f, 0.5f) + up).normalized * h * 0.5f;
                var top = mid + (o * Range(rng, 0.05f, 0.2f) + up).normalized * h * 0.5f;
                Rod(b, foot, mid, s * 0.0024f, s * 0.002f, stemC, stemC, false);
                Rod(b, mid, top, s * 0.002f, s * 0.0016f, stemC, stemC, false);
                // one stalked stem leaf at the bend
                var pd = Around(Turn(rng));
                var pt = mid + (pd + up * 0.6f).normalized * h * 0.12f;
                Rod(b, mid, pt, s * 0.0012f, s * 0.001f, stemC, stemC, false);
                Trefoil(b, rng, pt, pd, H * 0.13f, Vary(rng, leaf, 0.06f));
                // the sessile pair cupping the head
                float pa = Turn(rng);
                Trefoil(b, rng, top - up * H * 0.01f, Around(pa), H * 0.1f, Vary(rng, leaf, 0.06f));
                Trefoil(b, rng, top - up * H * 0.01f, Around(pa + Mathf.PI), H * 0.1f, Vary(rng, leaf, 0.06f));
                ClovHead(b, rng, top + up * H * 0.05f, H * Range(rng, 0.06f, 0.07f), Vary(rng, petal, 0.06f));
            }
        }

        // three elliptic leaflets spreading from `at` around `d`, each with a pale chevron
        static void Trefoil(Builder b, System.Random rng, Vector3 at, Vector3 d, float len, Color c)
        {
            float a = Mathf.Atan2(d.z, d.x);
            var pale = Color.Lerp(c, new Color(0.85f, 0.9f, 0.8f), 0.45f);
            for (int k = -1; k <= 1; k++)
            {
                var dir = new Vector3(Mathf.Cos(a + k * 1.25f), 0.25f, Mathf.Sin(a + k * 1.25f)).normalized;
                Blade(b, at, dir, len, len * 0.24f, len * 0.08f, c, LeafCut.Obovate);
                var side = Vector3.Cross(Vector3.up, dir).normalized;
                var m = at + dir * len * 0.45f + Vector3.up * len * 0.05f; // the chevron, a pale V across the middle
                Sheet(b, m + side * len * 0.16f - dir * len * 0.08f, m + dir * len * 0.06f, m + dir * len * 0.01f, pale);
                Sheet(b, m - side * len * 0.16f - dir * len * 0.08f, m + dir * len * 0.01f, m + dir * len * 0.06f, pale);
            }
        }

        // a globose-ovoid head of erect tubular florets: pale bases, pink-purple tips
        static void ClovHead(Builder b, System.Random rng, Vector3 c, float r, Color petal)
        {
            var pale = Color.Lerp(petal, Color.white, 0.55f);
            AddGem(b, c, new Vector3(r * 0.72f, r * 0.8f, r * 0.72f), Tone(petal, 0.95f), Vector3.up); // the packed core
            int n = 36;
            for (int i = 0; i < n; i++)
            {
                float y = 1f - 1.55f * (i + 0.5f) / n; // the upper ~3/4 of the ball
                float rad = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y)), a = i * 2.39996f;
                var d = new Vector3(Mathf.Cos(a) * rad, y * 1.15f, Mathf.Sin(a) * rad).normalized;
                var flo = (d + Vector3.up * 0.45f).normalized; // florets point up and out
                var foot = c + d * r * 0.55f;
                var tip = foot + flo * r * 0.6f;
                var side = Vector3.Cross(flo, d); side = side.sqrMagnitude < 1e-5f ? Vector3.right : side.normalized;
                var col = Vary(rng, petal, 0.07f);
                Sheet(b, foot - side * r * 0.2f, foot + side * r * 0.2f, tip, Color.Lerp(col, pale, 0.3f));
                var side2 = Vector3.Cross(flo, side).normalized;
                Sheet(b, foot - side2 * r * 0.18f, foot + side2 * r * 0.18f, tip, col);
            }
        }

        // ---- Wild onion (allium) ----

        // Allium (genus; steppe onions such as A. rotundum, A. sphaerocephalon, chives): a small
        // clump of bulbs with a few narrow, linear, often hollow, grey-green leaves about half the
        // scape's height, arching; 1-4 leafless, straight scapes 20-60 cm, each topped by a dense
        // globose to hemispheric umbel 2-5 cm across of many small six-tepalled star or bell flowers
        // on short pedicels, a papery spathe at its base. `s` = size * m (Flower form scale).
        static void AddWildOnion(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.42f, 0.56f, 0.40f), 0.05f);
            var scapeC = new Color(0.45f, 0.60f, 0.36f);
            var petal = Color.Lerp(TryColor(plant.blossom, out var bc) ? bc : new Color(0.63f, 0.44f, 0.85f), new Color(0.84f, 0.7f, 0.96f), 0.35f);
            float H = s * Range(rng, 0.2f, 0.26f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(10, 15); i < n; i++) // narrow arching leaves
            {
                var d = Around(a0 + i * 2.39996f);
                var dir = (d * Range(rng, 0.25f, 0.6f) + up).normalized;
                var c = rng.NextDouble() < 0.2 ? Vary(rng, new Color(0.72f, 0.66f, 0.45f)) : Vary(rng, leaf, 0.06f); // some withering
                GramaBlade(b, root + d * H * 0.02f, dir, H * Range(rng, 0.45f, 0.7f), Range(rng, 0.15f, 0.4f), H * 0.013f, c);
            }
            for (int i = 0, n = rng.Next(2, 5); i < n; i++) // scapes with umbels
            {
                var o = Around(a0 + 1.3f + i * 2.39996f);
                var top = root + o * H * 0.03f + (up + o * Range(rng, 0.04f, 0.14f)).normalized * H * (i == 0 ? 1f : Range(rng, 0.78f, 0.95f));
                Rod(b, root + o * H * 0.02f, top, s * 0.0024f, s * 0.002f, scapeC, scapeC, false);
                float r = H * Range(rng, 0.065f, 0.08f);
                var c = top + up * r * 0.85f;
                // the papery spathe, split and folded back under the umbel
                var sp = new Color(0.86f, 0.82f, 0.70f);
                Sheet(b, top - o * r * 0.15f, top + o * r * 0.15f, top - up * r * 0.6f + o * r * 0.5f, sp);
                AddGem(b, c, new Vector3(r * 0.6f, r * 0.6f, r * 0.6f), Tone(petal, 0.75f), up); // the packed pedicels and buds
                int nf = 34;
                for (int k = 0; k < nf; k++) // star flowers over the upper ~4/5 of a ball
                {
                    float y = 1f - 1.7f * (k + 0.5f) / nf;
                    float rad = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y)), a = k * 2.39996f;
                    var d = new Vector3(Mathf.Cos(a) * rad, y, Mathf.Sin(a) * rad);
                    OnionStar(b, c + d * r * 0.88f, d, r * 0.3f, Vary(rng, petal, 0.07f));
                }
            }
        }

        // one small six-tepalled flower facing `n`: two crossed triangles (a hexagram), 4 tris
        static void OnionStar(Builder b, Vector3 at, Vector3 n, float r, Color c)
        {
            var (u, v) = Across(n);
            var lift = n * r * 0.25f;
            Vector3 P(int k) => at + (u * Mathf.Cos(k * 1.0472f) + v * Mathf.Sin(k * 1.0472f)) * r + (k % 2 == 0 ? lift : lift * 0.6f);
            Sheet(b, P(0), P(2), P(4), c);
            Sheet(b, P(1), P(3), P(5), Tone(c, 0.92f));
        }

        // ---- Woolly fringe-moss (racomitrium_lanuginosum) (w10) ----

        // Racomitrium lanuginosum (tools/dossiers/plants/racomitrium_lanuginosum.md): broad, low,
        // lumpy hummocks and mats of irregularly branched shoots up to 12 cm long, every leaf ending
        // in a long toothed hyaline hair point, so the surface is a hoary grey-white fleece over
        // olive-brown shoots, browner and darker in the sides. `r` = old Moss scale (hummock radius).
        static void AddWoollyFringeMoss(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var olive = Shade(rng, L(new Color(0.60f, 0.60f, 0.40f)), 0.05f);
            var hoar = Shade(rng, new Color(0.90f, 0.92f, 0.86f), 0.04f);
            var foot = new Color(0.40f, 0.34f, 0.24f);
            int n = rng.Next(2, 5);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float R = r * (i == 0 ? Range(rng, 0.95f, 1.15f) : Range(rng, 0.55f, 0.8f));
                var c = root + (i == 0 ? Vector3.zero : Around(a0 + i * 2.1f + Range(rng, -0.4f, 0.4f)) * r * Range(rng, 0.8f, 1.05f));
                float hk = Range(rng, 0.6f, 0.75f);
                // the fleece: the dome's top is grey-white, its sides olive-brown
                W5Dome(b, rng, c, R, R * hk, Color.Lerp(olive, hoar, 0.7f), Color.Lerp(foot, olive, 0.5f), 0.09f);
                // the lumpy top: a few low bulges of fleece
                for (int k = 0, nb = i == 0 ? rng.Next(2, 4) : rng.Next(0, 2); k < nb; k++)
                {
                    var q = c + Around(Turn(rng)) * R * Range(rng, 0.25f, 0.6f);
                    float rr = R * Range(rng, 0.3f, 0.45f), dy = R * hk * (1f - Mathf.Pow((q - c).magnitude / R, 2f)) * 0.8f;
                    W5Dome(b, rng, q + Vector3.up * dy, rr, rr * 0.55f, Tone(hoar, Range(rng, 0.95f, 1.03f)), Color.Lerp(olive, hoar, 0.5f), 0.1f);
                }
                // shoot tips standing out of it: an olive shoot ending in a white hair tuft
                for (int k = 0, m = 5 + (int)(6 * R / r); k < m; k++)
                {
                    float az = Turn(rng), el = Mathf.Acos(Range(rng, 0.2f, 1f));
                    var d = Around(az) * Mathf.Sin(el) + Vector3.up * Mathf.Cos(el);
                    var p = c + new Vector3(d.x * R, d.y * R * hk, d.z * R) * 0.95f;
                    var nrm = (new Vector3(d.x, d.y / hk, d.z).normalized + Around(Turn(rng)) * 0.35f).normalized;
                    float len = R * Range(rng, 0.1f, 0.16f);
                    var mid = p + nrm * len * 0.55f;
                    Rod(b, p, mid, R * 0.022f, R * 0.016f, Tone(olive, Range(rng, 0.85f, 1.05f)), olive, false);
                    var bend = (nrm + Around(Turn(rng)) * 0.6f).normalized;
                    Rod(b, mid, mid + bend * len * 0.6f, R * 0.02f, R * 0.003f, Tone(hoar, Range(rng, 0.94f, 1.06f)), hoar, false);
                }
            }
        }

        // ---- Stair-step moss (hylocomium_splendens) (w10) ----

        // Hylocomium splendens (tools/dossiers/plants/hylocomium_splendens.md): a loose carpet of
        // feathery, bi- to tripinnate fronds on red-brown stems; each year's frond rises from near
        // the middle of the last one, so a shoot climbs in arching "steps" (2-3 in the tundra), the
        // old fronds browner and lower, the new ones yellow-olive and lifted. `r` = old Moss scale.
        static void AddStairStepMoss(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var fresh = Shade(rng, L(new Color(0.68f, 0.82f, 0.30f)), 0.05f);
            var old = Color.Lerp(fresh, new Color(0.45f, 0.38f, 0.20f), 0.45f);
            var stem = new Color(0.55f, 0.22f, 0.12f);
            float R = r * Range(rng, 1.0f, 1.2f);
            W5Dome(b, rng, root, R * 0.8f, R * 0.07f, Tone(old, 0.85f), new Color(0.32f, 0.27f, 0.16f), 0.12f);
            int n = rng.Next(9, 13);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float az = a0 + i * 2.39996f + Range(rng, -0.3f, 0.3f);
                var foot = root + Around(az) * R * Mathf.Sqrt((i + 0.5f) / n) * 0.7f + Vector3.up * R * 0.04f;
                var dir = Around(Turn(rng)); // the shoots criss-cross into one carpet
                float Lf = R * Range(rng, 0.85f, 1.05f), rise = Range(rng, 0.25f, 0.4f);
                int steps = rng.NextDouble() < 0.75 ? 2 : 3;
                for (int k = 0; k < steps; k++)
                {
                    bool top = k == steps - 1;
                    var leaf = top ? Tone(fresh, Range(rng, 0.95f, 1.08f)) : Color.Lerp(old, fresh, k * 0.4f);
                    GFrond(b, foot, dir, Lf, rise, 0.22f, 0.12f, top ? 5 : 4, 0.42f, 0.7f, 0, 0.2f, false, leaf, stem, 0f, leaf, 0.8f);
                    // next year's frond from near the middle of this one, steeper and a little shorter
                    var d0 = dir * Mathf.Cos(rise) + Vector3.up * Mathf.Sin(rise);
                    foot = foot + d0 * Lf * 0.45f + Vector3.down * 0.22f * Lf * 0.2f;
                    dir = Around(Mathf.Atan2(dir.x, dir.z) + Range(rng, -0.35f, 0.35f));
                    Lf *= Range(rng, 0.85f, 0.95f); rise = Mathf.Min(rise + 0.15f, 0.7f);
                }
            }
        }

        // ---- Sheepgrass (leymus_chinensis) (w10) ----

        // Leymus chinensis (tools/dossiers/plants/leymus_chinensis.md): a rhizomatous steppe grass
        // in loose patches - laxly tufted shoots a little apart along the rhizome, each a fan of
        // stiff, flat-to-rolled, glaucous blue-grey blades (7-18 x 0.3-0.6 cm) held at 30-60
        // degrees - and erect culms 40-90 cm with 4-5 nodes, ending in a narrow, stiffly erect
        // spike (7-15 x 1-1.5 cm) of overlapping spikelets in two rows. `h` = the tallest culm.
        static void AddSheepgrass(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var leaf = Shade(rng, L(new Color(0.50f, 0.66f, 0.62f)), 0.05f); // glaucous
            var spike = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, leaf, 0.5f) : new Color(0.66f, 0.70f, 0.56f);
            var culmC = Color.Lerp(leaf, new Color(0.72f, 0.72f, 0.55f), 0.35f);
            int tufts = rng.Next(3, 6);
            float a0 = Turn(rng);
            for (int t = 0; t < tufts; t++)
            {
                var c0 = root + (t == 0 ? Vector3.zero : Around(a0 + t * 2.39996f) * h * Range(rng, 0.12f, 0.3f));
                for (int i = 0, n = rng.Next(6, 10); i < n; i++) // stiff blades, little droop
                {
                    var dir = Around(a0 + t + i * 2.39996f) * Range(rng, 0.3f, 0.85f) + Vector3.up;
                    Blade(b, Spread(rng, c0, 0.015f * h), dir, h * Range(rng, 0.28f, 0.42f), h * 0.02f, h * Range(rng, 0.03f, 0.08f), Vary(rng, leaf), LeafCut.Lance);
                }
                for (int i = 0, n = rng.Next(0, 3) == 0 ? 0 : 1; i < n; i++) // the culms with their spikes
                {
                    var out_ = Around(Turn(rng));
                    var foot = Spread(rng, c0, 0.02f * h);
                    var top = foot + (Vector3.up + out_ * Range(rng, 0.03f, 0.12f)).normalized * h * Range(rng, 0.8f, 1f);
                    var mid = Vector3.Lerp(foot, top, 0.45f);
                    Rod(b, foot, mid, h * 0.005f, h * 0.0042f, culmC, culmC, false);
                    Rod(b, mid, top, h * 0.0042f, h * 0.0035f, culmC, culmC, false);
                    Blade(b, Vector3.Lerp(foot, top, 0.25f), out_ * 0.7f + Vector3.up, h * 0.16f, h * 0.012f, h * 0.03f, Vary(rng, leaf), LeafCut.Lance);
                    Blade(b, mid, -out_ * 0.6f + Vector3.up, h * 0.12f, h * 0.011f, h * 0.02f, Vary(rng, leaf), LeafCut.Lance);
                    // the spike: spikelets alternating in two rows, pressed against the axis
                    var axis = (top - mid).normalized;
                    var side = Vector3.Cross(axis, out_).normalized;
                    float sl = h * Range(rng, 0.14f, 0.18f);
                    var sb = top - axis * sl;
                    for (int k = 0; k < 7; k++)
                    {
                        float u = (k + 0.3f) / 7f, sg = k % 2 == 0 ? 1f : -1f;
                        var at = Vector3.Lerp(sb, top, u);
                        float len = sl * 0.24f * (1f - 0.35f * u), w = h * 0.009f;
                        var tip = at + (axis + side * sg * 0.35f).normalized * len;
                        var c = Tone(Vary(rng, spike, 0.08f), 1f + 0.05f * sg);
                        Sheet(b, at - out_ * w, at + out_ * w, tip, c);
                        Sheet(b, at + side * sg * w * 0.6f, at - side * sg * w * 0.2f, tip, Tone(c, 0.94f));
                    }
                }
            }
        }

        // ---- Sunflower (helianthus) (w10) ----

        // Helianthus annuus, wild type (tools/dossiers/plants/helianthus.md): a coarse, rough-hairy
        // annual 1-3 m, one stout stem branching in its upper half; big alternate, broadly ovate to
        // heart-shaped, toothed leaves (10-40 cm) on long stalks, drooping a little, smaller upward;
        // several heads 5-15 cm across - a dark red-brown disc ringed by 15-25 broad golden rays over
        // a cup of green bracts - the main one at the top, turned sideways to the east. `s` = old
        // Flower scale.
        static void AddSunflower(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var stemC = new Color(0.36f, 0.48f, 0.22f);
            var leaf = Shade(rng, L(new Color(0.38f, 0.60f, 0.24f)), 0.05f);
            var ray = TryColor(plant.blossom, out var bc) ? bc : new Color(0.96f, 0.78f, 0.12f);
            float h = s * Range(rng, 0.34f, 0.44f);
            var lean = Around(Turn(rng)) * Range(rng, 0.02f, 0.06f);
            var top = root + (up + lean).normalized * h;
            float r0 = h * 0.018f;
            AddLimb(b, root - up * 0.002f, Vector3.Lerp(root, top, 0.5f), r0, r0 * 0.8f, stemC);
            AddLimb(b, Vector3.Lerp(root, top, 0.5f), top, r0 * 0.8f, r0 * 0.5f, stemC);
            // leaves spiral up the stem, large below, small at the top, on long stalks
            float a = Turn(rng);
            int nl = rng.Next(8, 11);
            for (int i = 0; i < nl; i++, a += 2.39996f)
            {
                float t = 0.12f + 0.8f * i / nl;
                var at = Vector3.Lerp(root, top, t);
                var d = Around(a);
                float size = Mathf.Lerp(1f, 0.5f, t);
                var pe = at + (d + up * 0.5f).normalized * h * 0.07f * size;
                Rod(b, at, pe, r0 * 0.3f, r0 * 0.22f, stemC, stemC, false);
                Blade(b, pe, d + up * Range(rng, -0.1f, 0.15f), h * 0.26f * size, h * 0.2f * size, h * 0.07f * size, Vary(rng, leaf), LeafCut.Ovate);
            }
            // the heads: the main one on top, nodding to one side; 1-3 smaller on side branches
            var eastward = Around(Turn(rng));
            SunHead(b, rng, top, (eastward + up * 0.5f).normalized, h * Range(rng, 0.09f, 0.11f), ray, leaf);
            for (int k = 0, n = rng.Next(1, 4); k < n; k++)
            {
                var at = Vector3.Lerp(root, top, Range(rng, 0.55f, 0.8f));
                var d = Around(a + k * 2.1f);
                var tip = at + (d * 0.55f + up).normalized * h * Range(rng, 0.2f, 0.3f);
                Rod(b, at, tip, r0 * 0.4f, r0 * 0.28f, stemC, stemC, false);
                Blade(b, Vector3.Lerp(at, tip, 0.5f), d + up * 0.1f, h * 0.1f, h * 0.08f, h * 0.03f, Vary(rng, leaf), LeafCut.Ovate);
                SunHead(b, rng, tip, (eastward + d * 0.4f + up * 0.6f).normalized, h * Range(rng, 0.06f, 0.075f), ray, leaf);
            }
        }

        // One sunflower head facing `face`: a slightly domed dark disc, a ring of broad golden rays
        // tilted a little forward, and green bracts behind. ~60 tris.
        static void SunHead(Builder b, System.Random rng, Vector3 at, Vector3 face, float r, Color ray, Color green)
        {
            var (u, v) = Across(face);
            var c = at + face * r * 0.15f;
            var disc = new Color(0.30f, 0.16f, 0.07f);
            const int n = 10;
            Vector3 Rim(int k, float rr) => c + (u * Mathf.Cos(k * Mathf.PI * 2f / n) + v * Mathf.Sin(k * Mathf.PI * 2f / n)) * rr;
            var apex = c + face * r * 0.12f;
            for (int k = 0; k < n; k++)
            {
                b.AddTri(Rim(k, r * 0.42f), Rim(k + 1, r * 0.42f), apex, Tone(disc, 0.9f + 0.1f * (k % 2)), c - face * r);
                b.AddTri(Rim(k + 1, r * 0.45f), Rim(k, r * 0.45f), c - face * r * 0.25f, Tone(green, 0.8f), c + face * r); // the back
            }
            int nr = rng.Next(17, 23);
            float a0 = Turn(rng);
            for (int k = 0; k < nr; k++)
            {
                float a = a0 + k * Mathf.PI * 2f / nr;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var side = Vector3.Cross(face, d);
                float L = r * Range(rng, 0.9f, 1.05f), w = r * 0.2f;
                var foot = c + d * r * 0.4f;
                var mid = foot + d * L * 0.45f + face * r * 0.03f;
                var tip = foot + d * L + face * r * Range(rng, -0.05f, 0.12f);
                var col = Vary(rng, ray, 0.05f);
                Sheet(b, foot - side * w * 0.6f, mid + side * w, tip, col);
                Sheet(b, foot - side * w * 0.6f, tip, mid - side * w, Tone(col, 0.95f));
            }
            for (int k = 0; k < 8; k++) // the bracts, pointed, behind the rays
            {
                float a = a0 + (k + 0.5f) * Mathf.PI * 2f / 8f;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var side = Vector3.Cross(face, d);
                var foot = c + d * r * 0.4f - face * r * 0.1f;
                Sheet(b, foot - side * r * 0.1f, foot + side * r * 0.1f, foot + d * r * 0.62f - face * r * 0.12f, Vary(rng, green, 0.06f));
            }
        }

        // ---- Wild angelica (angelica) (w10) ----

        // Angelica sylvestris (tools/dossiers/plants/angelica.md): a robust perennial 1-2 m - a
        // leafy base of big 2-3-pinnate leaves (to 60 cm) with ovate, toothed leaflets on long
        // channelled stalks; one stout, hollow, purple-flushed stem branching above, each branch
        // from an inflated, bladder-like sheath; domed compound umbels 3-15 cm across of 15-40 rays,
        // each ray ending in a ball-like umbellet of small white-to-pink flowers, the terminal umbel
        // largest. `s` = old Flower scale.
        static void AddWildAngelica(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var stemC = Color.Lerp(new Color(0.40f, 0.48f, 0.26f), new Color(0.46f, 0.26f, 0.30f), Range(rng, 0.4f, 0.75f));
            var leaf = Shade(rng, L(new Color(0.30f, 0.50f, 0.20f)), 0.05f);
            var flower = TryColor(plant.blossom, out var bc) ? bc : new Color(0.96f, 0.94f, 0.88f);
            float h = s * Range(rng, 0.36f, 0.46f);
            float a = Turn(rng);
            // the basal leaves: a long stalk arching out, three pinnae of ovate leaflets
            for (int i = 0, n = rng.Next(3, 5); i < n; i++, a += 2.39996f)
            {
                var d = Around(a);
                float Lp = h * Range(rng, 0.22f, 0.3f);
                var end = root + (d * 0.75f + up).normalized * Lp;
                Rod(b, root, end, h * 0.008f, h * 0.006f, stemC, stemC, false);
                for (int k = -1; k <= 1; k++)
                {
                    var pd = (d + Vector3.Cross(up, d) * (k * 0.9f) + up * 0.1f).normalized;
                    float lp = h * (k == 0 ? 0.16f : 0.12f);
                    var pe = end + pd * lp;
                    Rod(b, end, pe, h * 0.004f, h * 0.003f, stemC, stemC, false);
                    var side = Vector3.Cross(up, pd).normalized;
                    Blade(b, pe, pd + up * 0.05f, h * 0.1f, h * 0.045f, h * 0.012f, Vary(rng, leaf), LeafCut.Ovate, true);
                    Blade(b, Vector3.Lerp(end, pe, 0.5f), (pd + side).normalized, h * 0.085f, h * 0.04f, h * 0.012f, Vary(rng, leaf), LeafCut.Ovate, true);
                    Blade(b, Vector3.Lerp(end, pe, 0.5f), (pd - side).normalized, h * 0.085f, h * 0.04f, h * 0.012f, Vary(rng, leaf), LeafCut.Ovate, true);
                }
            }
            // the stem and its branches
            var top = root + (up + Around(Turn(rng)) * 0.04f).normalized * h;
            float r0 = h * 0.016f;
            AddLimb(b, root - up * 0.002f, Vector3.Lerp(root, top, 0.55f), r0, r0 * 0.85f, stemC);
            AddLimb(b, Vector3.Lerp(root, top, 0.55f), top, r0 * 0.85f, r0 * 0.6f, stemC);
            Angelumbel(b, rng, top, up, h * Range(rng, 0.1f, 0.12f), 20, flower, stemC);
            var sheathC = Color.Lerp(stemC, new Color(0.70f, 0.72f, 0.52f), 0.45f);
            for (int k = 0, n = rng.Next(2, 4); k < n; k++)
            {
                float t = Range(rng, 0.5f, 0.75f);
                var at = Vector3.Lerp(root, top, t);
                var d = Around(a + k * 2.4f);
                Bead(b, at + (d * 0.4f + up).normalized * h * 0.03f, new Vector3(h * 0.016f, h * 0.035f, h * 0.016f), sheathC, (d * 0.4f + up).normalized, 0);
                var tip = at + (d * 0.6f + up).normalized * h * (1f - t) * Range(rng, 0.85f, 1.05f);
                Rod(b, at, tip, r0 * 0.45f, r0 * 0.32f, stemC, stemC, false);
                Angelumbel(b, rng, tip, (d * 0.3f + up).normalized, h * Range(rng, 0.07f, 0.085f), 14, flower, stemC);
            }
        }

        // A domed compound umbel at `at` on `axis`: `n` rays spreading up to ~75 degrees, their
        // tips on a dome of radius r, each with a ball-like umbellet
        static void Angelumbel(Builder b, System.Random rng, Vector3 at, Vector3 axis, float r, int n, Color flower, Color stemC)
        {
            var (u, v) = Across(axis);
            for (int k = 0; k < n; k++)
            {
                float y = 1f - 0.75f * (k + 0.5f) / n, rad = Mathf.Sqrt(1f - y * y), az = k * 2.39996f;
                var d = (axis * y + (u * Mathf.Cos(az) + v * Mathf.Sin(az)) * rad).normalized;
                var tip = at + d * r;
                Rod(b, at, tip, r * 0.025f, r * 0.02f, stemC, stemC, false);
                Bead(b, tip + d * r * 0.12f, new Vector3(r * 0.3f, r * 0.22f, r * 0.3f), Vary(rng, flower, 0.04f), d, 0);
            }
        }

        // ---- Lion's ear (leonotis) (w10) ----

        // Leonotis leonurus (tools/dossiers/plants/leonotis.md): a soft-wooded shrub 2-3 m tall and
        // ~1.5 m wide - many straight, square, erect stems from a woody base, with opposite narrow
        // lance-shaped leaves 5-10 cm on the lower parts; the upper ~0.9 m carries 2-5 spaced
        // tiers (verticillasters), each a ball of spiny green calyces ringed by many curved, furry,
        // orange tubular flowers 4-5 cm long, radiating outward and curving up. `s` = old Flower scale.
        static void AddLionsEar(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var stemC = new Color(0.40f, 0.44f, 0.26f);
            var leaf = Shade(rng, L(new Color(0.30f, 0.44f, 0.20f)), 0.05f);
            var petal = TryColor(plant.blossom, out var bc) ? bc : new Color(0.94f, 0.44f, 0.06f);
            var calyx = new Color(0.42f, 0.48f, 0.24f);
            float h = s * Range(rng, 0.38f, 0.48f);
            float a0 = Turn(rng);
            int n = rng.Next(3, 6);
            for (int i = 0; i < n; i++)
            {
                var o = Around(a0 + i * 2.39996f);
                var foot = root + o * h * 0.03f * Range(rng, 0.3f, 1f);
                float hi = h * Range(rng, 0.78f, 1f);
                var top = foot + (up + o * Range(rng, 0.15f, 0.35f)).normalized * hi;
                Rod(b, foot, Vector3.Lerp(foot, top, 0.5f), h * 0.009f, h * 0.007f, stemC, stemC, false);
                Rod(b, Vector3.Lerp(foot, top, 0.5f), top, h * 0.007f, h * 0.005f, stemC, stemC, false);
                // opposite pairs of narrow leaves on the lower 55%, each pair turned 90 degrees
                float la = Turn(rng);
                for (int k = 0; k < 3; k++, la += Mathf.PI * 0.5f)
                {
                    var at = Vector3.Lerp(foot, top, 0.14f + 0.16f * k);
                    for (int sgn = -1; sgn <= 1; sgn += 2)
                        Blade(b, at, Around(la) * sgn + up * 0.35f, h * 0.1f * (1f - 0.12f * k), h * 0.018f, h * 0.02f, Vary(rng, leaf), LeafCut.Lance);
                }
                // the tiers, spaced up the top ~40%, the uppermost the smallest
                int tiers = rng.Next(2, 4);
                for (int k = 0; k < tiers; k++)
                {
                    var at = Vector3.Lerp(foot, top, 0.62f + 0.38f * k / Mathf.Max(1, tiers - 1) * 0.97f);
                    float r = h * 0.085f * (1f - 0.15f * k);
                    Bead(b, at, new Vector3(r * 0.4f, r * 0.34f, r * 0.4f), Vary(rng, calyx, 0.06f), up, 0);
                    float ta = Turn(rng);
                    for (int f = 0, nf = 13; f < nf; f++) // the furry tubes, radiating and rising
                    {
                        var d = Around(ta + f * Mathf.PI * 2f / nf + Range(rng, -0.12f, 0.12f));
                        var b0 = at + d * r * 0.25f + up * r * Range(rng, -0.12f, 0.15f);
                        var tip = b0 + (d + up * Range(rng, 0.35f, 0.75f)).normalized * r * Range(rng, 0.8f, 0.95f);
                        Rod(b, b0, tip, r * 0.11f, r * 0.05f, Vary(rng, petal, 0.06f), petal, false);
                    }
                }
            }
        }

        // ---- Phyllotheca (phyllotheca) (w10) ----

        // Phyllotheca australis (tools/dossiers/plants/phyllotheca.md): a Gondwanan Permian-Triassic
        // horsetail - slender, jointed, little-branched stems; at every node a short cup-like sheath
        // from which radiate ~20 long, linear, single-veined leaves, longer than the internode,
        // spreading and curving upward, so each joint is a star; the whorls smaller toward the tip;
        // spore cones (strobili) at some shoot tips. `h` = old Horsetail scale (tallest stem).
        static void AddPhyllotheca(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var green = Shade(rng, L(Horsetail)) * 1.3f;
            var leafC = Tone(green, 1.08f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : Sporangium;
            int shoots = rng.Next(2, 5);
            for (int i = 0; i < shoots; i++)
            {
                var foot = root + Around(Turn(rng)) * Range(rng, 0.03f, 0.25f) * h;
                var dir = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.05f, 0.2f)).normalized;
                float len = h * Range(rng, 0.75f, 1.05f);
                var at = new List<Vector3>();
                const int nodes = 6;
                JointStem(b, foot, dir, len, h * 0.014f, h * 0.007f, nodes, green, Tone(green, 0.5f), 0.1f, 4, false, at);
                float internode = len / nodes;
                for (int k = 1; k <= nodes; k++) // a star of long linear leaves at every joint
                {
                    float t = k / (float)nodes;
                    float ll = internode * Mathf.Lerp(1.9f, 0.9f, t) * Range(rng, 0.9f, 1.1f);
                    float a0 = Turn(rng);
                    int nl = k == nodes ? 6 : 8;
                    var (u, v) = Across(dir);
                    for (int j = 0; j < nl; j++)
                    {
                        float a = a0 + j * Mathf.PI * 2f / nl;
                        var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                        var d = (o + dir * Range(rng, 0.7f, 1.1f)).normalized; // spreading, rising
                        var side = Vector3.Cross(d, o).normalized;
                        var b0 = at[k] + o * h * 0.012f;
                        float w = h * 0.006f;
                        Sheet(b, b0 - side * w, b0 + side * w, b0 + d * ll + dir * ll * 0.12f, Vary(rng, leafC, 0.06f));
                    }
                }
                // a spore cone on the tip of some shoots
                if (showCones && rng.NextDouble() < 0.5)
                    Strobilus(b, rng, at[nodes], dir, h * 0.1f, h * 0.022f, Shade(rng, cone, 0.08f));
            }
        }

        // ---- Dictyophyllum (dictyophyllum) (w10) ----

        // Dictyophyllum (Dipteridaceae, Triassic-Jurassic; tools/dossiers/plants/dictyophyllum.md),
        // drawn like its living relative Dipteris: fronds a little apart on a creeping rhizome, each a
        // long, bare stipe topped by a palmate wheel of 8-14 long segments joined at the base, each
        // segment deeply pinnatifid - a comb of many rounded-triangular lobes either side of a strong
        // midrib (D. nilssonii, D. acutilobum) - the wheel held tilted like a half-open umbrella.
        // `s` = old ground-fern scale.
        static void AddDictyophyllum(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.55f, 0.85f)) * 1.05f;
            var stipeC = new Color(0.33f, 0.27f, 0.17f);
            var line = Around(Turn(rng));
            int n = rng.Next(2, 4);
            for (int i = 0; i < n; i++)
            {
                var foot = root + line * ((i - (n - 1) * 0.5f) * 0.32f * s) + Around(Turn(rng)) * Range(rng, 0f, 0.07f) * s;
                float h = s * Range(rng, 0.5f, 0.75f);
                var lean = Around(Turn(rng));
                var top = foot + Vector3.up * h + lean * Range(rng, 0.08f, 0.2f) * h;
                Rod(b, foot - Vector3.up * 0.01f * s, Vector3.Lerp(foot, top, 0.5f), 0.011f * s, 0.009f * s, Vary(rng, stipeC), stipeC, false);
                Rod(b, Vector3.Lerp(foot, top, 0.5f), top, 0.009f * s, 0.007f * s, Vary(rng, stipeC), stipeC, false);
                var tilt = (Vector3.up + lean * Range(rng, 0.3f, 0.6f)).normalized;
                var u = Vector3.Cross(tilt, Vector3.right).normalized; var v = Vector3.Cross(tilt, u);
                int segs = rng.Next(8, 13);
                float span = Range(rng, 4.2f, 5.4f), a0 = Turn(rng); // the wheel opens round ~240-310 deg
                float len = s * Range(rng, 0.45f, 0.55f);
                var c = Vary(rng, leaf);
                for (int k = 0; k < segs; k++)
                {
                    float f = (k + 0.5f) / segs, a = a0 + span * (f - 0.5f) + Range(rng, -0.05f, 0.05f);
                    var d = (u * Mathf.Cos(a) + v * Mathf.Sin(a) - tilt * 0.28f).normalized; // dipping like an umbrella's arms
                    float mid = 1f - Mathf.Abs(f - 0.5f) * 2f;
                    float l = len * Mathf.Lerp(0.7f, 1.05f, mid) * Range(rng, 0.92f, 1.06f);
                    var face = (tilt - d * Vector3.Dot(tilt, d)).normalized;
                    var cc = c * Range(rng, 0.94f, 1.06f);
                    var start = top + d * 0.03f * s;
                    Rod(b, start, start + d * l * 0.95f, 0.005f * s, 0.002f * s, Tone(cc, 0.8f), cc, false); // the midrib
                    GPinna(b, start, d, face, l, 7, 0.3f, false, cc); // the pinnatifid lobes
                }
            }
        }

        // ---- Holly (ilex) ----

        // Ilex (drawn as European holly, I. aquifolium, the familiar species): an evergreen shrub
        // or small tree, as a ground shrub 2-4 m, dense, broadly conical to egg-shaped (taller than
        // wide), smooth grey bark; leaves alternate, stiff, very glossy dark green above, paler
        // below, 5-10 cm, wavy with 3-7 sharp spines a side (smooth higher up); females carry
        // clusters of 2-6 glossy scarlet berries (6-10 mm) along the twigs in the leaf axils.
        // `r` = old Shrub scale.
        static void AddHolly(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = new Color(0.50f, 0.50f, 0.46f);
            var leaf = Tone(L(new Color(0.25f, 0.47f, 0.27f)), Range(rng, 0.95f, 1.08f));
            var berry = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.12f, 0.16f);
            bool female = rng.NextDouble() < 0.7;
            float H = r * Range(rng, 2.3f, 2.7f), W = H * Range(rng, 0.46f, 0.52f); // crown half-width at the foot
            // a dark inner mass that hides the inside, egg-shaped, widest low down
            AddCone(b, rng, root + up * H * 0.04f, W * 0.6f, H * 0.55f, Tone(leaf, 0.6f)); // the dense dark inside
            Bead(b, root + up * H * 0.55f, new Vector3(W * 0.32f, H * 0.2f, W * 0.32f), Tone(leaf, 0.6f), up, 0); // its rounded top
            Rod(b, root - up * r * 0.05f, root + up * H * 0.7f, r * 0.07f, r * 0.03f, bark, bark, false); // the leader
            float a0 = Turn(rng);
            int tips = rng.Next(22, 26);
            for (int k = 0; k < tips; k++)
            {
                float t = (k + 0.5f) / tips;
                float y = Mathf.Lerp(0.06f, 0.9f, Mathf.Pow(t, 1.25f)); // height on the crown, 0 = foot (more tips low, where it is wide)
                float rad = W * Mathf.Pow(1f - y, 0.5f) * Mathf.Lerp(0.85f, 1f, Mathf.Clamp01(y * 5f)); // a broad, rounded cone, foliage to the ground
                var d = Around(a0 + k * 2.39996f);
                var at = root + d * rad * Range(rng, 0.9f, 1.05f) + up * (H * y);
                var from = root + up * Mathf.Max(H * 0.1f, H * y - rad * 0.6f) + d * rad * 0.1f;
                AddLimb(b, from, at, r * 0.02f, r * 0.012f, bark);
                var dir = (d * (y > 0.8f ? 1.6f : 1f) + up * Range(rng, 0.4f, 1.1f) + Around(Turn(rng)) * 0.35f).normalized; // twigs every which way, no tiers
                HollySpray(b, rng, at, dir, r * Mathf.Lerp(1.05f, 0.75f, y), leaf, female && rng.NextDouble() < 0.7, berry, y > 0.75f);
            }
        }

        // a leafy twig tip: 6-8 glossy, wavy, spiny leaves alternate along a short twig, berries in the axils
        static void HollySpray(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, Color leaf, bool fruit, Color berry, bool smooth)
        {
            var up = Vector3.up;
            var side = Vector3.Cross(up, dir); side = side.sqrMagnitude < 1e-5f ? Vector3.right : side.normalized;
            int n = rng.Next(7, 10);
            for (int k = 0; k < n; k++)
            {
                float t = (k + 0.5f) / n;
                var p = at - dir * len * 0.5f * (1f - t);
                var s = side * (k % 2 == 0 ? 1f : -1f);
                var d = (s * 0.9f + dir * 0.7f + up * Range(rng, -0.1f, 0.35f)).normalized;
                HollyLeaf(b, p, d, len * Range(rng, 0.36f, 0.44f), len * 0.14f, Vary(rng, leaf, 0.16f), smooth); // glossy: some catch the light
                if (fruit && k < n - 2 && rng.NextDouble() < 0.45) // a cluster of 3-5 berries in the axil, sitting out on the twig
                {
                    var cc = p + dir * len * 0.08f + up * len * 0.04f;
                    for (int j = 0, m = rng.Next(3, 6); j < m; j++)
                        Bead(b, cc + (Around(j * 2.1f + k) * 0.8f + up * Range(rng, -0.3f, 0.5f)).normalized * len * 0.075f,
                               Vector3.one * len * 0.065f, Vary(rng, berry, 0.05f), up, 0);
                }
            }
            HollyLeaf(b, at, (dir + up * 0.3f).normalized, len * 0.34f, len * 0.12f, Vary(rng, leaf, 0.08f), smooth);
        }

        // one holly leaf: an elliptic blade folded along the midrib, its margin waving up and down
        // through 2 spines a side (or smooth); upper side glossy dark, 12 tris
        static void HollyLeaf(Builder b, Vector3 foot, Vector3 dir, float len, float w, Color c, bool smooth)
        {
            var side = Vector3.Cross(Vector3.up, dir); side = side.sqrMagnitude < 1e-5f ? Vector3.right : side.normalized;
            var face = Vector3.Cross(dir, side).normalized; if (face.y < 0f) face = -face;
            var tip = foot + dir * len - face * len * 0.06f;
            var mid0 = foot + dir * len * 0.33f; var mid1 = foot + dir * len * 0.66f;
            float spine = smooth ? 1f : 1.35f;
            for (int k = -1; k <= 1; k += 2)
            {
                var col = Tone(c, k < 0 ? 1.08f : 0.95f);
                var e1 = mid0 + side * (k * w * spine) + face * w * 0.35f;       // a spine tip, raised
                var e2 = mid1 + side * (k * w * 0.85f * spine) - face * w * 0.3f; // a spine tip, lowered
                Sheet(b, foot, e1, mid1, col);
                Sheet(b, mid1, e1, e2, Tone(col, 0.96f));
                Sheet(b, mid1, e2, tip, Tone(col, 1.04f));
            }
        }

        // ---- Yellow pond lily (nuphar) ----

        // Nuphar (N. lutea / N. advena): from a thick creeping rhizome, floating leaves 15-40 cm long,
        // oval (about 1.3-1.5 x as long as wide) with a deep, narrow basal sinus ~1/3 of the length,
        // yellow-green, flat on the water; often a few leaves standing or half-raised above it (N. advena);
        // flowers held 5-15 cm above the water on stout stalks, 3-6 cm wide, a globular, half-closed cup
        // of 5-6 concave, waxy yellow sepals round a flat, rayed yellow-orange stigma disc; green,
        // flask-shaped fruits. `s` = size * m.
        static void AddYellowPondLily(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var pad = Shade(rng, L(new Color(0.48f, 0.62f, 0.26f)), 0.06f);
            var yellow = Color.Lerp(TryColor(plant.blossom, out var bc) ? bc : new Color(0.94f, 0.82f, 0.19f), new Color(1f, 0.92f, 0.3f), 0.4f);
            var stalk = new Color(0.42f, 0.52f, 0.25f);
            for (int i = 0, n = rng.Next(6, 10); i < n; i++) // floating pads
            {
                var c = root + new Vector3(Range(rng, -0.07f, 0.07f), 0.004f + i * 0.0004f, Range(rng, -0.07f, 0.07f)) * s;
                NupharPad(b, c, Turn(rng), Range(rng, 0.06f, 0.08f) * s, Vary(rng, pad, 0.07f), 0f);
            }
            for (int i = 0, n = rng.Next(0, 3); i < n; i++) // a few leaves standing half out of the water
            {
                var foot = root + Around(Turn(rng)) * Range(rng, 0.01f, 0.05f) * s;
                float len = Range(rng, 0.05f, 0.065f) * s;
                var at = foot + up * len * 0.35f;
                Rod(b, foot, at, s * 0.0015f, s * 0.0013f, stalk, stalk, false);
                NupharPad(b, at, Turn(rng), len, Vary(rng, Tone(pad, 1.08f), 0.05f), Range(rng, 0.7f, 1.1f));
            }
            for (int i = 0, n = rng.NextDouble() < 0.85 ? rng.Next(1, 4) : 0; i < n; i++) // flowers on stalks, now and then a fruit
            {
                var foot = root + new Vector3(Range(rng, -0.04f, 0.04f), 0f, Range(rng, -0.04f, 0.04f)) * s;
                var top = foot + (up + Around(Turn(rng)) * 0.15f).normalized * s * Range(rng, 0.022f, 0.034f);
                Rod(b, foot, top, s * 0.0016f, s * 0.0014f, stalk, stalk, false);
                if (rng.NextDouble() < 0.2) { Bead(b, top + up * s * 0.006f, new Vector3(0.005f, 0.008f, 0.005f) * s, Tone(stalk, 1.15f), up, 0); continue; }
                float r = s * Range(rng, 0.016f, 0.02f);
                var col = Vary(rng, yellow, 0.05f);
                Bead(b, top + up * r * 0.45f, new Vector3(r * 0.7f, r * 0.5f, r * 0.7f), Tone(col, 0.9f), up, 0); // the cup's rounded base
                Cup(b, rng, top, up, r, r * 1.1f, 5, -0.15f, col); // incurved sepals: a half-closed globe
                // the flat, rayed stigma disc in the throat
                var d = top + up * r * 0.95f;
                var disc = new Color(0.93f, 0.62f, 0.16f);
                for (int k = 0; k < 6; k++)
                {
                    var p0 = d + Around(k * 1.0472f) * r * 0.42f; var p1 = d + Around((k + 1) * 1.0472f) * r * 0.42f;
                    Sheet(b, d + up * r * 0.03f, p0, p1, k % 2 == 0 ? disc : Tone(disc, 0.9f));
                }
            }
        }

        // an oval pad with a deep narrow sinus (fan of 12 tris); `raise` > 0 tilts it up out of the water
        static void NupharPad(Builder b, Vector3 c, float rot, float len, Color col, float raise)
        {
            var ax = Around(rot); var lat = Vector3.Cross(Vector3.up, ax).normalized;
            const int segs = 12;
            float gap = 0.28f;
            Vector3 P(float a)
            {
                var o = ax * (Mathf.Cos(a) * len * 0.5f) + lat * (Mathf.Sin(a) * len * 0.36f);
                float along = Vector3.Dot(o, -ax);
                return c + o + Vector3.up * Mathf.Max(0f, along) * raise * 1.2f + Vector3.up * Mathf.Min(0f, along) * raise * 0.3f;
            }
            var mid = c + ax * len * 0.12f; // the petiole joins near the sinus
            for (int k = 0; k < segs; k++)
            {
                float a0 = gap + k * (Mathf.PI * 2f - 2f * gap) / segs, a1 = gap + (k + 1) * (Mathf.PI * 2f - 2f * gap) / segs;
                var pc = col * (k % 2 == 0 ? 1f : 0.96f); pc.a = 1f;
                if (raise > 0f) Sheet(b, mid, P(a0), P(a1), pc);
                else b.AddTri(mid, P(a0), P(a1), pc, mid - Vector3.up);
            }
        }

        // ---- Rellimia (rellimia) ----

        // Rellimia thomsonii (Middle-Late Devonian aneurophytalean progymnosperm; Dannenhoffer &
        // Bonamo 2003, 2007): a leafless, woody shrub; an upright main axis with helically set
        // lateral branches, at least five orders of branching, each order about half the parent's
        // diameter; the last orders carry small, recurved, 2-3 times forked terete appendages
        // instead of leaves (photosynthetic), giving a fine, fuzzy, twiggy look; fertile branches
        // end in clusters of small fusiform sporangia on recurved, pinnately forked stalks.
        // `r` = old Shrub scale.
        static void AddRellimia(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var wood = new Color(0.42f, 0.42f, 0.26f);
            var green = Tone(L(new Color(0.5f, 0.68f, 0.3f)), Range(rng, 0.95f, 1.06f));
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.64f, 0.24f);
            float H = r * Range(rng, 2.2f, 2.6f);
            int axes = rng.Next(1, 3);
            for (int a = 0; a < axes; a++)
            {
                var foot = root + Around(Turn(rng)) * (a == 0 ? 0f : r * 0.25f);
                float h = H * (a == 0 ? 1f : Range(rng, 0.6f, 0.8f));
                var axis = (up + Around(Turn(rng)) * Range(rng, 0.03f, 0.12f)).normalized;
                var top = foot + axis * h;
                Rod(b, foot - up * r * 0.03f, top, r * 0.06f, r * 0.02f, wood, wood, false);
                int nb = rng.Next(6, 8);
                float phi = Turn(rng);
                for (int k = 0; k < nb; k++) // helical laterals, longest low down
                {
                    float t = Mathf.Lerp(0.28f, 0.92f, k / (nb - 1f));
                    var at = foot + axis * h * t;
                    phi += 2.39996f;
                    var o = Around(phi);
                    var d = (o + up * Mathf.Lerp(0.15f, 0.8f, t)).normalized; // spreading, the frond-like laterals arch over
                    float len = h * Mathf.Lerp(0.55f, 0.22f, t) * Range(rng, 0.85f, 1.1f);
                    RellBranch(b, rng, at, d, len, r * Mathf.Lerp(0.03f, 0.018f, t), 2, green, wood, spor);
                }
                RellBranch(b, rng, top, axis, h * 0.14f, r * 0.016f, 2, green, wood, spor); // the leading tip
            }
        }

        // a branch of order `ord` (2..3): a slightly arching axis with alternate/helical side branches of
        // the next order; order 3 carries the forked appendages, or (fertile) a sporangium cluster
        static void RellBranch(Builder b, System.Random rng, Vector3 at, Vector3 d, float len, float rad, int ord, Color green, Color wood, Color spor)
        {
            var up = Vector3.up;
            var end = at + d * len + Vector3.down * len * (ord == 2 ? 0.22f : 0.1f);
            var c = Color.Lerp(wood, green, ord == 2 ? 0.5f : 0.85f); // the younger axes green (photosynthetic)
            Rod(b, at, end, rad, rad * 0.6f, c, c, false);
            var dir = (end - at).normalized;
            var (u, v) = Across(dir);
            if (ord >= 3)
            {
                if (showCones && rng.NextDouble() < 0.25) // a fertile tip: fusiform sporangia in a recurved cluster
                {
                    for (int k = 0; k < 6; k++)
                    {
                        var o = u * Mathf.Cos(k * 1.05f) + v * Mathf.Sin(k * 1.05f);
                        var sp = end + o * len * 0.12f + Vector3.down * len * 0.06f;
                        Bead(b, sp, new Vector3(len * 0.04f, len * 0.13f, len * 0.04f), Vary(rng, spor, 0.06f), (dir - up * 0.6f + o * 0.3f).normalized, 0);
                    }
                    return;
                }
                for (int k = 0; k < 4; k++) // forked terete appendages along the twig, recurved at the tips
                {
                    float t = 0.2f + 0.8f * k / 3f;
                    var p = Vector3.Lerp(at, end, t);
                    var o = u * Mathf.Cos(k * 2.4f) + v * Mathf.Sin(k * 2.4f);
                    RellFork(b, p, (o + dir * 0.7f).normalized, len * 0.5f, len * 0.06f, Vary(rng, green, 0.07f), 1);
                }
                RellFork(b, end, dir, len * 0.5f, len * 0.06f, Vary(rng, green, 0.07f), 1);
                return;
            }
            int n = rng.Next(4, 7);
            float phi = Turn(rng);
            for (int k = 0; k < n; k++)
            {
                float t = Mathf.Lerp(0.25f, 0.95f, k / (n - 1f));
                var p = Vector3.Lerp(at, end, t);
                phi += Mathf.PI + Range(rng, -0.4f, 0.4f); // two-ranked, a flat-ish frond-like branch system
                var o = u * Mathf.Cos(phi) + v * Mathf.Sin(phi);
                var nd = (o + dir * 0.8f - up * 0.1f).normalized;
                RellBranch(b, rng, p, nd, len * Mathf.Lerp(0.5f, 0.3f, t), rad * 0.5f, ord + 1, green, wood, spor);
            }
        }

        // a terete appendage forking `depth` times into a recurved Y (thin double-sided slivers)
        static void RellFork(Builder b, Vector3 at, Vector3 d, float len, float w, Color c, int depth)
        {
            var side = Vector3.Cross(d, Vector3.up); side = side.sqrMagnitude < 1e-5f ? Vector3.right : side.normalized;
            var e = at + d * len * 0.5f;
            Sheet(b, at - side * w, at + side * w, e, c);
            if (depth <= 0) return;
            var tw = Vector3.Cross(d, side).normalized;
            RellFork(b, e, (d + side * 0.6f + tw * 0.2f - Vector3.up * 0.15f).normalized, len * 0.6f, w * 0.8f, c, depth - 1);
            RellFork(b, e, (d - side * 0.6f - tw * 0.2f - Vector3.up * 0.15f).normalized, len * 0.6f, w * 0.8f, c, depth - 1);
        }

        // ---- Weichselia (weichselia) ----

        // Weichselia reticulata (Early Cretaceous; Blanco-Moreno et al. 2018-2019): fronds with a long,
        // stout, erect petiole ending in a pedate head from which ~14 primary pinnae radiate like the
        // ribs of an umbrella, held flat (plagiotropic) to catch the sun; each pinna elliptic, its rachis
        // slightly zigzag, set with crowded, thick, triangular secondary pinnae. Separate fertile fronds
        // with shrunken, sorus-laden pinnae. Grew in dense stands. `s` = frond scale (GroundFern 0.09).
        static void AddWeichselia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Tone(L(new Color(0.40f, 0.55f, 0.28f)), Range(rng, 0.95f, 1.06f)); // thick, leathery, a dull green
            var stalk = new Color(0.40f, 0.42f, 0.25f);
            var spore = TryColor(plant.fruit, out var fc) ? fc : new Color(0.83f, 0.54f, 0.2f);
            int n = rng.Next(3, 5);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var foot = root + Around(turn + i * 2.39996f) * Range(rng, 0.03f, 0.2f) * s;
                float H = s * (i == 0 ? Range(rng, 0.62f, 0.72f) : Range(rng, 0.4f, 0.65f));
                var head = foot + (up + Around(Turn(rng)) * Range(rng, 0.05f, 0.2f)).normalized * H;
                Rod(b, foot, head, s * 0.012f, s * 0.008f, stalk, stalk, false);
                bool fertile = showCones && i > 0 && rng.NextDouble() < 0.3;
                int np = rng.Next(11, 15);
                float a0 = Turn(rng), fan = 5.4f; // the pinnae fill ~310 deg, a gap where the head splits
                float span = s * Range(rng, 0.42f, 0.55f) * (fertile ? 0.65f : 1f);
                for (int k = 0; k < np; k++)
                {
                    float a = a0 + fan * k / (np - 1f);
                    var o = Around(a);
                    float mid = 1f - Mathf.Abs(k - (np - 1) * 0.5f) / (np * 0.5f); // the middle pinnae longest (pedate)
                    float len = span * Mathf.Lerp(0.65f, 1f, mid) * Range(rng, 0.9f, 1.05f);
                    var dir = (o + up * Range(rng, 0.0f, 0.18f)).normalized;
                    var face = Vector3.Cross(dir, Vector3.Cross(up, dir)).normalized; if (face.y < 0f) face = -face;
                    var c = fertile ? Vary(rng, Color.Lerp(leaf, spore, 0.6f), 0.06f) : Vary(rng, leaf, 0.06f);
                    WeichPinna(b, head, dir, face, len, c, fertile ? 0.08f : 0.12f);
                }
            }
        }

        // one elliptic primary pinna: a gently drooping, slightly zigzag rachis with crowded triangular
        // secondary pinnae a side, longest at mid-length (an elliptic outline)
        static void WeichPinna(Builder b, Vector3 at, Vector3 dir, Vector3 face, float len, Color c, float lobe)
        {
            var lat = Vector3.Cross(face, dir).normalized;
            const int n = 9;
            for (int j = 0; j < n; j++)
            {
                float t0 = j / (float)n, t1 = (j + 1f) / n;
                var p0 = at + dir * (len * t0) + Vector3.down * (len * 0.12f * t0 * t0) + lat * (len * 0.012f * (j % 2 == 0 ? 1f : -1f));
                var p1 = at + dir * (len * t1) + Vector3.down * (len * 0.12f * t1 * t1) + lat * (len * 0.012f * (j % 2 == 0 ? -1f : 1f));
                float tm = (t0 + t1) * 0.5f;
                float w = len * lobe * Mathf.Sin(Mathf.PI * Mathf.Lerp(0.12f, 1f, tm)); // elliptic outline
                var droop = Vector3.down * w * 0.25f;
                for (int sd = -1; sd <= 1; sd += 2)
                {
                    var col = Tone(c, sd < 0 ? 1.04f : 0.95f);
                    var tip = Vector3.Lerp(p0, p1, 0.75f) + lat * (sd * w) + droop + dir * (len * 0.03f);
                    Sheet(b, p0, p1, tip, col);
                }
                if (j == 0) Sheet(b, p0 - lat * len * 0.006f, p0 + lat * len * 0.006f, p1, Tone(c, 0.8f)); // bare base of the rachis
            }
        }

        // ---- Great scented liverwort (conocephalum_conicum) ----

        // Conocephalum conicum: large, glossy, overlapping mats of broad, ribbon-like thallus lobes,
        // 1-2 cm wide and up to 20 cm long, forking once or twice, with rounded tips, flat on wet rock;
        // the upper side patterned like snakeskin with hexagonal air chambers, each with a white pore at
        // its centre; in spring conical female heads (carpocephala) raised on pale, translucent
        // stalks 3-8 cm tall. Uses W5Lobe (plain lobes). `r` = old Moss scale.
        static void AddGreatScentedLiverwort(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Shade(rng, L(new Color(0.92f, 1.0f, 0.75f)), 0.05f); // bright, glossy
            var rim = Color.Lerp(green, new Color(0.35f, 0.45f, 0.22f), 0.5f);
            var pore = Color.Lerp(green, Color.white, 0.6f);
            var head = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, green, 0.35f) : new Color(0.5f, 0.45f, 0.25f);
            int heads = rng.NextDouble() < 0.6 ? rng.Next(1, 4) : 0;
            float a0 = Turn(rng);
            int starts = rng.Next(4, 6);
            for (int i = 0; i < starts; i++)
            {
                var c = root + Around(a0 + i * 2.39996f) * r * Range(rng, 0.1f, 1f) + up * 0.003f * r * i;
                var d0 = Around(a0 + i * 1.3f + Range(rng, -0.4f, 0.4f)); // creeping roughly one way, as on a stream bank
                for (int k = 0, n = rng.Next(2, 4); k < n; k++)
                {
                    var d = Quaternion.AngleAxis(Range(rng, -50f, 50f), up) * d0;
                    float len = r * Range(rng, 0.6f, 0.85f), w = r * Range(rng, 0.38f, 0.46f); // long ribbons
                    var col = Tone(green, Range(rng, 0.92f, 1.07f));
                    W5Lobe(b, rng, c, d, len, w, 1, col, rim, 9, col, false);
                    var side = new Vector3(-d.z, 0f, d.x);
                    for (int q = 0; q < 6; q++) // the white pores of the snakeskin, in two loose rows
                    {
                        float t = 0.15f + 0.13f * q;
                        var p = c + d * len * t + side * ((q % 2 == 0 ? 1f : -1f) * w * 0.2f) + up * (len * 0.06f * t * t + w * 0.2f);
                        Sheet(b, p - d * w * 0.04f, p + side * w * 0.04f, p + d * w * 0.04f, pore);
                    }
                    if (heads > 0 && rng.NextDouble() < 0.5) // a conical head on a pale translucent stalk
                    {
                        heads--;
                        var foot = c + d * len * 0.85f + up * w * 0.15f;
                        var top = foot + (up + d * 0.12f).normalized * r * Range(rng, 0.45f, 0.65f);
                        var stalk = Color.Lerp(col, new Color(0.93f, 0.93f, 0.85f), 0.6f);
                        Rod(b, foot, top, w * 0.05f, w * 0.04f, stalk, stalk, false);
                        Bead(b, top + up * w * 0.02f, new Vector3(w * 0.2f, w * 0.06f, w * 0.2f), Tone(head, 0.85f), up, 0); // the lobed rim
                        AddCone(b, rng, top, w * 0.2f, w * 0.38f, head);
                    }
                }
            }
        }

        // ---- Marattiopsis (marattiopsis) (w11) ----

        // Marattiopsis (Marattiaceae, Triassic-Cretaceous; tools/dossiers/plants/marattiopsis.md),
        // drawn like its living twin Marattia: a squat fleshy stock wrapped in thick stipules, 5-8
        // big arching bipinnate fronds on stout, pale, fleshy stipes swollen at the foot and at the
        // first pinna (pulvini); 4-6 pairs of pinnae, each a comb of long, narrow, blunt, entire
        // "tongue" pinnules (L:W ~5-6), glossy mid-green. The synangia sit under the pinnules, so
        // nothing shows from above. `s` = frond length.
        static void AddMarattiopsis(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = L(new Color(0.34f, 0.60f, 0.24f));
            var stipe = new Color(0.50f, 0.58f, 0.30f);
            var stock = new Color(0.36f, 0.32f, 0.20f);
            AddBlob(b, rng, root + up * 0.01f * s, 0.05f * s, 0.45f, 0, stock); // the fleshy stock, half buried
            int n = rng.Next(3, 6);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float t = n > 1 ? i / (float)(n - 1) : 0f;
                var az = Around(a0 + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.08f) * Mathf.Lerp(1f, 0.82f, t);
                float rise = Mathf.Lerp(0.62f, 1.0f, t) + Range(rng, -0.08f, 0.08f);
                float arch = Mathf.Lerp(0.38f, 0.2f, t);
                var foot = root + az * 0.05f * s + up * 0.03f * s;
                var d0 = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                Vector3 P(float u) => foot + d0 * (L * u) + Vector3.down * (arch * L * u * u);
                // the fleshy stipe, thick and swollen at the foot (stipules) and at the first pinna
                Rod(b, foot - up * 0.02f * s, P(0.06f), L * 0.045f, L * 0.03f, stock, stock, false);
                Rod(b, P(0.06f), P(0.33f), L * 0.024f, L * 0.019f, stipe, stipe, false);
                Rod(b, P(0.31f), P(0.36f), L * 0.027f, L * 0.02f, Tone(stipe, 0.9f), stipe, false); // the pulvinus
                // the rachis above the stipe, thinning to the tip
                for (int k = 0; k < 3; k++)
                {
                    float u0 = 0.33f + 0.67f * k / 3f, u1 = 0.33f + 0.67f * (k + 1) / 3f;
                    Rod(b, P(u0), P(u1), L * 0.017f * (1f - 0.6f * k / 3f), L * 0.017f * (1f - 0.6f * (k + 1) / 3f), stipe, stipe, false);
                }
                var side = Vector3.Cross(up, az).normalized;
                var c = Vary(rng, leaf, 0.07f);
                int pairs = 3;
                for (int p = 0; p < pairs * 2; p++)
                {
                    int k = p % 2 == 0 ? 1 : -1; // sub-opposite pinnae
                    float u = 0.36f + 0.6f * (p / 2 + (k > 0 ? 0f : 0.35f)) / pairs;
                    var at = P(u);
                    var tan = (P(Mathf.Min(1f, u + 0.02f)) - P(u - 0.02f)).normalized;
                    var sd = (side - tan * Vector3.Dot(side, tan)).normalized;
                    var face = Vector3.Cross(tan, sd).normalized; if (face.y < 0f) face = -face;
                    float len = L * 0.4f * (1f - 0.45f * Mathf.Pow((u - 0.36f) / 0.6f, 1.6f));
                    var dir = (sd * k * 0.78f + tan * 0.62f - face * 0.08f).normalized;
                    TonguePinna(b, rng, at, dir, face, len, rng.Next(6, 9), Tone(c, 1f + 0.03f * k), stipe);
                }
                // the terminal pinna straight on
                var tt = (P(1f) - P(0.97f)).normalized;
                var tf = Vector3.Cross(tt, side).normalized; if (tf.y < 0f) tf = -tf;
                TonguePinna(b, rng, P(0.98f), tt, tf, L * 0.3f, 6, c, stipe);
            }
        }

        // One Marattia pinna: a slender rachis from `at` along `dir` with `count` pairs of separate,
        // long, narrow, blunt, entire pinnules (each ~0.3 x len long, L:W ~5), set at ~65 degrees,
        // spaced with small gaps, shorter toward the tip, ending in a terminal pinnule. Each pinnule
        // is a blunt quad facing up.
        static void TonguePinna(Builder b, System.Random rng, Vector3 at, Vector3 dir, Vector3 face, float len, int count, Color c, Color rachis)
        {
            var lat = Vector3.Cross(face, dir).normalized;
            Up1(b, at - lat * (len * 0.01f), at + lat * (len * 0.01f), at + dir * len, rachis); // the pinna rachis, a flat sliver
            float step = len * 0.86f / count;
            for (int j = 0; j < count; j++)
            {
                float a = (j + 0.4f) * step, shrink = 1f - 0.4f * j / count;
                float pl = len * 0.26f * shrink, w = step * 0.42f; // near-contiguous, L:W ~3
                for (int s = -1; s <= 1; s += 2)
                {
                    var o = at + dir * (a + (s > 0 ? 0f : step * 0.15f));
                    var pd = (lat * s * 0.9f + dir * 0.45f - face * 0.1f).normalized; // pinnule axis, angled forward
                    var pw = Vector3.Cross(face, pd).normalized * w;
                    var tip = o + pd * pl - face * (pl * 0.12f);
                    var m = o + pd * (pl * 0.72f) - face * (pl * 0.06f);
                    var col = Tone(c, s < 0 ? 1.04f : 0.96f);
                    Up1(b, o - pw * 0.7f, o + pw * 0.7f, tip + pw * 0.55f, col); // a blunt tongue, one-sided (seen from above)
                    Up1(b, o - pw * 0.7f, tip + pw * 0.55f, tip - pw * 0.55f, col);
                }
            }
            var et = at + dir * len;
            var ew = lat * (len * 0.035f);
            Sheet(b, at + dir * (len * 0.82f) - ew, at + dir * (len * 0.82f) + ew, et, c);
        }

        // One triangle facing up only (cheap leaf pieces seen from above)
        static void Up1(Builder b, Vector3 p0, Vector3 p1, Vector3 p2, Color c)
        {
            var n = Vector3.Cross(p1 - p0, p2 - p0);
            if (n.sqrMagnitude < 1e-14f) return;
            n.Normalize(); if (n.y < 0f) n = -n;
            b.AddTri(p0, p1, p2, c, (p0 + p1 + p2) / 3f - n);
        }


        // ---- Bilberry (vaccinium) ----

        // Vaccinium (drawn as the bilberry, V. myrtillus): a low deciduous dwarf shrub 10-60 cm tall
        // spreading by rhizomes into carpets; many upright, bright green, sharply angled stems that
        // branch into zig-zag twigs held at 30-45 deg; leaves alternate in two ranks, ovate 1-3 cm,
        // finely toothed, bright yellow-green, held near-flat; single pendent greenish-pink urn
        // flowers (5 mm) in the axils in spring, then single blue-black berries (5-9 mm) with a
        // grey bloom hanging under the leaves. `r` = Shrub scale (size * 0.045 * m).
        static void AddBilberry(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var stem = new Color(0.36f, 0.55f, 0.24f);
            var leaf = Tone(L(new Color(0.74f, 0.98f, 0.5f)), Range(rng, 0.92f, 1.06f));
            var berry = TryColor(plant.fruit, out var fc) ? fc : new Color(0.16f, 0.16f, 0.34f);
            var bloom = TryColor(plant.blossom, out var bc) ? bc : new Color(0.94f, 0.72f, 0.78f);
            bool fruiting = rng.NextDouble() < 0.75;
            float H = r * Range(rng, 3.1f, 3.5f), R = H * Range(rng, 1.05f, 1.2f);
            float a0 = Turn(rng);
            int shoots = rng.Next(10, 13);
            for (int i = 0; i < shoots; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * R * Mathf.Sqrt((i + 0.5f) / shoots) * 0.8f;
                float h = H * Range(rng, 0.7f, 1.05f);
                var lean = (up + d * Range(rng, 0.1f, 0.3f) + Around(Turn(rng)) * 0.1f).normalized;
                // the upright stem in three zig-zag internodes
                var p = foot;
                float side = rng.NextDouble() < 0.5 ? 1f : -1f;
                for (int k = 0; k < 4; k++)
                {
                    var lat = Vector3.Cross(up, lean).normalized;
                    var q = p + lean * h * (k == 0 ? 0.3f : 0.2f) + lat * side * h * 0.04f;
                    Rod(b, p, q, h * (0.022f - k * 0.004f), h * (0.018f - k * 0.004f), Tone(stem, 0.85f + 0.05f * k), stem, false);
                    // a side twig from each node (not the foot), ascending 30-45 deg, alternate sides
                    if (k > 0 || rng.NextDouble() < 0.6)
                    {
                        var td = (lean * 0.75f + lat * side * 0.75f + d * 0.15f).normalized;
                        BilberryTwig(b, rng, q, td, h * Range(rng, 0.34f, 0.42f) * (1f - 0.12f * k), stem, leaf, fruiting, berry, bloom);
                    }
                    side = -side;
                    p = q;
                }
                BilberryTwig(b, rng, p, lean, h * 0.22f, stem, leaf, fruiting, berry, bloom);
            }
        }

        // a zig-zag green twig with alternate, near-flat ovate leaves and a berry or urn flower hanging under some
        static void BilberryTwig(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, Color stem, Color leaf,
                                 bool fruiting, Color berry, Color bloom)
        {
            var up = Vector3.up;
            var tip = at + dir * len;
            Rod(b, at, tip, len * 0.045f, len * 0.025f, stem, stem, false);
            var lat = Vector3.Cross(up, dir); lat = lat.sqrMagnitude < 1e-5f ? Vector3.right : lat.normalized;
            int n = rng.Next(4, 6);
            for (int k = 0; k < n; k++)
            {
                float t = (k + 0.6f) / n;
                var p = Vector3.Lerp(at, tip, t);
                float sgn = k % 2 == 0 ? 1f : -1f;
                var ld = (lat * sgn + dir * 0.55f + up * 0.12f).normalized;
                float ll = len * Range(rng, 0.55f, 0.65f) * (1f - 0.3f * t);
                Blade(b, p, ld, ll, ll * 0.4f, ll * 0.08f, Vary(rng, leaf, 0.1f), LeafCut.Ovate);
                if (k < n - 1 && rng.NextDouble() < 0.5)
                {
                    var hang = p - up * len * 0.1f + ld * len * 0.2f;
                    if (fruiting)
                    {
                        Rod(b, p, hang, len * 0.012f, len * 0.012f, stem, stem, false);
                        float br = len * Range(rng, 0.12f, 0.14f);
                        Bead(b, hang - up * br * 0.7f, new Vector3(br, br * 0.92f, br), Vary(rng, Color.Lerp(berry, new Color(0.5f, 0.56f, 0.78f), 0.5f), 0.08f), up, 0);
                    }
                    else
                    {
                        float fr = len * 0.06f;
                        Bead(b, hang - up * fr * 0.8f, new Vector3(fr, fr * 1.15f, fr), Vary(rng, Color.Lerp(bloom, new Color(0.7f, 0.82f, 0.55f), 0.3f), 0.06f), up, 0);
                    }
                }
            }
        }


        // ---- Bird's-foot trefoil (lotus_corniculatus) ----

        // Lotus corniculatus: a low perennial legume, stems 10-40 cm, sprawling (decumbent) from a
        // woody crown and turning up at the tips into a loose mat; leaves of five small obovate
        // leaflets (3 at the tip of a short stalk, 2 stipule-like at its base), 4-10 mm, often
        // greyish-green; flower heads (umbels) of 2-8 pea flowers 10-16 mm, bright yellow, the
        // standard often red-streaked in bud, on long stalks held above the leaves; pods 2-3 cm,
        // slender, straight, spread like a bird's foot, ripening brown. `s` = Flower scale (size * m).
        static void AddBirdsfootTrefoil(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(0.40f, 0.58f, 0.28f)), 0.05f);
            var stemC = new Color(0.42f, 0.54f, 0.26f);
            var yellow = Color.Lerp(TryColor(plant.blossom, out var bc) ? bc : new Color(0.95f, 0.78f, 0.12f), new Color(1f, 0.9f, 0.2f), 0.4f);
            float H = s * Range(rng, 0.17f, 0.21f); // ascending tips ~ the plant's height; stems run ~1.6 H out
            float a0 = Turn(rng);
            int stems = rng.Next(4, 7);
            for (int i = 0; i < stems; i++)
            {
                var d = Around(a0 + i * Mathf.PI * 2f / stems + Range(rng, -0.3f, 0.3f));
                float L1 = H * Range(rng, 0.9f, 1.2f);
                // a decumbent stem: out low over the ground, curving up at the end
                var p0 = root + up * H * 0.02f;
                var p1 = root + d * L1 * 0.45f + up * H * 0.12f;
                var p2 = root + d * L1 * 0.8f + up * H * 0.35f;
                var p3 = root + d * L1 * 0.92f + up * H * Range(rng, 0.6f, 0.8f);
                Rod(b, p0, p1, H * 0.03f, H * 0.026f, stemC, stemC, false);
                Rod(b, p1, p2, H * 0.026f, H * 0.022f, stemC, stemC, false);
                Rod(b, p2, p3, H * 0.022f, H * 0.018f, stemC, stemC, false);
                var lat = Vector3.Cross(up, d).normalized;
                for (int k = 0; k < 5; k++) // alternate leaves
                {
                    float t = (k + 0.5f) / 5f;
                    var p = t < 0.5f ? Vector3.Lerp(p0, p1, t * 2f) : t < 0.83f ? Vector3.Lerp(p1, p2, (t - 0.5f) / 0.33f) : Vector3.Lerp(p2, p3, (t - 0.83f) / 0.17f);
                    var ld = (lat * (k % 2 == 0 ? 1f : -1f) + d * 0.4f + up * 0.35f).normalized;
                    TrefoilLeaf5(b, rng, p, ld, H * Range(rng, 0.26f, 0.32f), Vary(rng, leaf, 0.07f), stemC);
                }
                // one or two long-stalked umbels from the upper axils, above the leaves
                for (int u = 0, nu = rng.NextDouble() < 0.4 ? 2 : 1; u < nu; u++)
                {
                    var from = u == 0 ? p3 : p2;
                    var head = from + (up * 1.0f + d * 0.25f + Around(Turn(rng)) * 0.15f).normalized * H * Range(rng, 0.35f, 0.5f);
                    Rod(b, from, head, H * 0.016f, H * 0.014f, stemC, stemC, false);
                    if (rng.NextDouble() < 0.15) LotusPods(b, rng, head, H * 0.3f);
                    else LotusUmbel(b, rng, head, H * 0.2f, yellow, rng.Next(3, 6));
                }
            }
        }

        // a short-stalked leaf: three obovate leaflets at the tip (the two small stipule-like basal ones are left out: invisible at map size)
        static void TrefoilLeaf5(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, Color c, Color stem)
        {
            var up = Vector3.up;
            var tip = at + dir * len * 0.35f;
            Rod(b, at, tip, len * 0.02f, len * 0.02f, stem, stem, false);
            var side = Vector3.Cross(up, dir).normalized;
            for (int k = -1; k <= 1; k++)
                Blade(b, tip, (dir + side * k * 0.8f + up * 0.15f).normalized, len * 0.55f, len * 0.22f, len * 0.04f, c, LeafCut.Obovate);
        }

        // an umbel of `n` yellow pea flowers fanning out in a ring from the stalk tip, each a
        // rounded upright standard over a forward-pointing keel, some red-tinged buds
        static void LotusUmbel(Builder b, System.Random rng, Vector3 head, float r, Color yellow, int n)
        {
            var up = Vector3.up;
            var red = new Color(0.85f, 0.35f, 0.12f);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var o = Around(a0 + i * Mathf.PI * 2f / n);
                var f = head + o * r * 0.55f + up * r * 0.1f;
                var c = Vary(rng, yellow, 0.05f);
                bool bud = rng.NextDouble() < 0.15;
                if (bud) { Bead(b, f, new Vector3(r * 0.22f, r * 0.32f, r * 0.22f), Color.Lerp(c, red, 0.5f), (o + up).normalized, 0); continue; }
                // keel + wings: a plump yellow boat pointing out and a little down
                Bead(b, f + o * r * 0.25f, new Vector3(r * 0.24f, r * 0.24f, r * 0.42f), Tone(c, 0.95f), o, 0);
                // the standard: a broad rounded petal standing up behind it, faintly red at the base
                Petal(b, f - o * r * 0.05f, (up * 1.0f + o * 0.35f).normalized, o, r * 0.7f, r * 0.75f, 0.45f, Color.Lerp(c, red, 0.2f), c, true, 3);
            }
        }

        // the ripe pods: 3-5 slender straight brown pods spread like a bird's foot
        static void LotusPods(Builder b, System.Random rng, Vector3 head, float len)
        {
            var up = Vector3.up;
            var brown = Shade(rng, new Color(0.40f, 0.30f, 0.18f), 0.08f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                var d = (Around(a0 + i * 0.6f) + up * 0.25f).normalized;
                Rod(b, head, head + d * len * Range(rng, 0.85f, 1.05f), len * 0.05f, len * 0.035f, brown, brown, false);
            }
        }

        // ---- Autunia and Comia (autunia, comia) (w11) ----

        // Peltasperm seed-fern shrubs of the Permian (tools/dossiers/plants/autunia.md, comia.md); the
        // whole plants are unknown, so the habit follows the peltasperm shrub (AddPeltaspermum): 1-3
        // short, leaning, pale stems, each topped by a spiral of stiff, rising fronds.
        //   Autunia conferta (Callipteris): narrow lanceolate bipinnate fronds, 10-13 pairs of close-set
        //   pinnae combed with small, blunt pinnules attached by their whole base, and small
        //   "intercalary" pinnules on the main rachis between the pinnae (the callipterid mark);
        //   some fronds end in fertile axes of small orange ovule-bearing heads (Autunia milleryensis).
        //   Comia: once-pinnate fronds on a bare stipe, 12-18 pairs of long, narrow, blunt,
        //   parallel-sided pinnules joined at the base, the apex forked into two equal end pinnules.
        // `s` = old Shrub scale.
        static void AddCallipterid(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, bool comia)
        {
            var up = Vector3.up;
            var leaf = L(comia ? new Color(0.36f, 0.56f, 0.28f) : new Color(0.33f, 0.52f, 0.25f));
            var bark = new Color(0.45f, 0.42f, 0.36f);
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.42f, 0.19f);
            int stems = comia ? rng.Next(2, 4) : (rng.NextDouble() < 0.45 ? 1 : 2);
            float a0 = Turn(rng);
            bool fertilePlant = showCones || rng.NextDouble() < 0.5;
            for (int i = 0; i < stems; i++)
            {
                var lean = Around(a0 + i * 2.39996f);
                float h = s * Range(rng, 0.32f, 0.45f) * (i == 0 ? 1f : 0.8f);
                var foot = root + lean * s * 0.04f * i;
                var top = foot + up * h + lean * h * Range(rng, 0.15f, 0.3f);
                float r0 = s * 0.03f;
                AddLimb(b, foot - up * 0.02f * s, Vector3.Lerp(foot, top, 0.6f), r0, r0 * 0.7f, bark);
                Rod(b, Vector3.Lerp(foot, top, 0.6f), top, r0 * 0.7f, r0 * 0.45f, Tone(bark, 1.08f), bark, false);
                int fr = comia ? rng.Next(5, 8) : (i == 0 ? 5 : 3) + rng.Next(0, 2);
                float ft = Turn(rng);
                for (int j = 0; j < fr; j++)
                {
                    float t = j / (float)(fr - 1);
                    var at = Vector3.Lerp(foot, top, Mathf.Lerp(0.72f, 1f, t));
                    var az = Around(ft + j * 2.39996f);
                    float Lf = s * Range(rng, 0.85f, 1.05f) * (1.05f - 0.25f * t) * (comia ? 0.9f : 1f);
                    float rise = Mathf.Lerp(0.55f, 1.15f, t) + Range(rng, -0.1f, 0.1f); // stiff, rising
                    float arch = Range(rng, 0.12f, 0.22f);
                    var c = Vary(rng, leaf, 0.07f);
                    if (comia) ComiaFrond(b, at, az, Lf, rise, arch, c, Tone(c, 0.75f));
                    else
                    {
                        bool fert = fertilePlant && i == 0 && j == fr - 1;
                        GFrond(b, at, az, Lf, rise, arch, 0.1f, 11, 0.2f, 0.5f, 2, 0.34f, false, c, Tone(c, 0.72f),
                               fert ? 0.4f : 0f, Vary(rng, seed, 0.08f), 0.5f);
                        // intercalary pinnules on the main rachis between the pinnae
                        var d0 = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                        var sd = Vector3.Cross(up, az).normalized;
                        for (int k = 0; k < 9; k++)
                        {
                            float u = 0.18f + 0.6f * k / 9f;
                            var p = at + d0 * (Lf * u) + Vector3.down * (arch * Lf * u * u);
                            float w = Lf * 0.035f;
                            Up1(b, p, p + d0 * (w * 1.2f), p + sd * w + d0 * (w * 0.4f), Tone(c, 1.05f));
                            Up1(b, p, p - sd * w + d0 * (w * 0.4f), p + d0 * (w * 1.2f), Tone(c, 0.97f));
                        }
                    }
                }
                // Comia: peltasperm seed heads, a short raceme of stalked orange discs among the fronds
                if (!fertilePlant || i > 0 || !comia) continue; // (Autunia shows its fertile frond tips instead)
                var fd = (up + lean * 0.5f + Around(Turn(rng)) * 0.15f).normalized;
                float fl = s * Range(rng, 0.18f, 0.24f);
                Rod(b, top, top + fd * fl, s * 0.008f, s * 0.005f, Tone(leaf, 0.75f), bark, false);
                int heads = rng.Next(4, 7);
                float ht = Turn(rng);
                for (int k = 0; k < heads; k++)
                {
                    var hp = top + fd * fl * (0.35f + 0.65f * k / heads);
                    var hd = (Around(ht + k * 2.39996f) + up * 0.5f).normalized;
                    var hc = hp + hd * s * 0.035f;
                    Rod(b, hp, hc, s * 0.004f, s * 0.004f, Tone(leaf, 0.75f), bark, false);
                    PeltaShield(b, hc, hd, s * Range(rng, 0.026f, 0.034f), Vary(rng, seed, 0.1f));
                }
            }
        }

        // A Comia frond: a bare stipe (~1/5), then 12-18 pairs of long, narrow, blunt pinnules (each
        // ~0.2 x L, L:W ~5), close-set and joined at the base, shortening toward the apex, which
        // forks into two equal end pinnules. Pinnules are one-sided quads (seen from above).
        static void ComiaFrond(Builder b, Vector3 foot, Vector3 az, float L, float rise, float arch, Color c, Color stalk)
        {
            var up = Vector3.up;
            var d0 = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
            Vector3 P(float t) => foot + d0 * (L * t) + Vector3.down * (arch * L * t * t);
            for (int k = 0; k < 3; k++)
                Rod(b, P(k / 3f), P((k + 1) / 3f), L * 0.012f * (1f - 0.25f * k), L * 0.012f * (1f - 0.25f * (k + 1)), stalk, stalk, false);
            var side = Vector3.Cross(up, az).normalized;
            const int pairs = 14;
            float stipe = 0.2f, step = (1f - stipe) * 0.93f / pairs;
            for (int i = 0; i < pairs; i++)
            {
                float u = stipe + (i + 0.5f) * step;
                var tan = (P(u + 0.01f) - P(u - 0.01f)).normalized;
                var sd = (side - tan * Vector3.Dot(side, tan)).normalized;
                var face = Vector3.Cross(tan, sd).normalized; if (face.y < 0f) face = -face;
                float x = (u - stipe) / (1f - stipe);
                float pl = L * 0.2f * Mathf.Lerp(0.7f, 1f, Mathf.Clamp01(x * 4f)) * (1f - 0.55f * x * x);
                float w = L * step * 0.5f;
                for (int sgn = -1; sgn <= 1; sgn += 2)
                {
                    var o = P(u);
                    var pd = (sd * sgn * 0.88f + tan * 0.48f - face * 0.08f).normalized;
                    var pw = Vector3.Cross(face, pd).normalized * w;
                    var tip = o + pd * pl - face * (pl * 0.1f);
                    var col = Tone(c, sgn < 0 ? 1.04f : 0.96f);
                    Up1(b, o - pw, o + pw, tip + pw * 0.75f, col);
                    Up1(b, o - pw, tip + pw * 0.75f, tip - pw * 0.75f, col);
                }
            }
            // the forked apex: two equal end pinnules in a narrow V
            var tt = (P(1f) - P(0.96f)).normalized;
            var tf = Vector3.Cross(tt, side).normalized; if (tf.y < 0f) tf = -tf;
            for (int sgn = -1; sgn <= 1; sgn += 2)
            {
                var o = P(0.97f);
                var pd = (tt + side * (sgn * 0.3f)).normalized;
                var pw = Vector3.Cross(tf, pd).normalized * (L * step * 0.45f);
                float pl = L * 0.11f;
                Up1(b, o - pw, o + pw, o + pd * pl + pw * 0.7f, c);
                Up1(b, o - pw, o + pd * pl + pw * 0.7f, o + pd * pl - pw * 0.7f, c);
            }
        }

        // ---- Sphenopteridium (sphenopteridium) (w11) ----

        // Sphenopteridium pachyrrachis (Early Carboniferous seed-fern foliage;
        // tools/dossiers/plants/sphenopteridium.md): a clump of 3-4 large fronds on thick, transversely
        // striated rachises ("pachyrrachis"); a few pinnae sit on the main rachis below its mid-frond
        // fork, then the rachis forks into two equal, spreading bipinnate arms, their pinnae close-set
        // and finely cut into small wedge-shaped segments (lacy). Seeds are not drawn on the fronds.
        // `s` = frond length.
        static void AddSphenopteridium(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = L(new Color(0.34f, 0.52f, 0.26f));
            var stalk = new Color(0.40f, 0.40f, 0.26f);
            AddBlob(b, rng, root + up * 0.01f * s, 0.05f * s, 0.5f, 0, new Color(0.30f, 0.26f, 0.18f));
            int n = rng.NextDouble() < 0.7 ? 3 : 4;
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float t = n > 1 ? i / (float)(n - 1) : 0f;
                var az = Around(a0 + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.1f) * Mathf.Lerp(1f, 0.85f, t);
                float rise = Mathf.Lerp(0.75f, 1.1f, t) + Range(rng, -0.08f, 0.08f);
                var foot = root + az * 0.03f * s + up * 0.02f * s;
                var d0 = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                float lower = 0.45f; // the fork, mid-frond
                var fork = foot + d0 * (L * lower) + Vector3.down * (0.08f * L * lower * lower);
                // the thick main rachis, in two pieces
                var mid = Vector3.Lerp(foot, fork, 0.5f);
                Rod(b, foot - up * 0.01f * s, mid, L * 0.022f, L * 0.019f, stalk, stalk, false);
                Rod(b, mid, fork, L * 0.019f, L * 0.016f, stalk, stalk, false);
                var c = Vary(rng, leaf, 0.07f);
                var side = Vector3.Cross(up, az).normalized;
                // 2 pairs of pinnae below the fork
                for (int p = 0; p < 4; p++)
                {
                    int k = p % 2 == 0 ? 1 : -1;
                    float u = 0.55f + 0.4f * (p / 2) / 2f + (k < 0 ? 0.08f : 0f);
                    var at = Vector3.Lerp(foot, fork, u);
                    var face = Vector3.Cross(d0, side).normalized; if (face.y < 0f) face = -face;
                    var dir = (side * k * 0.85f + d0 * 0.5f - up * 0.15f).normalized;
                    GPinna(b, at, dir, face, L * 0.16f, 2, 0.3f, false, Tone(c, 1f + 0.03f * k));
                }
                // the two arms, spreading ~25-35 deg either side, each a bipinnate comb
                float spread = Range(rng, 0.42f, 0.6f);
                for (int k = -1; k <= 1; k += 2)
                {
                    var armAz = (az * Mathf.Cos(spread) + side * (k * Mathf.Sin(spread))).normalized;
                    GFrond(b, fork, armAz, L * 0.68f, rise * 0.55f, Range(rng, 0.25f, 0.4f), 0.04f, 4, 0.36f, 0.55f, 2, 0.3f, false,
                           Tone(c, 1f + 0.03f * k), stalk, 0f, c, 0.85f);
                }
            }
        }


        // ---- Zosterophylls (zosterophyllum, distichophytum) ----

        // Zosterophyllum (Z. myretonianum, Early Devonian Scotland) and Distichophytum (late
        // Silurian-Early Devonian): tufts of smooth, leafless stems 1-3 mm wide, ~10-30 cm tall,
        // rising from creeping axes that branch in an H or K pattern; some upright stems fork once,
        // sterile tips often curled (circinate). The top 1/4-1/3 of a fertile stem is a spike of
        // kidney-shaped (reniform) spore sacs on short stalks: crowded all round in a spiral in
        // Zosterophyllum, in two rows on one side of a compact spike of up to ~20 in Distichophytum
        // (the "two-ranked plant"; stems 1.5-2 mm wide, Hueber 1972).
        // `s` = Clubmoss scale (size * 0.07 * m).
        static void AddZosterophyll(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, bool distichous)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Rhynia), L(new Color(0.58f, 0.62f, 0.3f)), 0.5f); // olive, yellowish
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.9f, 0.6f, 0.17f);
            float a0 = Turn(rng);
            // the creeping axes: two or three, joined by short H-shaped cross-links
            int nr = rng.Next(2, 4);
            var feet = new List<Vector3>();
            for (int i = 0; i < nr; i++)
            {
                var d = Around(a0 + i * 2.1f);
                var a = root - d * s * 0.17f + Around(a0 + 1.57f) * s * (i - 1) * 0.08f + up * s * 0.005f;
                var e = a + d * s * Range(rng, 0.3f, 0.38f);
                var c = Color.Lerp(Vary(rng, green, 0.06f), new Color(0.42f, 0.36f, 0.22f), 0.45f);
                Rod(b, a, e, s * 0.009f, s * 0.008f, c, c, false);
                for (int k = 0; k < 3; k++) feet.Add(Vector3.Lerp(a, e, 0.2f + 0.3f * k + Range(rng, -0.05f, 0.05f)));
                if (i > 0) { var m = Vector3.Lerp(a, e, 0.5f); Rod(b, m, feet[(i - 1) * 3 + 1], s * 0.008f, s * 0.008f, c, c, false); }
            }
            foreach (var f in feet)
            {
                if (rng.NextDouble() < 0.12) continue;
                float H = s * Range(rng, 0.7f, 1.05f);
                var c = Vary(rng, green, 0.07f);
                var lean = (up + Around(Turn(rng)) * Range(rng, 0.05f, 0.2f)).normalized;
                // rising from the creeping axis with a little elbow
                var p1 = f + (lean + Around(Turn(rng)) * 0.4f).normalized * H * 0.08f;
                Rod(b, f, p1, s * 0.013f, s * 0.012f, c, c, false);
                var p2 = p1 + lean * H * 0.45f;
                Rod(b, p1, p2, s * 0.012f, s * 0.011f, c, c, false);
                bool fork = rng.NextDouble() < (distichous ? 0.3f : 0.4f);
                int arms = fork ? 2 : 1;
                float fa = Turn(rng);
                for (int k = 0; k < arms; k++)
                {
                    var d = fork ? (lean + Around(fa + k * Mathf.PI) * 0.3f).normalized : lean;
                    float len = H * (fork ? 0.45f : 0.47f);
                    var top = p2 + d * len;
                    bool fertile = rng.NextDouble() < 0.7;
                    if (fertile)
                    {
                        var sp = p2 + d * len * 0.1f;
                        Rod(b, p2, sp, s * 0.011f, s * 0.01f, c, c, false);
                        Rod(b, sp, top, s * 0.009f, s * 0.006f, c, c, false);
                        ZosterSpike(b, rng, sp, top, s, Vary(rng, spor, 0.08f), distichous);
                    }
                    else
                    {
                        // a sterile tip curled into a crook
                        var q = p2 + d * len * 0.8f;
                        Rod(b, p2, q, s * 0.011f, s * 0.008f, c, c, false);
                        var side = Around(Turn(rng));
                        var q2 = q + (d + side * 1.2f).normalized * len * 0.12f;
                        var q3 = q2 + (side - d * 0.6f).normalized * len * 0.08f;
                        Rod(b, q, q2, s * 0.008f, s * 0.007f, c, c, false);
                        Rod(b, q2, q3, s * 0.007f, s * 0.005f, c, c, false);
                    }
                }
            }
        }

        // the fertile spike from `a` to `e`: stalked reniform spore sacs, a spiral all round or two flat rows
        static void ZosterSpike(Builder b, System.Random rng, Vector3 a, Vector3 e, float s, Color spor, bool distichous)
        {
            var ax = (e - a).normalized;
            var (u, v) = Across(ax);
            int n = distichous ? rng.Next(12, 15) : rng.Next(12, 15);
            float r = s * (distichous ? 0.038f : 0.035f);
            float spin = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float t = (i + 0.5f) / n;
                var p = Vector3.Lerp(a, e, t);
                float ang = distichous ? spin + (i % 2) * 1.9f : spin + i * 2.4f; // Distichophytum: two rows, both toward one side
                var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                var at = p + o * r * (distichous ? 0.75f : 0.6f) + ax * r * 0.2f;
                float k = 1f - 0.3f * t; // smaller toward the tip
                // a kidney: wide across, flattened against the axis
                var tang = Vector3.Cross(ax, o).normalized;
                Bead(b, at, new Vector3(r * 1.1f * k, r * 0.75f * k, r * 0.55f * k), Tone(spor, 1f - 0.1f * t), o, 0);
            }
        }

        // ---- Pertica (pertica) (w11) ----

        // Pertica quadrifaria (Early Devonian trimerophyte; tools/dossiers/plants/pertica.md; Kasper &
        // Andrews 1972 reconstruction): one straight, leafless main axis ~1 m, bare at the foot, with
        // side branches spiralling off in four rows; each forks 2-3 times into slender twigs with
        // incurved tips, so the plant reads as a narrow, bushy column; some upper branches end in dense
        // clusters of spindle-shaped spore sacs instead. `s` = plant height.
        static void AddPertica(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var axis = L(new Color(0.50f, 0.62f, 0.30f));
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.58f, 0.2f);
            float H = s * Range(rng, 0.85f, 1.1f);
            var lean = Around(Turn(rng)) * Range(rng, 0.02f, 0.06f);
            Vector3 A(float u) => root + (up + lean * u) * (H * u);
            float R(float u) => H * 0.018f * (1f - 0.65f * u);
            for (int k = 0; k < 4; k++)
                Rod(b, A(k / 4f) - (k == 0 ? up * 0.02f * H : Vector3.zero), A((k + 1) / 4f), R(k / 4f), R((k + 1) / 4f), Tone(axis, 0.9f + 0.03f * k), axis, false);
            bool fertile = showCones || rng.NextDouble() < 0.6;
            int n = rng.Next(8, 10); // (8-9 side branches keep the tile under 30k)
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float u = Mathf.Lerp(0.2f, 0.95f, i / (float)(n - 1));
                float az = a0 + i * (Mathf.PI * 0.5f + 0.12f); // four rows, slowly twisting (spiral tetrastichy)
                var dir0 = Around(az);
                float len = H * 0.36f * Mathf.Pow(Mathf.Sin(Mathf.PI * Mathf.Lerp(0.12f, 0.92f, u)), 0.7f) * Range(rng, 0.85f, 1.1f);
                float rise = Range(rng, 0.12f, 0.35f) + 0.4f * u;
                var d = (dir0 * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                bool fert = fertile && u > 0.55f && rng.NextDouble() < 0.45;
                PerticaFork(b, rng, A(u), d, len * 0.36f, R(u) * 0.65f, 3, axis, fert, spor);
            }
            // the apex: a last small fork
            PerticaFork(b, rng, A(1f), (up + lean).normalized, H * 0.06f, R(1f), 1, axis, false, spor);
        }

        // One dichotomising branch: a segment from `at` along `d`, then (while `depth` > 0) two
        // daughters splitting ~35-50 deg in a plane, each 0.75x long; the last twigs curl inward
        // (a bent tip), or on fertile branches end in clusters of 4-6 spindle-shaped spore sacs.
        static void PerticaFork(Builder b, System.Random rng, Vector3 at, Vector3 d, float len, float r, int depth, Color c, bool fert, Color spor)
        {
            if (depth <= 0 && !fert) // the last twig curls in (incurved tip)
                d = (d + Vector3.up * 0.7f - Vector3.ProjectOnPlane(d, Vector3.up) * 0.8f).normalized;
            var end = at + d * len;
            Rod(b, at, end, r, r * 0.75f, c, c, false);
            if (depth <= 0)
            {
                if (fert)
                {
                    int k = rng.Next(5, 8);
                    var (u, v) = Across(d);
                    for (int j = 0; j < k; j++)
                    {
                        float a = j * 2.39996f;
                        var sd = (d * 0.5f + Vector3.up * 0.3f + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * 0.6f).normalized;
                        var p0 = end + sd * (len * 0.1f);
                        var tip = p0 + sd * (len * 0.95f);
                        var col = Vary(rng, spor, 0.08f);
                        Rod(b, p0, tip, len * 0.2f, len * 0.03f, col, col, false); // a spindle (one tapering rod)
                    }
                }
                return;
            }
            var (pu, pv) = Across(d);
            float roll = Range(rng, 0f, Mathf.PI);
            var plane = pu * Mathf.Cos(roll) + pv * Mathf.Sin(roll);
            float spread = Range(rng, 0.4f, 0.58f);
            for (int s = -1; s <= 1; s += 2)
            {
                var nd = (d * Mathf.Cos(spread) + plane * (s * Mathf.Sin(spread)) + Vector3.up * 0.03f).normalized;
                PerticaFork(b, rng, end, nd, len * 0.78f, r * 0.75f, depth - 1, c, fert && s > 0, spor); // one spore cluster per fertile branch
            }
        }


        // ---- Callistophyton (callistophyton) ----

        // Callistophyton boyssetii (Callistophytales, Late Carboniferous; Grand-Croix, France, and
        // coal balls of the USA; Rothwell 1981): a small scrambling or semi-climbing seed-fern shrub,
        // slender stems (to ~2 cm) leaning on neighbours, fronds borne spirally with a bud (often
        // grown into a branch) in each axil; fronds tri- to quadripinnate (Dicksonites-type foliage),
        // finely divided into small rounded, lobed pinnules, so a frond reads as a lacy triangle.
        // Seeds and pollen organs sit under the pinnules (not visible). `s` = old Shrub scale.
        static void AddCallistophyton(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = L(new Color(0.34f, 0.54f, 0.26f));
            var stemC = new Color(0.42f, 0.40f, 0.28f);
            int stems = rng.Next(2, 4);
            float a0 = Turn(rng);
            for (int i = 0; i < stems; i++)
            {
                var lean = Around(a0 + i * 2.39996f);
                float h = s * Range(rng, 0.95f, 1.15f) * (i == 0 ? 1f : 0.8f);
                // a slender, scrambling stem: rising, then arching over in three pieces
                var p0 = root + lean * s * 0.03f * i;
                var p1 = p0 + (up + lean * 0.35f).normalized * h * 0.45f;
                var p2 = p1 + (up * 0.7f + lean).normalized * h * 0.35f;
                var p3 = p2 + (lean - up * 0.25f).normalized * h * 0.3f;
                float r0 = s * 0.016f;
                Rod(b, p0 - up * s * 0.02f, p1, r0, r0 * 0.85f, stemC, stemC, false);
                Rod(b, p1, p2, r0 * 0.85f, r0 * 0.7f, stemC, stemC, false);
                Rod(b, p2, p3, r0 * 0.7f, r0 * 0.5f, Tone(stemC, 1.1f), stemC, false);
                // an axillary branch from the middle of the stem, leaning the other way
                var bd = (up * 0.6f + Around(a0 + i * 2.39996f + Range(rng, 1.6f, 2.4f))).normalized;
                var q = p1 + bd * h * 0.35f;
                Rod(b, p1, q, r0 * 0.6f, r0 * 0.45f, stemC, stemC, false);
                // fronds spirally along the upper stem and the branch tip, spreading, lacy
                int fr = rng.Next(4, 6);
                float ft = Turn(rng);
                for (int j = 0; j < fr; j++)
                {
                    float t = j / (float)(fr - 1);
                    var at = j == fr - 1 ? q : t < 0.3f ? Vector3.Lerp(p0, p1, 0.45f + t * 1.8f) : t < 0.65f ? Vector3.Lerp(p1, p2, (t - 0.3f) / 0.35f) : Vector3.Lerp(p2, p3, (t - 0.65f) / 0.35f);
                    var az = Around(ft + j * 2.39996f);
                    float Lf = s * Range(rng, 0.5f, 0.65f);
                    var c = Vary(rng, leaf, 0.08f);
                    GFrond(b, at, az, Lf, Range(rng, 0.3f, 0.65f), Range(rng, 0.18f, 0.26f), 0.12f, 5, 0.45f, 0.75f, 3, 0.3f, false,
                           c, Tone(c, 0.7f), 0f, c, 0.85f);
                }
            }
        }

        // ---- Spinifex (triodia) (w11) ----

        // Triodia (spinifex; tools/dossiers/plants/triodia.md): a low, wide, domed hummock (~0.3-1 m
        // tall, 0.5-3 m across) of stiff, rolled, needle-sharp leaves bristling out every way, grey- to
        // yellow-green with dry straw ones; old hummocks die in the middle and grow out as rings. Above
        // it a few thin straw culms (to ~2x the hummock) carry open, sparse panicles. Each needle is
        // one two-sided sliver (2 tris); the dense core is one low blob. `s` = hummock width.
        static void AddSpinifex(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(Grass), new Color(0.70f, 0.74f, 0.50f), 0.75f);
            var straw = new Color(0.80f, 0.72f, 0.48f);
            var seed = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, straw, 0.4f) : straw;
            float R = s * 0.5f * Range(rng, 0.85f, 1.1f), Hh = R * Range(rng, 0.6f, 0.75f);
            bool ring = rng.NextDouble() < 0.3; // an old hummock, dead in the middle
            float a0 = Turn(rng);
            if (ring)
                for (int k = 0; k < 5; k++)
                    AddBlob(b, rng, root + Around(a0 + k * 1.2566f) * R * 0.6f + up * Hh * 0.2f, R * 0.26f, 0.75f, 0, Color.Lerp(Tone(leaf, 0.7f), straw * 0.6f, 0.3f));
            else
                AddBlob(b, rng, root + up * Hh * 0.12f, R * 0.6f, 0.65f, 0, Color.Lerp(Tone(leaf, 0.7f), straw * 0.6f, 0.3f));
            int n = rng.Next(170, 200);
            for (int i = 0; i < n; i++)
            {
                float u = (i + 0.5f) / n;
                var az = Around(a0 + i * 2.39996f);
                float rr = ring ? Mathf.Lerp(0.35f, 0.85f, Mathf.Sqrt(u)) : Mathf.Sqrt(u) * 0.8f;
                // a point on the dome (or ring) surface, the needle pointing out along its normal
                float hgt = ring ? Hh * 0.55f * Mathf.Sin(Mathf.PI * Mathf.InverseLerp(0.3f, 0.9f, rr))
                                 : Hh * Mathf.Sqrt(Mathf.Max(0f, 1f - rr * rr / 0.81f)) * 0.75f;
                var foot = root + az * (R * rr) + up * hgt;
                var nrm = (az * (ring ? (rr - 0.6f) * 2f : rr * 1.1f) + up * (1.2f - rr)).normalized;
                var d = (nrm + new Vector3(Range(rng, -0.35f, 0.35f), Range(rng, -0.1f, 0.25f), Range(rng, -0.35f, 0.35f))).normalized;
                float len = R * Range(rng, 0.45f, 0.62f);
                var lat = Vector3.Cross(up, d); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
                float w = R * 0.022f;
                var c = rng.NextDouble() < 0.3 ? Vary(rng, straw) : Vary(rng, leaf, 0.1f);
                Sheet(b, foot - d * (len * 0.35f) - lat * w, foot - d * (len * 0.35f) + lat * w, foot + d * len, c);
            }
            // flowering culms with open, sparse panicles
            int culms = rng.NextDouble() < 0.3 ? 0 : rng.Next(3, 8);
            for (int i = 0; i < culms; i++)
            {
                var out_ = Around(a0 + i * 2.39996f + 0.7f);
                var foot = root + out_ * R * Range(rng, 0.1f, 0.5f) + up * Hh * 0.5f;
                var dir = (up + out_ * Range(rng, 0.1f, 0.3f)).normalized;
                var top = foot + dir * (Hh * Range(rng, 1.5f, 2.2f));
                Rod(b, foot, top, R * 0.011f, R * 0.007f, straw, straw, false);
                float pa = Turn(rng);
                for (int k = 0; k < 6; k++) // a few spreading branches, each tipped with a spikelet
                {
                    var at = top - dir * (Hh * (0.05f + 0.09f * k));
                    var bd = (dir * 0.8f + Around(pa + k * 2.4f) * 0.7f).normalized;
                    var bt = at + bd * (Hh * Range(rng, 0.18f, 0.3f));
                    var side = Vector3.Cross(bd, up).normalized;
                    Sheet(b, at - side * R * 0.004f, at + side * R * 0.004f, bt, straw);
                    Sheet(b, bt - side * R * 0.02f, bt + side * R * 0.02f, bt + bd * (Hh * 0.12f), Vary(rng, seed, 0.08f));
                }
            }
        }


        // ---- Hedeia (hedeia) ----

        // Hedeia corymbosa (Cookson 1935; Baragwanathia flora, Victoria, Australia): slender, smooth,
        // leafless erect axes ~1-1.5 mm wide, a few cm tall, forking repeatedly near the top so
        // that the branch tips reach about one level, each ending in a dense, flat-topped
        // (corymbose) cluster of erect, elongate, spindle-shaped spore sacs. `s` = Cooksonia scale.
        static void AddHedeia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Rhynia), L(new Color(0.58f, 0.62f, 0.3f)), 0.4f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.9f, 0.62f, 0.19f);
            int axes = rng.Next(3, 5);
            float a0 = Turn(rng);
            for (int i = 0; i < axes; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0.03f, 0.2f);
                float H = s * Range(rng, 0.8f, 1.05f);
                var c = Vary(rng, green, 0.07f);
                // a short creeping base, then the erect axis
                var bend = foot + d * s * 0.06f + up * s * 0.01f;
                Rod(b, foot, bend, s * 0.014f, s * 0.013f, Tone(c, 0.85f), c, false);
                var lean = (up + d * Range(rng, 0.05f, 0.18f)).normalized;
                var p1 = bend + lean * H * 0.62f;
                Rod(b, bend, p1, s * 0.013f, s * 0.011f, c, c, false);
                HedeiaFork(b, rng, p1, lean, H * 0.2f, s * 0.011f, 1, Turn(rng), c, Vary(rng, spor, 0.07f), s);
            }
        }

        // a fork whose arms spread wider each time (so the tips end level, corymb-like), ending in sporangium clusters
        static void HedeiaFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor, float s)
        {
            var up = Vector3.up;
            if (depth < 0)
            {
                // the cluster: 4-5 erect spindles packed side by side, tops level
                float sr = s * 0.026f, sl = s * 0.095f;
                int n = rng.Next(3, 5);
                for (int k = 0; k < n; k++)
                {
                    var o = k == 0 ? Vector3.zero : Around(plane + k * 6.283f / (n - 1)) * sr * 1.3f;
                    var a = from + o - up * sl * 0.05f;
                    var m = a + up * sl * 0.45f + o * 0.3f;
                    var t = a + up * sl * Range(rng, 0.9f, 1.05f) + o * 0.4f;
                    var cc = Tone(spor, Range(rng, 0.92f, 1.06f));
                    Rod(b, a, m, sr * 0.45f, sr, cc, cc, false);
                    Rod(b, m, t, sr, sr * 0.15f, Tone(cc, 1.05f), cc, false);
                }
                return;
            }
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                float spread = 0.45f + 0.25f * (1 - depth);
                var d = (dir + side * (k * spread)).normalized;
                var to = from + d * len;
                Rod(b, from, to, r, r * 0.85f, c, c, false);
                HedeiaFork(b, rng, to, (dir * 1.4f + d).normalized, len * 0.85f, r * 0.85f, depth - 1, plane + 1.5708f + Range(rng, -0.3f, 0.3f), c, spor, s);
            }
        }


        // ---- Aglaophyton (aglaophyton) ----

        // Aglaophyton major (Rhynie chert, Early Devonian, ~407 Ma; Edwards 1986): smooth leafless
        // axes up to ~6 mm wide; creeping axes arch over the ground in loops, touching down with
        // tufts of rhizoids, and turn up into erect axes ~18 cm tall that fork dichotomously 2-3
        // times at fairly wide angles; most tips end in a single ellipsoid, pointed sporangium
        // (~4-6 x 10-12 mm), others are blunt and sterile. `s` = Cooksonia scale.
        static void AddAglaophyton(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Rhynia), L(new Color(0.6f, 0.64f, 0.32f)), 0.35f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.9f, 0.6f, 0.17f);
            float a0 = Turn(rng);
            int loops = rng.Next(2, 4);
            for (int i = 0; i < loops; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var c = Vary(rng, green, 0.07f);
                float H = s * Range(rng, 0.85f, 1.05f);
                float r = H * 0.016f;
                // an arching creeping axis: up out of the ground, over, and down again
                var p0 = root + d * s * 0.05f;
                var p1 = p0 + d * H * 0.16f + up * H * 0.1f;
                var p2 = p0 + d * H * 0.34f + up * H * 0.04f;
                var p3 = p0 + d * H * 0.45f - up * H * 0.01f;
                Rod(b, p0, p1, r, r, Tone(c, 0.9f), c, false);
                Rod(b, p1, p2, r, r, Tone(c, 0.9f), c, false);
                Rod(b, p2, p3, r, r * 0.9f, Tone(c, 0.9f), c, false);
                // rhizoid tufts where it touches down
                var rz = Tone(new Color(0.62f, 0.56f, 0.42f), 1f);
                for (int k = 0; k < 3; k++) Rod(b, p3, p3 + (Around(Turn(rng)) * 0.6f - up * 0.3f) * H * 0.05f, r * 0.3f, r * 0.1f, rz, rz, false);
                // erect axes rising from the top of the arch and from the touch-down point
                foreach (var (at, h) in new[] { (p1, H), (p3, H * Range(rng, 0.65f, 0.85f)) })
                {
                    var lean = (up + Around(Turn(rng)) * 0.12f).normalized;
                    var q = at + lean * h * 0.5f;
                    Rod(b, at, q, r, r * 0.92f, c, c, false);
                    AglaoFork(b, rng, q, lean, h * 0.26f, r * 0.92f, 2, Turn(rng), c, spor);
                }
            }
        }

        static void AglaoFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor)
        {
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.2f, 0.32f))).normalized;
                var to = from + d * len;
                Rod(b, from, to, r, r * 0.88f, c, c, false);
                if (depth > 1 && (depth > 1 || rng.NextDouble() < 0.6))
                    AglaoFork(b, rng, to, (d + Vector3.up * 0.5f).normalized, len * Range(rng, 0.8f, 0.95f), r * 0.85f, depth - 1, plane + 1.5708f + Range(rng, -0.4f, 0.4f), c, spor);
                else
                {
                    var td = (d + Vector3.up * 0.6f).normalized;
                    var tip = to + td * len * 0.7f;
                    Rod(b, to, tip, r * 0.88f, r * 0.75f, c, c, false);
                    if (rng.NextDouble() < 0.7) // a terminal ellipsoid sporangium, pointed
                    {
                        float sl = len * 0.55f;
                        Bead(b, tip + td * sl * 0.45f, new Vector3(sl * 0.2f, sl * 0.5f, sl * 0.2f), Vary(rng, spor, 0.07f), td, 0);
                    }
                }
            }
        }

        // ---- Cottongrass (eriophorum) (w11) ----

        // Eriophorum (tools/dossiers/plants/eriophorum.md): a tuft of narrow, channelled, grass-like
        // leaves (some reddish-brown at the tips) and 4-9 slender, smooth, three-angled stems 30-60 cm;
        // in fruit each stem ends either in 2-5 nodding cotton-wool heads on short, unequal stalks
        // (common cottongrass, E. angustifolium) or in one erect round head (hare's-tail, E. vaginatum,
        // the tussock tundra species); a head is a loose white tuft of long silky bristles ~3-4 cm,
        // drawn as a burst of white slivers round two crossed cards, a dark seed knot at its top.
        // `s` = size * m (Flower form scale).
        static void AddCottongrass(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(0.40f, 0.56f, 0.30f)), 0.05f);
            var rust = new Color(0.60f, 0.36f, 0.22f);
            var stemC = new Color(0.46f, 0.60f, 0.32f);
            var white = TryColor(plant.tint, out var tc) ? Color.Lerp(tc, new Color(0.97f, 0.96f, 0.92f), 0.5f) : new Color(0.97f, 0.96f, 0.92f);
            float H = s * Range(rng, 0.24f, 0.3f);
            bool hareTail = rng.NextDouble() < 0.4;
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(12, 17); i < n; i++) // narrow channelled leaves
            {
                var d = Around(a0 + i * 2.39996f);
                var dir = (d * Range(rng, 0.2f, 0.55f) + up).normalized;
                var c = rng.NextDouble() < 0.25 ? Vary(rng, rust) : Vary(rng, leaf, 0.07f);
                GramaBlade(b, root + d * H * 0.02f, dir, H * Range(rng, 0.35f, 0.6f), Range(rng, 0.1f, 0.35f), H * 0.011f, c);
            }
            int stems = rng.Next(4, 8);
            for (int i = 0; i < stems; i++)
            {
                var o = Around(a0 + 1.1f + i * 2.39996f);
                var foot = root + o * H * 0.03f;
                var top = foot + (up + o * Range(rng, 0.03f, 0.15f)).normalized * H * Range(rng, 0.8f, 1.05f);
                Rod(b, foot, top, H * 0.007f, H * 0.005f, stemC, stemC, false);
                if (hareTail)
                {
                    CottonHead(b, rng, top + up * H * 0.07f, -up, H * 0.085f, white);
                    continue;
                }
                int heads = rng.Next(2, 5);
                float ha = Turn(rng);
                for (int k = 0; k < heads; k++) // nodding heads on unequal stalks
                {
                    var hd = (Around(ha + k * 2.39996f) * Range(rng, 0.6f, 1f) + up * 0.35f).normalized;
                    var hp = top + hd * H * Range(rng, 0.04f, 0.12f);
                    Rod(b, top, hp, H * 0.003f, H * 0.002f, stemC, stemC, false);
                    var hang = (hd * 0.5f + Vector3.down).normalized;
                    CottonHead(b, rng, hp + hang * H * 0.06f, -hang, H * Range(rng, 0.065f, 0.08f), white);
                }
            }
        }

        // A cotton-wool head centred at `c`, its seed knot toward `axis`: like a shaving brush, 20
        // bristle fans spring from the knot and splay in a cone away from it, each widening to a soft
        // blunt end, round a small white core (a loose, rounded teardrop tuft).
        static void CottonHead(Builder b, System.Random rng, Vector3 c, Vector3 axis, float r, Color white)
        {
            var (u, v) = Across(axis);
            var knot = c + axis * r * 0.8f;
            AddGem(b, c - axis * r * 0.3f, new Vector3(r * 0.6f, r * 0.9f, r * 0.6f), white, axis); // the dense core
            for (int k = 0; k < 20; k++)
            {
                float a = k * 2.39996f, spread = Mathf.Lerp(0.12f, 0.75f, Mathf.Sqrt((k + 0.5f) / 20f)); // cone half-angle
                var d = (-axis * Mathf.Cos(spread) + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * Mathf.Sin(spread)).normalized;
                float len = r * Range(rng, 1.9f, 2.4f) * (1f - 0.2f * spread);
                var lat = Vector3.Cross(d, axis); lat = lat.sqrMagnitude < 1e-6f ? u : lat.normalized;
                var tip = knot + d * len;
                Sheet(b, knot + d * (len * 0.1f), tip - lat * r * 0.38f, tip + lat * r * 0.38f, Tone(white, Range(rng, 1f, 1.06f)));
            }
            AddGem(b, knot, new Vector3(r * 0.1f, r * 0.14f, r * 0.1f), new Color(0.42f, 0.32f, 0.22f), axis); // the brown seed knot
        }


        // ---- Leclercqia (leclercqia) ----

        // Leclercqia complexa (Banks, Bonamo & Grierson 1972; Middle Devonian, Gilboa NY): a
        // herbaceous lycopsid with creeping and ascending stems up to ~4-5 mm wide (to a few dm
        // long), forking equally (isotomous) at intervals, densely clothed in helically arranged
        // small leaves ~4-6 mm long, each split into five pointed tips and curving upward, so a stem
        // reads as a slender, bristly bottlebrush; no cones - single sporangia sit on the upper side
        // of ordinary-looking fertile leaves in zones along the upper stems. `s` = Clubmoss scale.
        static void AddLeclercqia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int nMin = 3, int nMax = 5)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, Color.Lerp(L(LycopsidLeaf), new Color(0.5f, 0.66f, 0.3f), 0.55f), 0.06f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.9f, 0.72f, 0.3f);
            float a0 = Turn(rng);
            int n = rng.Next(nMin, nMax); // colpodexylon passes fewer (mi-g4)
            for (int i = 0; i < n; i++)
            {
                var d = Around(a0 + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f));
                float H = s * Range(rng, 0.8f, 1.05f);
                // a creeping start, then ascending
                var p0 = root + d * s * 0.03f;
                var p1 = p0 + (d + up * 0.15f).normalized * H * 0.22f;
                LeclStem(b, rng, p0, p1, H * 0.08f, leaf, false, spor);
                var dir = (up * Range(rng, 1.2f, 2.2f) + d).normalized;
                LeclFork(b, rng, p1, dir, H * 0.38f, H, rng.NextDouble() < 0.5 ? 1 : 2, Turn(rng), leaf, spor);
            }
        }

        static void LeclFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float H, int depth, float plane, Color leaf, Color spor)
        {
            var to = from + dir * len;
            LeclStem(b, rng, from, to, H * 0.08f * (0.8f + 0.1f * depth), leaf, depth == 0 && rng.NextDouble() < 0.6, spor);
            if (depth == 0) return;
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.35f, 0.5f)) + Vector3.up * 0.25f).normalized;
                LeclFork(b, rng, to, d, len * Range(rng, 0.62f, 0.75f), H, depth - 1, plane + 1.5708f, leaf, spor);
            }
        }

        // a leafy stem piece: a thin axis inside a fringe of up-curved leaves (two crossed sprays), the fertile zone dotted with sporangia
        static void LeclStem(Builder b, System.Random rng, Vector3 a, Vector3 e, float w, Color leaf, bool fertile, Color spor, float leafLen = 0.7f, float axisR = 0.3f)
        {
            var c = Vary(rng, leaf, 0.07f);
            Rod(b, a, e, w * axisR, w * axisR * 0.87f, Tone(c, 0.9f), c, false); // the axis inside its sleeve of leaf bases
            var ax = (e - a);
            var (u, v) = Across(ax.normalized);
            // the leaves: helical rows of narrow pointed blades angled up along the stem, an even bristly sleeve
            float L = ax.magnitude, ll = w * leafLen;
            int rows = Mathf.Max(2, Mathf.RoundToInt(L / (ll * 0.85f)));
            float spin = Turn(rng);
            for (int r = 0; r < rows; r++)
            {
                var p = a + ax * ((r + 0.5f) / rows);
                for (int k = 0; k < 3; k++)
                {
                    float ang = spin + r * 1.05f + k * 2.094f;
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    var tip = p + (o * 0.75f + ax.normalized * 0.65f).normalized * ll;
                    var t = Vector3.Cross(o, ax.normalized) * ll * 0.3f;
                    Sheet(b, p - t, p + t, tip, (k & 1) == 0 ? c : Tone(c, 0.88f));
                }
            }
            if (!fertile) return;
            for (int k = 0; k < 4; k++)
            {
                float t = 0.35f + 0.15f * k, ang = k * 2.4f;
                var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                Bead(b, a + ax * t + o * w * 0.55f, Vector3.one * w * 0.22f, Vary(rng, spor, 0.07f), Vector3.up, 0);
            }
        }

        // ---- Bird of paradise (strelitzia) (w11) ----

        // Strelitzia reginae (tools/dossiers/plants/strelitzia.md): a stemless clump ~1-1.5 m of
        // grey-green, leathery, oblong paddle leaves on long, stiff petioles, set in two ranks so each
        // shoot is a flat fan; 1-3 stout scapes about as tall as the leaves each end in a horizontal,
        // beak-like green spathe (flushed red-purple at its base) at right angles to the scape, from
        // which 3 erect orange sepals and a blue arrow of petals rise like a crest. `s` = size * m
        // (Flower form scale).
        static void AddBirdOfParadise(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(0.40f, 0.52f, 0.42f)), 0.04f);
            var stalk = new Color(0.50f, 0.58f, 0.46f);
            var orange = TryColor(plant.blossom, out var bc) ? bc : new Color(0.94f, 0.5f, 0.12f);
            var blue = new Color(0.24f, 0.30f, 0.78f);
            float H = s * Range(rng, 0.22f, 0.27f);
            float fan = Turn(rng);
            int fans = rng.Next(1, 3);
            for (int f = 0; f < fans; f++) // each shoot a flat, two-ranked fan of leaves
            {
                var plane = Around(fan + f * 1.3f);
                var foot = root + Around(fan + f * 1.3f + 1.57f) * H * 0.05f * f;
                int n = rng.Next(4, 7);
                for (int i = 0; i < n; i++)
                {
                    float t = n > 1 ? i / (float)(n - 1) : 0.5f;
                    float lean = Mathf.Lerp(-0.6f, 0.6f, t) + Range(rng, -0.08f, 0.08f); // fanned out in the plane
                    var off = Vector3.Cross(up, plane) * Range(rng, -0.12f, 0.12f);
                    var pd = (up * Mathf.Cos(lean) + plane * Mathf.Sin(lean) + off).normalized;
                    float pl = H * Range(rng, 0.5f, 0.65f) * (1f - 0.25f * Mathf.Abs(lean));
                    var top = foot + pd * pl;
                    Rod(b, foot, top, H * 0.012f, H * 0.008f, stalk, stalk, false);
                    var bd = (pd + plane * Mathf.Sign(lean) * 0.45f).normalized; // the blade tips outward a little
                    var face2 = Vector3.Cross(plane, up).normalized * (rng.NextDouble() < 0.5 ? 1f : -1f);
                    W3Lance(b, top, bd, (face2 + up * 0.9f).normalized, H * Range(rng, 0.36f, 0.46f), H * Range(rng, 0.055f, 0.07f), 0.2f, 3,
                            Vary(rng, leaf, 0.05f), 0.25f, 0.12f, 0f, null, 0.6f);
                }
            }
            int scapes = rng.Next(1, 4);
            for (int i = 0; i < scapes; i++)
            {
                var o = Around(fan + 0.8f + i * 2.39996f);
                var foot = root + o * H * 0.04f;
                var bend = foot + (up + o * Range(rng, 0.05f, 0.15f)).normalized * H * Range(rng, 0.85f, 1.05f);
                Rod(b, foot, bend, H * 0.01f, H * 0.008f, stalk, stalk, false);
                var dir = (Around(fan + 0.8f + i * 2.39996f + Range(rng, -0.6f, 0.6f)) + up * 0.12f).normalized; // the beak, horizontal
                var side = Vector3.Cross(up, dir).normalized;
                var red = new Color(0.62f, 0.30f, 0.32f);
                // the spathe: a boat-shaped, channelled beak pointing away, red-flushed at the bend
                W3Lance(b, bend - dir * H * 0.03f, dir, up, H * 0.3f, H * 0.045f, -0.05f, 3, new Color(0.38f, 0.50f, 0.36f), 0.5f, 0.8f, 0f, red);
                Rod(b, bend - up * H * 0.04f, bend, H * 0.012f, H * 0.015f, red, red, false);
                var crest = bend + dir * H * 0.08f + up * H * 0.03f;
                for (int k = 0; k < 3; k++) // three erect orange sepals, fanned
                {
                    var sd = (up * 1f + dir * (0.15f + 0.35f * k) + side * ((k - 1) * 0.35f)).normalized;
                    W3Lance(b, crest + dir * H * 0.02f * k, sd, side, H * Range(rng, 0.17f, 0.21f), H * 0.026f, 0.1f, 2, Vary(rng, orange, 0.06f));
                }
                var td = (up * 0.5f + dir).normalized; // the blue arrow of petals, pointing forward
                W3Lance(b, crest + dir * H * 0.03f, td, side, H * 0.16f, H * 0.016f, 0f, 2, blue);
            }
        }


        // ---- Rhacophyton (rhacophyton) ----

        // Rhacophyton ceratangium (Late Devonian, Red Hill PA, Belgium; Cornet, Phillips & Andrews
        // 1976): a shrub with a main stem 1-1.5 m, partly sprawling and rooting at the base, upright
        // above; laterals (fronds) ~50 cm in a quadriseriate pattern - two vertical rows of
        // alternating paired branches - each a planar, finely divided frond whose ultimate
        // segments are narrow, forked and leafless (no lamina); fertile laterals carry two highly
        // branched pinnae with dense clusters of spindle-shaped sporangia. It grew in dense, nearly
        // pure thickets on floodplains. `s` = GroundFern scale.
        static void AddRhacophyton(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(FernGreen), new Color(0.42f, 0.56f, 0.26f), 0.5f);
            var stemC = new Color(0.38f, 0.38f, 0.24f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.8f, 0.54f, 0.22f);
            int stems = rng.NextDouble() < 0.7 ? 1 : 2;
            float a0 = Turn(rng);
            for (int i = 0; i < stems; i++)
            {
                var lean = Around(a0 + i * Mathf.PI);
                float H = s * Range(rng, 0.9f, 1.1f) * (i == 0 ? 1f : 0.8f);
                // a sprawling, rooting base turning up into the semi-erect main stem
                var p0 = root - lean * H * 0.12f;
                var p1 = root + lean * H * 0.02f + up * H * 0.04f;
                var p2 = p1 + (up + lean * 0.25f).normalized * H * 0.5f;
                var p3 = p2 + (up + lean * 0.45f).normalized * H * 0.42f;
                float r = H * 0.018f;
                Rod(b, p0, p1, r, r, Tone(stemC, 0.85f), stemC, false);
                Rod(b, p1, p2, r, r * 0.8f, stemC, stemC, false);
                Rod(b, p2, p3, r * 0.8f, r * 0.45f, stemC, stemC, false);
                // the laterals: pairs at alternating sides, two vertical rows (the quadriseriate plan)
                var side = Vector3.Cross(up, lean).normalized;
                int nodes = rng.Next(4, 6);
                for (int j = 0; j < nodes; j++)
                {
                    float t = 0.22f + 0.72f * j / (nodes - 1);
                    var at = t < 0.55f ? Vector3.Lerp(p1, p2, t / 0.55f) : Vector3.Lerp(p2, p3, (t - 0.55f) / 0.45f);
                    float sd = (j & 1) == 0 ? 1f : -1f;
                    bool fertile = t > 0.6f && rng.NextDouble() < 0.6;
                    for (int k = -1; k <= 1; k += 2) // the pair, splayed fore and aft of the side
                    {
                        var az = (side * sd + lean * (k * 0.45f)).normalized;
                        float Lf = H * Range(rng, 0.42f, 0.52f) * (1.1f - 0.35f * t);
                        var c = Vary(rng, leaf, 0.08f);
                        GFrond(b, at, az, Lf, Range(rng, 0.25f, 0.55f), Range(rng, 0.15f, 0.25f), 0.1f, 6, 0.4f, 0.75f, 0, 0.1f, false,
                               c, Tone(stemC, 1.1f), fertile && k > 0 ? 0.45f : 0f, Vary(rng, spor, 0.08f), 0.8f);
                    }
                }
                // the shoot tip: a last small, rising frond
                GFrond(b, p3, lean, H * 0.25f, 0.9f, 0.1f, 0.1f, 4, 0.4f, 0.75f, 0, 0.1f, false, Vary(rng, leaf, 0.08f), stemC, 0f, spor, 0.8f);
            }
        }

        // ---- Lily (lilium) (w11) ----

        // Lilium (tools/dossiers/plants/lilium.md): from a scaly bulb, 1-3 tall, unbranched, leafy stems
        // (60-150 cm) clothed all the way up in many narrow lance leaves (spiralled), topped by a few
        // large six-tepalled flowers on spreading pedicels. Two looks, as in the genus: upward-facing
        // open stars (orange lily, L. bulbiferum, and its Asiatic kin) or nodding Turk's caps whose
        // tepals sweep right back (tiger lily, L. lancifolium; martagon), both with six long stamens
        // tipped by dark, swinging anthers and a darker-spotted throat. `s` = size * m (Flower form).
        static void AddLily(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(0.34f, 0.52f, 0.24f)), 0.05f);
            var stemC = new Color(0.36f, 0.48f, 0.24f);
            var petal = TryColor(plant.blossom, out var bc) ? bc : new Color(0.96f, 0.44f, 0.12f);
            float H = s * Range(rng, 0.3f, 0.36f);
            bool turk = rng.NextDouble() < 0.35;
            int stems = rng.NextDouble() < 0.55 ? 1 : rng.Next(2, 4);
            float a0 = Turn(rng);
            for (int i = 0; i < stems; i++)
            {
                var o = Around(a0 + i * 2.39996f);
                var foot = root + o * H * 0.05f * i;
                float h = H * (i == 0 ? 1f : Range(rng, 0.75f, 0.92f));
                var tilt = (up + o * Range(rng, 0.02f, 0.08f)).normalized;
                var top = foot + tilt * h;
                Rod(b, foot, Vector3.Lerp(foot, top, 0.5f), H * 0.011f, H * 0.009f, stemC, stemC, false);
                Rod(b, Vector3.Lerp(foot, top, 0.5f), top, H * 0.009f, H * 0.006f, stemC, stemC, false);
                int nl = rng.Next(22, 32);
                for (int k = 0; k < nl; k++) // many narrow leaves spiralling up the stem, shorter near the top
                {
                    float u = Mathf.Lerp(0.12f, 0.82f, k / (float)(nl - 1));
                    var at = Vector3.Lerp(foot, top, u);
                    var d = (Around(a0 + k * 2.39996f + i) * 0.85f + up * 0.75f).normalized;
                    float len = H * 0.15f * (1.1f - 0.5f * u), w = len * (turk ? 0.11f : 0.15f);
                    var lat = Vector3.Cross(up, d).normalized;
                    var mid = at + d * (len * 0.45f) + Vector3.down * len * 0.05f;
                    var tip = at + d * len + Vector3.down * len * 0.22f;
                    var c = Vary(rng, leaf, 0.06f);
                    Sheet(b, at, mid + lat * w, tip, c);
                    Sheet(b, at, tip, mid - lat * w, Tone(c, 0.94f));
                }
                int nf = rng.Next(2, i == 0 ? 6 : 4);
                for (int k = 0; k < nf; k++)
                {
                    var out_ = Around(a0 + i + k * 2.39996f);
                    var pa = top - tilt * (h * 0.04f * k);
                    var pd = (out_ * 0.8f + up * (turk ? 0.55f : 0.9f)).normalized;
                    var pe = pa + pd * H * (turk ? 0.14f : 0.08f);
                    Rod(b, pa, pe, H * 0.004f, H * 0.003f, stemC, stemC, false);
                    var n = turk ? (out_ * 0.35f + Vector3.down).normalized : (out_ * 0.45f + up).normalized;
                    LilyFlower(b, rng, turk ? pe + Vector3.down * H * 0.03f : pe, n, H * Range(rng, 0.12f, 0.14f), turk, Vary(rng, petal, 0.05f));
                }
            }
        }

        // One lily flower facing `n` from `c`: six tepals (two quads each) flaring from the throat and
        // curling back toward -n at their tips (open star: a little; Turk's cap: right round), six
        // stamens with dark anthers and a style along n.
        static void LilyFlower(Builder b, System.Random rng, Vector3 c, Vector3 n, float L, bool turk, Color col)
        {
            var (u, v) = Across(n);
            float spin = Range(rng, 0f, 1.05f);
            var throat = Tone(col, 0.82f);
            for (int k = 0; k < 6; k++)
            {
                float a = spin + k * Mathf.PI / 3f;
                var rad = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var lat = u * Mathf.Cos(a + 1.5708f) + v * Mathf.Sin(a + 1.5708f);
                float open = turk ? 0.95f : 0.62f, curl = turk ? 2.4f : 0.55f; // radians off the axis; tip sweep back
                var d1 = (n * Mathf.Cos(open) + rad * Mathf.Sin(open)).normalized;
                var d2 = (n * Mathf.Cos(open + curl) + rad * Mathf.Sin(open + curl)).normalized;
                float w = L * (k % 2 == 0 ? 0.17f : 0.21f); // inner tepals a little broader
                var m = c + d1 * (L * 0.5f);
                var tip = m + d2 * (L * 0.55f);
                var tc = Tone(col, k % 2 == 0 ? 1f : 0.96f);
                Sheet(b, c - lat * w * 0.25f, c + lat * w * 0.25f, m + lat * w, throat);
                Sheet(b, c - lat * w * 0.25f, m + lat * w, m - lat * w, throat);
                Sheet(b, m - lat * w, m + lat * w, m + d2 * (L * 0.3f) + lat * w * 0.7f, tc);
                Sheet(b, m - lat * w, m + d2 * (L * 0.3f) + lat * w * 0.7f, m + d2 * (L * 0.3f) - lat * w * 0.7f, tc);
                Sheet(b, m + d2 * (L * 0.3f) - lat * w * 0.7f, m + d2 * (L * 0.3f) + lat * w * 0.7f, tip, tc);
            }
            var fil = Color.Lerp(col, new Color(0.7f, 0.75f, 0.4f), 0.5f);
            var anther = new Color(0.35f, 0.18f, 0.1f);
            for (int k = 0; k < 6; k++) // stamens splaying a little round the style
            {
                float a = spin + 0.5f + k * Mathf.PI / 3f;
                var d = (n + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * 0.28f).normalized;
                var e = c + d * L * (turk ? 1.05f : 0.8f);
                Rod(b, c, e, L * 0.012f, L * 0.01f, fil, fil, false);
                Rod(b, e, e + d * L * 0.12f, L * 0.03f, L * 0.025f, anther, anther, false);
            }
        }


        // ---- Archaeosigillaria (archaeosigillaria) ----

        // Archaeosigillaria vanuxemii (Kidston 1901; Late Devonian, New York; Fairon-Demaret & Banks
        // 1978): a sturdy upright lycopsid, a small tree perhaps ~1-2 m, stems several cm thick;
        // leaves narrow, ~1 cm, with a broad base and finely toothed margins, set on rhombic leaf
        // cushions in neat vertical rows (Sigillaria-like), so the lower stem, once bare, shows a
        // pattern of diamond scars; the top forks once or twice (isotomous) into leafy branches.
        // Cones not known for certain - drawn as small terminal strobili on some tips (the data's
        // fruitForm). `s` = Clubmoss scale.
        static void AddArchaeosigillaria(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, Color.Lerp(L(LycopsidLeaf), new Color(0.46f, 0.6f, 0.28f), 0.45f), 0.06f);
            var bark = new Color(0.40f, 0.40f, 0.28f);
            var scar = Tone(bark, 0.7f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.66f, 0.23f);
            float H = s * Range(rng, 1.1f, 1.35f);
            var lean = (up + Around(Turn(rng)) * 0.06f).normalized;
            var top = root + lean * H * 0.4f;
            float r0 = H * 0.05f, r1 = H * 0.042f;
            AddLimb(b, root - up * H * 0.02f, top, r0, r1, bark);
            // the leaf cushions: diamonds in vertical rows (quincunx), dark scars on the bare stem
            var (u, v) = Across(lean);
            for (int row = 0; row < 6; row++)
            {
                for (int k = 0; k < 7; k++)
                {
                    float t = 0.08f + 0.13f * k + (row & 1) * 0.065f;
                    if (t > 0.95f) continue;
                    float ang = row * Mathf.PI / 3f;
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    var tg = Vector3.Cross(lean, o);
                    var cpt = Vector3.Lerp(root, top, t) + o * Mathf.Lerp(r0, r1, t) * 1.03f;
                    float dh = H * 0.028f, dw = H * 0.014f;
                    b.AddTri(cpt - lean * dh, cpt + tg * dw, cpt + lean * dh, scar, cpt - o);
                    b.AddTri(cpt - lean * dh, cpt + lean * dh, cpt - tg * dw, scar, cpt - o);
                }
            }
            // the leafy upper stem, then one or two equal forks
            var p1 = top + lean * H * 0.2f;
            LeclStem(b, rng, top, p1, H * 0.1f, leaf, false, spor, 2.4f, 0.4f);
            ArchSigFork(b, rng, p1, lean, H * 0.24f, H, rng.NextDouble() < 0.6 ? 2 : 1, Turn(rng), leaf, spor);
        }

        static void ArchSigFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float H, int depth, float plane, Color leaf, Color spor)
        {
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.45f, 0.6f))).normalized;
                var to = from + d * len;
                LeclStem(b, rng, from, to, H * (depth > 1 ? 0.08f : 0.065f), leaf, false, spor, 2.4f, 0.4f);
                if (depth > 1) ArchSigFork(b, rng, to, (d + Vector3.up * 0.6f).normalized, len * 0.8f, H, depth - 1, plane + 1.5708f, leaf, spor);
                else if (showCones || rng.NextDouble() < 0.4)
                    Strobilus(b, rng, to, (d + Vector3.up).normalized, H * 0.09f, H * 0.022f, Vary(rng, spor, 0.07f));
            }
        }

        // ---- Red-hot poker (kniphofia) (w11) ----

        // Kniphofia (K. uvaria and kin; tools/dossiers/plants/kniphofia.md): a dense grassy clump of
        // long, narrow, keeled, arching leaves (about half to two thirds of the scape height, the
        // older ones flopping and straw-tipped), and 2-6 stout, bare scapes standing above it, each
        // ending in a dense cylindrical torch of drooping tubular flowers: red-orange buds at the top,
        // opening and fading to yellow below, so each torch is red above and yellow beneath. A torch
        // is a tapered core with ~40 down-hanging flower tubes (one sliver each). `s` = size * m.
        static void AddRedHotPoker(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, L(new Color(0.36f, 0.50f, 0.30f)), 0.05f);
            var straw = new Color(0.70f, 0.64f, 0.44f);
            var scapeC = new Color(0.40f, 0.50f, 0.30f);
            var red = TryColor(plant.blossom, out var bc) ? bc : new Color(0.94f, 0.32f, 0.10f);
            var yellow = new Color(0.98f, 0.84f, 0.32f);
            float H = s * Range(rng, 0.27f, 0.33f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(26, 36); i < n; i++) // the grassy clump
            {
                float u = (i + 0.5f) / n;
                var d = Around(a0 + i * 2.39996f);
                var dir = (d * Mathf.Lerp(0.15f, 0.8f, u) + up).normalized; // inner leaves upright, outer ones arching out
                var c = rng.NextDouble() < 0.2 ? Vary(rng, straw) : Vary(rng, leaf, 0.07f);
                GramaBlade(b, root + d * H * 0.05f * Mathf.Sqrt(u), dir, H * Range(rng, 0.6f, 0.8f), Mathf.Lerp(0.08f, 0.5f, u), H * 0.014f, c);
            }
            int scapes = rng.Next(2, 6);
            for (int i = 0; i < scapes; i++)
            {
                var o = Around(a0 + 0.9f + i * 2.39996f);
                var foot = root + o * H * 0.04f;
                float h = H * Range(rng, 0.85f, 1.05f);
                var top = foot + (up + o * Range(rng, 0.03f, 0.12f)).normalized * h;
                var ax = (top - foot).normalized;
                float tl = H * Range(rng, 0.22f, 0.27f), tr = H * 0.06f;
                var t0 = top - ax * tl; // the torch runs from t0 up to top
                Rod(b, foot, t0, H * 0.011f, H * 0.009f, scapeC, scapeC, false);
                float open = Range(rng, 0.35f, 0.6f); // the fraction (from the bottom) already open and yellow
                Rod(b, t0, Vector3.Lerp(t0, top, 0.5f), tr * 0.78f, tr * 0.7f, Color.Lerp(yellow, red, 0.3f), red, false); // the packed core, yellow to red
                Rod(b, Vector3.Lerp(t0, top, 0.5f), top + ax * tl * 0.06f, tr * 0.7f, tr * 0.15f, red, red, false);
                int nf = 54;
                float sp = Turn(rng);
                for (int k = 0; k < nf; k++)
                {
                    float u = (k + 0.5f) / nf; // 0 bottom .. 1 top
                    var at = Vector3.Lerp(t0, top, u);
                    var rd = Around(sp + k * 2.39996f);
                    float r = tr * (1f - 0.55f * u * u);
                    var dir = (rd * 0.55f - ax * (u < open ? 0.85f : 0.45f)).normalized; // hanging tubes, buds closer to the axis
                    var col = u < open ? Color.Lerp(yellow, Color.Lerp(yellow, red, 0.4f), u / open)
                                       : Color.Lerp(Color.Lerp(red, yellow, 0.25f), red, (u - open) / (1f - open));
                    var side = Vector3.Cross(dir, ax).normalized;
                    var p = at + rd * r * 0.6f;
                    Sheet(b, p - side * tr * 0.3f, p + side * tr * 0.3f, p + dir * r * 1.25f, Vary(rng, col, 0.05f));
                }
            }
        }

        // ---- Supaia (supaia) (w13) ----

        // Supaia thinnfeldioides (Hermit Formation, Early Permian, Grand Canyon; White 1929;
        // tools/dossiers/plants/supaia.md): a peltasperm seed fern whose whole plant is unknown, drawn
        // as the peltasperm shrub (AddCallipterid): 1-2 short leaning stems, each crowned by stiff,
        // rising fronds. Each frond is bipartite: a bare petiole (~1/4) forks into two equal arms
        // spreading in a V, each arm once-pinnate with many close-set, narrow, blunt, thick pinnules
        // (L:W ~4) attached by a slightly decurrent base, longer on the arm's outer side.
        // Fertile plants carry a few stalked orange peltate seed heads (Autunia-type). `s` = Shrub scale.
        static void AddSupaia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = L(new Color(0.34f, 0.5f, 0.27f));
            var bark = new Color(0.45f, 0.41f, 0.35f);
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.82f, 0.47f, 0.22f);
            int stems = rng.NextDouble() < 0.5 ? 1 : 2;
            float a0 = Turn(rng);
            bool fertilePlant = showCones || rng.NextDouble() < 0.4;
            for (int i = 0; i < stems; i++)
            {
                var lean = Around(a0 + i * 2.39996f);
                float h = s * Range(rng, 0.22f, 0.32f) * (i == 0 ? 1f : 0.75f);
                var foot = root + lean * s * 0.05f * i;
                var top = foot + up * h + lean * h * Range(rng, 0.12f, 0.25f);
                float r0 = s * 0.032f;
                AddLimb(b, foot - up * 0.02f * s, Vector3.Lerp(foot, top, 0.6f), r0, r0 * 0.7f, bark);
                Rod(b, Vector3.Lerp(foot, top, 0.6f), top, r0 * 0.7f, r0 * 0.5f, Tone(bark, 1.08f), bark, false);
                int fr = (i == 0 ? 9 : 6) + rng.Next(0, 2);
                float ft = Turn(rng);
                for (int j = 0; j < fr; j++)
                {
                    float t = j / (float)(fr - 1);
                    var at = Vector3.Lerp(foot, top, Mathf.Lerp(0.75f, 1f, t));
                    var az = Around(ft + j * 2.39996f);
                    float Lf = s * Range(rng, 1.1f, 1.3f) * (1.05f - 0.2f * t);
                    float rise = Mathf.Lerp(0.35f, 1.15f, t) + Range(rng, -0.1f, 0.1f);
                    SupaiaFrond(b, rng, at, az, Lf, rise, Vary(rng, leaf, 0.07f));
                }
                if (!fertilePlant || i > 0) continue;
                for (int k = 0, n = rng.Next(2, 4); k < n; k++) // stalked peltate seed heads among the frond bases
                {
                    var hd = (up * 1.3f + Around(Turn(rng))).normalized;
                    var hc = top + hd * s * Range(rng, 0.12f, 0.18f);
                    Rod(b, top, hc, s * 0.006f, s * 0.005f, Tone(leaf, 0.75f), bark, false);
                    PeltaShield(b, hc, hd, s * Range(rng, 0.03f, 0.038f), Vary(rng, seed, 0.1f));
                }
            }
        }

        // One bipartite frond: a petiole from `foot` (rising `rise` along `az`), forking at ~0.28 L into
        // two once-pinnate arms that spread ~25-35 degrees either side and arch down a little.
        static void SupaiaFrond(Builder b, System.Random rng, Vector3 foot, Vector3 az, float L, float rise, Color c)
        {
            var up = Vector3.up;
            var stalk = Tone(c, 0.72f);
            var d0 = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
            var fork = foot + d0 * L * 0.28f;
            Rod(b, foot, fork, L * 0.014f, L * 0.011f, stalk, stalk, false);
            var side = Vector3.Cross(up, az).normalized;
            float spread = Range(rng, 0.42f, 0.6f);
            for (int k = -1; k <= 1; k += 2)
            {
                var ad = (d0 * Mathf.Cos(spread) + side * (k * Mathf.Sin(spread)) - up * 0.08f).normalized;
                SupaiaArm(b, fork, ad, L * Range(rng, 0.68f, 0.78f), Range(rng, 0.1f, 0.18f), k, c, stalk);
            }
        }

        // one arm: a rachis bending down `arch` x len, 13 pairs of narrow blunt pinnules, the outer
        // side (`outer` = +1 toward `side` of the arm's own right) ~1.25x longer
        static void SupaiaArm(Builder b, Vector3 from, Vector3 dir, float len, float arch, int outer, Color c, Color stalk)
        {
            var up = Vector3.up;
            Vector3 P(float t) => from + dir * (len * t) + Vector3.down * (arch * len * t * t);
            for (int k = 0; k < 3; k++)
                Rod(b, P(k / 3f), P((k + 1) / 3f), len * 0.012f * (1f - 0.25f * k), len * 0.012f * (1f - 0.25f * (k + 1)), stalk, stalk, false);
            var flat = new Vector3(dir.x, 0f, dir.z).normalized;
            var side = Vector3.Cross(up, flat).normalized;
            const int pairs = 13;
            float step = 0.94f / pairs;
            for (int i = 0; i < pairs; i++)
            {
                float u = 0.04f + (i + 0.5f) * step;
                var tan = (P(u + 0.01f) - P(u - 0.01f)).normalized;
                var sd = (side - tan * Vector3.Dot(side, tan)).normalized;
                var face = Vector3.Cross(tan, sd).normalized; if (face.y < 0f) face = -face;
                float x = u;
                float baseL = len * 0.17f * Mathf.Lerp(0.75f, 1f, Mathf.Clamp01(x * 4f)) * (1f - 0.6f * x * x);
                float w = len * step * 0.48f;
                for (int sgn = -1; sgn <= 1; sgn += 2)
                {
                    float pl = baseL * (sgn == outer ? 1.2f : 0.85f);
                    var o = P(u);
                    var pd = (sd * sgn * 0.9f + tan * 0.42f - face * 0.1f).normalized;
                    var pw = Vector3.Cross(face, pd).normalized * w;
                    var tip = o + pd * pl - face * (pl * 0.12f);
                    var col = Tone(c, sgn < 0 ? 1.04f : 0.95f);
                    Up1(b, o - pw - tan * w * 0.6f, o + pw, tip + pw * 0.7f, col); // decurrent base
                    Up1(b, o - pw - tan * w * 0.6f, tip + pw * 0.7f, tip - pw * 0.7f, col);
                }
            }
            var tt = (P(1f) - P(0.96f)).normalized; // a short blunt terminal pinnule
            var tf = Vector3.Cross(tt, side).normalized; if (tf.y < 0f) tf = -tf;
            var tw = Vector3.Cross(tf, tt).normalized * (len * step * 0.45f);
            var o2 = P(0.97f);
            Up1(b, o2 - tw, o2 + tw, o2 + tt * len * 0.07f + tw * 0.6f, c);
            Up1(b, o2 - tw, o2 + tt * len * 0.07f + tw * 0.6f, o2 + tt * len * 0.07f - tw * 0.6f, c);
        }


        // ---- Aneurophytalean progymnosperms (w14: tetraxylopteris, aneurophyton) ----

        // Tetraxylopteris schmidtii (Givetian-Frasnian, New York; Beck 1957, Bonamo & Banks 1967,
        // Hammond & Berry 2005) and Aneurophyton germanicum (Givetian, Germany; Kraeusel & Weyland
        // 1923, Serlin & Banks 1978): leafless woody shrubs to small trees a few metres tall, one
        // straight pseudomonopodial main stem with three orders of lateral branch systems, the last
        // orders carrying small, recurved, 2-3 times forked terete appendages (proto-leaves), so the
        // crown reads fine and fuzzy, the lower branch systems long, arching out and drooping at the
        // tips, the upper ones short and ascending (a tiered, roughly conical crown). Tetraxylopteris
        // sets everything in opposite pairs, successive pairs at right angles (decussate); Aneurophyton
        // sets its branches helically. Fertile branch systems end in clusters of small fusiform
        // sporangia. `r` = old Shrub scale.
        static void AddAneurophyte(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant, bool decussate)
        {
            var up = Vector3.up;
            var wood = new Color(0.40f, 0.37f, 0.24f);
            var green = Tone(L(new Color(0.34f, 0.5f, 0.2f)), Range(rng, 0.95f, 1.06f));
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.64f, 0.24f);
            float h = r * Range(rng, 3.0f, 3.5f);
            var axis = (up + Around(Turn(rng)) * Range(rng, 0.02f, 0.07f)).normalized;
            var top = root + axis * h;
            var mid = root + axis * h * 0.5f + Around(Turn(rng)) * r * 0.03f;
            Rod(b, root - up * r * 0.03f, root + axis * h * 0.08f, r * 0.11f, r * 0.075f, wood, wood, false); // the foot flares a little
            Rod(b, root + axis * h * 0.08f, mid, r * 0.075f, r * 0.05f, wood, wood, false);
            Rod(b, mid, top, r * 0.05f, r * 0.015f, Color.Lerp(wood, green, 0.3f), wood, false);
            int nodes = decussate ? 4 : rng.Next(8, 10);
            float phi = Turn(rng);
            for (int k = 0; k < nodes; k++)
            {
                float t = Mathf.Lerp(decussate ? 0.38f : 0.22f, 0.88f, k / (nodes - 1f));
                var at = Vector3.Lerp(root, top, t);
                float len = h * Mathf.Lerp(0.78f, 0.26f, t) * Range(rng, 0.88f, 1.08f);
                float rise = decussate ? Mathf.Lerp(0.18f, 0.75f, t) : Mathf.Lerp(0.55f, 1.3f, t); // Aneurophyton's laterals ascend at 40-60 deg // low systems spread, high ones ascend
                if (decussate)
                {
                    phi += Mathf.PI * 0.5f + Range(rng, -0.12f, 0.12f);
                    for (int sd = 0; sd < 2; sd++)
                    {
                        var o = Around(phi + sd * Mathf.PI);
                        AneuLimb(b, rng, at, (o + up * rise).normalized, len, r * Mathf.Lerp(0.035f, 0.016f, t), 2, decussate, green, wood, spor);
                    }
                }
                else
                {
                    phi += 2.39996f;
                    AneuLimb(b, rng, at, (Around(phi) + up * rise).normalized, len * 0.95f, r * Mathf.Lerp(0.035f, 0.016f, t), 2, decussate, green, wood, spor);
                }
            }
            AneuLimb(b, rng, top, axis, h * 0.12f, r * 0.014f, 3, decussate, green, wood, spor); // the leading tip
        }

        // a lateral branch system of order `ord` (2 or 3): an axis arching out and drooping toward the
        // tip, with side branches of the next order in opposite-decussate pairs (or alternating),
        // order 3 carrying the forked appendages or a fertile sporangium cluster at its end
        static void AneuLimb(Builder b, System.Random rng, Vector3 at, Vector3 d, float len, float rad, int ord, bool decussate, Color green, Color wood, Color spor)
        {
            var up = Vector3.up;
            float droop = ord == 2 ? 0.38f : 0.2f;
            Vector3 P(float t) => at + d * (len * t) + Vector3.down * (len * droop * t * t);
            var c0 = Color.Lerp(wood, green, ord == 2 ? 0.35f : 0.75f);
            var c1 = Color.Lerp(wood, green, ord == 2 ? 0.7f : 0.9f);
            int segs = ord == 2 ? 3 : 0;
            if (ord >= 3) // a twig: a thin two-sided sliver (cheap; these are many)
            {
                var sdv = Vector3.Cross(d, up); sdv = sdv.sqrMagnitude < 1e-5f ? Vector3.right : sdv.normalized;
                Sheet(b, P(0f) - sdv * rad, P(0f) + sdv * rad, P(1f), c1);
            }
            for (int s = 0; s < segs; s++)
                Rod(b, P(s / (float)segs), P((s + 1f) / segs), Mathf.Lerp(rad, rad * 0.4f, s / (float)segs), Mathf.Lerp(rad, rad * 0.4f, (s + 1f) / segs), c0, c1, false);
            if (ord >= 3)
            {
                var dir = (P(1f) - P(0f)).normalized;
                var (u, v) = Across(dir);
                if (showCones && rng.NextDouble() < 0.1) // a fertile tip: a recurved cluster of fusiform sporangia
                {
                    var end = P(1f);
                    for (int k = 0; k < 6; k++)
                    {
                        var o = u * Mathf.Cos(k * 1.05f) + v * Mathf.Sin(k * 1.05f);
                        Bead(b, end + o * len * 0.1f + Vector3.down * len * 0.08f, new Vector3(len * 0.035f, len * 0.12f, len * 0.035f), Vary(rng, spor, 0.06f), (dir - up * 0.7f + o * 0.3f).normalized, 0);
                    }
                    return;
                }
                // the twig's crowded, recurved forked proto-leaves, a fine fuzzy comb on both sides
                var side = Vector3.Cross(dir, up); side = side.sqrMagnitude < 1e-5f ? u : side.normalized;
                var lift = Vector3.Cross(side, dir).normalized;
                for (int k = 0; k < 5; k++)
                {
                    float t = 0.15f + 0.85f * k / 4f;
                    var p = P(t);
                    float al = len * Mathf.Lerp(0.42f, 0.24f, t);
                    for (int sd = -1; sd <= 1; sd += 2)
                    {
                        var o = (side * sd * 0.9f + lift * ((k + (sd > 0 ? 1 : 0)) % 2 == 0 ? 0.45f : -0.35f) + dir * 0.55f).normalized;
                        var tip = p + o * al - up * al * 0.25f; // recurved down at the tip
                        var w = Vector3.Cross(o, lift).normalized * al * 0.3f;
                        var col = Vary(rng, green, 0.08f);
                        Sheet(b, p, tip + w, tip - w, col); // a forked appendage seen as a narrow V-fan
                    }
                }
                return;
            }
            int n = decussate ? 4 : rng.Next(5, 7);
            float phi = Turn(rng);
            for (int k = 0; k < n; k++)
            {
                float t = Mathf.Lerp(0.25f, 0.9f, k / (n - 1f));
                var p = P(t);
                var tan = (P(t + 0.02f) - P(t - 0.02f)).normalized;
                var side = Vector3.Cross(tan, up); side = side.sqrMagnitude < 1e-5f ? Vector3.right : side.normalized;
                var lift = Vector3.Cross(side, tan).normalized;
                float sl = len * Mathf.Lerp(0.5f, 0.28f, t);
                if (decussate)
                {
                    // pairs alternate between the flat (left/right) and the upright (up/down-ish) plane
                    bool flat = k % 2 == 0;
                    for (int sd = -1; sd <= 1; sd += 2)
                    {
                        var o = flat ? side * sd : (sd > 0 ? lift : (-lift * 0.5f + side * 0.3f * (k % 4 == 1 ? 1f : -1f)).normalized);
                        AneuLimb(b, rng, p, (o + tan * 0.75f).normalized, sl, rad * 0.45f, ord + 1, decussate, green, wood, spor);
                    }
                }
                else
                {
                    phi += 2.39996f;
                    var o = side * Mathf.Cos(phi) + lift * Mathf.Abs(Mathf.Sin(phi)) * 0.8f;
                    AneuLimb(b, rng, p, (o.normalized + tan * 0.7f).normalized, sl * 1.1f, rad * 0.45f, ord + 1, decussate, green, wood, spor);
                }
            }
        }

        // ---- Ruffordia (ruffordia) (w13) ----

        // Ruffordia goeppertii (Wealden, Early Cretaceous; Seward 1894; tools/dossiers/plants/ruffordia.md):
        // a schizaeaceous fern like a living Anemia - a loose clump of broad, deltoid, finely divided
        // sterile fronds (the lowest pinnae longest, pinnules cut into narrow wedge-based, forking
        // lobes) on long bare stipes, and 1-2 taller, erect fertile fronds whose upper half is
        // contracted into very narrow brown-orange segments lined with sporangia. `s` = frond length.
        static void AddRuffordia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.35f, 0.65f));
            var stalk = Tone(leaf, 0.7f);
            var spore = TryColor(plant.fruit, out var fc) ? fc : new Color(0.82f, 0.53f, 0.22f);
            int n = rng.Next(6, 9);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.05f);
                float rise = Range(rng, 0.6f, 1.0f), arch = Range(rng, 0.25f, 0.38f);
                GFrond(b, root + az * 0.02f * s + Vector3.up * 0.01f * s, az, L, rise, arch, 0.3f, 7, 0.4f, 0.55f, 3, 0.3f, false,
                       Vary(rng, leaf, 0.06f), stalk, 0f, spore, 1f); // deltoid: the lowest pinnae longest
            }
            for (int i = 0, nf = rng.Next(1, 3); i < nf; i++) // the erect fertile fronds, their upper half contracted
            {
                var az = Around(turn + 1.2f + i * 3.1f);
                GFrond(b, root + Vector3.up * 0.01f * s, az, s * Range(rng, 1.15f, 1.35f), Range(rng, 1.2f, 1.35f), 0.08f, 0.35f, 7, 0.22f, 0.7f, 2, 0.3f, false,
                       Vary(rng, leaf, 0.06f), stalk, 0.55f, Vary(rng, spore, 0.08f), 0.9f);
            }
        }

        // ---- Haskinsia (haskinsia) (w13) ----

        // Haskinsia colophylla (Grierson & Banks 1983; Middle Devonian, New York;
        // tools/dossiers/plants/haskinsia.md): a herbaceous lycopsid, creeping then ascending stems
        // 5-7 mm wide that fork occasionally, set with spiral pseudowhorls of ~7 spreading leaves;
        // each leaf is a narrow stalk widening into a flat arrow-shaped (hastate) blade with two
        // backward barbs and a long pointed tip, so a shoot reads as a rough bottlebrush of tiny
        // arrowheads. Sporangia sit singly on some leaves near the shoot tips. `s` = Clubmoss scale.
        static void AddHaskinsia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, Color.Lerp(L(LycopsidLeaf), new Color(0.46f, 0.66f, 0.3f), 0.75f), 0.06f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.86f, 0.66f, 0.22f);
            float a0 = Turn(rng);
            int n = rng.Next(3, 5);
            for (int i = 0; i < n; i++)
            {
                var d = Around(a0 + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f));
                float H = s * Range(rng, 0.8f, 1.05f);
                var p0 = root + d * s * 0.03f;
                var p1 = p0 + (d + up * 0.12f).normalized * H * 0.25f; // creeping start
                HaskStem(b, rng, p0, p1, H * 0.06f, leaf, false, spor);
                var dir = (up * Range(rng, 1.3f, 2.4f) + d).normalized;
                HaskFork(b, rng, p1, dir, H * 0.42f, H, rng.NextDouble() < 0.6 ? 1 : 0, Turn(rng), leaf, spor);
            }
        }

        static void HaskFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float H, int depth, float plane, Color leaf, Color spor)
        {
            var to = from + dir * len;
            HaskStem(b, rng, from, to, H * 0.06f * (0.85f + 0.1f * depth), leaf, depth == 0, spor);
            if (depth == 0) return;
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.3f, 0.45f)) + Vector3.up * 0.3f).normalized;
                HaskFork(b, rng, to, d, len * Range(rng, 0.65f, 0.8f), H, depth - 1, plane + 1.5708f, leaf, spor);
            }
        }

        // a leafy stem piece of width w: the axis inside spiral pseudowhorls of stalked arrowhead leaves
        static void HaskStem(Builder b, System.Random rng, Vector3 a, Vector3 e, float w, Color leaf, bool fertile, Color spor)
        {
            var c = Vary(rng, leaf, 0.06f);
            Rod(b, a, e, w * 0.3f, w * 0.26f, Tone(c, 0.85f), c, false);
            var ax = e - a; float L = ax.magnitude; var an = ax / L;
            var (u, v) = Across(an);
            float ll = w * 2.6f; // leaf length (stalk + blade), ~2x the stem width
            int rows = Mathf.Max(2, Mathf.RoundToInt(L / (ll * 0.5f)));
            float spin = Turn(rng);
            for (int r = 0; r < rows; r++)
            {
                var p = a + ax * ((r + 0.5f) / rows);
                bool tipZone = fertile && r >= rows - 2;
                for (int k = 0; k < 3; k++)
                {
                    float ang = spin + r * 1.05f + k * 2.094f;
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    var ld = (o * 0.7f + an * 0.75f).normalized; // ascending
                    var lat = Vector3.Cross(o, an).normalized; // the blade lies across the leaf (tangential), its face toward the stem tip
                    var bs = p + o * w * 0.3f;
                    var bb = bs + ld * ll * 0.4f; // end of the stalk, base of the blade
                    var tip = bs + ld * ll;
                    var col = (k & 1) == 0 ? c : Tone(c, 0.9f);
                    Sheet(b, bs - lat * ll * 0.04f, bs + lat * ll * 0.04f, bb, Tone(col, 0.92f)); // the stalk
                    var barbL = bb - ld * ll * 0.1f - lat * ll * 0.24f;
                    var barbR = bb - ld * ll * 0.1f + lat * ll * 0.24f;
                    Sheet(b, barbL, bb + ld * ll * 0.12f, tip, col); // hastate blade: two barbs and a long point
                    Sheet(b, bb + ld * ll * 0.12f, barbR, tip, Tone(col, 0.96f));
                    if (tipZone && k == r % 3) Bead(b, bb + an * w * 0.12f, Vector3.one * w * 0.16f, Vary(rng, spor, 0.07f), Vector3.up, 0);
                }
            }
        }

        // ---- Duisbergia (duisbergia) (w13) ----

        // Duisbergia mirabilis (Kräusel & Weyland 1929, Middle Devonian, Rhineland;
        // tools/dossiers/plants/duisbergia.md): the classic reconstruction - an unbranched column
        // ~2 m tall on a swollen, club-shaped base (to ~24 cm wide) with short roots, the lower half a
        // bare, longitudinally ribbed trunk, the upper half densely clad in short (~5 cm), stiff,
        // fan-shaped appendages set in vertical rows and angled upward, shortening toward the
        // pointed top. (Giesen & Berry 2013 showed these "leaves" are the abscised branch bases of
        // a Calamophyton-type cladoxylopsid trunk.) `s` = Clubmoss scale.
        static void AddDuisbergia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var trunk = new Color(0.56f, 0.6f, 0.34f);
            var leaf = Vary(rng, L(new Color(0.42f, 0.64f, 0.28f)), 0.06f);
            float H = s * Range(rng, 0.9f, 1.1f);
            float rb = H * 0.085f, rm = H * 0.055f, rt = H * 0.035f;
            var lean = Around(Turn(rng)) * Range(rng, 0f, 0.05f);
            Vector3 P(float t) => root + (up + lean * t) * (H * t);
            float R(float t) => t < 0.15f ? Mathf.Lerp(rb, rm * 1.15f, Mathf.Sqrt(t / 0.15f)) : Mathf.Lerp(rm * 1.15f, rt, (t - 0.15f) / 0.85f);
            float[] ts = { 0f, 0.05f, 0.1f, 0.15f, 0.3f, 0.48f, 0.7f, 0.9f };
            for (int i = 0; i + 1 < ts.Length; i++) // the club-based column (alternate tones hint at its longitudinal ribbing)
                Rod(b, P(ts[i]), P(ts[i + 1]), R(ts[i]), R(ts[i + 1]), Tone(trunk, 0.88f + 0.03f * i), trunk, false);
            Rod(b, P(0.9f), P(1f), R(0.9f), rt * 0.2f, leaf, leaf, false);
            float sp = Turn(rng);
            for (int k = 0; k < 5; k++) // short roots at the base
            {
                var o = Around(sp + k * 1.2566f + 0.3f);
                Rod(b, root + o * rb * 0.7f + up * H * 0.01f, root + o * rb * 1.8f - up * H * 0.02f, H * 0.012f, H * 0.004f, Tone(trunk, 0.7f), trunk, false);
            }
            // the "leaves": vertical rows of short upward fans on the upper half, shortening to the top
            const int rows = 9, tiers = 12;
            for (int j = 0; j < tiers; j++)
            {
                float t = Mathf.Lerp(0.46f, 0.97f, j / (tiers - 1f));
                float ll0 = H * Mathf.Lerp(0.11f, 0.04f, (t - 0.46f) / 0.51f);
                for (int k = 0; k < rows; k++)
                {
                    var o = Around(sp + (k + 0.5f * (j & 1)) * Mathf.PI * 2f / rows);
                    var at = P(t) + o * R(t) * 0.9f;
                    float ll = ll0 * Range(rng, 0.75f, 1.2f);
                    var d = (o * Range(rng, 0.45f, 0.8f) + up + Around(Turn(rng)) * 0.15f).normalized;
                    var lat = Vector3.Cross(up, o).normalized;
                    var tip = at + d * ll;
                    var c = Tone(leaf, Range(rng, 0.9f, 1.08f));
                    Sheet(b, at - lat * ll * 0.06f, tip - lat * ll * 0.28f, tip, c); // a fan, notched at the tip
                    Sheet(b, at + lat * ll * 0.06f, tip, tip + lat * ll * 0.28f, Tone(c, 0.94f));
                    Sheet(b, at - lat * ll * 0.06f, at + lat * ll * 0.06f, tip - d * ll * 0.25f, Tone(c, 0.97f));
                }
            }
        }


        // ---- Chaloneria (chaloneria) (w14) ----

        // Chaloneria cormosa (Middle Pennsylvanian coal-ball isoetalean; Pigg & Rothwell 1983,
        // tools/dossiers/plants/chaloneria.md): one unbranched pole ~2 m tall and ~10 cm thick
        // (H/20 diameter), on a rounded, lobed corm that sprouts a skirt of rootlets; the stem clothed in
        // helically set, narrow, grass-like leaves (shed low down, leaving irregular scars), the upper
        // stem bearing the fertile zones directly - bands of sporophylls, alternately micro- and
        // megasporangiate - with no separate terminal cone; the apex a tapering tuft of short leaves.
        // A plant = 1-2 poles. `h` = old Clubmoss scale (the pole height).
        static void AddChaloneria(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var up = Vector3.up;
            var stemC = new Color(0.56f, 0.6f, 0.38f);
            var leaf = Tone(Color.Lerp(L(LycopsidLeaf), L(FernLight), 0.7f), 1.15f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.83f, 0.6f, 0.19f);
            var micro = Color.Lerp(spor, new Color(0.93f, 0.85f, 0.45f), 0.45f); // pale microsporangia
            int n = rng.NextDouble() < 0.7 ? 1 : 2;
            for (int s = 0; s < n; s++)
            {
                var foot = root + (s == 0 ? Vector3.zero : Around(Turn(rng)) * Range(rng, 0.2f, 0.32f) * h);
                float H = h * Range(rng, 0.95f, 1.15f) * (s == 0 ? 1f : 0.75f), r = H / 36f;
                var axis = (up + Around(Turn(rng)) * Range(rng, 0f, 0.04f)).normalized;
                var tip = foot + axis * H;
                // the corm: a squat rounded bulb, a few shallow lobes, with a skirt of rootlets
                Bead(b, foot + up * r * 0.6f, new Vector3(r * 2.4f, r * 1.8f, r * 2.4f), Tone(stemC, 0.82f), up, 0);
                float a0 = Turn(rng);
                for (int k = 0; k < 3; k++)
                    Bead(b, foot + Around(a0 + k * 2.094f) * r * 1.6f + up * r * 0.5f, new Vector3(r * 1.4f, r * 1.1f, r * 1.4f), Tone(stemC, 0.78f), up, 0);
                for (int k = 0; k < 9; k++) // rootlets fanning out and down from the corm
                {
                    var o = Around(a0 + k * 0.698f + Range(rng, -0.15f, 0.15f));
                    var p0 = foot + o * r * 1.6f + up * r * 0.3f;
                    Sliver(b, p0, p0 + o * r * Range(rng, 4f, 6f) - up * r * 1.2f, r * 0.3f, new Color(0.42f, 0.38f, 0.28f));
                }
                CushionTrunk(b, rng, foot + up * r, tip, r, r * 0.55f, 6, 10, 0.1f, Vary(rng, stemC, 0.05f));
                // leaves: helical, from ~0.28 H up; fertile bands (short sporophylls with a sporangium) in the upper stem
                int nl = rng.Next(84, 96);
                float t0 = Range(rng, 0.18f, 0.24f), ga = Turn(rng);
                float f1 = Range(rng, 0.6f, 0.66f); // first fertile band (megasporangiate), then a sterile gap, then a micro band
                for (int i = 0; i < nl; i++)
                {
                    float u = i / (float)(nl - 1);
                    float t = Mathf.Lerp(t0, 0.985f, u);
                    var at = Vector3.Lerp(foot, tip, t) ;
                    var o = Around(ga + i * 2.39996f);
                    float rr = r * Mathf.Lerp(1f, 0.55f, t);
                    at += o * rr;
                    bool mega = t > f1 && t < f1 + 0.08f, mic = t > f1 + 0.14f && t < f1 + 0.22f;
                    if (mega || mic)
                    {
                        var sp = at + (o + up * 0.9f).normalized * r * 0.8f;
                        Sliver(b, at, sp + (o * 0.6f + up).normalized * r * 1.6f, r * 0.35f, Tone(leaf, 0.9f)); // the sporophyll's lamina
                        Bead(b, sp, new Vector3(r * 0.5f, r * (mega ? 0.6f : 0.45f), r * 0.5f), Vary(rng, mega ? spor : micro, 0.06f), (o + up).normalized, 0);
                        continue;
                    }
                    float len = H * Range(rng, 0.17f, 0.21f) * Mathf.Lerp(1.0f, 0.35f, u * u);
                    var end = at + (o * Mathf.Lerp(0.85f, 0.45f, u) + up * Mathf.Lerp(0.45f, 1.0f, u)).normalized * len;
                    var c = Color.Lerp(Tone(leaf, 0.85f), leaf, u) * Range(rng, 0.92f, 1.08f);
                    Sliver(b, at, end, r * 1.4f, c); // a narrow, stiff, ascending leaf
                }
                for (int k = 0; k < 12; k++) // shed leaves' scars below: small pale lens marks on the lower stem
                {
                    float t = Range(rng, 0.08f, t0);
                    var o = Around(ga + k * 2.39996f);
                    var p = Vector3.Lerp(foot + up * r, tip, t) + o * r * 1.02f;
                    Sheet(b, p - up * r * 0.25f, p + Vector3.Cross(o, up) * r * 0.18f, p + up * r * 0.25f, Tone(stemC, 1.25f));
                }
            }
        }

        // ---- Bellard's bog sedge (carex_myosuroides, formerly Kobresia) (w13) ----

        // Kobresia (Carex) myosuroides (FNA vol. 23; tools/dossiers/plants/carex_myosuroides.md):
        // a dense, firm turf-tuft of many filiform, wiry leaves (0.2-0.5 mm wide, 2-20 cm) rising
        // stiffly then curving out, from a collar of glossy chestnut-brown old leaf sheaths; slender
        // culms 5-20(-35) cm a little above the leaves, each ending in one narrow, erect, brown
        // "mouse-tail" spike 10-30 x 2-3 mm. Dry tips straw-coloured. `h` = culm height.
        static void AddKobresia(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(Grass), new Color(0.5f, 0.62f, 0.32f), 0.6f);
            var straw = new Color(0.72f, 0.64f, 0.44f);
            var sheath = new Color(0.45f, 0.28f, 0.15f);
            var spike = TryColor(plant.fruit, out var fc) ? fc : new Color(0.54f, 0.42f, 0.25f);
            float a0 = Turn(rng), tuft = h * Range(rng, 0.8f, 0.92f), w = h * 0.011f;
            for (int i = 0, n = rng.Next(14, 19); i < n; i++) // the glossy brown sheath collar at the base
            {
                var az = Around(a0 + i * 2.39996f);
                var foot = root + az * h * 0.025f * Range(rng, 0.3f, 1f);
                var d = (up * 3f + az).normalized;
                var lat = Vector3.Cross(up, az).normalized * h * 0.012f;
                float sl = h * Range(rng, 0.06f, 0.1f);
                Sheet(b, foot - lat, foot + lat, foot + d * sl, Vary(rng, sheath, 0.08f));
            }
            for (int i = 0, n = rng.Next(70, 86); i < n; i++) // filiform wiry leaves, stiff then curving out
            {
                float u = (i + 0.5f) / n;
                float el = Mathf.Lerp(1.5f, 1.05f, Mathf.Sqrt(u)) + Range(rng, -0.08f, 0.08f);
                var az = Around(a0 + i * 2.39996f);
                var d = az * Mathf.Cos(el) + up * Mathf.Sin(el);
                var c = rng.NextDouble() < 0.2 ? Vary(rng, straw) : Vary(rng, leaf, 0.08f);
                GramaBlade(b, root + az * h * 0.03f * Mathf.Sqrt(u) + up * h * 0.03f, d, tuft * Range(rng, 0.7f, 1.1f), Mathf.Lerp(0.03f, 0.2f, u), w, c);
            }
            for (int i = 0, n = rng.Next(4, 8); i < n; i++) // culms, each with one mouse-tail spike
            {
                var o = Around(a0 + 0.7f + i * 2.39996f);
                var foot = root + o * h * 0.02f + up * h * 0.03f;
                var top = foot + (up + o * Range(rng, 0.04f, 0.18f)).normalized * h * Range(rng, 0.85f, 1.05f);
                var ax = (top - foot).normalized;
                Rod(b, foot, top, h * 0.006f, h * 0.005f, Color.Lerp(leaf, straw, 0.4f), leaf, false);
                float sl = h * Range(rng, 0.12f, 0.16f), sr = h * 0.02f;
                var sc = Vary(rng, spike, 0.08f);
                Rod(b, top - ax * sl * 0.05f, top + ax * sl * 0.3f, sr * 0.7f, sr, Tone(sc, 0.9f), sc, false);
                Rod(b, top + ax * sl * 0.3f, top + ax * sl, sr, sr * 0.25f, sc, sc, false);
            }
        }

        // ---- Saxaul (haloxylon) (w13) ----

        // Haloxylon (H. ammodendron, black saxaul; H. persicum, white saxaul; tools/dossiers/plants/haloxylon.md):
        // a leafless desert shrub or small tree, usually 1.5-5 m, of 2-4 crooked, twisted, grey to
        // whitish stems that lean apart and fork into gnarled branches; the open, airy crown is a mass
        // of thin, jointed, green photosynthetic twigs (leaves reduced to scales) - drooping, weeping
        // sprays in H. persicum, more upright brooms in H. ammodendron; in autumn the twigs carry
        // small fruits ringed by five pinkish-buff papery wings. `s` = Shrub scale.
        static void AddSaxaul(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = TryColor(plant.accent, out var ac) ? ac : new Color(0.54f, 0.51f, 0.46f);
            var twig = Shade(rng, L(new Color(0.66f, 0.7f, 0.52f)), 0.05f);
            var wing = TryColor(plant.fruit, out var fc) ? fc : new Color(0.88f, 0.66f, 0.56f);
            bool fruiting = showCones || rng.NextDouble() < 0.4;
            bool weeping = rng.NextDouble() < 0.5;
            float H = s * Range(rng, 1.2f, 1.45f);
            int stems = rng.Next(2, 5);
            float a0 = Turn(rng);
            for (int i = 0; i < stems; i++)
            {
                var dir = (up + Around(a0 + i * 6.283f / stems + Range(rng, -0.4f, 0.4f)) * Range(rng, 0.25f, 0.5f)).normalized;
                SaxaulLimb(b, rng, root, dir, H * Range(rng, 0.27f, 0.33f), s * 0.035f, 2, bark, twig, wing, fruiting, weeping, H);
            }
        }

        // a crooked limb in two kinked pieces, forking; the ends carry tufts of jointed green twigs
        static void SaxaulLimb(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color bark, Color twig, Color wing, bool fruiting, bool weeping, float H)
        {
            var up = Vector3.up;
            var kink = (dir + Around(Turn(rng)) * Range(rng, 0.2f, 0.4f)).normalized;
            var mid = from + kink * len * 0.5f;
            var to = mid + (dir * 1.2f - (kink - dir)).normalized * len * 0.5f;
            Rod(b, from, mid, r, r * 0.85f, Tone(bark, 0.92f), bark, false);
            Rod(b, mid, to, r * 0.85f, r * 0.7f, bark, bark, false);
            if (depth > 0)
            {
                int n = rng.Next(2, 4);
                float a = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    var d = (dir + Around(a + k * 6.283f / n) * Range(rng, 0.25f, 0.5f) + up * 0.35f).normalized;
                    SaxaulLimb(b, rng, to, d, len * Range(rng, 0.7f, 0.85f), r * 0.62f, depth - 1, bark, twig, wing, fruiting, weeping, H);
                }
                if (depth == 1) // twigs also spring along the upper limbs, so the crown is a full, airy mass
                    for (int k = 0; k < 3; k++)
                    {
                        var at = Vector3.Lerp(mid, to, Range(rng, 0f, 1f));
                        var d = (Around(Turn(rng)) + up * (weeping ? 0.3f : 1.2f)).normalized;
                        var c = Vary(rng, twig, 0.06f);
                        if (weeping) TamarPlume(b, rng, at, d, H * Range(rng, 0.2f, 0.26f), c, c);
                        else SaxaulBroom(b, rng, at, d, H * Range(rng, 0.2f, 0.28f), c);
                    }
                return;
            }
            // the twig tuft: thin jointed green twigs, weeping or broom-like
            for (int k = 0, n = rng.Next(4, 6); k < n; k++)
            {
                var d = (dir * (weeping ? 0.5f : 1.2f) + Around(Turn(rng)) * 0.8f).normalized;
                var c = Vary(rng, twig, 0.06f);
                if (weeping) TamarPlume(b, rng, to, d, H * Range(rng, 0.22f, 0.3f), c, c);
                else SaxaulBroom(b, rng, to, (d + up * 0.8f).normalized, H * Range(rng, 0.24f, 0.32f), c);
                if (fruiting && rng.NextDouble() < 0.5) // a few winged fruits near the twig bases
                {
                    var fp = to + d * H * 0.05f;
                    var fd = (d + up).normalized;
                    var (u, v) = Across(fd);
                    float fr = H * 0.018f;
                    for (int w = 0; w < 5; w++)
                    {
                        float ang = w * 1.2566f;
                        var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                        var o2 = u * Mathf.Cos(ang + 1.2566f) + v * Mathf.Sin(ang + 1.2566f);
                        Sheet(b, fp, fp + o * fr, fp + o2 * fr, Vary(rng, wing, 0.05f));
                    }
                }
            }
        }

        // an upright broom of jointed twigs: a short axis with 4 thin strands fanning up, nodes as tone steps
        static void SaxaulBroom(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, Color c)
        {
            var lat = Vector3.Cross(Vector3.up, dir); lat = lat.sqrMagnitude < 1e-6f ? Vector3.right : lat.normalized;
            float w = len * 0.035f;
            for (int k = 0; k < 6; k++)
            {
                var d = (dir + Around(Turn(rng)) * Range(rng, 0.15f, 0.4f)).normalized;
                var l2 = Quaternion.AngleAxis(Range(rng, 0f, 180f), d) * lat;
                var p = at;
                for (int j = 0; j < 3; j++) // three joints
                {
                    var q = p + d * len * Range(rng, 0.3f, 0.36f);
                    Sheet(b, p - l2 * w, p + l2 * w, q, j % 2 == 0 ? c : Tone(c, 0.9f));
                    p = q;
                    d = (d + Vector3.down * 0.12f).normalized;
                }
            }
        }


        // ---- Danaeopsis (danaeopsis) (w14) ----

        // Danaeopsis (Marattiales, Middle-Late Triassic; tools/dossiers/plants/danaeopsis.md): a squat
        // fleshy marattialean stock with stipules, 4-7 large ONCE-pinnate fronds 1-2 m long on stout
        // stipes, arching; 10-15 pairs of long, strap-shaped, entire pinnae (to ~25 x 3-5 cm),
        // parallel-sided with a blunt-acute tip, attached at an acute angle by a broad base, close-set
        // so their margins nearly touch, plus a terminal pinna; synangia in rows beneath (not seen
        // from above). Like its living kin Danaea (but far bigger). `s` = frond scale (GroundFern 0.09).
        static void AddDanaeopsis(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Tone(Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.3f, 0.5f)), Range(rng, 0.95f, 1.05f));
            var stalk = new Color(0.42f, 0.44f, 0.26f);
            var stock = new Color(0.36f, 0.3f, 0.2f);
            Bead(b, root + up * s * 0.03f, new Vector3(s * 0.09f, s * 0.07f, s * 0.09f), stock, up, 0); // the fleshy stock
            int n = rng.Next(4, 6);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var az = Around(turn + i * 2.39996f + Range(rng, -0.2f, 0.2f));
                var foot = root + az * s * 0.05f + up * s * 0.05f;
                Bead(b, foot, new Vector3(s * 0.03f, s * 0.035f, s * 0.03f), Tone(stock, 1.1f), up, 0); // a stipule pair at the frond base
                float L = s * Range(rng, 0.85f, 1.1f) * (i == 0 ? 1f : Range(rng, 0.8f, 1f));
                float rise = Range(rng, 0.6f, 0.9f), arch = Range(rng, 0.25f, 0.35f);
                DanFrond(b, rng, foot, az, L, rise, arch, Vary(rng, leaf, 0.05f), stalk);
            }
        }

        static void DanFrond(Builder b, System.Random rng, Vector3 foot, Vector3 az, float L, float rise, float arch, Color leaf, Color stalk)
        {
            var d0 = az * Mathf.Cos(rise) + Vector3.up * Mathf.Sin(rise);
            Vector3 P(float t) => foot + d0 * (L * t) + Vector3.down * (arch * L * t * t);
            Vector3 T(float t) => (d0 + Vector3.down * (2f * arch * t)).normalized;
            var side = Vector3.Cross(Vector3.up, az).normalized;
            for (int i = 0; i < 3; i++)
            {
                float t0 = i / 3f, t1 = (i + 1) / 3f;
                Rod(b, P(t0), P(t1), L * 0.016f * (1f - 0.7f * t0), L * 0.016f * (1f - 0.7f * t1), Color.Lerp(stalk, leaf, t0), Color.Lerp(stalk, leaf, t1), false);
            }
            float stipe = 0.22f;
            int pairs = rng.Next(7, 9);
            for (int i = 0; i < pairs; i++)
            {
                float u = (i + 0.5f) / pairs, t = stipe + (1f - stipe) * u * 0.96f;
                float len = L * 0.42f * Mathf.Lerp(0.8f, 1f, Mathf.Clamp01(u * 3f)) * (1f - 0.5f * u * u);
                var at = P(t); var tan = T(t);
                var sd = (side - tan * Vector3.Dot(side, tan)).normalized;
                var face = Vector3.Cross(tan, sd).normalized; if (face.y < 0f) face = -face;
                for (int k = -1; k <= 1; k += 2)
                {
                    var dir = (sd * k * 0.84f + tan * 0.54f - face * 0.06f).normalized; // acute attachment (~45 deg)
                    DanPinna(b, at + tan * (k * 0.006f * L), dir, face, len, len * 0.085f, leaf * (1f + 0.04f * k));
                }
            }
            var tt = T(1f);
            var tf = Vector3.Cross(tt, side).normalized; if (tf.y < 0f) tf = -tf;
            DanPinna(b, P(1f) - tt * 0.03f * L, tt, tf, L * 0.2f, L * 0.2f * 0.15f, leaf); // the terminal pinna
        }

        // a strap-shaped entire pinna: broad base, parallel sides, a blunt-acute tip, drooping a little
        static void DanPinna(Builder b, Vector3 at, Vector3 dir, Vector3 face, float len, float w, Color c)
        {
            var lat = Vector3.Cross(face, dir).normalized;
            Vector3 M(float t) => at + dir * (len * t) - face * (len * 0.12f * t * t);
            float[] ts = { 0f, 0.14f, 0.8f, 1f };
            float[] ws = { 0.55f, 1f, 0.85f, 0f };
            for (int j = 0; j < ts.Length - 1; j++)
            {
                var a0 = M(ts[j]); var a1 = M(ts[j + 1]);
                var l0 = lat * (w * ws[j]); var l1 = lat * (w * ws[j + 1]);
                var cc = j == 0 ? Tone(c, 0.94f) : c;
                Sheet(b, a0 - l0, a0 + l0, a1 + l1, cc);
                if (ws[j + 1] > 0f) Sheet(b, a0 - l0, a1 + l1, a1 - l1, cc);
            }
        }

        // ---- Cooksonia (cooksonia) (w13) ----

        // Cooksonia pertoni (Lang 1937; Welsh Borderland, late Silurian-Early Devonian;
        // tools/dossiers/plants/cooksonia.md): a tiny, leafless plant a few cm tall - a small tuft of
        // smooth, slender axes (~1-1.5 mm, height:width ~30:1) that fork dichotomously 2-3 times in
        // wide, even Y's, each branch ending in a trumpet: the axis flares into a short funnel that
        // carries a flat, lens-shaped sporangium much wider than high. `s` = Cooksonia scale.
        static void AddCooksonia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Rhynia), L(new Color(0.55f, 0.62f, 0.32f)), 0.45f);
            var spor = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, new Color(0.62f, 0.38f, 0.16f), 0.45f) : new Color(0.72f, 0.45f, 0.18f);
            int axes = rng.Next(2, 5);
            float a0 = Turn(rng);
            for (int i = 0; i < axes; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0.02f, 0.14f);
                float H = s * Range(rng, 0.75f, 1.05f);
                float r = H * 0.018f;
                var c = Vary(rng, green, 0.07f);
                var lean = (up + d * Range(rng, 0.05f, 0.2f)).normalized;
                var p1 = foot + lean * H * 0.42f;
                Rod(b, foot - up * H * 0.02f, p1, r, r * 0.95f, Tone(c, 0.88f), c, false);
                CookFork(b, rng, p1, lean, H * 0.26f, r * 0.95f, rng.NextDouble() < 0.3 ? 2 : 1, Turn(rng), c, spor);
            }
        }

        static void CookFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor)
        {
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.4f, 0.55f))).normalized;
                var bend = from + d * len * 0.5f; // the arm curves back toward the vertical
                var td = (d + Vector3.up * 0.7f).normalized;
                var to = bend + td * len * 0.5f;
                Rod(b, from, bend, r, r * 0.95f, c, c, false);
                Rod(b, bend, to, r * 0.95f, r * 0.9f, c, c, false);
                if (depth > 0)
                    CookFork(b, rng, to, td, len * Range(rng, 0.75f, 0.9f), r * 0.9f, depth - 1, plane + 1.5708f + Range(rng, -0.4f, 0.4f), c, spor);
                else
                {
                    // the trumpet: a flaring funnel, then a flat lens-shaped sporangium on top
                    float sr = r * Range(rng, 3.2f, 3.8f);
                    var f = to + td * sr * 0.9f;
                    Rod(b, to, f, r * 0.9f, sr * 0.75f, c, Tone(c, 1.05f), false);
                    Bead(b, f + td * sr * 0.22f, new Vector3(sr, sr * 0.38f, sr), Vary(rng, spor, 0.07f), td, 0);
                }
            }
        }

        // ---- Baragwanathia (baragwanathia) (w13) ----

        // Baragwanathia longifolia (Lang & Cookson 1935; Ludlow-Pragian, Victoria, Australia;
        // tools/dossiers/plants/baragwanathia.md): a large herbaceous lycopsid - a few stout, leafy
        // shoots 1-2 cm thick (leaves excluded), sprawling at the base then ascending, forking
        // dichotomously now and then, so densely clothed in helically set, long (to ~4 cm), very
        // narrow, limp leaves spreading at ~45-60 degrees that each shoot reads as a shaggy foxtail
        // or bottlebrush ~5x as wide as its axis; kidney-shaped sporangia sit among the leaves in
        // fertile zones, without cones. `s` = Clubmoss scale.
        static void AddBaragwanathia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, Color.Lerp(L(LycopsidLeaf), new Color(0.45f, 0.62f, 0.3f), 0.6f), 0.06f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.86f, 0.7f, 0.25f);
            float a0 = Turn(rng);
            int n = rng.Next(2, 4);
            for (int i = 0; i < n; i++)
            {
                var d = Around(a0 + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f));
                float H = s * Range(rng, 0.85f, 1.1f);
                float w = H * 0.07f; // axis width (leaves excluded)
                var p0 = root + d * s * 0.03f;
                var p1 = p0 + (d + up * 0.2f).normalized * H * 0.3f; // sprawling base
                BaragShoot(b, rng, p0, p1, w, leaf, false, spor);
                var dir = (up * Range(rng, 1.6f, 2.6f) + d).normalized;
                var p2 = p1 + dir * H * 0.38f;
                BaragShoot(b, rng, p1, p2, w * 0.95f, leaf, false, spor);
                if (rng.NextDouble() < 0.55) // an occasional dichotomy
                {
                    var side = Around(Turn(rng));
                    for (int k = -1; k <= 1; k += 2)
                    {
                        var dd = (dir + side * (k * 0.4f) + up * 0.2f).normalized;
                        BaragShoot(b, rng, p2, p2 + dd * H * 0.3f, w * 0.8f, leaf, true, spor);
                    }
                }
                else BaragShoot(b, rng, p2, p2 + (dir + up * 0.3f).normalized * H * 0.32f, w * 0.85f, leaf, true, spor);
            }
        }

        // one leafy shoot piece of axis width w: the axis inside a dense shag of long, narrow leaves
        // (each ~2.7w), helical rows of 4, angled up; fertile pieces carry small kidney sporangia
        static void BaragShoot(Builder b, System.Random rng, Vector3 a, Vector3 e, float w, Color leaf, bool fertile, Color spor)
        {
            var c = Vary(rng, leaf, 0.05f);
            Rod(b, a, e, w * 0.5f, w * 0.45f, Tone(c, 0.8f), Tone(c, 0.85f), false);
            var ax = e - a; float L = ax.magnitude; var an = ax / L;
            var (u, v) = Across(an);
            float ll = w * 3.4f;
            int rows = Mathf.Max(3, Mathf.RoundToInt(L / (ll * 0.2f)));
            float spin = Turn(rng);
            for (int r = 0; r < rows; r++)
            {
                var p = a + ax * ((r + 0.5f) / rows);
                for (int k = 0; k < 4; k++)
                {
                    float ang = spin + r * 0.785f + k * 1.5708f;
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    var ld = (o * Range(rng, 0.7f, 0.95f) + an * 0.7f + Vector3.down * 0.15f).normalized; // limp
                    var t = Vector3.Cross(o, an).normalized * w * 0.18f;
                    var bs = p + o * w * 0.4f;
                    Sheet(b, bs - t, bs + t, bs + ld * ll * Range(rng, 0.85f, 1.1f), (k & 1) == 0 ? c : Tone(c, 0.9f));
                }
                if (fertile && r % 3 == 1)
                {
                    float ang = spin + r * 1.7f;
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    Bead(b, p + o * w * 0.75f, new Vector3(w * 0.32f, w * 0.2f, w * 0.32f), Vary(rng, spor, 0.07f), an, 0);
                }
            }
        }

        // ---- Senftenbergia (senftenbergia) (w13) ----

        // Senftenbergia (S. plumosa, S. dentata; Late Carboniferous-Permian; tools/dossiers/plants/senftenbergia.md):
        // a schizaealean fern known from pecopterid foliage - large, lanceolate, bipinnate fronds
        // with long, narrow, parallel-sided pinnae set almost at right angles and close together,
        // each a fine comb of small, blunt, crowded pinnules attached by their whole base; fertile
        // pinnules carry single marginal pear-shaped sporangia (a rusty fringe). The whole plant is
        // unknown; drawn as a loose clump of arching fronds. `s` = frond length.
        static void AddSenftenbergia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.25f, 0.5f));
            var stalk = Tone(leaf, 0.7f);
            var spore = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, leaf, 0.3f) : new Color(0.7f, 0.5f, 0.24f);
            int n = rng.Next(3, 6);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.1f);
                float rise = Range(rng, 0.75f, 1.1f), arch = Range(rng, 0.3f, 0.4f);
                bool fert = i == 0 && rng.NextDouble() < 0.5;
                GFrond(b, root + az * 0.02f * s + Vector3.up * 0.01f * s, az, L, rise, arch, 0.15f, 8, 0.3f, 0.2f, 3, 0.2f, false,
                       Vary(rng, leaf, 0.06f), stalk, fert ? 0.35f : 0f, Vary(rng, spore, 0.06f), 0.85f);
            }
        }


        // ---- Mountain avens (dryas) (w14) ----

        // Dryas octopetala (tools/dossiers/plants/dryas.md): a prostrate, mat-forming evergreen dwarf
        // shrub; woody stems creeping and rooting, crowded with small oblong-ovate leaves 0.5-4 cm,
        // round-toothed (crenate), dark glossy green above with sunken veins, white-felted beneath
        // (edges rolled under), the mat 3-6 cm deep; single flowers 2.5-4 cm across on reddish,
        // glandular-hairy stalks 3-12 cm, with (7-)8(-10) white petals round a boss of yellow stamens,
        // facing the sun; after flowering, heads of long silky-plumed achenes twisted together, later
        // spreading into a fluffy ball. `s` = Flower scale (cell * m).
        static void AddMountainAvens(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.2f, 0.36f, 0.16f), 0.06f);
            var wood = new Color(0.36f, 0.27f, 0.2f);
            var stalk = new Color(0.5f, 0.24f, 0.2f); // reddish-brown, glandular
            var petal = TryColor(plant.blossom, out var bc) ? bc : new Color(0.98f, 0.97f, 0.93f);
            var gold = new Color(0.95f, 0.78f, 0.15f);
            var plume = new Color(0.93f, 0.92f, 0.86f);
            float a0 = Turn(rng);
            int arms = rng.Next(4, 7);
            var leafAt = new List<Vector3>();
            for (int i = 0; i < arms; i++) // creeping woody stems, the leaves crowded along their ends
            {
                var d = Around(a0 + i * Mathf.PI * 2f / arms + Range(rng, -0.3f, 0.3f));
                float len = s * Range(rng, 0.04f, 0.058f);
                var mid = root + d * len * 0.5f + up * s * 0.004f;
                var end = root + (d + Around(Turn(rng)) * 0.25f).normalized * len + up * s * 0.006f;
                Rod(b, root + up * s * 0.002f, mid, s * 0.0022f, s * 0.0018f, wood, wood, false);
                Rod(b, mid, end, s * 0.0018f, s * 0.0012f, wood, wood, false);
                for (int k = 0; k < 19; k++) leafAt.Add(Vector3.Lerp(root, end, Mathf.Sqrt(Range(rng, 0.02f, 1.1f))) + Around(Turn(rng)) * s * 0.012f + up * s * Range(rng, 0.005f, 0.016f));
            }
            foreach (var p in leafAt)
            {
                var d = (Around(Turn(rng)) + up * Range(rng, 0.2f, 0.55f)).normalized;
                Blade(b, p, d, s * Range(rng, 0.011f, 0.015f), s * 0.0048f, s * 0.0012f, Vary(rng, leaf, 0.08f), LeafCut.Strap, true);
            }
            int heads = rng.Next(3, 7);
            for (int i = 0; i < heads; i++)
            {
                var foot = root + Around(Turn(rng)) * s * Range(rng, 0.0f, 0.05f) + up * s * 0.006f;
                float h = s * Range(rng, 0.04f, 0.07f);
                var face = (up + Around(a0 + 0.6f) * 0.35f + Around(Turn(rng)) * 0.12f).normalized; // most face the same way (the sun)
                var top = foot + (up * 0.9f + face * 0.1f).normalized * h + Around(Turn(rng)) * h * 0.08f;
                var bend = Vector3.Lerp(foot, top, 0.6f) + Around(Turn(rng)) * h * 0.06f;
                Rod(b, foot, bend, s * 0.0011f, s * 0.001f, stalk, stalk, false);
                Rod(b, bend, top, s * 0.001f, s * 0.0009f, stalk, stalk, false);
                if (i > 0 && rng.NextDouble() < 0.3) // a fruiting head: silky plumed achenes twisted into a tuft
                {
                    for (int k = 0; k < 10; k++)
                    {
                        var o = Around(k * 0.628f);
                        var m1 = top + o * s * 0.003f + up * s * 0.012f;
                        var m2 = m1 + Around(k * 0.628f + 0.9f) * s * 0.004f + up * s * 0.014f;
                        Sliver(b, top, m1, s * 0.0025f, plume);
                        Sliver(b, m1, m2, s * 0.002f, Tone(plume, 1.03f));
                    }
                    continue;
                }
                var (u, v) = Across(face);
                int np = rng.NextDouble() < 0.8 ? 8 : 9;
                float pa = Turn(rng);
                for (int k = 0; k < np; k++)
                {
                    var o = u * Mathf.Cos(pa + k * Mathf.PI * 2f / np) + v * Mathf.Sin(pa + k * Mathf.PI * 2f / np);
                    Petal(b, top + o * s * 0.0015f, o, face, s * 0.013f, s * 0.0065f, 0.1f, petal, Tone(petal, 0.97f), true, 2);
                }
                Bead(b, top + face * s * 0.002f, new Vector3(s * 0.0042f, s * 0.0022f, s * 0.0042f), gold, face, 0); // the boss of stamens
            }
        }

        // ---- Rhynia (rhynia) (w13) ----

        // Rhynia gwynne-vaughanii (Rhynie chert, Early Devonian ~407 Ma; Edwards 1980;
        // tools/dossiers/plants/rhynia.md): a creeping, brownish rhizome on the ground, tufted with
        // rhizoids, sends up slender, smooth, leafless aerial axes ~2-3 mm wide and up to ~20 cm
        // tall (H:W ~60-70); they fork a few times and also bear short lateral (adventitious)
        // branchlets and small hemispherical bumps; fertile tips end in a fusiform, elongate,
        // orange-brown sporangium (~2-3 x 4-6 mm), often overtopped by later branches. `s` = Cooksonia scale.
        // `lift`: the rhizome is raised just above the height the tile builder sinks (Builder.SinkBase), so it stays a rod
        static void AddRhynia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, float lift)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Rhynia), L(new Color(0.58f, 0.64f, 0.34f)), 0.5f);
            var rhiz = new Color(0.58f, 0.46f, 0.3f);
            var spor = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, new Color(0.85f, 0.42f, 0.14f), 0.4f) : new Color(0.86f, 0.5f, 0.17f);
            float H = s * Range(rng, 0.9f, 1.1f), r = H * 0.011f;
            var d = Around(Turn(rng));
            var side = Vector3.Cross(up, d);
            // the creeping rhizome: a gently wandering line along the ground, rhizoid tufts below
            var pts = new Vector3[5];
            pts[0] = root - d * H * 0.3f + up * (lift + r * 1.5f);
            for (int k = 1; k < 5; k++) pts[k] = pts[k - 1] + (d + side * Range(rng, -0.35f, 0.35f)).normalized * H * 0.16f;
            for (int k = 0; k < 4; k++)
            {
                Rod(b, pts[k], pts[k + 1], r * 1.4f, r * 1.3f, Tone(rhiz, 0.95f), rhiz, false);
                for (int j = 0; j < 3; j++) Rod(b, pts[k], pts[k] + Around(Turn(rng)) * H * 0.03f, r * 0.3f, r * 0.1f, Tone(rhiz, 0.8f), rhiz, false); // rhizoids spread on the ground
            }
            // aerial axes rising from the rhizome
            for (int k = 1, n = rng.Next(3, 5); k <= n && k < 5; k++)
            {
                var foot = pts[k];
                var lean = (up + Around(Turn(rng)) * Range(rng, 0.04f, 0.12f)).normalized;
                float h = H * Range(rng, 0.75f, 1f);
                var c = Vary(rng, green, 0.06f);
                Rod(b, foot, foot + lean * h * 0.08f, r * 1.2f, r, rhiz, c, false); // brownish base
                RhyniaAxis(b, rng, foot + lean * h * 0.08f, lean, h * 0.42f, r, 2, Turn(rng), c, spor);
            }
        }

        // one axis piece: a lateral branchlet or bumps on the way, then a fork, or a terminal sporangium
        static void RhyniaAxis(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor)
        {
            var up = Vector3.up;
            var to = from + dir * len;
            Rod(b, from, to, r, r * 0.9f, c, c, false);
            var (u, v) = Across(dir);
            for (int k = 0; k < 2; k++) // small hemispherical bumps
            {
                float a = Turn(rng);
                Bead(b, Vector3.Lerp(from, to, Range(rng, 0.2f, 0.9f)) + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * r * 0.8f, Vector3.one * r * 0.55f, Tone(c, 0.92f), up, 0);
            }
            if (depth > 0 && rng.NextDouble() < 0.6) // a short adventitious lateral branchlet
            {
                var at = Vector3.Lerp(from, to, Range(rng, 0.3f, 0.7f));
                var ld = (dir + Around(Turn(rng)) * 0.9f).normalized;
                var lt = at + ld * len * 0.18f;
                Rod(b, at, lt, r * 0.6f, r * 0.5f, c, c, false);
                Rod(b, lt, lt + (ld + up).normalized * len * 0.22f, r * 0.5f, r * 0.4f, c, c, false);
            }
            if (depth > 0)
            {
                var side = Around(plane);
                for (int k = -1; k <= 1; k += 2)
                {
                    var d = (dir + side * (k * Range(rng, 0.4f, 0.6f)) + up * 0.1f).normalized;
                    RhyniaAxis(b, rng, to, d, len * Range(rng, 0.55f, 0.75f) * (k > 0 ? 1f : 0.8f), r * 0.85f, depth - 1 - (rng.NextDouble() < 0.3 ? 1 : 0), plane + 1.5708f + Range(rng, -0.5f, 0.5f), c, spor);
                }
                return;
            }
            if (rng.NextDouble() < 0.75) // the fusiform sporangium
            {
                float sl = len * Range(rng, 0.4f, 0.5f);
                Bead(b, to + dir * sl * 0.45f, new Vector3(r * 2.4f, sl * 0.5f, r * 2.4f), Vary(rng, spor, 0.07f), dir, 0);
            }
        }


        // ---- Marsh marigold (caltha) ---- (w15)

        // Caltha palustris: a stout, hairless clump 20-50 cm tall and wider than tall. A mound of
        // long-stalked, glossy dark-green, kidney- to heart-shaped basal leaves 5-15 cm (to 20) wide,
        // with a deep sinus at the stalk and a crenate edge, blades held near-flat and a little
        // cupped; thick hollow stems arch up through and just above the mound, forking into 2-4
        // long-stalked flowers 2.5-5 cm across: 5 (-8) broad, overlapping, glossy golden sepals in a
        // shallow cup round a dense boss of yellow stamens and green follicles, with round buds.
        // `s` = size * m (Flower form scale).
        static void AddMarshMarigold(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.22f, 0.47f, 0.14f), 0.05f);
            var stem = new Color(0.32f, 0.48f, 0.18f);
            var petal = (TryColor(plant.blossom, out var bc) ? bc : new Color(0.97f, 0.82f, 0.06f)) * 1.05f;
            float H = s * Range(rng, 0.28f, 0.34f);
            float a0 = Turn(rng);
            // the leaf mound: blades on stalks of many lengths, stacked into a low dome
            int nl = rng.Next(11, 15);
            for (int i = 0; i < nl; i++)
            {
                var d = Around(a0 + i * 2.39996f + Range(rng, -0.2f, 0.2f));
                float t = (i + 0.5f) / nl;
                float hy = H * Mathf.Lerp(0.62f, 0.12f, t) * Range(rng, 0.9f, 1.1f);
                float rad = H * 0.5f * Mathf.Sqrt(Mathf.Max(0.05f, 1f - Mathf.Pow(hy / (H * 0.7f), 2f))) * Range(rng, 0.75f, 1f);
                var top = root + d * rad + up * hy;
                var mid = root + d * rad * 0.35f + up * hy * 0.62f;
                Rod(b, root, mid, s * 0.003f, s * 0.0026f, stem, stem, false);
                Rod(b, mid, top, s * 0.0026f, s * 0.0022f, stem, stem, false);
                CalthaLeaf(b, rng, top, d, H * Mathf.Lerp(0.16f, 0.22f, t) * Range(rng, 0.9f, 1.1f), Mathf.Lerp(0.5f, 0.15f, t), Vary(rng, leaf, 0.08f));
            }
            // flowering stems arching up through the mound, each forking into 2-3 flowers just above it
            int stems = rng.Next(3, 6);
            for (int i = 0; i < stems; i++)
            {
                var az = Around(a0 + 0.7f + i * 2.39996f);
                float h = H * Range(rng, 0.72f, 0.85f);
                float out0 = H * Range(rng, 0.08f, 0.3f);
                var fork = root + az * out0 + up * h * 0.78f;
                var bend = root + az * out0 * 0.3f + up * h * 0.4f;
                Rod(b, root, bend, s * 0.0042f, s * 0.0036f, stem, stem, false);
                Rod(b, bend, fork, s * 0.0036f, s * 0.0032f, stem, stem, false);
                CalthaLeaf(b, rng, fork, Around(Turn(rng)), H * 0.09f, 0.4f, Vary(rng, leaf, 0.06f));
                int br = rng.Next(2, 4);
                float pa = Turn(rng);
                for (int k = 0; k < br; k++)
                {
                    var d = (up + Around(pa + k * 2.4f) * Range(rng, 0.45f, 0.8f) + az * 0.35f).normalized;
                    float len = h * Range(rng, 0.2f, 0.32f);
                    var end = fork + d * len;
                    Rod(b, fork, end, s * 0.0028f, s * 0.0022f, stem, stem, false);
                    CalthaFlower(b, rng, end, d, H, petal, k < 2 ? 0 : rng.NextDouble() < 0.5 ? 1 : 0);
                }
            }
        }

        // A kidney-shaped leaf whose stalk meets it at `at`; the blade spreads out along `d` with its
        // deep sinus at the stalk, `R` its half-width, tilted up `tilt` (0 flat .. 1 steep) toward the
        // centre of the clump, the edge crenate and the blade a little cupped
        static void CalthaLeaf(Builder b, System.Random rng, Vector3 at, Vector3 d, float R, float tilt, Color c)
        {
            var lat = Vector3.Cross(Vector3.up, d).normalized;
            var fwd = (d - Vector3.up * tilt * 0.6f).normalized;   // the blade dips outward, rises to the stalk
            var face = Vector3.Cross(fwd, lat).normalized; if (face.y < 0f) face = -face;
            var ctr = at + fwd * R * 0.55f;
            const int segs = 11;
            float gap = 0.42f;                                      // the sinus, half-angle
            Vector3 P(float a, float k)
            {
                // a = 0 points back to the stalk; the blade is wider (lat) than long (fwd)
                float cren = 1f + 0.05f * Mathf.Cos(a * 9f);
                var o = -fwd * Mathf.Cos(a) * R * 0.85f + lat * Mathf.Sin(a) * R * 1.05f;
                return ctr + o * k * cren + face * R * 0.18f * k * k;  // margin raised: a shallow cup
            }
            var inner = new Vector3[segs + 1]; var outer = new Vector3[segs + 1];
            for (int k = 0; k <= segs; k++)
            {
                float a = gap + k * (Mathf.PI * 2f - 2f * gap) / segs;
                inner[k] = P(a, 0.55f); outer[k] = P(a, 1f);
            }
            var hub = at + fwd * R * 0.12f;
            for (int k = 0; k < segs; k++)
            {
                var cc = Tone(c, k % 2 == 0 ? 1.04f : 0.97f);
                Sheet(b, hub, inner[k], inner[k + 1], Tone(cc, 1.06f));
                Sheet(b, inner[k], outer[k], outer[k + 1], cc);
                Sheet(b, inner[k], outer[k + 1], inner[k + 1], cc);
            }
        }

        // One marsh-marigold flower: stage 0 an open cup of 5 broad glossy sepals, 1 a round bud
        static void CalthaFlower(Builder b, System.Random rng, Vector3 at, Vector3 dir, float H, Color petal, int stage)
        {
            if (stage == 1) { Bead(b, at + dir * H * 0.015f, new Vector3(1f, 1.1f, 1f) * H * 0.022f, Color.Lerp(new Color(0.5f, 0.6f, 0.2f), petal, 0.5f), dir, 0); return; }
            var n = (Vector3.up * 1.6f + dir).normalized;
            n = (n + Around(Turn(rng)) * 0.25f).normalized;
            float r = H * Range(rng, 0.08f, 0.095f);
            var (u, v) = Across(n);
            float spin = Turn(rng);
            int np = rng.NextDouble() < 0.75 ? 5 : 6;
            var c0 = at + n * r * 0.08f;
            for (int k = 0; k < np; k++)
            {
                float a = spin + k * Mathf.PI * 2f / np;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var w = u * Mathf.Cos(a + 1.5708f) + v * Mathf.Sin(a + 1.5708f);
                var lift = n * r * 0.42f;   // a cup
                var p1 = c0 + d * r * 0.35f + w * r * 0.42f + lift * 0.35f;
                var p2 = c0 + d * r * 0.78f + w * r * 0.5f + lift * 0.8f;
                var tip = c0 + d * r * 1.02f + lift;
                var p3 = c0 + d * r * 0.78f - w * r * 0.5f + lift * 0.8f;
                var p4 = c0 + d * r * 0.35f - w * r * 0.42f + lift * 0.35f;
                var col = Vary(rng, petal, 0.04f);
                Sheet(b, c0, p1, p2, Tone(col, 0.95f));
                Sheet(b, c0, p2, tip, Tone(col, 1.08f));
                Sheet(b, c0, tip, p3, Tone(col, 1.08f));
                Sheet(b, c0, p3, p4, Tone(col, 0.95f));
            }
            Bead(b, c0 + n * r * 0.16f, new Vector3(r * 0.42f, r * 0.2f, r * 0.42f), Tone(petal, 0.85f), n, 0);      // stamens
            Bead(b, c0 + n * r * 0.3f, new Vector3(r * 0.16f, r * 0.12f, r * 0.16f), new Color(0.45f, 0.58f, 0.2f), n, 0); // follicles
        }

        // ---- Oxeye daisy (leucanthemum_vulgare) (w14) ----

        // Leucanthemum vulgare (tools/dossiers/plants/leucanthemum_vulgare.md): a clump with a basal
        // rosette of long-stalked, spoon-shaped, round-toothed leaves; 2-6 erect, little-branched stems
        // 30-80 cm, with alternate, narrow, toothed, stalkless (clasping) leaves shrinking upward; each
        // stem ends in ONE flat head 3-6 cm across: 20-30 white strap-shaped rays round a flat-domed
        // golden-yellow disc about a third of the head's width, green-black-edged bracts beneath.
        // `s` = Flower scale (cell * m).
        static void AddOxeyeDaisy(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.24f, 0.42f, 0.17f), 0.05f);
            var stem = new Color(0.32f, 0.46f, 0.2f);
            var ray = TryColor(plant.blossom, out var bc) ? bc : new Color(0.97f, 0.96f, 0.92f);
            float H = s * Range(rng, 0.22f, 0.28f);
            float a0 = Turn(rng);
            for (int i = 0, nl = rng.Next(6, 9); i < nl; i++) // the basal rosette: spoon-shaped leaves on stalks
            {
                var d = Around(a0 + i * 2.39996f);
                Blade(b, root + d * H * 0.01f, (d + up * Range(rng, 0.25f, 0.5f)).normalized, H * Range(rng, 0.16f, 0.2f), H * 0.05f, H * 0.02f, Vary(rng, leaf, 0.07f), LeafCut.Obovate, true);
            }
            int stems = rng.Next(3, 6);
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Around(a0 + i * 2.1f) * H * Range(rng, 0.01f, 0.05f);
                var lean = (up + Around(a0 + i * 2.1f) * Range(rng, 0.05f, 0.22f)).normalized;
                float h = H * (i == 0 ? 1f : Range(rng, 0.7f, 0.95f));
                var mid = foot + lean * h * 0.55f + Around(Turn(rng)) * h * 0.02f;
                var top = foot + (lean + up * 0.3f).normalized * h;
                Rod(b, foot, mid, s * 0.0024f, s * 0.002f, stem, stem, false);
                Rod(b, mid, top, s * 0.002f, s * 0.0016f, stem, stem, false);
                float pa = Turn(rng);
                for (int k = 0, nk = rng.Next(4, 6); k < nk; k++) // narrow, toothed, clasping stem leaves, smaller upward
                {
                    float t = Mathf.Lerp(0.12f, 0.7f, k / (nk - 1f));
                    var at = t < 0.55f ? Vector3.Lerp(foot, mid, t / 0.55f) : Vector3.Lerp(mid, top, (t - 0.55f) / 0.45f);
                    var d = (Around(pa + k * 2.39996f) + up * 0.7f).normalized;
                    Blade(b, at, d, H * Mathf.Lerp(0.11f, 0.05f, t), H * Mathf.Lerp(0.022f, 0.012f, t), H * 0.01f, Vary(rng, leaf, 0.07f), LeafCut.Lance, true);
                }
                var face = (up + Around(Turn(rng)) * Range(rng, 0.1f, 0.4f)).normalized;
                if (i > 0 && rng.NextDouble() < 0.2) { Bead(b, top, new Vector3(H * 0.018f, H * 0.014f, H * 0.018f), Tone(leaf, 1.1f), face, 0); continue; } // a bud
                DaisyHead(b, rng, top, face, H * Range(rng, 0.068f, 0.08f), ray, Tone(leaf, 0.85f)); // (heads 4-6 cm on ~60 cm stems, a touch large to read on the map)
            }
        }

        // a flat daisy head: a low golden dome (a third of the width), 20-28 strap rays with blunt,
        // slightly notched tips, spreading flat or a little reflexed, and a cup of bracts beneath
        static void DaisyHead(Builder b, System.Random rng, Vector3 at, Vector3 face, float r, Color ray, Color bract)
        {
            var (u, v) = Across(face);
            var c = at + face * r * 0.08f;
            var gold = new Color(0.96f, 0.76f, 0.1f);
            const int n = 9;
            Vector3 Rim(int k, float rr) => c + (u * Mathf.Cos(k * Mathf.PI * 2f / n) + v * Mathf.Sin(k * Mathf.PI * 2f / n)) * rr;
            var apex = c + face * r * 0.14f;
            for (int k = 0; k < n; k++)
            {
                b.AddTri(Rim(k, r * 0.34f), Rim(k + 1, r * 0.34f), apex, Tone(gold, 0.94f + 0.06f * (k % 2)), c - face * r);
                b.AddTri(Rim(k + 1, r * 0.36f), Rim(k, r * 0.36f), c - face * r * 0.3f, bract, c + face * r); // the bract cup
            }
            int nr = rng.Next(20, 27);
            float a0 = Turn(rng);
            for (int k = 0; k < nr; k++)
            {
                float a = a0 + k * Mathf.PI * 2f / nr;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var side = Vector3.Cross(face, d).normalized;
                float L = r * Range(rng, 0.62f, 0.72f), w = r * 0.075f;
                var foot = c + d * r * 0.3f;
                var droop = -face * r * Range(rng, 0.0f, 0.12f);
                var mid = foot + d * L * 0.8f + droop * 0.6f;
                var tip = foot + d * L + droop;
                var col = Vary(rng, ray, 0.03f);
                Sheet(b, foot - side * w * 0.7f, foot + side * w * 0.7f, mid + side * w, col);
                Sheet(b, foot - side * w * 0.7f, mid + side * w, mid - side * w, col);
                Sheet(b, mid - side * w, mid + side * w, tip, Tone(col, 0.98f));
            }
        }


        // ---- Tatarina (tatarina) ---- (w15)

        // Tatarina (Late Permian peltasperm leaf genus, Russian Platform; Meyen 1969, Gomankov &
        // Meyen 1986), whole plant with Peltaspermopsis seed heads: inferred a low shrub of a few
        // forking woody stems; known leaves simple, linear to narrowly lanceolate (T. conspicua, ~5-10
        // cm long, ~1 cm wide) with a strong midrib, thick-cuticled and grey-green, crowded in
        // spiral tufts at the shoot tips (as in other peltasperm reconstructions, e.g. Furcula);
        // erect fertile axes carry stalked umbrella-like Peltaspermopsis heads. `s` = old Shrub scale.
        static void AddTatarina(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(new Color(0.42f, 0.6f, 0.3f), new Color(0.58f, 0.7f, 0.44f), Range(rng, 0.2f, 0.6f));
            var bark = new Color(0.42f, 0.36f, 0.28f);
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.42f, 0.2f);
            int stems = rng.Next(3, 5);
            float a0 = Turn(rng);
            var tips = new List<(Vector3 p, Vector3 d)>();
            for (int i = 0; i < stems; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                var d = (up + az * Range(rng, 0.25f, 0.55f)).normalized;
                float h = s * Range(rng, 0.2f, 0.28f) * (i == 0 ? 1.15f : 1f);
                var foot = root + az * s * 0.02f;
                var fork = foot + d * h;
                Rod(b, foot - up * s * 0.01f, fork, s * 0.022f, s * 0.016f, bark, bark, false);
                int arms = rng.Next(2, 4);
                float pa = Turn(rng);
                for (int k = 0; k < arms; k++)
                {
                    var ad = (d + Around(pa + k * 2.4f) * Range(rng, 0.35f, 0.6f)).normalized;
                    float al = s * Range(rng, 0.18f, 0.28f);
                    var end = fork + ad * al;
                    Rod(b, fork, end, s * 0.014f, s * 0.009f, Tone(bark, 1.08f), bark, false);
                    tips.Add((end, ad));
                    // a few scattered leaves on the younger branch
                    for (int j = 0; j < 3; j++)
                    {
                        var lp = Vector3.Lerp(fork, end, Range(rng, 0.35f, 0.8f));
                        var ld = (Around(Turn(rng)) + up * Range(rng, 0.1f, 0.5f)).normalized;
                        Blade(b, lp, ld, s * Range(rng, 0.13f, 0.17f), s * 0.024f, s * 0.03f, Vary(rng, leaf, 0.08f), LeafCut.Strap);
                    }
                }
            }
            // a spiral tuft of narrow leaves at every shoot tip, spreading and arching over
            foreach (var (p, d) in tips)
            {
                int n = rng.Next(10, 13);
                float ta = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    float t = k / (float)n;
                    var ld = (Around(ta + k * 2.39996f) * Mathf.Lerp(1f, 0.45f, t) + d * Mathf.Lerp(0.25f, 0.9f, t)).normalized;
                    float len = s * Range(rng, 0.22f, 0.28f) * Mathf.Lerp(1f, 0.75f, t);
                    Blade(b, p + d * s * 0.01f * t, ld, len, s * 0.026f, len * Mathf.Lerp(0.3f, 0.12f, t), Vary(rng, leaf, 0.08f), LeafCut.Strap);
                }
            }
            // Peltaspermopsis: 1-2 erect fertile axes with a raceme of stalked umbrella heads
            if (!showCones && rng.NextDouble() < 0.35) return;
            for (int f = 0, nf = rng.Next(1, 3); f < nf && f < tips.Count; f++)
            {
                var (p, d) = tips[rng.Next(tips.Count)];
                var fd = (up * 1.5f + d).normalized;
                float fl = s * Range(rng, 0.14f, 0.2f);
                Rod(b, p, p + fd * fl, s * 0.007f, s * 0.005f, Tone(leaf, 0.8f), bark, false);
                int heads = rng.Next(4, 7);
                float ht = Turn(rng);
                for (int k = 0; k < heads; k++)
                {
                    var hp = p + fd * fl * (0.35f + 0.65f * k / (float)heads);
                    var hd = (Around(ht + k * 2.39996f) + up * 0.6f).normalized;
                    var hc = hp + hd * s * 0.03f;
                    Rod(b, hp, hc, s * 0.004f, s * 0.004f, Tone(leaf, 0.8f), bark, false);
                    PeltaShield(b, hc, hd, s * Range(rng, 0.022f, 0.03f), Vary(rng, seed, 0.1f));
                }
            }
        }

        // ---- Marchantites (marchantites) (w14) ----

        // Marchantites (fossil marchantialean liverworts, Triassic-Cretaceous; tools/dossiers/plants/
        // marchantites.md): flat, ribbon-like thalli 2-8 mm wide, forking dichotomously two or three
        // times into a rosette or a creeping patch, each ribbon with a faint midrib (groove) and
        // notched tips, lying flat on wet ground; no gemma cups or receptacles are known from the
        // compressions, so none are drawn. Uses W5Lobe (plain lobes, midline groove). `r` = old Moss scale.
        static void AddMarchantites(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Shade(rng, L(new Color(0.82f, 0.95f, 0.66f)), 0.05f);
            var rim = Color.Lerp(green, new Color(0.3f, 0.32f, 0.2f), 0.5f);
            int rosettes = rng.Next(2, 4);
            float a0 = Turn(rng);
            for (int i = 0; i < rosettes; i++)
            {
                var c = root + Around(a0 + i * 2.39996f) * r * (i == 0 ? 0f : Range(rng, 0.6f, 0.95f)) + up * 0.004f * r * i;
                int n = rng.Next(3, 5);
                float a = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    var d = Around(a + (k + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / n);
                    W5Lobe(b, rng, c, d, r * Range(rng, 0.4f, 0.48f), r * Range(rng, 0.26f, 0.3f), 1,
                           Tone(green, Range(rng, 0.92f, 1.06f)), rim, -1, green, true);
                }
            }
        }


        // ---- Foxglove (digitalis) (w14) ----

        // Digitalis purpurea in its second (flowering) year (tools/dossiers/plants/digitalis.md): a
        // rosette of large, soft, ovate-lanceolate, downy leaves (10-35 cm) and one (sometimes 2-3)
        // erect unbranched stem 1-2 m, leafy below with leaves shrinking upward, ending in a long
        // one-sided raceme of 20-80 drooping, tubular-bell flowers 4-6 cm, pink-purple outside, the
        // paler mouth and lower lip spotted dark purple in white rings; opening from the bottom up,
        // green buds tapering to the tip. `s` = Flower scale (cell * m).
        static void AddFoxglove(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Shade(rng, new Color(0.3f, 0.45f, 0.22f), 0.05f); // soft, greyish-downy green
            var stem = new Color(0.36f, 0.42f, 0.24f);
            var bell = TryColor(plant.blossom, out var bc) ? Color.Lerp(bc, new Color(0.9f, 0.48f, 0.8f), 0.5f) : new Color(0.78f, 0.38f, 0.7f);
            var bud = new Color(0.45f, 0.56f, 0.3f);
            float H = s * Range(rng, 0.42f, 0.5f);
            float a0 = Turn(rng);
            for (int i = 0, nl = rng.Next(8, 12); i < nl; i++) // the rosette
            {
                var d = Around(a0 + i * 2.39996f);
                Blade(b, root + d * H * 0.01f, (d + up * Range(rng, 0.2f, 0.45f)).normalized, H * Range(rng, 0.24f, 0.29f), H * 0.09f, H * 0.04f, Vary(rng, leaf, 0.06f), LeafCut.Ovate, false);
            }
            int spikes = rng.NextDouble() < 0.7 ? 1 : 2;
            for (int sp = 0; sp < spikes; sp++)
            {
                float h = H * (sp == 0 ? 1f : Range(rng, 0.65f, 0.8f));
                var foot = root + Around(a0 + sp * 2.5f) * H * 0.02f * sp;
                var lean = Around(Turn(rng));
                Vector3 S(float t) => foot + up * (h * t) + lean * (h * 0.06f * t * t); // a gently curving stem
                for (int k = 0; k < 3; k++)
                    Rod(b, S(k / 3f), S((k + 1) / 3f), s * Mathf.Lerp(0.0045f, 0.002f, k / 3f), s * Mathf.Lerp(0.0045f, 0.002f, (k + 1) / 3f), stem, stem, false);
                for (int k = 0; k < 7; k++) // stem leaves, shrinking upward
                {
                    float t = Mathf.Lerp(0.06f, 0.48f, k / 6f);
                    var d = (Around(a0 + 1f + k * 2.39996f) + up * 0.55f).normalized;
                    Blade(b, S(t), d, H * Mathf.Lerp(0.17f, 0.04f, k / 6f), H * Mathf.Lerp(0.055f, 0.015f, k / 6f), H * 0.01f, Vary(rng, leaf, 0.06f), LeafCut.Lance, false);
                }
                // the raceme: one-sided, the bells hanging toward `face`, open low, buds at the top
                var face = (Around(Turn(rng)) - lean * 0.3f).normalized;
                int nb = rng.Next(20, 28);
                float t0 = 0.5f;
                for (int k = 0; k < nb; k++)
                {
                    float u = k / (nb - 1f), t = Mathf.Lerp(t0, 0.985f, u);
                    var at = S(t);
                    var o = (face + Vector3.Cross(up, face) * Range(rng, -0.7f, 0.7f)).normalized;
                    if (u > 0.78f) // the buds, small and green, closing to the tip
                    {
                        float bl = H * Mathf.Lerp(0.03f, 0.012f, (u - 0.78f) / 0.22f);
                        Bead(b, at + o * bl * 0.5f, new Vector3(bl * 0.3f, bl * 0.55f, bl * 0.3f), Color.Lerp(bud, bell, Mathf.Lerp(0.5f, 0f, (u - 0.78f) / 0.22f)), (o + up).normalized, 0);
                        continue;
                    }
                    float len = H * Range(rng, 0.055f, 0.065f) * Mathf.Lerp(1f, 0.85f, u);
                    var pedTip = at + o * len * 0.25f;
                    Rod(b, at, pedTip, s * 0.0009f, s * 0.0008f, stem, stem, false);
                    var dir = (o * 0.75f - up * 0.65f).normalized; // drooping, mouth out and down
                    FoxBell(b, pedTip, dir, len, Vary(rng, bell, 0.05f));
                }
            }
        }

        // a foxglove bell: a 6-sided tube widening from a narrow base to an oblique open mouth, a paler
        // lower lip projecting at the mouth with dark spots
        static void FoxBell(Builder b, Vector3 at, Vector3 dir, float len, Color c)
        {
            var (u, v) = Across(dir);
            var low = Vector3.Cross(dir, Vector3.Cross(Vector3.down, dir)).normalized; // the side facing the ground
            if (low.sqrMagnitude < 1e-6f) low = u;
            float[] ts = { 0f, 0.45f, 1f };
            float[] rs = { 0.14f, 0.27f, 0.36f };
            const int n = 6;
            var ring = new Vector3[3, n];
            for (int i = 0; i < 3; i++)
                for (int k = 0; k < n; k++)
                {
                    var o = u * Mathf.Cos(k * Mathf.PI * 2f / n) + v * Mathf.Sin(k * Mathf.PI * 2f / n);
                    float back = i == 2 ? Vector3.Dot(o, low) * len * 0.08f : 0f; // the upper side longer: an oblique mouth
                    ring[i, k] = at + dir * (len * ts[i] - back) + o * (len * rs[i]);
                }
            for (int i = 0; i < 2; i++)
            {
                var axis = at + dir * len * (ts[i] + ts[i + 1]) * 0.5f;
                var col = i == 0 ? Tone(c, 0.92f) : c;
                for (int k = 0; k < n; k++)
                {
                    int k1 = (k + 1) % n;
                    b.AddTri(ring[i, k], ring[i, k1], ring[i + 1, k1], col, axis);
                    b.AddTri(ring[i, k], ring[i + 1, k1], ring[i + 1, k], col, axis);
                }
            }
            // the paler, spotted throat seen through the mouth, and the projecting lower lip
            var mouth = at + dir * len;
            var pale = Color.Lerp(c, new Color(0.97f, 0.9f, 0.95f), 0.55f);
            var side = Vector3.Cross(dir, low).normalized;
            Sheet(b, mouth - side * len * 0.3f, mouth + side * len * 0.3f, mouth + low * len * 0.22f + dir * len * 0.2f, pale);
            Sheet(b, mouth + low * len * 0.1f + dir * len * 0.08f - side * len * 0.06f, mouth + low * len * 0.1f + dir * len * 0.08f + side * len * 0.06f, mouth + low * len * 0.16f + dir * len * 0.14f, new Color(0.4f, 0.1f, 0.3f)); // the spots
            for (int k = 0; k < n; k++) // the throat (inside, paler) closing the mouth from within
            {
                int k1 = (k + 1) % n;
                b.AddTri(ring[1, k1], ring[1, k], at + dir * len * 0.5f, Tone(pale, 0.85f), at + dir * len * 1.2f);
            }
        }


        // ---- Xylopteris (xylopteris) ---- (w15)

        // Xylopteris (corystosperm foliage, Middle-Late Triassic Gondwana; Frenguelli 1943, Anderson
        // & Anderson 1983, Ameghiniana 53(5) 2016): fronds forked at the base into two arms, as in
        // Dicroidium, each arm pinnate with pinnae cut into narrow, one-veined, needle-like linear
        // segments, so the foliage reads as fine, wiry and grey-green (thick cuticle). Habit inferred:
        // a shrub of forking woody stems with tufts of forked fronds at the shoot tips, a few
        // Umkomasia seed cupules hanging below. `s` = old Shrub scale.
        static void AddXylopteris(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(new Color(0.3f, 0.46f, 0.22f), new Color(0.42f, 0.55f, 0.32f), Range(rng, 0.2f, 0.7f));
            var bark = new Color(0.44f, 0.37f, 0.28f);
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.77f, 0.42f, 0.22f);
            int stems = rng.Next(3, 5);
            float a0 = Turn(rng);
            var tips = new List<(Vector3 p, Vector3 d)>();
            for (int i = 0; i < stems; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                var d = (up + az * Range(rng, 0.25f, 0.5f)).normalized;
                float h = s * Range(rng, 0.24f, 0.32f) * (i == 0 ? 1.15f : 1f);
                var fork = root + az * s * 0.02f + d * h;
                Rod(b, root - up * s * 0.01f, fork, s * 0.02f, s * 0.014f, bark, bark, false);
                int arms = rng.Next(2, 4);
                float pa = Turn(rng);
                for (int k = 0; k < arms; k++)
                {
                    var ad = (d + Around(pa + k * 2.4f) * Range(rng, 0.35f, 0.65f)).normalized;
                    var end = fork + ad * s * Range(rng, 0.18f, 0.26f);
                    Rod(b, fork, end, s * 0.012f, s * 0.008f, Tone(bark, 1.08f), bark, false);
                    tips.Add((end, ad));
                }
            }
            foreach (var (p, d) in tips)
            {
                int n = rng.Next(4, 6);
                float ta = Turn(rng);
                for (int k = 0; k < n; k++)
                {
                    float t = k / (float)n;
                    var fd = (Around(ta + k * 2.39996f) * Mathf.Lerp(1f, 0.55f, t) + d * Mathf.Lerp(0.35f, 0.9f, t)).normalized;
                    XyloFrond(b, rng, p, fd, s * Range(rng, 0.28f, 0.34f), Vary(rng, leaf, 0.08f));
                }
            }
            // Umkomasia: a few small clusters of hooded seed cupules hanging on short stalks
            if (!showCones && rng.NextDouble() < 0.35) return;
            for (int f = 0, nf = rng.Next(1, 3); f < nf && f < tips.Count; f++)
            {
                var (p, d) = tips[rng.Next(tips.Count)];
                var hd = (Around(Turn(rng)) - up * 0.5f).normalized;
                var hc = p - d * s * 0.03f + hd * s * 0.05f;
                Rod(b, p - d * s * 0.03f, hc, s * 0.004f, s * 0.003f, Tone(leaf, 0.75f), bark, false);
                for (int k = 0; k < 3; k++)
                    Bead(b, hc + Around(k * 2.1f + f) * s * 0.012f - up * s * 0.01f, new Vector3(0.012f, 0.016f, 0.012f) * s, Vary(rng, seed, 0.1f), Vector3.down, 0);
            }
        }

        // One Dicroidium-type frond: a short stalk forking at `foot + stalk` into two arching arms,
        // each with alternate, narrow, needle-like pinnae (one triangle each, both sides)
        static void XyloFrond(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float L, Color c)
        {
            var side = Vector3.Cross(Vector3.up, dir); if (side.sqrMagnitude < 1e-4f) side = Vector3.right; side.Normalize();
            var fork = foot + dir * L * 0.12f;
            Sheet(b, foot - side * L * 0.012f, foot + side * L * 0.012f, fork, Tone(c, 0.8f));
            for (int arm = -1; arm <= 1; arm += 2)
            {
                var ad = (dir + side * (arm * 0.45f)).normalized;
                float al = L * 0.88f;
                Vector3 P(float t) => fork + ad * al * t + Vector3.down * al * 0.22f * t * t;
                var asd = Vector3.Cross(Vector3.up, ad).normalized;
                Sheet(b, P(0f) - asd * L * 0.01f, P(0f) + asd * L * 0.01f, P(0.55f), Tone(c, 0.85f));
                Sheet(b, P(0.5f) - asd * L * 0.007f, P(0.5f) + asd * L * 0.007f, P(1f), Tone(c, 0.85f));
                const int n = 9;
                for (int j = 0; j < n; j++)
                {
                    float t = 0.1f + 0.85f * j / n;
                    int sd = (j & 1) == 0 ? 1 : -1;
                    var at = P(t);
                    float pl = al * 0.32f * (1f - 0.55f * t);
                    var pd = (asd * sd + ad * 0.8f + Vector3.up * 0.1f).normalized;
                    float w = L * 0.03f;
                    Sheet(b, at - ad * w, at + ad * w, at + pd * pl, Tone(c, (j & 2) == 0 ? 1f : 1.06f));
                }
            }
        }


        // ---- Otozamites (otozamites) (w16) ----

        // An Otozamites leaf: a rachis from `foot` heading `az`, `rise` radians up, its tip sinking
        // `droop` x L; `pairs` pairs of crowded, nearly opposite leaflets on the rachis' upper side,
        // spread almost square to it and overlapping a little: each ovate with an obtuse tip, fixed
        // by one narrow point, with the rounded ear (auricle) on the forward side of its base that
        // names the genus. The leaf outline is oblong (leaflets about equal, shrinking only near the
        // foot and the tip). `leaflet` = leaflet length, `wide` = width / length.
        static void W16OtozamitesLeaf(Builder b, Vector3 foot, Vector3 az, float L, float rise, float droop, int pairs,
                                      float leaflet, float wide, Color c)
        {
            var up = Vector3.up;
            var d0 = (az * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
            Vector3 P(float t) => foot + d0 * (L * t) + Vector3.down * (droop * L * t * t);
            var side = Vector3.Cross(up, az).normalized;
            Rod(b, P(0f), P(0.5f), L * 0.014f, L * 0.01f, c * 0.75f, c, false);
            Rod(b, P(0.5f), P(1f), L * 0.01f, L * 0.004f, c * 0.75f, c, false);
            for (int i = 0; i < pairs; i++)
            {
                float u = (i + 0.5f) / pairs, t = 0.12f + 0.86f * u;
                float len = leaflet * Mathf.Lerp(0.5f, 1f, Mathf.Clamp01(u * 4f)) * (1f - 0.55f * Mathf.Pow(u, 3f));
                var at = P(t);
                var tan = (P(Mathf.Min(1f, t + 0.02f)) - P(Mathf.Max(0f, t - 0.02f))).normalized;
                var face = Vector3.Cross(tan, side).normalized; if (face.y < 0f) face = -face;
                var col = c * Mathf.Lerp(1.03f, 0.93f, u);
                for (int k = -1; k <= 1; k += 2)
                {
                    var dir = (side * k * 0.93f + tan * 0.36f + face * 0.06f).normalized;
                    var lat = Vector3.Cross(face, dir).normalized; // toward the leaf tip on the right, toward the foot on the left
                    if (Vector3.Dot(lat, tan) < 0f) lat = -lat;   // lat now points forward (acroscopic)
                    float w = len * wide;
                    var o = at + tan * (k * 0.008f * L);         // nearly opposite
                    var ear = o + lat * (w * 0.55f) + dir * (len * 0.08f) + face * (len * 0.03f);
                    var f1 = o + dir * (len * 0.55f) + lat * (w * 0.55f);
                    var tip = o + dir * len - face * len * 0.07f;
                    var b2 = o + dir * (len * 0.75f) - lat * (w * 0.36f) - face * len * 0.04f;
                    var b1 = o + dir * (len * 0.35f) - lat * (w * 0.42f);
                    Sheet(b, o, ear, f1, Tone(col, 1.05f));
                    Sheet(b, o, f1, tip, col);
                    Sheet(b, o, tip, b2, Tone(col, 0.95f));
                    Sheet(b, o, b2, b1, Tone(col, 0.97f));
                }
            }
        }

        // Otozamites (Late Triassic-Early Cretaceous; tools/dossiers/plants/otozamites.md): a leaf
        // genus of the Williamsoniaceae, so the plant is drawn as a low Williamsonia-type bennettite -
        // a short stem armoured in leaf bases, forked into two or three heads, each crowned by a
        // rosette of short, oblong pinnate leaves with crowded ovate, eared leaflets; one or two
        // Williamsonia "flowers" (a cup of pointed bracts round a domed receptacle) among them.
        // `s` = old Bennettitalean scale.
        static void AddOtozamites(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var dark = L(new Color(0.20f, 0.38f, 0.17f)); var young = L(Color.Lerp(new Color(0.20f, 0.38f, 0.17f), LeafLight, 0.45f));
            var bract = TryColor(plant.blossom, out var bc) ? bc : new Color(0.9f, 0.66f, 0.41f);
            float H = s * Range(rng, 0.09f, 0.12f), r = s * Range(rng, 0.013f, 0.016f);
            var trunkTop = root + up * H;
            CushionTrunk(b, rng, root - up * 0.01f * s, trunkTop, r * 1.25f, r, 7, 5, 0.15f, Shade(rng, CycadTrunk));
            var heads = new List<Vector3>();
            int nh = rng.NextDouble() < 0.35 ? 3 : 2;
            float fa = Turn(rng);
            for (int k = 0; k < nh; k++)
            {
                var d = (up * Range(rng, 1.1f, 1.6f) + Around(fa + k * Mathf.PI * 2f / nh + Range(rng, -0.3f, 0.3f))).normalized;
                var t2 = trunkTop + d * H * Range(rng, 0.55f, 0.85f);
                CushionTrunk(b, rng, trunkTop - d * r * 0.3f, t2, r * 0.8f, r * 0.7f, 6, 4, 0.15f, Shade(rng, CycadTrunk));
                heads.Add(t2);
            }
            bool flowers = showCones || rng.NextDouble() < 0.6;
            int nf = flowers ? rng.Next(1, 3) : 0;
            for (int hi = 0; hi < heads.Count; hi++)
            {
                var top = heads[hi];
                float rr = r * 0.7f;
                int n = rng.Next(7, 9);
                float a0 = Turn(rng), len = s * Range(rng, 0.16f, 0.19f);
                for (int i = 0; i < n; i++)
                {
                    float t = i / (float)(n - 1);
                    var az = Around(a0 + i * 2.39996f);
                    float l = len * Mathf.Lerp(1f, 0.75f, t * t) * Range(rng, 0.9f, 1.08f);
                    W16OtozamitesLeaf(b, top + az * rr * 0.5f + up * Mathf.Lerp(-0.3f, 0.3f, t) * rr, az, l,
                                      Mathf.Lerp(0.35f, 1.1f, t) + Range(rng, -0.1f, 0.1f), Mathf.Lerp(0.45f, 0.12f, t),
                                      rng.Next(8, 10), l * 0.19f, 0.5f, Color.Lerp(dark, young, t * t) * Range(rng, 0.92f, 1.06f));
                }
                if (hi >= nf) continue;
                var fz = Around(a0 + 1.2f);
                var axis = (up * 1.6f + fz).normalized;
                var fc = top + axis * s * Range(rng, 0.03f, 0.04f);
                AddLimb(b, top, fc, rr * 0.45f, rr * 0.35f, Tone(CycadTrunk, 1.1f));
                var (u, w) = Across(axis);
                float R = s * Range(rng, 0.018f, 0.022f);
                for (int k = 0; k < 10; k++) // the bract cup
                {
                    float a = k * Mathf.PI / 5f + Range(rng, -0.1f, 0.1f);
                    var rad = u * Mathf.Cos(a) + w * Mathf.Sin(a);
                    Blade(b, fc + rad * R * 0.25f, (rad * 0.5f + axis).normalized, R * 2f, R * 0.3f, R * 0.3f, Vary(rng, bract, 0.06f), LeafCut.Lance);
                }
                Bead(b, fc + axis * R * 0.45f, new Vector3(R * 0.6f, R * 0.55f, R * 0.6f), Tone(bract, 0.78f), axis, 0);
            }
        }



        // ---- Klukia (klukia) (w16) ----

        // Klukia exilis (Middle Jurassic, Yorkshire; tools/dossiers/plants/klukia.md): a schizaeaceous
        // ground fern (cf. living Anemia) with Cladophlebis-like bi- to tripinnate fronds - a grooved
        // rachis, long, narrow, close-set alternate pinnae (to 5 cm x 1 cm) cut into rows of small
        // oblong, blunt pinnules attached by their whole base; fertile pinnules alike, with single
        // sporangia beneath (rusty dots). A loose clump of arching, lance-oblong fronds. `s` = frond length.
        static void AddKlukia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var leaf = Color.Lerp(L(FernDark), L(FernGreen), Range(rng, 0.45f, 0.8f));
            var stalk = Tone(leaf, 0.72f);
            var spore = TryColor(plant.fruit, out var fc) ? fc : new Color(0.72f, 0.42f, 0.18f);
            AddBlob(b, rng, root + Vector3.up * 0.02f * s, 0.045f * s, 0.6f, 0, new Color(0.26f, 0.2f, 0.13f));
            int n = rng.Next(5, 7);
            float turn = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                var az = Around(turn + i * 2.39996f);
                float L = s * Range(rng, 0.85f, 1.08f);
                bool young = i == 0;
                float rise = young ? Range(rng, 1.05f, 1.25f) : Range(rng, 0.6f, 0.95f);
                float arch = young ? 0.12f : Range(rng, 0.28f, 0.4f);
                bool fertile = i == 1 && rng.NextDouble() < 0.5;
                // pinnae long and close (7 pairs, 0.28 x L), each a comb of 4 blunt pinnule teeth a side
                GFrond(b, root + az * 0.02f * s + Vector3.up * 0.015f * s, az, L, rise, arch, 0.16f, 7, 0.28f, 0.42f, 4, 0.22f, false,
                       Vary(rng, fertile ? Color.Lerp(leaf, spore, 0.35f) : leaf), stalk, 0f, spore, 0.85f);
            }
        }

        // ---- Asteroxylon (asteroxylon) ---- (w15)

        // Asteroxylon mackiei (Rhynie chert, Early Devonian; Kidston & Lang 1920, Hetherington et al.
        // 2021 3D reconstruction): leafy, creeping axes lying on the ground give rise to upright
        // shoots up to ~40 cm, ~1 cm thick, that fork a few times near the top; every axis is densely
        // clothed in small (2-5 mm), stiff, narrow, spirally set leaves, so the shoots look like
        // furry green bottle-brushes; tips often inrolled (circinate); fertile zones carry small
        // kidney-shaped sporangia on short stalks among the leaves. `s` = old Clubmoss scale.
        static void AddAsteroxylon(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, Color.Lerp(new Color(0.56f, 0.7f, 0.32f), L(Color.white) * 1.15f, 0.8f), 0.06f); // (mi-g: toward the light tint)
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.9f, 0.76f, 0.32f);
            float a0 = Turn(rng);
            float lift = s * 0.06f;
            int creep = rng.NextDouble() < 0.75 ? 2 : 3; // (mi-g: was 2-3 evenly; fewer, fuller shoots)
            for (int i = 0; i < creep; i++)
            {
                var d = Around(a0 + i * Mathf.PI * 2f / creep + Range(rng, -0.4f, 0.4f));
                float H = s * Range(rng, 0.8f, 1.05f);
                float w = H * 0.062f; // (mi-g: was 0.042, wiry; the brush of leaves is ~1/14 of the height)
                // the creeping leafy axis, lying just above the ground, with a short side branch
                var p0 = root + up * lift;
                var p1 = p0 + (d + Around(Turn(rng)) * 0.25f).normalized * H * Range(rng, 0.35f, 0.5f);
                AsteroShoot(b, rng, p0, p1, w * 0.85f, leaf, false, spor);
                if (rng.NextDouble() < 0.6)
                {
                    var sd = Vector3.Cross(up, d).normalized * (rng.NextDouble() < 0.5 ? 1f : -1f);
                    var mid = Vector3.Lerp(p0, p1, 0.5f);
                    AsteroShoot(b, rng, mid, mid + (d + sd).normalized * H * 0.25f, w * 0.7f, leaf, false, spor);
                }
                // the upright shoot rising from its end, bending up, forking near the top
                var dir = (up * Range(rng, 3f, 5f) + d).normalized;
                var p2 = p1 + (d + up * 1.2f).normalized * H * 0.12f;
                AsteroShoot(b, rng, p1, p2, w, leaf, false, spor);
                var p3 = p2 + dir * H * Range(rng, 0.45f, 0.6f);
                AsteroShoot(b, rng, p2, p3, w, leaf, true, spor);
                int forks = rng.NextDouble() < 0.7 ? 1 : 0;
                AsteroTop(b, rng, p3, dir, H * 0.3f, w * 0.9f, forks, leaf, spor);
            }
        }

        static void AsteroTop(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float w, int forks, Color leaf, Color spor)
        {
            if (forks > 0)
            {
                var side = Around(Turn(rng));
                for (int k = -1; k <= 1; k += 2)
                {
                    var dd = (dir + side * (k * Range(rng, 0.3f, 0.45f))).normalized;
                    var e = at + dd * len * 0.55f;
                    AsteroShoot(b, rng, at, e, w * 0.85f, leaf, true, spor);
                    AsteroTop(b, rng, e, (dd + Vector3.up * 0.2f).normalized, len * 0.7f, w * 0.8f, forks - 1, leaf, spor);
                }
                return;
            }
            // the tip: straight, or inrolled (circinate) - three short pieces curling over
            var e1 = at + dir * len * 0.5f;
            AsteroShoot(b, rng, at, e1, w, leaf, false, spor);
            if (rng.NextDouble() < 0.5) return;
            var bend = Vector3.Cross(dir, Around(Turn(rng))).normalized;
            var d = dir; var p = e1; float l = len * 0.2f, ww = w * 0.85f;
            for (int k = 0; k < 3; k++)
            {
                d = (Quaternion.AngleAxis(55f, bend) * d).normalized;
                var q = p + d * l;
                AsteroShoot(b, rng, p, q, ww, leaf, false, spor);
                p = q; l *= 0.75f; ww *= 0.85f;
            }
        }

        // one leafy piece of Asteroxylon axis, width w: a dense shag of short, stiff, narrow leaves
        // (~1.3w long) in helical rows of 5, spreading at ~50 deg; fertile pieces carry kidney sporangia
        static void AsteroShoot(Builder b, System.Random rng, Vector3 a, Vector3 e, float w, Color leaf, bool fertile, Color spor)
        {
            var c = Vary(rng, leaf, 0.05f);
            // (mi-g) the overlapping leaf bases read as a green sleeve around the axis, the free leaf
            // tips standing out of it at ~35 deg; was a dark rod with sparse spines
            TubeG(b, a, e, w * 0.62f, w * 0.56f, Tone(c, 0.9f), 6);
            var ax = e - a; float L = ax.magnitude; if (L < 1e-6f) return; var an = ax / L;
            var (u, v) = Across(an);
            float ll = w * 1.3f;
            int rows = Mathf.Max(2, Mathf.RoundToInt(L / (w * 1.1f)));
            float spin = Turn(rng);
            for (int r = 0; r < rows; r++)
            {
                var p = a + ax * ((r + 0.5f) / rows);
                for (int k = 0; k < 6; k++)
                {
                    float ang = spin + r * 0.52f + k * 1.0472f + Range(rng, -0.2f, 0.2f);
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    var ld = (o + an * 1.1f).normalized;
                    var t = Vector3.Cross(o, an).normalized * w * 0.26f;
                    var bs = p + o * w * 0.5f;
                    Sheet(b, bs - t, bs + t, bs + ld * ll * Range(rng, 0.85f, 1.15f), (k & 1) == 0 ? c : Tone(c, 0.9f));
                }
                if (fertile && r % 3 == 1 && r > rows / 3)
                {
                    float ang = spin + r * 1.7f;
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    Bead(b, p + o * w * 0.9f, new Vector3(w * 0.42f, w * 0.26f, w * 0.42f), Vary(rng, spor, 0.07f), an, 0);
                }
            }
        }
            // A straight tube between two points (the same as MapFeatureMeshes' two-point Tube, kept here so
        // this file builds on its own)
        static void TubeG(Builder b, Vector3 from, Vector3 to, float r0, float r1, Color color, int sides)
        {
            var axis   = (to - from).normalized;
            var u      = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.99f ? Vector3.up : Vector3.right).normalized;
            var v      = Vector3.Cross(axis, u);
            var inside = (from + to) * 0.5f;
            for (int i = 0; i < sides; i++)
            {
                float a0 = Mathf.PI * 2f * i / sides, a1 = Mathf.PI * 2f * (i + 1) / sides;
                var d0 = u * Mathf.Cos(a0) + v * Mathf.Sin(a0);
                var d1 = u * Mathf.Cos(a1) + v * Mathf.Sin(a1);
                var c0 = b.Foliage ? color * (0.82f + 0.3f * Hash01(from + d0 * r0 + to)) : color;
                var c1 = b.Foliage ? color * (0.82f + 0.3f * Hash01(from + d1 * r0 + to)) : color;
                b.AddSmoothTri(from + d0 * r0, from + d1 * r0, to + d1 * r1, d0, d1, d1, c0, c1, c1, inside);
                b.AddSmoothTri(from + d0 * r0, to + d1 * r1, to + d0 * r1, d0, d1, d0, c0, c1, c0, inside);
            }
        }

        // ---- mi-g: ground species from the model-iterate pass (tools/dossiers/plants/<id>.md) ----

        // Riccardiothallus (mi-g): a low mat of narrow, flat ribbons without a midrib that fork
        // regularly again and again (Guo et al. 2012; like Riccardia), the ribbons overlapping
        static void AddRiccardiothallus(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var green = Shade(rng, L(new Color(1f, 1f, 0.92f)), 0.06f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(9, 12); i < n; i++)
            {
                float a = a0 + i * 2.39996f;
                var foot = root + Around(a + 1.6f) * r * Range(rng, 0.05f, 0.55f) + Vector3.up * 0.01f * r * i;
                MiRibbon(b, rng, foot, Around(a + Range(rng, -0.4f, 0.4f)), r * Range(rng, 0.32f, 0.42f), r * Range(rng, 0.11f, 0.14f),
                         3, Tone(green, Range(rng, 0.88f, 1.1f)), 0.38f);
            }
        }

        // One flat, slightly domed ribbon from `foot` along `dir`, `width` across, forking `levels`
        // more times at about ±`spread` radians; the last forks end in a rounded, notched tip lifted a little
        static void MiRibbon(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float width, int levels, Color c, float spread, float lift = 0.18f)
        {
            var up = Vector3.up;
            dir.y = 0f; dir.Normalize();
            var side = new Vector3(-dir.z, 0f, dir.x);
            var end = foot + dir * len + up * len * (levels == 0 ? lift : lift * 0.22f);
            float h = width * 0.5f, dome = width * 0.12f;
            var below = (foot + end) * 0.5f - up * width;
            for (int k = -1; k <= 1; k += 2)
                b.AddQuad(foot + up * dome, foot + side * (k * h), end + side * (k * h * 1.05f), end + up * dome,
                          Tone(c, k < 0 ? 1.05f : 0.95f), below);
            if (levels > 0)
            {
                float s = spread * Range(rng, 0.85f, 1.15f), tw = Range(rng, -0.12f, 0.12f);
                for (int k = -1; k <= 1; k += 2)
                    MiRibbon(b, rng, end - dir * h * 0.3f, Quaternion.AngleAxis((k * s + tw) * Mathf.Rad2Deg, up) * dir,
                             len * Range(rng, 0.72f, 0.9f), width * 0.9f, levels - 1, Tone(c, Range(rng, 1f, 1.05f)), spread, lift);
                return;
            }
            var tip = end + dir * h * 0.75f + up * dome;
            var notch = end + dir * h * 0.45f + up * dome;
            for (int k = -1; k <= 1; k += 2)
            {
                var e = end + side * (k * h * 1.05f);
                var round = end + dir * h * 0.6f + side * (k * h * 0.75f);
                var cc = Tone(c, k < 0 ? 1.08f : 1f);
                b.AddTri(end + up * dome, e, round, cc, below);
                b.AddTri(end + up * dome, round, notch, cc, below);
            }
        }

        // Frullania (mi-g): flat, creeping, regularly once- to twice-pinnate shoots pressed to
        // the ground or bark, each axis a chain of two rows of small, round, overlapping leaves;
        // green to red-brown (Frullania tamarisci, F. eboracensis photos)
        static void AddFrullania(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var green = Shade(rng, L(new Color(1f, 1f, 0.95f)), 0.06f);
            var brown = new Color(0.40f, 0.22f, 0.15f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(4, 6); i < n; i++)
            {
                var c = Color.Lerp(green, brown, Range(rng, 0f, 0.5f));
                float a = a0 + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var foot = root + Around(a + Mathf.PI) * r * Range(rng, 0.1f, 0.3f) + Vector3.up * 0.01f * r * i;
                MiLeafyShoot(b, rng, foot, Around(a), r * Range(rng, 1.1f, 1.4f), r * 0.15f, 8, 2, Range(rng, -0.3f, 0.3f), c);
            }
        }

        // A creeping leafy shoot from `foot` along `dir`, `len` long, its leaves `leaf` across in two
        // alternating rows (`pairs` per row), curving by `bend` radians over its length; `orders`
        // > 1 sends alternate side shoots off at ~55 degrees
        static void MiLeafyShoot(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float leaf, int pairs, int orders, float bend, Color c)
        {
            var up = Vector3.up;
            dir.y = 0f; dir.Normalize();
            float step = len / pairs;
            var p = foot;
            for (int i = 0; i < pairs; i++)
            {
                var d = Quaternion.AngleAxis(bend * Mathf.Rad2Deg * (i + 0.5f) / pairs, up) * dir;
                var side = new Vector3(-d.z, 0f, d.x);
                float shrink = Mathf.Lerp(1f, 0.6f, i / (float)pairs);
                for (int k = -1; k <= 1; k += 2)
                {
                    var at = p + d * step * (k < 0 ? 0.25f : 0.75f) + side * (k * leaf * 0.55f * shrink) + up * leaf * 0.08f;
                    MiRoundLeaf(b, at, (d + side * k * 0.9f).normalized, leaf * shrink, Tone(c, (k < 0 ? 1.06f : 0.94f) * Range(rng, 0.94f, 1.06f)));
                }
                if (orders > 1 && i >= 1 && i < pairs - 1 && rng.NextDouble() < 0.8)
                {
                    int k = (i & 1) == 0 ? 1 : -1;
                    var sd = (d * 0.6f + side * k).normalized;
                    MiLeafyShoot(b, rng, p + d * step * 0.5f, sd, len * Range(rng, 0.3f, 0.42f) * shrink, leaf * 0.85f,
                                 Mathf.Max(3, pairs / 2), orders - 1, k * Range(rng, 0.1f, 0.3f), Tone(c, Range(rng, 0.95f, 1.08f)));
                }
                p += d * step;
            }
        }

        // A small round leaf lying almost flat at `at`, pointing along `dir`, `w` across: a domed fan of 5 tris
        static void MiRoundLeaf(Builder b, Vector3 at, Vector3 dir, float w, Color c)
        {
            var up = Vector3.up;
            var side = new Vector3(-dir.z, 0f, dir.x);
            var top = at + up * w * 0.16f;
            var below = at - up * w;
            Vector3 prev = default;
            for (int j = 0; j <= 5; j++)
            {
                float t = Mathf.PI * (-0.5f + j / 5f) * 1.6f;
                var e = at + dir * (Mathf.Cos(t) * w * 0.55f) + side * (Mathf.Sin(t) * w * 0.5f) - dir * w * 0.12f;
                if (j > 0) b.AddTri(top, prev, e, c, below);
                prev = e;
            }
        }

        // The cryptospore plants (mi-g), known from spores and from the minute charred "cryptophytes"
        // of the Welsh Borderland (Edwards et al. 2014, New Phytol. 202: Partitatheca, Cymbohilarium,
        // Grisellatheca): a low, pale liverwort-like crust of flat lobes, and over it tiny, leafless
        // sporophyte axes each ending in a small spore sac. `kind`: 0 cryptospore_moss (axes forking
        // once, Partitatheca), 1 tetrad_plant (unbranched axes, round sacs), 2 dyad_spore_plant (mostly
        // crust, a few short axes with flattened, disc-like sacs), 3 oman_sporangia (sacs sitting on
        // the crust and on very short stalks, with loose sheets of cuticle)
        static void AddCryptophyte(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var green = Shade(rng, L(new Color(1f, 1f, 0.95f)), 0.05f);
            var crust = Color.Lerp(green, CrustDark, 0.35f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(4, 7); i < n; i++)
            {
                float a = a0 + i * 2.39996f;
                var foot = root + Around(a + 1.9f) * r * Range(rng, 0f, 0.35f) + up * 0.008f * r * i;
                MiRibbon(b, rng, foot, Around(a), r * Range(rng, 0.34f, 0.44f), r * Range(rng, 0.22f, 0.28f), 2,
                         Color.Lerp(green, crust, Range(rng, 0f, 1f)), 0.5f, 0.06f);
            }
            var stalk = Color.Lerp(green, new Color(0.55f, 0.45f, 0.25f), 0.45f);
            int axes = kind switch { 0 => rng.Next(5, 8), 1 => rng.Next(6, 9), 2 => rng.Next(3, 5), _ => rng.Next(3, 5) };
            for (int i = 0; i < axes; i++)
            {
                var foot = root + Around(Turn(rng)) * r * Range(rng, 0.05f, 0.6f) + up * 0.04f * r;
                float h = r * (kind switch { 0 => Range(rng, 0.7f, 1.0f), 1 => Range(rng, 0.55f, 0.85f), 2 => Range(rng, 0.3f, 0.45f), _ => Range(rng, 0.12f, 0.3f) });
                var tip = foot + new Vector3(Range(rng, -0.12f, 0.12f) * r, h, Range(rng, -0.12f, 0.12f) * r);
                float rad = 0.022f * r;
                if (kind == 0)
                {
                    var fork = Vector3.Lerp(foot, tip, Range(rng, 0.5f, 0.65f));
                    AddLimb(b, foot, fork, rad, rad * 0.9f, stalk);
                    var side = Around(Turn(rng)) * h * 0.22f;
                    for (int k = -1; k <= 1; k += 2)
                    {
                        var t2 = tip + side * k;
                        AddLimb(b, fork, t2, rad * 0.85f, rad * 0.75f, stalk);
                        SporeBall(b, rng, t2 + up * 0.05f * r, 0.065f * r, 1.25f);
                    }
                }
                else
                {
                    AddLimb(b, foot, tip, rad, rad * 0.8f, stalk);
                    SporeBall(b, rng, tip + up * 0.04f * r, (kind == 2 ? 0.085f : 0.075f) * r, kind == 2 ? 0.55f : 1f);
                }
            }
            if (kind == 3)
            {
                for (int i = 0, n = rng.Next(5, 8); i < n; i++) // sacs sitting on the crust
                    SporeBall(b, rng, root + Around(Turn(rng)) * r * Range(rng, 0.1f, 0.65f) + up * 0.07f * r, 0.07f * r, 0.85f);
                for (int i = 0, n = rng.Next(2, 4); i < n; i++) // loose, pale sheets of cuticle
                {
                    var c = root + Around(Turn(rng)) * r * Range(rng, 0.5f, 0.9f) + up * 0.05f * r;
                    var rim = Ring(rng, c, r * Range(rng, 0.12f, 0.2f), 5, 0.4f);
                    var col = Color.Lerp(green, new Color(0.85f, 0.78f, 0.55f), 0.5f);
                    for (int k = 0; k < rim.Length; k++) b.AddTri(c + up * 0.01f * r, rim[k], rim[(k + 1) % rim.Length], col, c - up);
                }
            }
        }

        // Drepanophycus spinaeformis (mi-g): a thick creeping, rooting rhizome lying on the ground
        // sends up a row of stout, mostly unbranched upright stems (rarely forking once), clothed
        // in rather sparse, stiff, sickle-shaped spine leaves curving upward; kidney-shaped spore sacs
        // sit on some leaves in the upper part (Stubblefield & Banks 1978; Li & Edwards 1995).
        // `s` = the plant's height scale. `proto`: Protolepidodendron scharyanum (Middle Devonian;
        // Schweitzer & Giesen 1980): the same creeping-and-upright habit, ~1 cm stems forking more often,
        // clothed more densely in short leaves forked at the tip, spore sacs on the upper side of some.
        static void AddDrepanophycus(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, bool proto = false)
        {
            var up = Vector3.up;
            var green = Vary(rng, L(Color.white) * 1.05f, 0.05f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.66f, 0.3f);
            float a = Turn(rng);
            var d = Around(a);
            float w = s * 0.05f;
            var p0 = root - d * s * 0.55f + up * w * 0.6f;
            var p1 = root + d * s * 0.55f + up * w * 0.6f;
            var bend = Around(a + Mathf.PI * 0.5f) * s * Range(rng, -0.15f, 0.15f);
            var pm = (p0 + p1) * 0.5f + bend;
            DrepShoot(b, rng, p0, pm, w * 1.1f, Tone(green, 0.85f), false, spor, proto);
            DrepShoot(b, rng, pm, p1, w * 1.05f, Tone(green, 0.85f), false, spor, proto);
            for (int i = 0, n = proto ? rng.Next(2, 4) : rng.Next(2, 5); i < n; i++)
            {
                float t = (i + Range(rng, 0.2f, 0.8f)) / n;
                var foot = t < 0.5f ? Vector3.Lerp(p0, pm, t * 2f) : Vector3.Lerp(pm, p1, t * 2f - 1f);
                float H = s * Range(rng, 0.55f, 1f);
                var dir = (up * 4f + Around(Turn(rng))).normalized;
                var mid = foot + dir * H * 0.55f;
                DrepShoot(b, rng, foot, mid, w, green, false, spor, proto);
                if (rng.NextDouble() < (proto ? 0.65 : 0.3))
                {
                    var side = Around(Turn(rng));
                    for (int k = -1; k <= 1; k += 2)
                        DrepShoot(b, rng, mid, mid + (dir + side * (k * 0.35f)).normalized * H * 0.45f, w * 0.85f, green, true, spor, proto);
                }
                else DrepShoot(b, rng, mid, mid + (dir + Around(Turn(rng)) * 0.1f).normalized * H * 0.45f, w * 0.9f, green, true, spor, proto);
            }
        }

        // one piece of Drepanophycus axis `w` thick: a green tube with helical rows of 4 stiff, upcurved
        // spine leaves (each two narrow pieces, ~1.6w long); fertile pieces have spore sacs on some leaves
        static void DrepShoot(Builder b, System.Random rng, Vector3 a, Vector3 e, float w, Color c, bool fertile, Color spor, bool proto = false)
        {
            c = Vary(rng, c, 0.04f);
            TubeG(b, a, e, w * 0.5f, w * 0.46f, Tone(c, 0.92f), 5);
            var ax = e - a; float L = ax.magnitude; if (L < 1e-6f) return; var an = ax / L;
            var (u, v) = Across(an);
            int rows = Mathf.Max(2, Mathf.RoundToInt(L / (w * (proto ? 1.45f : 1.5f))));
            float spin = Turn(rng), ll = w * (proto ? 1.2f : 1.7f);
            for (int r = 0; r < rows; r++)
            {
                var p = a + ax * ((r + 0.5f) / rows);
                for (int k = 0; k < 3; k++)
                {
                    float ang = spin + r * 1.047f + k * Mathf.PI * 0.6667f + Range(rng, -0.2f, 0.2f);
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    var t = Vector3.Cross(o, an).normalized * w * 0.17f;
                    var bs = p + o * w * 0.42f;
                    var knee = bs + (o * 1.0f + an * 0.35f).normalized * ll * 0.55f;
                    var tip = knee + (o * 0.35f + an).normalized * ll * 0.5f; // sickle: curving up toward the tip
                    var cc = (k & 1) == 0 ? c : Tone(c, 0.9f);
                    Sheet(b, bs - t, bs + t, knee, cc);
                    if (proto) // the leaf tip forked in two
                    {
                        var fork = (tip - knee).magnitude * 0.6f;
                        Sheet(b, knee - t * 0.6f, knee + t * 0.6f, tip - t * 1.6f, cc);
                        Sheet(b, knee - t * 0.6f, knee + t * 0.6f, tip + t * 1.6f + an * fork * 0.1f, cc);
                    }
                    else Sheet(b, knee - t * 0.6f, knee + t * 0.6f, tip, cc);
                    if (fertile && k == 0 && r % 2 == 1)
                        Bead(b, Vector3.Lerp(bs, knee, 0.6f) + an * w * 0.25f, new Vector3(w * 0.36f, w * 0.22f, w * 0.36f), Vary(rng, spor, 0.07f), an, 0);
                }
            }
        }

        // Elkinsia polymorpha (mi-g; Rothwell, Scheckler & Gillespie 1989, Serbet & Rothwell 1992):
        // the oldest seed plant. Sterile fronds as the early seed ferns' (Sphenopteridium-type: a
        // rachis forking mid-frond into two lacy bipinnate arms), plus one or two fertile fronds:
        // naked axes forking dichotomously three times, every tip a small cupule of 4 spreading lobes
        // around a pale ovule. `s` = frond length.
        static void AddElkinsia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            AddSphenopteridium(b, rng, root, s, plant);
            var up = Vector3.up;
            var stalk = new Color(0.42f, 0.42f, 0.26f);
            var cup = TryColor(plant.fruit, out var fc) ? fc : new Color(0.62f, 0.56f, 0.3f);
            for (int i = 0, n = rng.NextDouble() < 0.7 ? 1 : 2; i < n; i++)
            {
                var az = Around(Turn(rng));
                var foot = root + az * 0.03f * s + up * 0.02f * s;
                var dir = (az * 0.5f + up).normalized;
                ElkFork(b, rng, foot, dir, s * 0.3f, s * 0.012f, 2, stalk, cup);
            }
        }

        static void ElkFork(Builder b, System.Random rng, Vector3 a, Vector3 dir, float len, float r, int levels, Color stalk, Color cup)
        {
            var e = a + dir * len;
            Rod(b, a, e, r, r * 0.85f, stalk, stalk, false);
            if (levels > 0)
            {
                var side = Vector3.Cross(dir, Around(Turn(rng))).normalized;
                for (int k = -1; k <= 1; k += 2)
                    ElkFork(b, rng, e, (dir + side * (k * 0.5f)).normalized, len * 0.62f, r * 0.8f, levels - 1, stalk, cup);
                return;
            }
            // the cupule: 4 lobes spreading from the tip like a little crown, the ovule inside
            var (u, v) = Across(dir);
            float c = len * 0.75f;
            for (int k = 0; k < 4; k++)
            {
                float ang = k * Mathf.PI * 0.5f;
                var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                var t = Vector3.Cross(o, dir).normalized * c * 0.22f;
                Sheet(b, e - t, e + t, e + (dir + o * 0.45f).normalized * c, Tone(cup, k % 2 == 0 ? 1f : 0.9f));
            }
            Bead(b, e + dir * c * 0.4f, new Vector3(c * 0.2f, c * 0.35f, c * 0.2f), new Color(0.82f, 0.78f, 0.55f), dir, 0);
        }

        // Sporogonites exuberans (mi-g2; Halle 1916, Early Devonian of Norway; Andersson et al.): a
        // moss-like plant of many straight, parallel, unbranched stalks up to ~5 cm tall rising from a
        // flat, thin basal sheet (the presumed gametophyte), each ending in one elongate club-shaped,
        // longitudinally ribbed capsule ~1/7 of the stalk. `r` = Moss scale.
        static void AddSporogonites(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Vary(rng, L(Color.white) * 0.9f, 0.05f);
            Thallus(b, rng, root, r * 1.1f, rng.Next(3, 5), green);
            var stalk = new Color(0.62f, 0.56f, 0.34f);
            var cap = TryColor(plant.fruit, out var fc) ? fc : new Color(0.75f, 0.48f, 0.2f);
            var lean = Around(Turn(rng)) * 0.08f;
            for (int i = 0, n = rng.Next(8, 14); i < n; i++)
            {
                var foot = root + Around(Turn(rng)) * Range(rng, 0f, 0.45f) * r + Vector3.up * 0.03f * r;
                float h = r * Range(rng, 0.8f, 1.5f);
                var dir = (up + lean + Around(Turn(rng)) * 0.06f).normalized;
                var tip = foot + dir * h;
                Rod(b, foot, tip, r * 0.016f, r * 0.012f, Vary(rng, stalk, 0.06f), stalk, false);
                float cl = h * Range(rng, 0.13f, 0.17f);
                Bead(b, tip + dir * cl * 0.5f, new Vector3(cl * 0.3f, cl * 0.55f, cl * 0.3f), Vary(rng, cap, 0.07f), dir, 0);
            }
        }

        // Spiny and toothed zosterophylls (mi-g2), `s` = Clubmoss scale. Slender leafless axes rising
        // from a creeping base, forking unequally (pseudomonopodial, K/H-branching) two or three times,
        // the sterile tips rolled into fiddlehead coils, kidney-shaped sporangia on short stalks
        // standing out from the axis below the fertile tips.
        //   kind 0 Sawdonia ornata (Hueber 1971, Gaspé/Wales): axes ~2-3 mm wide prickled all round with
        //          dense spines ~1-3 mm, sporangia scattered singly, 30-40 cm tall.
        //   kind 1 Crenaticaulis verruculosus (Banks & Davis 1969): two opposite rows of short teeth
        //          (the crenulate flanks), sporangia in two rows on one side.
        //   kind 2 Serrulacaulis furcatus (Hueber & Banks 1979): two rows of sharp teeth along the axis
        //          flanks, sporangia in two rows on the inner side of the fertile tip.
        //   kind 3 Discalis longistipa (Hao 1989, Posongchong Fm): spiny all round like Sawdonia, the
        //          sporangia on long stalks in a loose spike.
        //   kind 4 Gosslingia breconensis (Heard 1927, Edwards 1970, Senni Beds, Wales): smooth naked axes
        //          to ~5 mm wide with an axillary tubercle below each fork, kidney sporangia scattered singly
        //          (also Ventarura lyonii, Rhynie chert: smooth, H-branching, coiled tips, lateral kidney sporangia).
        //   kind 6 Bathurstia denticulata (Hueber 1972, Early Devonian, Bathurst Island): axes with two rows of
        //          tiny teeth, fertile tips a dense spike of kidney sporangia in two rows.
        //   kind 5 Eohostimella heathana (Schopf et al. 1966, Llandovery, Maine): slender, smooth, dichotomous
        //          upright axes with sparse tiny spines, some tips ending in small sporangium clusters.
        static void AddMiSpinyZoster(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var green = Color.Lerp(Vary(rng, L(Color.white) * 0.85f, 0.05f), new Color(0.42f, 0.46f, 0.24f), 0.25f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.88f, 0.6f, 0.18f);
            float a0 = Turn(rng);
            var feet = new List<Vector3>();
            for (int i = 0, nr = rng.Next(2, 4); i < nr; i++) // the creeping base, rooting along the ground
            {
                var d = Around(a0 + i * 2.1f);
                var a = root - d * s * 0.15f + Around(a0 + 1.57f) * s * (i - 1) * 0.07f + up * s * 0.005f;
                var e = a + d * s * Range(rng, 0.28f, 0.36f);
                var c = Color.Lerp(green, new Color(0.4f, 0.34f, 0.22f), 0.45f);
                Rod(b, a, e, s * 0.01f, s * 0.009f, c, c, false);
                feet.Add(Vector3.Lerp(a, e, Range(rng, 0.3f, 0.7f)));
            }
            foreach (var f in feet)
            {
                var lean = (up + Around(Turn(rng)) * Range(rng, 0.05f, 0.18f)).normalized;
                SpinyAxis(b, rng, f, lean, s * Range(rng, 0.32f, 0.44f), s * 0.016f, 2, green, spor, s, kind);
            }
        }

        static void SpinyAxis(Builder b, System.Random rng, Vector3 a, Vector3 dir, float len, float r, int depth, Color c, Color spor, float s, int kind)
        {
            var up = Vector3.up;
            var bend = (dir + Around(Turn(rng)) * 0.1f).normalized;
            var e = a + bend * len;
            Rod(b, a, e, r, r * 0.85f, c, c, false);
            var (u, v) = Across(dir);
            bool rows = kind == 1 || kind == 2 || kind == 6;
            // spines all round (Sawdonia, Discalis) or two rows of teeth along the flanks
            int ns = kind == 4 || kind == 6 ? 0 : kind == 5 ? 4 : rows ? 8 : 7;
            float spin = Turn(rng);
            for (int k = 0; k < ns; k++)
            {
                float t = (k + 0.5f) / ns;
                var at = Vector3.Lerp(a, e, t);
                Vector3 o;
                if (rows) o = (k % 2 == 0 ? u : -u);
                else { float ang = spin + k * 2.39996f; o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang); }
                float sl = kind == 5 || kind == 6 ? r * 0.9f : rows ? (kind == 1 ? r * 1.3f : r * 2f) : r * 2.6f;
                var tip = at + (o + dir * 0.5f).normalized * (r + sl);
                var w = dir * sl * (rows ? 0.45f : 0.25f);
                Sheet(b, at - w, at + w, tip, Tone(c, 0.92f));
            }
            if (depth > 0)
            {
                var side = Vector3.Cross(dir, Around(Turn(rng))).normalized;
                float k = Range(rng, 0.5f, 0.75f);
                if (kind == 4) Bead(b, e - dir * r * 1.5f + side * r * 1.2f, Vector3.one * r * 0.8f, Tone(c, 0.9f), dir, 0); // the axillary tubercle
                SpinyAxis(b, rng, e, (dir + side * k * 0.25f).normalized, len * Range(rng, 0.75f, 0.9f), r * 0.85f, depth - 1, c, spor, s, kind);
                SpinyAxis(b, rng, e, (dir - side * k * 0.6f).normalized, len * Range(rng, 0.55f, 0.7f), r * 0.8f, depth - 1, c, spor, s, kind);
                return;
            }
            if (kind == 5) // Eohostimella: straight tips, some ending in a small cluster of sporangia
            {
                if (rng.NextDouble() < 0.4)
                    for (int k = 0; k < 4; k++)
                        Bead(b, e + (dir + Around(Turn(rng)) * 0.5f).normalized * r * 2.2f, new Vector3(r * 1.3f, r * 2.2f, r * 1.3f), Vary(rng, spor, 0.08f), dir, 0);
                return;
            }
            bool fertile = rng.NextDouble() < (kind == 4 || kind == 6 ? 0.7 : 0.45);
            if (fertile)
            {
                // sporangia along the last part of the axis, each kidney-shaped on a short stalk
                var face = Vector3.Cross(dir, u).normalized; // the side the rows face (kinds 1, 2)
                for (int k = 0, n = kind == 6 ? rng.Next(5, 7) : rng.Next(3, 6); k < n; k++)
                {
                    float t = (kind == 6 ? 0.55f : 0.35f) + (kind == 6 ? 0.42f : 0.6f) * k / (n - 1f);
                    var at = Vector3.Lerp(a, e, t);
                    Vector3 o = kind == 1 || kind == 2 || kind == 6 ? (face + (k % 2 == 0 ? u : -u) * 0.7f).normalized
                                                        : Around(Turn(rng));
                    float stalk = kind == 3 ? s * 0.035f : s * 0.012f;
                    var st = at + (o + dir * 0.6f).normalized * (r + stalk);
                    Rod(b, at, st, r * 0.4f, r * 0.35f, c, c, false);
                    float sr = s * 0.016f;
                    var axis = (st - at).normalized;
                    Bead(b, st + axis * sr * 0.4f, new Vector3(sr * 1.15f, sr * 0.75f, sr * 0.45f), Vary(rng, spor, 0.08f),
                         Quaternion.LookRotation(axis, dir), 0);
                }
            }
            // the tip rolled into a coil
            var sideC = Around(Turn(rng));
            float cl = len * 0.16f;
            var p = e; var d = dir;
            for (int k = 0; k < 3; k++)
            {
                d = Quaternion.AngleAxis(70f, Vector3.Cross(d, sideC).normalized) * d;
                var q = p + d * cl * (1f - k * 0.18f);
                Rod(b, p, q, r * (0.85f - k * 0.15f), r * (0.7f - k * 0.15f), c, c, false);
                p = q;
            }
        }

        // Tingia (mi-g2; T. unita whole plant, Wang 2006, Wang et al. 2021 Rev. Palaeobot. Palynol. 294:
        // 104204; T. carbonica slabs): a noeggerathialean small tree of the Early Permian Wuda peat swamps,
        // a slender unbranched stem crowned by a rosette of arching, once-pinnate leafy shoots and long
        // cylindrical strobili. Each shoot carries four rows of linear leaves (~15 x 80 mm) toothed at the
        // tip: two rows of large ones spreading on top, two rows of small ones beneath. The strobili are
        // > 20 cm long and ~2 cm wide on ~7 cm stalks, sporophylls in whorls of 8-10. `s` = Cycad scale.
        static void AddTingia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white) * 0.85f, 0.05f);
            var bark = new Color(0.36f, 0.31f, 0.24f);
            var cone = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, bark, 0.35f) : new Color(0.6f, 0.45f, 0.26f);
            float H = s * Range(rng, 0.2f, 0.3f);
            var top = root + up * H + Around(Turn(rng)) * H * 0.05f;
            AddLimb(b, root - up * 0.01f * s, top, 0.02f * s, 0.014f * s, bark);
            float a0 = Turn(rng);
            int n = rng.Next(7, 10);
            for (int i = 0; i < n; i++)
            {
                var az = Around(a0 + i * Mathf.PI * 2f / n + Range(rng, -0.15f, 0.15f));
                float rise = Range(rng, 0.25f, 0.7f), len = s * Range(rng, 0.14f, 0.18f);
                var d0 = (az * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                // the shoot arches out and down: 3 segments
                var pts = new Vector3[4];
                pts[0] = top;
                var d = d0;
                for (int k = 1; k < 4; k++)
                {
                    d = (d - up * 0.28f).normalized;
                    pts[k] = pts[k - 1] + d * len / 3f;
                }
                for (int k = 0; k < 3; k++) Rod(b, pts[k], pts[k + 1], s * 0.004f, s * 0.003f, Tone(leaf, 0.8f), leaf, false);
                var side = Vector3.Cross(up, az).normalized;
                for (int j = 0; j < 6; j++)
                {
                    float t = 0.12f + 0.85f * j / 5f;
                    int seg = Mathf.Min(2, (int)(t * 3f));
                    var at = Vector3.Lerp(pts[seg], pts[seg + 1], t * 3f - seg);
                    var along = (pts[seg + 1] - pts[seg]).normalized;
                    float ll = s * 0.05f * Mathf.Lerp(1f, 0.6f, t);
                    for (int k = -1; k <= 1; k += 2)
                    {
                        // the large upper leaves, spread flat and a little forward
                        Blade(b, at, side * k + along * 0.5f + up * 0.15f, ll, s * 0.011f, ll * 0.1f, Vary(rng, leaf, 0.05f), LeafCut.Strap);
                        // the small lower leaves, angled down
                        Sliver(b, at, at + (side * k * 0.7f + along * 0.5f - up * 0.5f).normalized * ll * 0.45f, s * 0.006f, Tone(leaf, 0.85f));
                    }
                }
            }
            for (int i = 0, m = rng.Next(2, 5); i < m; i++)
            {
                var az = Around(Turn(rng));
                var st = top + (az * 0.5f + up).normalized * s * 0.025f;
                AddLimb(b, top, st, 0.003f * s, 0.003f * s, bark);
                var dir = (az * 0.25f + up).normalized;
                float cl = s * Range(rng, 0.07f, 0.09f), cr = s * 0.007f;
                var (u, v) = Across(dir);
                AddLimb(b, st, st + dir * cl, cr * 0.9f, cr * 0.7f, Tone(cone, 0.85f));
                for (int k = 0; k < 4; k++) // whorls of sporophylls: rings standing out of the cylinder
                    Bead(b, st + dir * cl * (k + 0.5f) / 4f, new Vector3(cr * 1.15f, cl / 14f, cr * 1.15f), Tone(cone, k % 2 == 0 ? 1f : 0.9f), dir, 0);
            }
        }

        // Psygmophyllum (mi-g2; P. expansum, P. cuneifolium, Naugolnykh 2007 Paleont. J. 41: 815; Permian
        // Angara and North China): known mostly from its leaves - broad fans, wedge-shaped at the base,
        // deeply cut into a few narrow wedge lobes with fine fanning veins, like a deeply split ginkgo
        // leaf, on a short stalk. Drawn (habit inferred, as for the ginkgophyte reconstructions) as a
        // low woody shrub of a few rising shoots with fan leaves set spirally along them. `s` = Shrub scale.
        static void AddPsygmophyllum(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white) * 0.85f, 0.05f);
            var bark = new Color(0.38f, 0.32f, 0.24f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                float tilt = Range(rng, 0.2f, 0.6f);
                var az = Around(a0 + i * 2.39996f);
                var dir = (up * Mathf.Cos(tilt) + az * Mathf.Sin(tilt)).normalized;
                float len = s * Range(rng, 0.3f, 0.42f);
                var mid = root + az * s * 0.02f + dir * len * 0.5f + Around(Turn(rng)) * len * 0.05f;
                var tip = mid + (dir + up * 0.3f).normalized * len * 0.5f;
                Rod(b, root + az * s * 0.02f, mid, s * 0.009f, s * 0.007f, bark, bark, false);
                Rod(b, mid, tip, s * 0.007f, s * 0.004f, bark, bark, false);
                int nl = rng.Next(8, 11);
                for (int k = 0; k < nl; k++)
                {
                    float t = 0.2f + 0.8f * k / (nl - 1f);
                    var at = t < 0.5f ? Vector3.Lerp(root, mid, t * 2f) : Vector3.Lerp(mid, tip, t * 2f - 1f);
                    var out_ = Around(Turn(rng) + k * 2.39996f);
                    var ldir = (out_ + up * Range(rng, 0.3f, 0.8f)).normalized;
                    PsygmoLeaf(b, rng, at, ldir, s * Range(rng, 0.1f, 0.13f), Vary(rng, leaf, 0.06f));
                }
            }
        }

        // One fan leaf from `at` along `dir`: a short stalk, then 4-7 narrow wedge lobes spread over ~110°
        static void PsygmoLeaf(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, Color c)
        {
            var side = Vector3.Cross(Vector3.up, dir);
            side = side.sqrMagnitude < 1e-4f ? Vector3.right : side.normalized;
            var face = Vector3.Cross(dir, side).normalized;
            if (face.y < 0f) face = -face;
            var foot = at + dir * len * 0.25f;
            Sliver(b, at, foot, len * 0.05f, Tone(c, 0.85f));
            int lobes = rng.Next(4, 7);
            float spread = Range(rng, 1.6f, 2.1f);
            for (int k = 0; k < lobes; k++)
            {
                float t = lobes > 1 ? k / (lobes - 1f) - 0.5f : 0f;
                float a = t * spread;
                var d = (dir * Mathf.Cos(a) + side * Mathf.Sin(a) - face * 0.15f * Mathf.Abs(t)).normalized;
                float l = len * 0.75f * Range(rng, 0.85f, 1.05f);
                var w = Vector3.Cross(face, d).normalized * l * spread / lobes * 0.45f;
                var tip = foot + d * l;
                var col = Tone(c, Range(rng, 0.94f, 1.05f));
                Sheet(b, foot, tip - w, tip + w, col); // a narrow wedge, broad and squarish at its end
                Sheet(b, tip - w, tip + d * l * 0.06f, tip + w, col);
            }
        }

        // Lobatannularia (mi-g2; L. sinensis, L. ensifolia, L. linjiaensis slabs; Kawasaki 1927, Halle
        // 1927; Permian-Triassic Cathaysia): calamitalean shoots whose branches lie in one plane, each
        // node of a branch with a flat whorl of linear leaves split into two lobes, one either side of the
        // branch, fanning like a split wheel (the leaves facing the branch tip shorter). Drawn as a clump of
        // 2-3 jointed upright stems with opposite branches in one plane at the upper nodes, a lobed leaf
        // whorl at each branch node and at the stem nodes, a slender cone on some tips. `s` = Horsetail scale.
        static void AddLobatannularia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white) * 0.85f, 0.05f);
            var stem = Tone(leaf, 0.82f);
            var joint = Tone(leaf, 0.55f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.7f, 0.32f);
            for (int i = 0, n = rng.Next(2, 4); i < n; i++)
            {
                var foot = root + Around(Turn(rng)) * Range(rng, 0f, 0.25f) * s;
                float H = s * Range(rng, 0.6f, 0.85f);
                var lean = (up + Around(Turn(rng)) * 0.08f).normalized;
                float plane = Turn(rng);
                const int nodes = 5;
                var prev = foot;
                for (int k = 1; k <= nodes; k++)
                {
                    var at = foot + lean * H * k / nodes;
                    Rod(b, prev, at, s * Mathf.Lerp(0.018f, 0.01f, k / (float)nodes), s * Mathf.Lerp(0.016f, 0.009f, k / (float)nodes), stem, joint, true);
                    prev = at;
                    if (k >= 3 && k < nodes)
                        for (int sg = -1; sg <= 1; sg += 2)
                        {
                            var bd = (Around(plane + (sg < 0 ? Mathf.PI : 0f) + (k % 2) * 0.35f) + up * 0.45f).normalized;
                            float bl = s * Mathf.Lerp(0.3f, 0.2f, (k - 3) / 2f);
                            var b1 = at + bd * bl * 0.4f;
                            var b2 = b1 + (bd + up * 0.15f).normalized * bl * 0.35f;
                            var b3 = b2 + (bd + up * 0.3f).normalized * bl * 0.25f;
                            Rod(b, at, b1, s * 0.007f, s * 0.006f, stem, joint, false);
                            Rod(b, b1, b3, s * 0.006f, s * 0.004f, stem, joint, false);
                            LobedWhorl(b, rng, b1, bd, s * 0.11f, leaf);
                            LobedWhorl(b, rng, b2, bd, s * 0.09f, leaf);
                            LobedWhorl(b, rng, b3, bd, s * 0.07f, leaf);
                        }
                    
                }
                if (rng.NextDouble() < 0.5) Strobilus(b, rng, prev, lean, s * 0.1f, s * 0.018f, Vary(rng, cone, 0.08f));
                else LobedWhorl(b, rng, prev, Around(plane), s * 0.05f, leaf);
            }
        }

        // A flat, two-lobed leaf whorl at `at` round a branch running along `dir`: linear leaves fanning to
        // either side, the ones turned toward the branch tip shorter
        static void LobedWhorl(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, Color c)
        {
            var up = Vector3.up;
            var fwd = new Vector3(dir.x, 0f, dir.z);
            fwd = fwd.sqrMagnitude < 1e-6f ? Vector3.forward : fwd.normalized;
            var side = Vector3.Cross(up, fwd);
            for (int sg = -1; sg <= 1; sg += 2)
                for (int k = 0; k < 6; k++)
                {
                    float a = Mathf.Lerp(-1.1f, 1.1f, k / 5f); // across the lobe, from the base side to the tip side
                    var d = (side * sg * Mathf.Cos(a) + fwd * Mathf.Sin(a)).normalized;
                    float l = len * Mathf.Lerp(1f, 0.6f, Mathf.Clamp01(a / 1.1f)) * Range(rng, 0.9f, 1.05f);
                    var w = Vector3.Cross(up, d) * len * 0.07f;
                    Sheet(b, at + w, at - w, at + d * l + up * l * 0.05f, Tone(c, Range(rng, 0.94f, 1.05f)));
                }
        }

        // Taeniocrada (mi-g2; T. decheniana, Kräusel & Weyland 1930, Early Devonian Rhineland): a plant of
        // shallow water with flat, ribbon-like axes several mm to ~2 cm wide, each with a darker central
        // strand, forking dichotomously, partly floating and partly rising out of the water, the upper
        // ribbons ending in loose clusters of elongate sporangia on short branches. `s` = Reed scale.
        static void AddTaeniocrada(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Vary(rng, L(Color.white) * 0.85f, 0.05f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.62f, 0.2f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(3, 5); i < n; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                bool rising = i % 3 != 2;
                float tilt = rising ? Range(rng, 0.05f, 0.3f) : Range(rng, 1.25f, 1.45f); // some lie on the water
                var dir = (up * Mathf.Cos(tilt) + az * Mathf.Sin(tilt)).normalized;
                Ribbon(b, rng, root + az * s * 0.01f, dir, s * Range(rng, 0.08f, 0.11f), s * 0.024f, 2, green, spor, s);
            }
        }

        static void Ribbon(Builder b, System.Random rng, Vector3 a, Vector3 dir, float len, float w, int depth, Color c, Color spor, float s)
        {
            var up = Vector3.up;
            var e = a + (dir + Around(Turn(rng)) * 0.08f).normalized * len;
            var flat = Vector3.Cross(dir, up);
            if (flat.sqrMagnitude < 1e-4f) flat = Vector3.right;
            flat = Quaternion.AngleAxis(Range(rng, -40f, 40f), dir) * flat.normalized; // ribbons twist a little
            var w0 = flat * w * 0.5f; var w1 = flat * w * 0.42f;
            Sheet(b, a - w0, a + w0, e + w1, c);
            Sheet(b, a - w0, e + w1, e - w1, Tone(c, 0.95f));
            if (depth > 0)
            {
                float k = Range(rng, 0.3f, 0.5f);
                var side = flat.normalized;
                Ribbon(b, rng, e, (dir + side * k).normalized, len * 0.9f, w * 0.84f, depth - 1, c, spor, s);
                Ribbon(b, rng, e, (dir - side * k).normalized, len * 0.9f, w * 0.84f, depth - 1, c, spor, s);
                return;
            }
            if (dir.y > 0.5f && rng.NextDouble() < 0.6) // a fertile tip: a loose cluster of elongate sporangia
                for (int j = 0; j < 4; j++)
                {
                    var d = (dir + Around(Turn(rng)) * 0.7f).normalized;
                    var st = e + d * s * 0.012f;
                    Sliver(b, e, st, w * 0.25f, Tone(c, 0.9f));
                    Bead(b, st + d * s * 0.008f, new Vector3(s * 0.004f, s * 0.009f, s * 0.004f), Vary(rng, spor, 0.08f), d, 0);
                }
        }

        // Whorled early sphenopsids and iridopterids (mi-g2), `s` = Horsetail scale.
        //   kind 0 Eviostachya hoegii (Stockmans 1948, Givetian Belgium; Leclercq 1957): upright jointed axes
        //          with whorls of 3 slender, repeatedly forked branchlets at the nodes, terminal cones whose
        //          whorled sporangiophores make them look ringed.
        //   kind 1 Iridopteris eriensis (Arnold 1940; Stein 1982, Givetian New York): upright axes with whorls
        //          of 4-5 slender ultimate appendages that fork once or twice, curled at the tips; no cones.
        //   kind 2 Trizygia speciosa (Royle 1839; Permian Gondwana/Cathaysia sphenophyll): slender, jointed,
        //          scrambling stems with flat whorls of 6 wedge leaves in three unequal pairs (two big, two
        //          middle, two small), like a three-armed propeller.
        static void AddMiWhorledSphen(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white) * 0.85f, 0.05f);
            var stem = Tone(leaf, 0.82f);
            var joint = Tone(leaf, 0.55f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.7f, 0.32f);
            for (int i = 0, n = rng.Next(kind == 2 ? 3 : 2, kind == 2 ? 5 : 4); i < n; i++)
            {
                var foot = root + Around(Turn(rng)) * Range(rng, 0f, 0.22f) * s;
                float H = s * Range(rng, 0.55f, 0.8f) * (kind == 2 ? 0.85f : 1f);
                float tilt = kind == 2 ? Range(rng, 0.5f, 1f) : Range(rng, 0f, 0.15f); // trizygia leans and scrambles
                var lean = (up * Mathf.Cos(tilt) + Around(Turn(rng)) * Mathf.Sin(tilt)).normalized;
                int nodes = kind == 2 ? 6 : kind == 0 ? 4 : 5;
                var prev = foot; var d = lean;
                float spin = Turn(rng);
                for (int k = 1; k <= nodes; k++)
                {
                    if (kind == 2) d = (d - up * 0.06f + Around(Turn(rng)) * 0.06f).normalized; // the arching stem
                    var at = prev + d * H / nodes;
                    Rod(b, prev, at, s * Mathf.Lerp(0.014f, 0.008f, k / (float)nodes), s * Mathf.Lerp(0.013f, 0.007f, k / (float)nodes), stem, joint, true);
                    prev = at;
                    if (k == nodes && kind == 0) break;
                    float wl = s * Mathf.Lerp(0.16f, 0.09f, k / (float)nodes) * (kind == 1 ? 1.3f : 1f);
                    if (kind == 2)
                    {
                        // three pairs of wedge leaves, flat, big - middle - small
                        float t0 = spin + k * 0.5f;
                        for (int j = 0; j < 6; j++)
                        {
                            float ang = t0 + (j / 2) * 2.094f + (j % 2 == 0 ? -0.25f : 0.25f);
                            float ll = s * 0.1f * (j / 2 == 0 ? 1f : j / 2 == 1 ? 0.75f : 0.5f);
                            var ld = (Around(ang) + up * 0.15f).normalized;
                            var side = Vector3.Cross(up, ld) * ll * 0.32f;
                            var tip = at + ld * ll;
                            Sheet(b, at, tip + side, tip - side, Tone(leaf, Range(rng, 0.95f, 1.05f)));
                        }
                        continue;
                    }
                    int nb = kind == 0 ? 3 : 4;
                    for (int j = 0; j < nb; j++)
                    {
                        var bd = (Around(spin + k * 0.6f + j * Mathf.PI * 2f / nb) + up * 0.9f).normalized;
                        var m1 = at + bd * wl * 0.45f;
                        Sliver(b, at, m1, s * 0.018f, leaf);
                        var side = Vector3.Cross(bd, up).normalized;
                        for (int f = -1; f <= 1; f += 2) // forking once (twice in Eviostachya), the tips curling in Iridopteris
                        {
                            var fd = (bd + side * f * 0.45f).normalized;
                            var m2 = m1 + fd * wl * 0.35f;
                            Sliver(b, m1, m2, s * 0.014f, leaf);
                            if (kind == 0)
                                for (int g = -1; g <= 1; g += 2)
                                    Sliver(b, m2, m2 + (fd + side * g * 0.4f + up * 0.2f).normalized * wl * 0.25f, s * 0.011f, leaf);
                            else
                                Sliver(b, m2, m2 + (fd - up * 0.7f).normalized * wl * 0.22f, s * 0.011f, Tone(leaf, 0.9f));
                        }
                    }
                }
                if (kind == 0) // the terminal cone, ringed by its whorled sporangiophores
                {
                    var c = Vary(rng, cone, 0.08f);
                    AddLimb(b, prev, prev + lean * s * 0.12f, s * 0.018f, s * 0.012f, Tone(c, 0.85f));
                    for (int k = 0; k < 4; k++)
                        Bead(b, prev + lean * s * 0.12f * (k + 0.5f) / 4f, new Vector3(s * 0.024f, s * 0.01f, s * 0.024f), Tone(c, k % 2 == 0 ? 1f : 0.9f), lean, 0);
                }
            }
        }

        // Floating aquatics of the WaterLily form drawn by id (mi-g2). The form's shared drawing
        // (AddWaterLilies) colours its flowers with the plant's tint, which for these is a leaf green, so
        // their flowers came out green with dark sepals; here each uses its blossom colour and its own habit.
        //   kind 0 Monetianthus mirus (Friis et al. 2009) and kind 1 Microvictoria svitkoana (Gandolfo et al.
        //          2004): known only from tiny charcoalified flowers; drawn as notched floating pads (inferred
        //          from living Nymphaeales; Microvictoria's pads with Victoria's upturned rim) with cream
        //          many-tepalled flowers.
        //   kind 2 Pluricarpellatia peltata (Mohr et al. 2008, Crato Fm): Cabombaceae with round peltate floating
        //          leaves (stalk at the centre, no notch) and small six-tepalled flowers held just above the water.
        //   kind 3 Cobbania corrugata (Stockey et al. 2007, Dinosaur Park Fm): Pistia-like floating rosettes of
        //          ribbed, wrinkled obovate leaves joined by runners.
        //   kind 4 water hyacinth (Pontederia crassipes): rosettes of glossy round leaves on swollen spongy
        //          stalks, and spikes of lilac flowers with a yellow-spotted upper lobe.
        static void AddMiFloater(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var bloom = TryColor(plant.blossom, out var bc) ? bc : new Color(0.97f, 0.94f, 0.9f);
            var green = Vary(rng, L(new Color(0.3f, 0.55f, 0.28f)), 0.06f);
            if (kind <= 1)
            {
                for (int i = rng.Next(4, 7); i > 0; i--)
                {
                    var c = root + new Vector3(Range(rng, -0.055f, 0.055f), 0.004f, Range(rng, -0.055f, 0.055f)) * size;
                    float r = Range(rng, 0.02f, 0.032f) * size;
                    MiLilyPad(b, rng, c, r, Shade(rng, new Color(0.24f, 0.5f, 0.24f), 0.08f));
                    if (kind == 1) // Victoria-like: the rim turned up
                        for (int k = 0; k < 14; k++)
                        {
                            var d0 = Around(k * Mathf.PI / 7f); var d1 = Around((k + 1) * Mathf.PI / 7f);
                            Sheet(b, c + d0 * r, c + d1 * r, c + d0 * r * 1.04f + up * r * 0.12f, new Color(0.45f, 0.3f, 0.25f));
                        }
                }
                for (int i = rng.Next(1, 3); i > 0; i--)
                {
                    var c = root + new Vector3(Range(rng, -0.04f, 0.04f), 0.01f, Range(rng, -0.04f, 0.04f)) * size;
                    MiLilyFlower(b, rng, c, Range(rng, 0.016f, 0.022f) * size, bloom);
                }
                return;
            }
            if (kind == 2)
            {
                for (int i = rng.Next(5, 8); i > 0; i--) // round shields, the stalk joined at the centre
                {
                    var c = root + new Vector3(Range(rng, -0.05f, 0.05f), 0.004f, Range(rng, -0.05f, 0.05f)) * size;
                    float r = Range(rng, 0.014f, 0.022f) * size;
                    var pad = Shade(rng, new Color(0.26f, 0.5f, 0.25f), 0.08f);
                    for (int k = 0; k < 12; k++)
                        b.AddTri(c + up * r * 0.04f, c + Around((k + 1) * Mathf.PI / 6f) * r, c + Around(k * Mathf.PI / 6f) * r, Tone(pad, k % 2 == 0 ? 1f : 0.96f), c - up);
                    Bead(b, c + up * r * 0.05f, new Vector3(r * 0.08f, r * 0.03f, r * 0.08f), Tone(pad, 0.7f), up, 0); // the peltate stalk scar
                }
                for (int i = rng.Next(2, 4); i > 0; i--)
                {
                    var c = root + new Vector3(Range(rng, -0.04f, 0.04f), 0.02f, Range(rng, -0.04f, 0.04f)) * size;
                    Rod(b, c - up * 0.016f * size, c, 0.0015f * size, 0.0012f * size, green, green, false);
                    float pr = 0.008f * size, turn = Turn(rng);
                    for (int k = 0; k < 6; k++)
                    {
                        var d = (Around(turn + k * Mathf.PI / 3f) + up * 0.5f).normalized;
                        var w = Vector3.Cross(up, d).normalized * pr * 0.35f;
                        Sheet(b, c, c + d * pr * 0.6f + w, c + d * pr, Vary(rng, bloom, 0.05f));
                        Sheet(b, c, c + d * pr, c + d * pr * 0.6f - w, Vary(rng, bloom, 0.05f));
                    }
                    Bead(b, c + up * pr * 0.2f, Vector3.one * pr * 0.25f, new Color(0.95f, 0.85f, 0.4f), up, 0);
                }
                return;
            }
            // kinds 3, 4: floating rosettes
            var light = kind == 3 ? Vary(rng, L(new Color(0.48f, 0.66f, 0.36f)), 0.05f) : Vary(rng, L(new Color(0.24f, 0.5f, 0.22f)), 0.05f);
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                var c = root + new Vector3(Range(rng, -0.05f, 0.05f), 0.004f, Range(rng, -0.05f, 0.05f)) * size;
                float rs = Range(rng, 0.7f, 1.1f);
                float turn = Turn(rng);
                int nl = kind == 3 ? rng.Next(7, 11) : rng.Next(5, 8);
                for (int k = 0; k < nl; k++)
                {
                    float rise = kind == 3 ? Range(rng, 0.35f, 0.7f) : Range(rng, 0.6f, 1.0f);
                    var d = (Around(turn + k * 2.39996f) * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                    if (kind == 3) // Pistia-like: wedge-based, broad-tipped, ribbed leaves
                        Blade(b, c, d, 0.03f * size * rs, 0.016f * size * rs, 0.002f * size, Vary(rng, light, 0.06f), LeafCut.Obovate, true);
                    else
                    {
                        // a swollen spongy stalk, then a round glossy blade
                        var bulb = c + d * 0.012f * size * rs;
                        Bead(b, Vector3.Lerp(c, bulb, 0.55f), new Vector3(0.004f, 0.008f, 0.004f) * size * rs, Tone(light, 1.1f), d, 0);
                        Blade(b, bulb, (d + up * 0.3f).normalized, 0.022f * size * rs, 0.02f * size * rs, 0.002f * size, Vary(rng, light, 0.05f), LeafCut.Ovate);
                    }
                }
                if (kind == 4 && rng.NextDouble() < 0.6) // a spike of lilac flowers
                {
                    var top = c + up * 0.05f * size * rs;
                    Rod(b, c, top, 0.002f * size, 0.0016f * size, light, light, false);
                    for (int k = 0; k < 6; k++)
                    {
                        var at = Vector3.Lerp(c, top, 0.55f + 0.45f * k / 5f);
                        var d = (Around(turn + k * 2.1f) + up * 0.3f).normalized;
                        float pr = 0.009f * size;
                        var (u, v) = Across(d);
                        for (int j = 0; j < 6; j++)
                        {
                            var o = (u * Mathf.Cos(j * 1.047f) + v * Mathf.Sin(j * 1.047f));
                            var w = Vector3.Cross(d, o).normalized * pr * 0.3f;
                            Sheet(b, at, at + o * pr * 0.6f + d * pr * 0.2f + w, at + o * pr + d * pr * 0.25f, Vary(rng, bloom, 0.05f));
                        }
                        Bead(b, at + d * pr * 0.25f, Vector3.one * pr * 0.15f, new Color(0.98f, 0.82f, 0.2f), d, 0);
                    }
                }
            }
        }

        // Leafy bryophytes (mi-g2), drawn as real leafy shoots instead of the Moss/Leafy blobs. `r` = Moss scale.
        //   kind 0 Muscites bertrandii (Lignier 1914, Carboniferous, France): a turf of upright moss shoots with
        //          spirally set narrow lance leaves (Polytrichum/Bryum-like).
        //   kind 1 Hepaticites kidstonii (Walton 1925, Carboniferous, England): a leafy liverwort, prostrate,
        //          flattened branching shoots with two rows of rounded overlapping leaves, pressed to the ground.
        //   kind 2 Protosphagnum nervatum (Neuburg 1960, Permian, Russia): Sphagnum-like; inferred peat-moss
        //          habit, crowded upright pale shoots each topped by a head (capitulum) of short spreading branches.
        //   kind 3 Naiadita lanceolata (Buckman 1850; Harris 1938, Late Triassic, England): a small aquatic
        //          liverwort of upright unbranched shoots ~1-2 cm with three ranks of lance leaves, some tipped with
        //          a gemma cup or a stalked capsule.
        static void AddMiLeafyMoss(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white) * 0.85f, 0.05f);
            var dark = Tone(leaf, 0.7f);
            var cap = TryColor(plant.fruit, out var fc) ? fc : new Color(0.65f, 0.35f, 0.18f);
            if (kind == 1)
            {
                float a0 = Turn(rng);
                for (int i = 0, n = rng.Next(7, 10); i < n; i++)
                {
                    var d = Around(a0 + i * 2.39996f);
                    var p = root + d * r * Range(rng, 0f, 0.2f) + up * r * 0.02f;
                    for (int k = 0, m = rng.Next(5, 8); k < m; k++) // a creeping shoot, wandering a little, leaves in two rows
                    {
                        d = (d + Around(Turn(rng)) * 0.25f).normalized;
                        var q = p + d * r * 0.11f;
                        Sliver(b, p, q, r * 0.03f, dark);
                        var side = Vector3.Cross(up, d);
                        for (int sg = -1; sg <= 1; sg += 2)
                        {
                            var at = Vector3.Lerp(p, q, 0.5f);
                            var tip = at + (side * sg + d * 0.5f).normalized * r * 0.13f + up * r * 0.015f;
                            var w = d * r * 0.065f;
                            Sheet(b, at - w, at + w, tip, Tone(leaf, Range(rng, 0.92f, 1.06f)));
                        }
                        if (k == 2 && rng.NextDouble() < 0.5) // a side branch
                        {
                            var bd = (d + Vector3.Cross(up, d) * (rng.NextDouble() < 0.5 ? 1f : -1f)).normalized;
                            var bq = q + bd * r * 0.2f;
                            Sliver(b, q, bq, r * 0.025f, dark);
                            var bs = Vector3.Cross(up, bd);
                            for (int sg = -1; sg <= 1; sg += 2)
                                Sheet(b, q, bq, Vector3.Lerp(q, bq, 0.5f) + bs * sg * r * 0.07f + up * r * 0.01f, leaf);
                        }
                        p = q;
                    }
                }
                return;
            }
            int shoots = kind == 3 ? rng.Next(16, 22) : rng.Next(30, 40);
            for (int i = 0; i < shoots; i++)
            {
                var foot = root + Around(Turn(rng)) * r * Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.5f;
                float h = r * (kind == 2 ? Range(rng, 0.25f, 0.4f) : kind == 3 ? Range(rng, 0.25f, 0.45f) : Range(rng, 0.2f, 0.38f));
                var dir = (up + Around(Turn(rng)) * 0.15f).normalized;
                var top = foot + dir * h;
                Rod(b, foot, top, r * 0.014f, r * 0.01f, dark, dark, false);
                int nl = kind == 2 ? 3 : 6;
                float spin = Turn(rng);
                for (int k = 0; k < nl; k++) // leaves up the shoot, spiralling
                {
                    float t = 0.2f + 0.75f * k / (nl - 1f);
                    var at = Vector3.Lerp(foot, top, t);
                    var o = Around(spin + k * 2.4f);
                    var tip = at + (o * (kind == 0 ? 0.8f : 1f) + dir * (kind == 3 ? 0.9f : 0.6f)).normalized * r * (kind == 3 ? 0.13f : 0.12f);
                    var w = Vector3.Cross(o, up) * r * (kind == 3 ? 0.035f : 0.03f);
                    Sheet(b, at - w, at + w, tip, Tone(leaf, Mathf.Lerp(0.85f, 1.05f, t)));
                }
                if (kind == 2) // the capitulum: a tuft of short spreading branches
                    for (int k = 0; k < 5; k++)
                    {
                        var o = Around(spin + k * 1.2566f);
                        Sliver(b, top, top + (o + up * 0.3f).normalized * r * 0.11f, r * 0.05f, Tone(leaf, 1.08f));
                    }
                else if (kind == 3 && rng.NextDouble() < 0.3) // a gemma cup or a stalked capsule
                {
                    if (rng.NextDouble() < 0.5)
                        for (int k = 0; k < 5; k++)
                        {
                            var o = Around(spin + k * 1.2566f);
                            Sheet(b, top, top + o * r * 0.035f + up * r * 0.04f, top + Around(spin + (k + 1) * 1.2566f) * r * 0.035f + up * r * 0.04f, Tone(leaf, 1.1f));
                        }
                    else
                    {
                        var st = top + up * r * 0.25f;
                        Rod(b, top, st, r * 0.008f, r * 0.007f, new Color(0.8f, 0.78f, 0.6f), leaf, false);
                        Bead(b, st, Vector3.one * r * 0.035f, Vary(rng, cap, 0.08f), up, 0);
                    }
                }
                else if (kind == 0 && rng.NextDouble() < 0.2) // now and then a capsule on a long seta
                {
                    var st = top + (up + Around(Turn(rng)) * 0.15f).normalized * r * 0.45f;
                    Rod(b, top, st, r * 0.007f, r * 0.006f, new Color(0.6f, 0.35f, 0.2f), leaf, false);
                    Bead(b, st, new Vector3(r * 0.03f, r * 0.06f, r * 0.03f), Vary(rng, cap, 0.08f), (st - top).normalized, 0);
                }
            }
        }

        // Small Carboniferous lycopsids (mi-g2), `s` = Clubmoss scale.
        //   kind 0 Polysporia mirabilis / Chaloneria cormosa (Pigg & Rothwell 1983, DiMichele et al. 1979): squat
        //          unbranched upright stems on a cormose base, clothed in long narrow leaves, with fertile zones of
        //          sporophylls along the upper stem; quillwort-like.
        //   kind 1 Paurodendron fraipontii (Phillips & Leisman 1966): Selaginella-like, a few cm tall, slender forking
        //          leafy stems on a tiny rhizomorph.
        //   kind 2 Oxroadia gracilis (Alvin 1965; Bateman 1992): slender forking leafy stems some tens of cm long,
        //          small cones at the branch tips.
        static void MiLeafyAxis(Builder b, System.Random rng, Vector3 a, Vector3 c, float r, float ll, int rings, Color stem, Color leaf)
        {
            Rod(b, a, c, r, r * 0.8f, stem, stem, false);
            var d = (c - a).normalized; var (u, v) = Across(d); float spin = Turn(rng);
            for (int k = 0; k < rings; k++)
            {
                var at = Vector3.Lerp(a, c, (k + 0.5f) / rings);
                for (int j = 0; j < 2; j++)
                {
                    float ang = spin + k * 1.57f + j * 3.1416f;
                    var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                    Sliver(b, at, at + (o * 0.7f + d * 0.75f).normalized * ll, ll * 0.22f, Vary(rng, leaf, 0.06f));
                }
            }
        }

        static void MiLycoFork(Builder b, System.Random rng, Vector3 p, Vector3 d, float len, int depth, float s, Color stem, Color leaf, Color cone, bool cones)
        {
            var q = p + d * len;
            MiLeafyAxis(b, rng, p, q, s * 0.008f, s * 0.05f, 3, stem, leaf);
            if (depth == 0)
            {
                if (cones && rng.NextDouble() < 0.6)
                    AddLimb(b, q, q + (d + Vector3.up * 2f).normalized * s * 0.08f, s * 0.016f, s * 0.012f, Vary(rng, cone, 0.06f)); // cones stand upright
                return;
            }
            var side = Vector3.Cross(d, Vector3.up); if (side.sqrMagnitude < 1e-4f) side = Vector3.right; side.Normalize();
            side = Quaternion.AngleAxis(Range(rng, 0f, 360f), d) * side;
            float sp = Range(rng, 0.35f, 0.55f);
            float lift = cones ? -0.05f : 0.2f; // Oxroadia sprawls; Paurodendron rises
            MiLycoFork(b, rng, q, (d + side * sp + Vector3.up * lift).normalized, len * 0.85f, depth - 1, s, stem, leaf, cone, cones);
            MiLycoFork(b, rng, q, (d - side * sp + Vector3.up * lift).normalized, len * 0.85f, depth - 1, s, stem, leaf, cone, cones);
        }

        static void AddMiSmallLycopsid(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white) * 0.9f, 0.05f);
            var stem = Tone(leaf, 0.65f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.75f, 0.62f, 0.3f);
            if (kind == 0)
            {
                for (int i = rng.Next(2, 5); i > 0; i--)
                {
                    var foot = root + Around(Turn(rng)) * s * Range(rng, 0f, 0.25f);
                    float h = s * Range(rng, 0.35f, 0.55f);
                    var dir = (up + Around(Turn(rng)) * 0.08f).normalized;
                    Bead(b, foot + up * s * 0.03f, new Vector3(s * 0.06f, s * 0.04f, s * 0.06f), stem, up, 0); // the cormose base
                    var top = foot + dir * h;
                    MiLeafyAxis(b, rng, foot + up * s * 0.04f, Vector3.Lerp(foot, top, 0.5f), s * 0.03f, s * 0.12f, 6, stem, leaf);
                    // a fertile zone of sporophylls, then more leaves, then a tuft at the top
                    AddLimb(b, Vector3.Lerp(foot, top, 0.5f), Vector3.Lerp(foot, top, 0.72f), s * 0.042f, s * 0.04f, Vary(rng, Color.Lerp(cone, leaf, 0.45f), 0.06f));
                    MiLeafyAxis(b, rng, Vector3.Lerp(foot, top, 0.72f), top, s * 0.026f, s * 0.13f, 4, stem, leaf);
                    for (int k = 0; k < 7; k++)
                    {
                        var o = Around(Turn(rng));
                        Sliver(b, top, top + (o * 0.5f + up).normalized * s * 0.16f, s * 0.025f, Vary(rng, leaf, 0.06f));
                    }
                }
                return;
            }
            int n = kind == 1 ? rng.Next(3, 5) : 2;
            for (int i = 0; i < n; i++)
            {
                var foot = root + Around(Turn(rng)) * s * Range(rng, 0f, 0.3f);
                // the rhizomorph: a few short forking rootlets
                for (int k = 0; k < 3; k++)
                    Sliver(b, foot, foot + Around(Turn(rng)) * s * 0.06f - up * s * 0.005f, s * 0.006f, stem);
                var d = kind == 1 ? (up + Around(Turn(rng)) * 0.35f).normalized : (up * 0.35f + Around(Turn(rng))).normalized; // Oxroadia: low, spreading axes
                MiLycoFork(b, rng, foot, d, s * (kind == 1 ? 0.09f : 0.16f), kind == 1 ? 2 : 3, s, stem, leaf, cone, kind == 2);
            }
        }

        // Runcaria heinzelinii (mi-g2; Gerrienne et al. 2004 Science 306: 856, Gerrienne et al.
        // 2005 Carnets de Géologie): only the fertile parts are known - short, repeatedly forked
        // naked axes ending in cupules. Each cupule is a ring of ~4 segments split into narrow
        // halves, standing round a preovule ~5 mm long: a fringe of ~16 thread-like integument
        // lobes free to the base around the megasporangium, whose slender tubular extension sticks
        // out above them. The vegetative plant is unknown; drawn (inferred) as a low clump of leafless,
        // dichotomously forked green axes, like the trimerophyte/aneurophyte progymnosperms of its
        // time, the upper forks ending in clusters of these crowned cupules. `s` = Shrub scale.
        static void AddRuncaria(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var axis = Vary(rng, L(Color.white) * 0.9f, 0.05f);
            var cup = TryColor(plant.fruit, out var fc) ? fc : new Color(0.78f, 0.56f, 0.22f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(3, 5); i < n; i++)
            {
                float tilt = Range(rng, 0.12f, 0.45f);
                var az = Around(a0 + i * 2.39996f + Range(rng, -0.25f, 0.25f));
                var dir = (up * Mathf.Cos(tilt) + az * Mathf.Sin(tilt)).normalized;
                RuncAxis(b, rng, root + az * s * 0.025f, dir, s * Range(rng, 0.26f, 0.34f), s * 0.014f, 2, axis, cup, s);
            }
        }

        static void RuncAxis(Builder b, System.Random rng, Vector3 a, Vector3 dir, float len, float r, int depth, Color axis, Color cup, float s)
        {
            var bend = (dir + Around(Turn(rng)) * 0.12f).normalized;
            var mid = a + bend * len * 0.5f;
            var e = mid + dir * len * 0.5f;
            Rod(b, a, mid, r, r * 0.92f, axis, axis, false);
            Rod(b, mid, e, r * 0.92f, r * 0.82f, axis, axis, false);
            if (depth > 0)
            {
                // unequal forks: one arm carries on, the other turns aside (anisotomous)
                var side = Vector3.Cross(dir, Around(Turn(rng))).normalized;
                float k = Range(rng, 0.45f, 0.7f);
                RuncAxis(b, rng, e, (dir + side * k * 0.6f).normalized, len * Range(rng, 0.75f, 0.9f), r * 0.82f, depth - 1, axis, cup, s);
                RuncAxis(b, rng, e, (dir - side * k).normalized, len * Range(rng, 0.6f, 0.75f), r * 0.78f, depth - 1, axis, cup, s);
                return;
            }
            if (rng.NextDouble() < 0.35) // a sterile tip, curled over a little
            {
                var c = (dir + Around(Turn(rng)) * 0.6f).normalized;
                Rod(b, e, e + c * len * 0.4f, r * 0.8f, r * 0.4f, axis, axis, false);
                return;
            }
            // a fertile tip: a short fork of 2-3 stalked cupules
            for (int j = 0, m = rng.Next(1, 3); j < m; j++)
            {
                var d = (dir * 1.4f + Around(Turn(rng))).normalized;
                var st = e + d * s * 0.035f;
                Rod(b, e, st, r * 0.75f, r * 0.7f, axis, axis, false);
                RuncCupule(b, rng, st, (d + Vector3.up * 0.6f).normalized, s * Range(rng, 0.065f, 0.08f), cup);
            }
        }

        // One cupule of length `c` along `d` round its preovule
        static void RuncCupule(Builder b, System.Random rng, Vector3 at, Vector3 d, float c, Color cup)
        {
            var (u, v) = Across(d);
            float turn = Turn(rng);
            for (int k = 0; k < 8; k++) // 4 segments, each split into 2 narrow lobes, flaring as a vase
            {
                float ang = turn + k * Mathf.PI * 0.25f + (k % 2 == 0 ? 0.08f : -0.08f);
                var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                var t = Vector3.Cross(o, d).normalized * c * 0.13f;
                var foot = at + o * c * 0.06f;
                var tip = at + (d + o * 0.38f).normalized * c;
                Sheet(b, foot - t, foot + t, tip, Tone(cup, k % 2 == 0 ? 1f : 0.88f));
            }
            var lobe = Color.Lerp(cup, new Color(0.9f, 0.84f, 0.6f), 0.45f);
            for (int k = 0; k < 8; k++) // the laciniate integument: thread-like lobes, a little longer than the cupule
            {
                float ang = turn + (k + 0.5f) * Mathf.PI * 2f / 8f;
                var o = u * Mathf.Cos(ang) + v * Mathf.Sin(ang);
                Sliver(b, at + d * c * 0.15f + o * c * 0.03f, at + (d + o * 0.2f).normalized * c * 1.18f, c * 0.06f, Tone(lobe, Range(rng, 0.92f, 1.05f)));
            }
            // the megasporangium, its slender tubular extension standing out of the fringe
            Bead(b, at + d * c * 0.45f, new Vector3(c * 0.14f, c * 0.3f, c * 0.14f), Tone(lobe, 1.05f), d, 0);
            Rod(b, at + d * c * 0.7f, at + d * c * 1.45f, c * 0.035f, c * 0.03f, Tone(lobe, 1.1f), lobe, false);
        }

        // Yuccites vogesiacus (mi-g; Schimper & Mougeot 1844, Grauvogel-Stamm 1978): a Middle Triassic
        // conifer of the Grès à Voltzia with long, narrow, strap-shaped, parallel-veined leaves set
        // helically and crowded at the ends of stout shoots, seed cones at some shoot tips. Drawn as a
        // low clump of 2-3 short stout stems, each crowned by a tuft of long arching straps (older,
        // lower ones drooping), not a stemless agave rosette. `s` = Succulent scale.
        static void AddYuccites(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white), 0.05f);
            var bark = new Color(0.42f, 0.36f, 0.27f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.55f, 0.4f, 0.24f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(2, 4); i < n; i++)
            {
                var lean = (up * 3f + Around(a0 + i * Mathf.PI * 2f / n)).normalized;
                var foot = root + Around(a0 + i * Mathf.PI * 2f / n) * s * 0.06f;
                float H = s * (i == 0 ? Range(rng, 0.45f, 0.6f) : Range(rng, 0.25f, 0.45f));
                var top = foot + lean * H;
                Rod(b, foot - up * 0.02f * s, top, s * 0.04f, s * 0.03f, bark, bark, false);
                int nl = rng.Next(22, 28);
                float spin = Turn(rng);
                for (int k = 0; k < nl; k++)
                {
                    float t = k / (float)(nl - 1); // 0 = lowest, oldest
                    var at = Vector3.Lerp(foot, top, Mathf.Lerp(0.55f, 1f, t));
                    float ang = spin + k * 2.39996f;
                    float rise = Mathf.Lerp(0.05f, 1.1f, t);
                    var dir = (Around(ang) * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                    float len = s * Range(rng, 0.5f, 0.62f) * Mathf.Lerp(1f, 0.75f, t);
                    Blade(b, at, dir, len, s * 0.065f, len * Mathf.Lerp(0.5f, 0.15f, t), Tone(leaf, Mathf.Lerp(0.85f, 1.05f, t)), LeafCut.Strap);
                }
                if (rng.NextDouble() < 0.45)
                    Bead(b, top + lean * s * 0.06f, new Vector3(s * 0.035f, s * 0.07f, s * 0.035f), Vary(rng, cone, 0.06f), lean, 0);
            }
        }

        // Archaefructus (mi-g; Sun et al. 1998, 2002; Yixian Fm. fossils): an aquatic herb with
        // slender, sparsely forking stems carrying finely dissected leaves (a small fan of thread-like
        // segments at each node), the fertile shoots ending in a long axis with paired stamens below
        // and many small pod-like carpels set alternately along its upper part, no petals. `s` = height.
        static void AddArchaefructus(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Vary(rng, L(Color.white) * 0.9f, 0.05f);
            var stem = Tone(green, 0.8f);
            var pod = TryColor(plant.fruit, out var fc) ? fc : new Color(0.6f, 0.55f, 0.3f);
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                var lean = (up * 3.2f + Around(Turn(rng))).normalized;
                var foot = root + Around(Turn(rng)) * s * 0.05f;
                float H = s * Range(rng, 0.6f, 1f);
                ArchShoot(b, rng, foot, lean, H, s * 0.012f, i == 0 || rng.NextDouble() < 0.5 ? 1 : 0, green, stem, pod);
            }
        }

        static void ArchShoot(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float H, float r, int forks, Color green, Color stem, Color pod)
        {
            var up = Vector3.up;
            int nodes = 4;
            var p = foot;
            var d = dir;
            for (int k = 0; k < nodes; k++)
            {
                d = (d + Around(Turn(rng)) * 0.12f).normalized;
                var q = p + d * H * 0.6f / nodes;
                Rod(b, p, q, r, r * 0.9f, stem, stem, false);
                // a dissected leaf: a short stalk and a fan of 4 thread-like segments
                var az = Around(Turn(rng));
                var lf = (az + up * 0.35f).normalized;
                var lb = q + lf * H * 0.06f;
                Sliver(b, q, lb, r * 1.4f, green);
                var side = Vector3.Cross(up, az).normalized;
                for (int j = 0; j < 4; j++)
                {
                    float t = -0.6f + 1.2f * j / 3f;
                    var sd = (lf + side * t + up * Range(rng, -0.1f, 0.2f)).normalized;
                    Sliver(b, lb, lb + sd * H * Range(rng, 0.13f, 0.18f), r * 1.6f, Tone(green, Range(rng, 0.95f, 1.08f)));
                }
                p = q;
            }
            if (forks > 0)
            {
                var sd = Around(Turn(rng));
                ArchShoot(b, rng, p, (d + sd * 0.5f).normalized, H * 0.55f, r * 0.85f, forks - 1, green, stem, pod);
            }
            // the fertile axis: stamens in pairs below, then alternating carpels
            var top = p + (d + up).normalized * H * 0.4f;
            Rod(b, p, top, r * 0.85f, r * 0.6f, stem, stem, false);
            var ax = (top - p).normalized;
            var (u, v) = Across(ax);
            for (int k = 0; k < 9; k++)
            {
                float t = 0.12f + 0.86f * k / 8f;
                var at = Vector3.Lerp(p, top, t);
                var o = (k & 1) == 0 ? u : -u;
                o = (o + v * Range(rng, -0.3f, 0.3f)).normalized;
                if (k < 2)
                {   // a pair of stamens on a short stalk
                    for (int j = -1; j <= 1; j += 2)
                        Bead(b, at + (o + v * 0.5f * j).normalized * H * 0.035f, new Vector3(r * 0.8f, r * 1.8f, r * 0.8f), new Color(0.85f, 0.78f, 0.45f), ax, 0);
                }
                else // a small pod-like carpel, pointing up and out
                {
                    var cd = (o + ax * 1.2f).normalized;
                    Bead(b, at + cd * H * 0.04f, new Vector3(r * 1.2f, H * 0.04f, r * 1.2f), Vary(rng, pod, 0.06f), cd, 0);
                }
            }
        }

        // Water lily, Nymphaea (mi-g): 4-6 round floating pads, each with its deep narrow notch
        // (sinus) to the stalk, a slightly raised rim, and 1-2 flowers held just above the water:
        // 4 green sepals, then whorls of ~14, 12 and 8 pointed petals rising ever steeper round a
        // golden crown of upright stamens (N. alba, N. 'Peach Glow', N. nouchali photos). White or pink
        // (plants.json tint white = the species' mix). `size` = AddGroundPlant's size * m.
        static void AddNymphaea(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant)
        {
            var up = Vector3.up;
            for (int i = rng.Next(4, 7); i > 0; i--)
            {
                var c = root + new Vector3(Range(rng, -0.055f, 0.055f), 0.004f, Range(rng, -0.055f, 0.055f)) * size;
                MiLilyPad(b, rng, c, Range(rng, 0.022f, 0.036f) * size, Shade(rng, new Color(0.24f, 0.5f, 0.24f), 0.08f));
            }
            var tint = plant.Tint;
            bool white = tint.r > 0.99f && tint.g > 0.99f && tint.b > 0.99f;
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                var c = root + new Vector3(Range(rng, -0.045f, 0.045f), 0.01f, Range(rng, -0.045f, 0.045f)) * size;
                var petal = !white ? tint : rng.NextDouble() < 0.6 ? new Color(0.99f, 0.98f, 0.95f) : new Color(0.97f, 0.62f, 0.78f);
                MiLilyFlower(b, rng, c, Range(rng, 0.02f, 0.027f) * size, petal);
            }
        }

        // A round floating leaf of radius `r` with its notch, the rim lifted a little
        static void MiLilyPad(Builder b, System.Random rng, Vector3 c, float r, Color pad)
        {
            var up = Vector3.up;
            const int segs = 14;
            float notch = Turn(rng), gap = 0.22f;
            var mid = c + up * r * 0.01f;
            for (int k = 0; k < segs; k++)
            {
                float a0 = notch + gap + k * (Mathf.PI * 2f - 2f * gap) / segs, a1 = notch + gap + (k + 1) * (Mathf.PI * 2f - 2f * gap) / segs;
                var p0 = c + new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0)) * r + up * r * 0.05f;
                var p1 = c + new Vector3(Mathf.Cos(a1), 0f, Mathf.Sin(a1)) * r + up * r * 0.05f;
                var pc = Tone(pad, k % 2 == 0 ? 1f : 0.96f);
                b.AddTri(mid, p0, p1, pc, c - up);
            }
        }

        // A water-lily flower of radius `r`: sepals, three whorls of pointed petals, stamens
        static void MiLilyFlower(Builder b, System.Random rng, Vector3 c, float r, Color petal)
        {
            var up = Vector3.up;
            float turn = Turn(rng);
            void Ring(int n, float len, float wid, float rise, float lift, float off, Color col)
            {
                for (int k = 0; k < n; k++)
                {
                    float a = turn + (k + off) * Mathf.PI * 2f / n;
                    var d = Around(a);
                    var dir = (d * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                    var side = Vector3.Cross(up, d).normalized;
                    var foot = c + up * lift + d * r * 0.08f;
                    var w = foot + dir * len * 0.45f + up * len * 0.04f;
                    var tip = foot + dir * len;
                    var cc = Tone(col, Range(rng, 0.95f, 1.04f));
                    Sheet(b, foot, w + side * wid, tip, cc);
                    Sheet(b, foot, tip, w - side * wid, Tone(cc, 0.97f));
                }
            }
            Ring(4, r * 0.95f, r * 0.22f, 0.12f, 0f, 0.3f, new Color(0.3f, 0.48f, 0.26f));
            Ring(14, r, r * 0.17f, 0.3f, r * 0.03f, 0f, petal);
            Ring(12, r * 0.82f, r * 0.16f, 0.62f, r * 0.06f, 0.5f, Color.Lerp(petal, Color.white, 0.15f));
            Ring(8, r * 0.6f, r * 0.14f, 1.0f, r * 0.08f, 0.25f, Color.Lerp(petal, Color.white, 0.25f));
            var gold = new Color(0.98f, 0.8f, 0.22f);
            Bead(b, c + up * r * 0.14f, new Vector3(0.22f, 0.08f, 0.22f) * r, gold, up, 0);
            for (int k = 0; k < 12; k++)
            {
                var d = Around(turn + k * Mathf.PI * 2f / 12f);
                var foot = c + up * r * 0.12f + d * r * 0.18f;
                Sliver(b, foot, foot + (d * 0.35f + up).normalized * r * 0.3f, r * 0.07f, gold);
            }
        }

        // Welwitschia mirabilis (mi-g): a low, dark, cracked woody crown, longer than wide and
        // hollowed along its top, with just two strap leaves growing from its two long rims; each
        // leaf lies on the sand, as wide as the crown is long, torn into many wavy ribbons that
        // spread in a fan and dry tan at their tips. Cones on short branched stalks from the rim
        // (photos: female plants, Namib). `s` = the plant's spread.
        static void AddWelwitschia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white) * 1.1f, 0.05f);
            var dry = new Color(0.8f, 0.7f, 0.54f);
            var wood = new Color(0.27f, 0.23f, 0.2f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.8f, 0.36f, 0.24f);
            float a = Turn(rng);
            var along = Around(a);                  // the crown's long axis
            var side = Around(a + Mathf.PI * 0.5f); // the leaves grow out to either side
            float cl = s * Range(rng, 0.26f, 0.32f), cw = cl * 0.42f, ch = s * 0.055f;
            // the crown: two low woody lobes either side of the central groove
            for (int k = -1; k <= 1; k += 2)
                Bead(b, root + side * (k * cw * 0.32f) + up * ch * 0.35f, new Vector3(cw * 0.42f, ch, cl * 0.5f), Tone(wood, k < 0 ? 1f : 0.9f),
                     Quaternion.LookRotation(along, up), 1);
            for (int k = -1; k <= 1; k += 2)
            {
                int n = rng.Next(5, 8);
                float spread = Range(rng, 0.55f, 0.85f); // the fan's half-angle, radians
                for (int i = 0; i < n; i++)
                {
                    float t = (i + 0.5f) / n;
                    var foot = root + side * (k * cw * 0.55f) + along * (cl * (t - 0.5f) * 0.95f) + up * ch * 0.3f;
                    float ang = (t - 0.5f) * 2f * spread * 0.5f + Range(rng, -0.08f, 0.08f);
                    var dir = (side * k * Mathf.Cos(ang) + along * Mathf.Sin(ang)).normalized;
                    float len = s * Range(rng, 0.3f, 0.42f) * (1f - 0.3f * Mathf.Abs(t - 0.5f));
                    MiRibbonLeaf(b, rng, foot + up * ch * 0.05f * i, dir, len, cl * 1.5f / n, leaf, dry, ch);
                }
            }
            for (int i = 0, n = rng.Next(2, 5); i < n; i++)
            {
                int k = rng.NextDouble() < 0.5 ? -1 : 1;
                var foot = root + side * (k * cw * 0.5f) + along * (cl * Range(rng, -0.4f, 0.4f)) + up * ch * 1.2f;
                var tip = foot + (up + side * k * 0.4f).normalized * s * 0.07f;
                Rod(b, foot, tip, s * 0.006f, s * 0.005f, Tone(cone, 0.7f), Tone(cone, 0.7f), false);
                for (int j = 0, m = rng.Next(3, 6); j < m; j++)
                {
                    var d = (up * 0.7f + Around(Turn(rng))).normalized;
                    var e = tip + d * s * 0.03f;
                    Rod(b, tip, e, s * 0.004f, s * 0.004f, Tone(cone, 0.7f), Tone(cone, 0.7f), false);
                    Bead(b, e + d * s * 0.02f, new Vector3(s * 0.014f, s * 0.026f, s * 0.014f), Vary(rng, cone, 0.08f), d, 0);
                }
            }
        }

        // One torn ribbon of a Welwitschia leaf: from `foot` along `dir` on the ground, `width`
        // across, rising a little off the crown then lying down with a gentle wave and a curl, its
        // tip fading from `c` to `dry`
        static void MiRibbonLeaf(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float width, Color c, Color dry, float h)
        {
            var up = Vector3.up;
            dir.y = 0f; dir.Normalize();
            var side = Vector3.Cross(up, dir).normalized;
            float phase = Turn(rng), curl = Range(rng, -0.25f, 0.25f);
            const int seg = 5;
            Vector3 P(float t) => foot + Quaternion.AngleAxis(curl * Mathf.Rad2Deg * t, up) * dir * len * t
                                  + up * (h * 1.8f * (1f - t) * (1f - t) * Mathf.Min(1f, t * 4f + 0.6f) + len * 0.025f * Mathf.Sin(t * 9f + phase) + len * 0.01f);
            float W(float t) => width * Mathf.Lerp(1f, 0.55f, t);
            for (int i = 0; i < seg; i++)
            {
                float t0 = i / (float)seg, t1 = (i + 1) / (float)seg;
                var p0 = P(t0); var p1 = P(t1);
                var s0 = Quaternion.AngleAxis(curl * Mathf.Rad2Deg * t0, up) * side * W(t0) * 0.5f;
                var s1 = Quaternion.AngleAxis(curl * Mathf.Rad2Deg * t1, up) * side * W(t1) * 0.5f;
                var col = Color.Lerp(c, dry, Mathf.Clamp01((t1 - 0.7f) * 2.8f));
                Sheet(b, p0 - s0, p0 + s0, p1 + s1, Tone(col, 1.02f));
                Sheet(b, p0 - s0, p1 + s1, p1 - s1, Tone(col, 0.97f));
            }
        }

        // Creosote bush, Larrea tridentata (mi-g): an open, airy, vase-shaped evergreen shrub,
        // 1-3 m, a little wider than tall: many slender grey-black stems (ringed at the nodes) rise
        // from the base at 20-45 degrees and branch in their upper half; small olive, resinous
        // leaves in sparse clusters along the twigs, so the bush is see-through; small yellow
        // five-petalled flowers and white fuzzy fruit balls (photos, Anza-Borrego, Furnace Creek).
        // `s` = height.
        static void AddCreosote(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var bark = new Color(0.30f, 0.28f, 0.26f);
            var leaf = Vary(rng, L(Color.white) * 0.95f, 0.05f);
            bool flowering = rng.NextDouble() < 0.5;
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(10, 15); i < n; i++)
            {
                float tilt = Range(rng, 0.45f, 0.95f);
                var az = Around(a0 + i * 2.39996f + Range(rng, -0.2f, 0.2f));
                var dir = (up * Mathf.Cos(tilt) + az * Mathf.Sin(tilt)).normalized;
                CreoStem(b, rng, root + az * s * 0.02f, dir, s * Range(rng, 0.42f, 0.55f), s * 0.014f, 2, bark, leaf, flowering, s);
            }
        }

        static void CreoStem(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color bark, Color leaf, bool flowering, float s)
        {
            var up = Vector3.up;
            var kink = (dir + Around(Turn(rng)) * 0.15f).normalized;
            var mid = from + kink * len * 0.5f;
            var to = mid + dir * len * 0.5f;
            Rod(b, from, mid, r, r * 0.9f, bark, bark, false);
            Rod(b, mid, to, r * 0.9f, r * 0.75f, bark, bark, false);
            if (depth < 2) // leaf clusters along the upper twigs
                for (int k = 0, m = depth == 0 ? 4 : 2; k < m; k++)
                    CreoTuft(b, rng, Vector3.Lerp(from, to, (k + 0.6f) / m), s * 0.095f, leaf, flowering, s);
            if (depth > 0)
            {
                var side = Around(Turn(rng));
                for (int k = -1; k <= 1; k += 2)
                {
                    var d = (dir + side * (k * Range(rng, 0.3f, 0.5f)) + up * 0.05f).normalized;
                    CreoStem(b, rng, to, d, len * Range(rng, 0.55f, 0.7f), r * 0.72f, depth - 1, bark, leaf, flowering, s);
                }
            }
        }

        // a sparse cluster of small paired leaves, now and then a yellow flower or a fuzzy white fruit
        static void CreoTuft(Builder b, System.Random rng, Vector3 at, float r, Color leaf, bool flowering, float s)
        {
            var up = Vector3.up;
            for (int k = 0; k < 3; k++)
            {
                var d = (Around(Turn(rng)) + up * Range(rng, 0f, 0.6f)).normalized;
                var side = Vector3.Cross(d, up).normalized * r * 0.28f;
                var c = Tone(leaf, Range(rng, 0.9f, 1.08f));
                var foot = at + Around(Turn(rng)) * r * 0.2f;
                Sheet(b, foot, foot + d * r * 0.5f + side, foot + d * r, c);
                Sheet(b, foot, foot + d * r, foot + d * r * 0.5f - side, Tone(c, 0.95f));
            }
            double roll = rng.NextDouble();
            if (flowering && roll < 0.25)
            {
                var c = at + up * r * 0.4f;
                for (int k = 0; k < 5; k++)
                {
                    var d = Around(k * 1.2566f);
                    Sheet(b, c, c + d * r * 0.45f + Vector3.Cross(d, up) * r * 0.15f, c + d * r * 0.45f - Vector3.Cross(d, up) * r * 0.15f, new Color(0.98f, 0.84f, 0.2f));
                }
            }
            else if (roll < 0.33)
                Bead(b, at + up * r * 0.35f, new Vector3(r * 0.22f, r * 0.22f, r * 0.22f), new Color(0.92f, 0.9f, 0.86f), up, 0);
        }

        // Saguaro, Carnegiea gigantea (mi-g): a massive pleated column, ~1/8 as thick as tall,
        // with a rounded crown; old plants carry 1-4 thick arms that leave the trunk at 1/3-2/3 of
        // its height, bend out briefly and turn up parallel to it, reaching 0.6-0.85 of its height.
        // 12-24 rounded ribs; pale grey-green; in May-June white flowers crowd the very tips of
        // trunk and arms, ripening into red fruit (photos: Saguaro N.P.). `s` = height.
        static void AddSaguaro(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Vary(rng, new Color(0.62f, 0.74f, 0.56f), 0.05f);
            float H = s * Range(rng, 0.8f, 1.05f), r = H * 0.08f;
            int ribs = 14;
            var top = root + up * H;
            MiRibbedColumn(b, root - up * 0.02f * H, top, r, r * 0.97f, ribs, green, true);
            int arms = rng.NextDouble() < 0.15 ? 0 : rng.Next(1, 5);
            float a0 = Turn(rng);
            var tips = new List<Vector3> { top };
            for (int i = 0; i < arms; i++)
            {
                var d = Around(a0 + i * Mathf.PI * 2f / arms + Range(rng, -0.4f, 0.4f));
                float h0 = H * Range(rng, 0.35f, 0.6f), ra = r * Range(rng, 0.7f, 0.8f);
                var at = root + up * h0 + d * r * 0.5f;
                var elbow = at + (d * 1.4f + up * 0.6f).normalized * r * 3.2f;
                var tip = elbow + up * (H * Range(rng, 0.6f, 0.85f) - (elbow.y - root.y));
                MiRibbedColumn(b, at, elbow, ra, ra, ribs, Tone(green, 0.97f), false);
                Bead(b, elbow, new Vector3(ra, ra, ra), Tone(green, 0.97f), up, 1);
                MiRibbedColumn(b, elbow, tip, ra, ra * 0.97f, ribs, Tone(green, 0.97f), true);
                tips.Add(tip);
            }
            if (rng.NextDouble() < 0.5) // the crown of flowers (or red fruit) at the tips
            {
                bool fruit = rng.NextDouble() < 0.4;
                foreach (var t in tips)
                    for (int k = 0; k < 5; k++)
                    {
                        var d = Around(Turn(rng));
                        var p = t + d * r * Range(rng, 0.2f, 0.6f) + up * r * 0.3f;
                        if (fruit) Bead(b, p, new Vector3(r * 0.18f, r * 0.25f, r * 0.18f), new Color(0.78f, 0.16f, 0.16f), up, 0);
                        else
                            for (int j = 0; j < 5; j++)
                            {
                                var pd = (Around(j * 1.2566f) + up * 0.6f).normalized;
                                var sd = Vector3.Cross(pd, up).normalized * r * 0.1f;
                                Sheet(b, p, p + pd * r * 0.32f + sd, p + pd * r * 0.32f - sd, new Color(0.97f, 0.96f, 0.9f));
                            }
                    }
            }
        }

        // A pleated column from `from` to `to`: `ribs` rounded ribs (crest radius r, grooves 0.84 r)
        // in 4 lengths, closed by a rounded top if `cap`
        static void MiRibbedColumn(Builder b, Vector3 from, Vector3 to, float r0, float r1, int ribs, Color c, bool cap)
        {
            var axis = to - from; float L = axis.magnitude; if (L < 1e-6f) return; var an = axis / L;
            var (u, v) = Across(an);
            int n = ribs * 2;
            const int seg = 4;
            Vector3 Pt(int k, float t, float shrink)
            {
                float a = k * Mathf.PI * 2f / n;
                float rr = Mathf.Lerp(r0, r1, t) * (k % 2 == 0 ? 1f : 0.84f) * shrink;
                return from + axis * t + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * rr;
            }
            for (int i = 0; i < seg; i++)
            {
                float t0 = i / (float)seg, t1 = (i + 1) / (float)seg;
                var inside = from + axis * ((t0 + t1) * 0.5f);
                for (int k = 0; k < n; k++)
                {
                    var cc = Tone(c, k % 2 == 0 ? 1.05f : 0.86f);
                    b.AddQuad(Pt(k, t0, 1f), Pt(k + 1, t0, 1f), Pt(k + 1, t1, 1f), Pt(k, t1, 1f), cc, inside);
                }
            }
            if (!cap) return;
            var mid = to + an * r1 * 0.45f;
            var top = to + an * r1 * 0.75f;
            for (int k = 0; k < n; k++)
            {
                var cc = Tone(c, k % 2 == 0 ? 1.05f : 0.86f);
                var a0 = Pt(k, 1f, 1f); var a1 = Pt(k + 1, 1f, 1f);
                var m0 = mid + (a0 - to) * 0.75f; var m1 = mid + (a1 - to) * 0.75f;
                b.AddQuad(a0, a1, m1, m0, cc, to - an * r1);
                b.AddTri(m0, m1, top, cc, to - an * r1);
            }
        }

        // Two small grasses (mi-g). kind 0, needleleaf sedge (Carex duriuscula): a loose tuft of
        // many stiff, thread-like grey-green leaves 5-20 cm, older ones curling, and 2-4 thin culms
        // a little taller, each topped by a small ovoid brown spike (photos, Alberta/Montana).
        // kind 1, Changii indicum (a Cretaceous rice-tribe grass known from phytoliths and
        // cuticle only; habit inferred from living Oryzeae such as Leersia): a tuft of flat, broader,
        // drooping leaves and 1-3 culms with a loose, nodding open panicle. `size` = cell size * m.
        static void AddMiGrass(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(Color.white), 0.05f);
            var seed = TryColor(plant.fruit, out var fc) ? fc : new Color(0.7f, 0.5f, 0.25f);
            bool sedge = kind == 0;
            float H = size * (sedge ? 0.11f : 0.13f);
            for (int i = 0, n = sedge ? rng.Next(16, 22) : rng.Next(9, 13); i < n; i++)
            {
                var dir = Around(Turn(rng));
                var foot = root + dir * size * Range(rng, 0f, 0.012f);
                GrassBlade(b, foot, dir, H * Range(rng, 0.55f, 1f), Range(rng, sedge ? 0.15f : 0.35f, sedge ? 0.8f : 0.95f),
                           size * (sedge ? 0.0022f : 0.0065f), Tone(leaf, Range(rng, 0.88f, 1.1f)));
            }
            for (int i = 0, n = sedge ? rng.Next(2, 5) : rng.Next(1, 4); i < n; i++)
            {
                var foot = root + Around(Turn(rng)) * size * 0.006f;
                var tip = foot + (up + Around(Turn(rng)) * 0.15f).normalized * H * Range(rng, 1.05f, 1.3f);
                AddLimb(b, foot, tip, size * 0.0016f, size * 0.0012f, Tone(leaf, 0.9f));
                if (sedge)
                    Bead(b, tip + up * H * 0.06f, new Vector3(H * 0.045f, H * 0.09f, H * 0.045f), Vary(rng, seed, 0.06f), up, 0);
                else
                {
                    var nod = Around(Turn(rng));
                    for (int k = 0; k < 6; k++) // the open panicle: drooping branches with spikelets
                    {
                        var d = (nod * Range(rng, 0.5f, 1f) + Around(Turn(rng)) * 0.5f - up * Range(rng, 0.1f, 0.6f)).normalized;
                        var at = tip - up * H * 0.04f * k;
                        var e = at + d * H * Range(rng, 0.14f, 0.24f);
                        AddLimb(b, at, e, size * 0.0008f, size * 0.0006f, Tone(leaf, 0.9f));
                        Bead(b, e, new Vector3(H * 0.02f, H * 0.045f, H * 0.02f), Vary(rng, seed, 0.06f), d, 0);
                    }
                }
            }
        }

        // Tundra dwarf shrubs (mi-g). kind 0, Arctic willow (Salix arctica): woody branches creeping
        // flat along the ground from the root crown, forking, with elliptic grey-green silky leaves
        // and upright catkins (female reddish, male silvery-yellow), a mat a few cm tall
        // (photos: Greenland, Alaska). kind 1, dwarf birch (Betula nana): low, ascending, wiry red-brown
        // branches to ~0.5 m, small round toothed dark green leaves, small upright catkins.
        // `s` = shrub scale (size * 0.045 * m).
        static void AddMiDwarfShrub(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            bool willow = kind == 0;
            var bark = willow ? new Color(0.42f, 0.32f, 0.26f) : new Color(0.46f, 0.26f, 0.2f);
            var leaf = Vary(rng, Color.Lerp(L(Color.white), willow ? new Color(0.5f, 0.64f, 0.4f) : new Color(0.3f, 0.48f, 0.22f), 0.45f), 0.05f);
            var cat = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.8f, 0.6f);
            bool female = rng.NextDouble() < 0.5;
            if (willow && female) cat = new Color(0.72f, 0.36f, 0.34f);
            float a0 = Turn(rng);
            for (int i = 0, n = willow ? rng.Next(4, 7) : rng.Next(7, 11); i < n; i++)
            {
                var az = Around(a0 + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f));
                float rise = willow ? Range(rng, 0.05f, 0.15f) : Range(rng, 0.6f, 1.05f);
                var dir = (az * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                MiDwarfBranch(b, rng, root + up * s * 0.01f, dir, s * Range(rng, 0.4f, 0.55f), s * 0.018f, 2, bark, leaf, cat, willow, s);
            }
        }

        static void MiDwarfBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color bark, Color leaf, Color cat, bool willow, float s)
        {
            var up = Vector3.up;
            var to = from + (dir + Around(Turn(rng)) * 0.15f).normalized * len;
            if (willow) to.y = Mathf.Max(from.y, to.y) * 0.5f + from.y * 0.5f + s * 0.004f; // hugging the ground
            Rod(b, from, to, r, r * 0.8f, bark, bark, false);
            // leaves along it, alternate, lying open toward the sky
            int nl = willow ? 6 : 6;
            for (int k = 0; k < nl; k++)
            {
                var at = Vector3.Lerp(from, to, (k + 0.6f) / nl);
                var d = (Vector3.Cross(dir, up).normalized * ((k & 1) == 0 ? 1f : -1f) + dir * 0.6f + up * 0.5f).normalized;
                float ll = s * (willow ? 0.14f : 0.08f);
                Blade(b, at, d, ll, ll * (willow ? 0.5f : 0.85f), ll * 0.1f, Tone(leaf, Range(rng, 0.9f, 1.08f)), willow ? LeafCut.Lance : LeafCut.Ovate);
            }
            if (rng.NextDouble() < (willow ? 0.7 : 0.45)) // an upright catkin near the tip
            {
                var c = to + up * s * (willow ? 0.05f : 0.03f);
                Rod(b, to, c, r * 0.4f, r * 0.4f, bark, bark, false);
                Bead(b, c + up * s * (willow ? 0.04f : 0.025f), new Vector3(s * 0.018f, s * (willow ? 0.045f : 0.03f), s * 0.018f), Vary(rng, cat, 0.06f), up, 0);
            }
            if (depth > 0)
            {
                var side = Vector3.Cross(dir, up).normalized;
                for (int k = -1; k <= 1; k += 2)
                {
                    var d = (dir + side * (k * Range(rng, 0.4f, 0.7f)) + up * (willow ? 0f : 0.2f)).normalized;
                    MiDwarfBranch(b, rng, to, d, len * Range(rng, 0.6f, 0.75f), r * 0.75f, depth - 1, bark, leaf, cat, willow, s);
                }
            }
        }

        // Rhyniophytoids of the Silurian-Early Devonian (mi-g; Edwards 1970, 1979; Edwards &
        // Richardson 1974; Fanning et al. 1990; Shute & Edwards 1989; Gonez & Gerrienne 2010;
        // Kidston & Lang 1923): small tufts of smooth, leafless axes ~1 mm wide, a few cm tall,
        // forking dichotomously, each told apart by its spore sac. `kind`:
        //   0 Salopella      long spindle-shaped sacs (~4:1), pointed at both ends, forking 2-3 times
        //   1 Tortilicaulis  elongate sacs with a twisted look, sinuous axes
        //   2 Steganotheca   sacs longer than wide, widening upward to a flat, squared-off top
        //   3 Uskiella       oval sacs, some split along the rim into two gaping valves
        //   4 Caia           small ellipsoid sacs on slender, short axes
        //   5 Aberlemnia     kidney-shaped sacs, wider than tall, with a pale rim (slit) round them
        //   6 Junggaria      small round sacs; axes with tiny spines ("spinosa")
        //   7 Hicklingia     a dense bushy tuft (to ~15 cm) of many forking axes; rounded-kidney
        //                    sacs on short stalks along the upper axes, zosterophyll-like
        // `s` = Cooksonia scale.
        static void AddMiRhyniophyte(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Rhynia), L(new Color(0.55f, 0.62f, 0.32f)), 0.45f);
            var spor = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, new Color(0.62f, 0.38f, 0.16f), 0.35f) : new Color(0.72f, 0.45f, 0.18f);
            int axes = kind == 7 ? rng.Next(4, 7) : rng.Next(3, 6);
            float a0 = Turn(rng);
            for (int i = 0; i < axes; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0.02f, kind == 7 ? 0.1f : 0.16f);
                float H = s * Range(rng, 0.75f, 1.05f) * (kind == 7 ? 1.4f : kind == 4 ? 0.8f : 1f);
                float r = H * (kind == 7 ? 0.011f : 0.015f);
                var c = Vary(rng, green, 0.07f);
                var lean = (up + d * Range(rng, 0.05f, 0.22f)).normalized;
                var p1 = foot + lean * H * 0.4f;
                MiRhyStem(b, rng, foot - up * H * 0.02f, p1, r, c, kind);
                int forks = kind == 0 ? (rng.NextDouble() < 0.4 ? 3 : 2) : kind == 7 ? 2 : (rng.NextDouble() < 0.4 ? 2 : 1);
                MiRhyFork(b, rng, p1, lean, H * 0.6f / (forks + 0.4f), r * 0.95f, forks, Turn(rng), c, spor, kind, H);
            }
        }

        static void MiRhyStem(Builder b, System.Random rng, Vector3 from, Vector3 to, float r, Color c, int kind)
        {
            if (kind == 1) // sinuous
            {
                var mid = Vector3.Lerp(from, to, 0.5f) + Around(Turn(rng)) * (to - from).magnitude * 0.08f;
                TubeG(b, from, mid, r, r * 0.97f, c, 5);
                TubeG(b, mid, to, r * 0.97f, r * 0.95f, c, 5);
            }
            else TubeG(b, from, to, r, r * 0.95f, c, 5);
            if (kind == 6) // tiny spines
            {
                var ax = to - from;
                for (int k = 0; k < 2; k++)
                {
                    var at = from + ax * ((k + 0.5f) / 2f);
                    var o = Around(Turn(rng));
                    AddLimb(b, at, at + (o + ax.normalized * 0.5f).normalized * r * 2.2f, r * 0.35f, r * 0.05f, Tone(c, 0.9f));
                }
            }
        }

        static void MiRhyFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor, int kind, float H)
        {
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.35f, 0.5f))).normalized;
                var td = (d + Vector3.up * 0.6f).normalized;
                var to = from + (d + td).normalized * len;
                MiRhyStem(b, rng, from, to, r, c, kind);
                if (kind == 7 && rng.NextDouble() < 0.6) // Hicklingia: sacs on short side stalks along the upper axes
                {
                    var at = Vector3.Lerp(from, to, Range(rng, 0.3f, 0.7f));
                    var o = Around(Turn(rng));
                    var e = at + (o + td * 0.5f).normalized * r * 3f;
                    Rod(b, at, e, r * 0.5f, r * 0.45f, c, c, false);
                    Bead(b, e + td * r * 0.6f, new Vector3(r * 1.9f, r * 1.4f, r * 1.9f), Vary(rng, spor, 0.07f), td, 0);
                }
                if (depth > 1)
                {
                    MiRhyFork(b, rng, to, td, len * Range(rng, 0.78f, 0.92f), r * 0.9f, depth - 1, plane + 1.5708f + Range(rng, -0.4f, 0.4f), c, spor, kind, H);
                    continue;
                }
                MiRhySac(b, rng, to, td, r * 0.9f, Vary(rng, spor, 0.07f), c, kind);
            }
        }

        // the terminal spore sac on a tip at `at` pointing along `d`; `r` = the tip's radius
        static void MiRhySac(Builder b, System.Random rng, Vector3 at, Vector3 d, float r, Color spor, Color stem, int kind)
        {
            switch (kind)
            {
                case 0: // long spindle
                    Bead(b, at + d * r * 4.2f, new Vector3(r * 1.7f, r * 4.4f, r * 1.7f), spor, d, 0);
                    break;
                case 1: // elongate, twisted: two offset halves, a little turned
                {
                    var (u, v) = Across(d);
                    Bead(b, at + d * r * 3.2f + u * r * 0.35f, new Vector3(r * 1.5f, r * 3.4f, r * 1.3f), spor, (d + v * 0.15f).normalized, 0);
                    Bead(b, at + d * r * 3.4f - u * r * 0.35f, new Vector3(r * 1.3f, r * 3.2f, r * 1.5f), Tone(spor, 0.86f), (d - v * 0.15f).normalized, 0);
                    break;
                }
                case 2: // widening up to a flat squared top
                {
                    var top = at + d * r * 6f;
                    Rod(b, at, top, r * 1.2f, r * 2.2f, spor, Tone(spor, 1.05f), false);
                    Bead(b, top, new Vector3(r * 2.2f, r * 0.35f, r * 2.2f), Tone(spor, 0.92f), d, 0);
                    break;
                }
                case 3: // oval; some split into two gaping valves
                    if (rng.NextDouble() < 0.35)
                    {
                        var (u, v) = Across(d);
                        for (int k = -1; k <= 1; k += 2)
                            Bead(b, at + d * r * 2.6f + u * (k * r * 1.1f), new Vector3(r * 0.7f, r * 2.6f, r * 1.7f), spor, (d + u * (k * 0.35f)).normalized, 0);
                    }
                    else Bead(b, at + d * r * 2.8f, new Vector3(r * 2f, r * 3.1f, r * 2f), spor, d, 0);
                    break;
                case 4: // small ellipsoid
                    Bead(b, at + d * r * 1.8f, new Vector3(r * 1.6f, r * 2.1f, r * 1.6f), spor, d, 0);
                    break;
                case 5: // kidney, wider than tall, pale rim
                    Bead(b, at + d * r * 1.8f, new Vector3(r * 3.2f, r * 1.9f, r * 2.2f), spor, d, 0);
                    Bead(b, at + d * r * 1.8f, new Vector3(r * 3.35f, r * 0.35f, r * 2.3f), Color.Lerp(spor, Color.white, 0.4f), d, 0);
                    break;
                default: // round
                    Bead(b, at + d * r * 2f, new Vector3(r * 2.1f, r * 2.1f, r * 2.1f), spor, d, 0);
                    break;
            }
        }

        // Three wetland monocots (mi-g), `size` = cell size * m, heights relative to the generic Reed (0.1-0.19 size).
        // kind 0, common reed (Phragmites australis): a stand of tall, straight, unbranched culms clothed in
        //   alternate, flat, grey-green leaves that spread at 45-60 degrees and droop at the tips, each culm
        //   topped by a large, soft, feathery, purple-brown plume (panicle) that nods to one side.
        // kind 1, cattail (Typha latifolia): a fan of flat, erect, sword-shaped leaves from the base, and
        //   round stems about as tall carrying the dark brown "cigar" (female spike) with a thin tan spike
        //   (male) just above it.
        // kind 2, papyrus (Cyperus papyrus): leafless, smooth, dark green triangular culms, tallest of the
        //   three, each crowned by a globe "mop" of 100+ thread-like green rays with brown spikelets at the tips.
        static void AddMiReed(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, Color.Lerp(L(Color.white), new Color(0.42f, 0.56f, 0.3f), 0.55f), 0.05f);
            var fruit = TryColor(plant.fruit, out var fc) ? fc : new Color(0.5f, 0.35f, 0.25f);
            float a0 = Turn(rng);
            if (kind == 0)
            {
                for (int i = 0, n = rng.Next(4, 7); i < n; i++)
                {
                    var d = Around(a0 + i * 2.39996f);
                    var foot = root + d * size * Range(rng, 0f, 0.035f);
                    float H = size * Range(rng, 0.17f, 0.23f);
                    var lean = (up + d * Range(rng, 0.02f, 0.1f)).normalized;
                    var top = foot + lean * H;
                    AddLimb(b, foot, top, size * 0.0022f, size * 0.0015f, Tone(leaf, 0.85f));
                    for (int k = 0; k < 6; k++) // alternate spreading leaves
                    {
                        var at = Vector3.Lerp(foot, top, 0.12f + k * 0.12f);
                        var ld = (Around(Turn(rng)) * 1.1f + up).normalized;
                        Blade(b, at, ld, H * Range(rng, 0.28f, 0.36f), size * 0.0055f, H * 0.08f, Tone(leaf, Range(rng, 0.9f, 1.08f)), LeafCut.Strap);
                    }
                    var nod = Around(Turn(rng));
                    var plume = Vary(rng, Color.Lerp(fruit, new Color(0.6f, 0.48f, 0.42f), 0.3f), 0.06f);
                    for (int k = 0; k < 11; k++) // the feathery plume: soft drooping branches
                    {
                        var at = top - lean * H * 0.022f * k;
                        var bd = (up * 0.8f + nod * 0.7f + Around(Turn(rng)) * 0.45f).normalized;
                        Sliver(b, at, at + bd * H * Range(rng, 0.16f, 0.24f), size * 0.012f, Tone(plume, Range(rng, 0.9f, 1.1f)));
                    }
                }
                return;
            }
            if (kind == 1)
            {
                for (int i = 0, n = rng.Next(9, 13); i < n; i++)
                {
                    var d = Around(a0 + i * 2.39996f);
                    GrassBlade(b, root + d * size * Range(rng, 0f, 0.012f), d, size * Range(rng, 0.13f, 0.19f), Range(rng, 0.05f, 0.4f),
                               size * 0.0075f, Tone(leaf, Range(rng, 0.88f, 1.1f)));
                }
                for (int i = 0, n = rng.Next(1, 4); i < n; i++)
                {
                    var foot = root + Around(Turn(rng)) * size * 0.01f;
                    float H = size * Range(rng, 0.15f, 0.19f);
                    var dir = (up + Around(Turn(rng)) * 0.05f).normalized;
                    var c0 = foot + dir * H * 0.68f; var c1 = foot + dir * H * 0.86f;
                    AddLimb(b, foot, c0, size * 0.002f, size * 0.0018f, Tone(leaf, 0.85f));
                    TubeG(b, c0, c1, size * 0.0065f, size * 0.0065f, Vary(rng, fruit, 0.05f), 6);
                    Bead(b, c1, new Vector3(size * 0.0065f, size * 0.003f, size * 0.0065f), Vary(rng, fruit, 0.05f), dir, 0);
                    Bead(b, c0, new Vector3(size * 0.0065f, size * 0.003f, size * 0.0065f), Vary(rng, fruit, 0.05f), dir, 0);
                    AddLimb(b, c1, foot + dir * H, size * 0.0022f, size * 0.0008f, new Color(0.72f, 0.6f, 0.4f));
                }
                return;
            }
            for (int i = 0, n = rng.Next(5, 9); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * size * Range(rng, 0f, 0.04f);
                float H = size * Range(rng, 0.17f, 0.25f);
                var lean = (up + d * Range(rng, 0.05f, 0.25f)).normalized;
                var top = foot + lean * H;
                TubeG(b, foot, top, size * 0.0035f, size * 0.0018f, Tone(leaf, 0.82f), 3);
                var green = Tone(leaf, 1.1f);
                for (int k = 0; k < 22; k++) // the mop: thin rays radiating to a globe, spikelets at tips
                {
                    float el = Range(rng, -0.5f, 1.3f);
                    var rd = (Around(Turn(rng)) * Mathf.Cos(el) + up * Mathf.Sin(el) + lean * 0.4f).normalized;
                    var e = top + rd * H * Range(rng, 0.22f, 0.3f);
                    Sliver(b, top, e, size * 0.0026f, green);
                    Sliver(b, e, e + rd * H * 0.03f, size * 0.003f, Vary(rng, fruit, 0.06f));
                }
            }
        }

        // Ibyka amphikoma (Skog & Banks 1973; Middle Devonian, New York; iridopterid): a small bushy plant,
        // a main axis (~5 mm) bearing first-order branches in a loose helix,
        // each carrying helically to sub-whorled ultimate branchlets that fork 1-2 times into fine, slightly
        // incurved tips; some branchlets end in paired, recurved elongate sporangia. `s` = Horsetail scale.
        static void AddIbyka(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Vary(rng, Color.Lerp(L(Color.white), new Color(0.42f, 0.55f, 0.3f), 0.5f), 0.05f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.7f, 0.55f, 0.25f);
            for (int t = 0, nt = rng.Next(1, 3); t < nt; t++)
            {
                var foot = root + Around(Turn(rng)) * s * (t == 0 ? 0f : 0.15f);
                float H = s * Range(rng, 0.85f, 1.1f) * (t == 0 ? 1f : 0.75f);
                float r = H * 0.032f;
                var top = foot + (up + Around(Turn(rng)) * 0.08f).normalized * H;
                TubeG(b, foot - up * H * 0.02f, top, r, r * 0.6f, Tone(green, 0.85f), 5);
                float az = Turn(rng);
                for (int i = 0, n = rng.Next(6, 9); i < n; i++)
                {
                    float h = 0.25f + 0.7f * i / n;
                    az += 2.39996f;
                    var at = Vector3.Lerp(foot, top, h);
                    var d = (Around(az) * 1.1f + up * 0.8f).normalized;
                    float len = H * 0.36f * (1.1f - h * 0.6f);
                    var e = at + d * len;
                    TubeG(b, at, e, r * 0.55f, r * 0.35f, green, 4);
                    for (int k = 0; k < 5; k++) // ultimate branchlets, sub-whorled
                    {
                        var p = Vector3.Lerp(at, e, 0.3f + 0.14f * k);
                        var o = (Around(az + k * 1.9f) + up * 0.6f).normalized;
                        var q = p + o * len * 0.4f;
                        Sliver(b, p, q, r * 0.6f, Tone(green, 1.05f));
                        bool fert = rng.NextDouble() < 0.18;
                        for (int f = -1; f <= 1; f += 2)
                        {
                            var fd = (o + Vector3.Cross(o, up).normalized * f * 0.6f + up * 0.3f).normalized;
                            if (fert)
                                Bead(b, q + fd * len * 0.07f, new Vector3(r * 0.35f, len * 0.08f, r * 0.35f), Vary(rng, spor, 0.06f), (fd - up * 0.6f).normalized, 0);
                            else Sliver(b, q, q + fd * len * 0.2f, r * 0.45f, Tone(green, 1.1f));
                        }
                    }
                }
            }
        }

        // Two Rhynie chert plants (Early Devonian, Scotland; mi-g), both ~ 15-20 cm.
        // kind 0, Horneophyton lignieri (Kidston & Lang 1920; Eggert 1974): a lobed, tuberous corm on the
        //   ground from which smooth, naked axes ~2 mm rise and fork dichotomously 2-3 times; the tips end
        //   in elongate cylindrical sporangia, often themselves forked into 2-4 lobes (a columella inside).
        // kind 1, Nothia aphylla (El-Saadawy & Lacey 1979; Kerp et al. 2001): a creeping rhizome sending up
        //   slender axes covered in low, rounded emergences (bumpy), forking dichotomously and laterally;
        //   kidney-shaped sporangia on short, recurved stalks spread helically along the upper axes.
        // `s` = Cooksonia scale * 1.3.
        static void AddMiRhynie(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Rhynia), L(new Color(0.55f, 0.62f, 0.32f)), 0.45f);
            var spor = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, new Color(0.62f, 0.38f, 0.16f), 0.35f) : new Color(0.72f, 0.45f, 0.18f);
            float a0 = Turn(rng);
            var feet = new List<Vector3>();
            if (kind == 0)
            {
                for (int i = 0, n = rng.Next(3, 5); i < n; i++) // one bulbous, lobed corm under each axis
                {
                    var p = root + Around(a0 + i * 1.7f) * s * 0.08f;
                    Bead(b, p + up * s * 0.03f, new Vector3(s * 0.045f, s * 0.04f, s * 0.045f), Tone(green, 0.8f), up, 0);
                    feet.Add(p + up * s * 0.06f);
                }
            }
            else
            {
                var d = Around(a0);
                var a = root - d * s * 0.25f;
                var e = root + d * s * 0.25f;
                TubeG(b, a + up * s * 0.005f, e + up * s * 0.005f, s * 0.012f, s * 0.011f, Tone(green, 0.8f), 5);
                for (int i = 0, n = rng.Next(2, 4); i < n; i++) feet.Add(Vector3.Lerp(a, e, (i + 0.5f) / n) + up * s * 0.01f);
            }
            foreach (var foot in feet)
            {
                float H = s * Range(rng, 0.75f, 1.05f);
                float r = H * 0.014f;
                var c = Vary(rng, green, 0.07f);
                var lean = (up + Around(Turn(rng)) * Range(rng, 0.05f, 0.2f)).normalized;
                var p1 = foot + lean * H * (kind == 0 ? 0.55f : 0.4f);
                MiRhynAxis(b, rng, foot, p1, r, c, kind, spor);
                MiRhynFork(b, rng, p1, lean, H * 0.24f, r * 0.95f, 2, Turn(rng), c, spor, kind);
            }
        }

        static void MiRhynAxis(Builder b, System.Random rng, Vector3 from, Vector3 to, float r, Color c, int kind, Color spor)
        {
            TubeG(b, from, to, r, r * 0.95f, c, 5);
            if (kind != 1) return;
            var ax = to - from;
            for (int k = 0; k < 1; k++) // low rounded emergences
            {
                var at = from + ax * 0.5f + Around(Turn(rng)) * r * 0.8f;
                Bead(b, at, new Vector3(r * 0.6f, r * 0.9f, r * 0.6f), Tone(c, 0.92f), ax.normalized, 0);
            }
        }

        static void MiRhynFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor, int kind)
        {
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.3f, 0.5f))).normalized;
                var td = (d + Vector3.up * 0.6f).normalized;
                var to = from + (d + td).normalized * len;
                MiRhynAxis(b, rng, from, to, r, c, kind, spor);
                if (kind == 1 && depth <= 1) // Nothia: stalked kidney sporangia along the upper axes
                    for (int q = 0; q < 1; q++)
                    {
                        var at = Vector3.Lerp(from, to, 0.55f);
                        var o = Around(Turn(rng));
                        var e = at + (o + td * 0.3f).normalized * r * 2.5f;
                        TubeG(b, at, e, r * 0.4f, r * 0.35f, c, 4);
                        Bead(b, e - td * r * 0.6f, new Vector3(r * 1.9f, r * 1.3f, r * 1.4f), Vary(rng, spor, 0.07f), (o - td).normalized, 0);
                    }
                if (depth > 1)
                {
                    MiRhynFork(b, rng, to, td, len * Range(rng, 0.8f, 0.95f), r * 0.9f, depth - 1, plane + 1.5708f + Range(rng, -0.4f, 0.4f), c, spor, kind);
                    continue;
                }
                if (kind == 0) // elongate sporangium, often forked into lobes
                {
                    int lobes = rng.NextDouble() < 0.5 ? 1 : rng.Next(2, 4);
                    for (int l = 0; l < lobes; l++)
                    {
                        var ld = lobes == 1 ? td : (td + Around(plane + l * 2.1f) * 0.35f).normalized;
                        Bead(b, to + ld * r * 1.8f, new Vector3(r * 1.1f, r * 2f, r * 1.1f), Vary(rng, spor, 0.07f), ld, 0);
                    }
                }
                else Bead(b, to + td * r * 0.6f, new Vector3(r * 0.8f, r * 1.5f, r * 0.8f), Tone(c, 1.05f), td, 0); // blunt tip
            }
        }

        // ---- mi-g3: ground species from the third model-iterate pass (tools/dossiers/plants/<id>.md) ----

        // Small Silurian-Devonian vascular plants and Rhynie-type gametophytes (mi-g3). `s` = Cooksonia scale.
        //   0 Yarravia oblonga (Lang & Cookson 1935): smooth axes forking 2-3 times, each tip a terminal oblong
        //     synangium of ~5-6 elongate sporangia fused side by side round the axis (a ribbed little barrel)
        //   1 Renalia hueberi (Gensel 1976; Commons reconstruction): a straight main axis to ~30 cm bearing
        //     alternate laterals in a helix, each forking 2-3 times, the tips with kidney sporangia (wider than
        //     tall, a pale slit round the rim) in twos and threes; sterile laterals end in small hooks
        //   2 Huvenia kleui (Hass & Remy 1991): ridged axes forking a few times; elongate spindle sporangia
        //     borne singly along the upper axes on short pads, held close and upright
        //   3 Stockmansella langii (Fairon-Demaret 1985-86): slender, partly creeping sinuous axes; elongate
        //     ellipsoid sporangia attached singly at the side of the axes, angled out
        //   4 Lyonophyton rhyniensis (Remy & Remy 1980; gametophyte of Aglaophyton): unbranched upright axes
        //     (rarely forked near the top) each topped by a shallow, lobed cup bearing the antheridia
        //   5 Sciadophyton (Kidston & Lang; Remy et al. 1993): a flat rosette of 8-14 axes radiating from one
        //     point, ascending and forking once, each tip a small cup gametangiophore
        //   6 Kidstonophyton discoides (Remy & Hass 1991; male gametophyte of Nothia): upright axes topped by
        //     a broad flat disc (wider than a cup, its rim barely raised) studded with antheridia
        //   7 Remyophyton delicatulum (Kerp et al. 2004; gametophyte of Rhynia gwynne-vaughanii): a creeping
        //     rhizome with delicate upright axes forking 1-2 times, the tips with tiny cup gametangiophores
        static void AddG3Early(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var green = Color.Lerp(L(Rhynia), L(new Color(0.55f, 0.62f, 0.32f)), 0.45f);
            var spor = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, new Color(0.62f, 0.38f, 0.16f), 0.3f) : new Color(0.72f, 0.45f, 0.18f);
            float a0 = Turn(rng);
            if (kind == 1) // Renalia: tall main axes with helical forking laterals
            {
                for (int t = 0, nt = 1; t < nt; t++) // (mi-g4) one plant a clump, drawn larger: tile budget
                {
                    var foot = root + Around(a0 + t * 2.4f) * s * (t == 0 ? 0.02f : Range(rng, 0.14f, 0.24f));
                    float H = s * Range(rng, 1.35f, 1.7f) * (t == 0 ? 1f : 0.8f);
                    float r = s * 0.022f;
                    var c = Vary(rng, green, 0.06f);
                    var top = foot + (up + Around(Turn(rng)) * 0.06f).normalized * H;
                    var mid = Vector3.Lerp(foot, top, 0.5f) + Around(Turn(rng)) * H * 0.025f;
                    TubeG(b, foot - up * H * 0.02f, mid, r, r * 0.85f, c, 5);
                    TubeG(b, mid, top, r * 0.85f, r * 0.55f, c, 5);
                    G3Fork(b, rng, top, up, H * 0.07f, r * 0.5f, 1, Turn(rng), c, spor, 1);
                    float az = Turn(rng);
                    for (int i = 0, n = rng.Next(5, 8); i < n; i++)
                    {
                        float h = 0.28f + 0.62f * i / n;
                        az += 2.39996f;
                        var at = Vector3.Lerp(foot, top, h) + (h < 0.5f ? (mid - Vector3.Lerp(foot, top, 0.5f)) * (h / 0.5f) : (mid - Vector3.Lerp(foot, top, 0.5f)) * ((1f - h) / 0.5f));
                        var d = (Around(az) * 1.0f + up * 0.75f).normalized;
                        float len = H * Range(rng, 0.13f, 0.18f) * (1.15f - h * 0.5f);
                        var e = at + d * len;
                        TubeG(b, at, e, r * 0.55f, r * 0.45f, c, 3);
                        var td = (d + up * 0.6f).normalized;
                        if (h < 0.4f && rng.NextDouble() < 0.5) { G3Fork(b, rng, e, td, len * 0.45f, r * 0.42f, 1, az + 1.57f, c, spor, 9); continue; } // sterile, hooked
                        G3Fork(b, rng, e, td, len * 0.42f, r * 0.42f, rng.NextDouble() < 0.4 ? 2 : 1, az + 1.57f, c, spor, 1);
                    }
                }
                return;
            }
            if (kind == 5) // Sciadophyton: a radiating rosette
            {
                var c = Vary(rng, green, 0.06f);
                for (int i = 0, n = rng.Next(10, 15); i < n; i++)
                {
                    float az = a0 + i * Mathf.PI * 2f / n + Range(rng, -0.2f, 0.2f);
                    var d = Around(az);
                    float len = s * Range(rng, 0.45f, 0.7f);
                    float r = s * 0.021f;
                    var p1 = root + d * len * 0.55f + up * len * 0.12f;
                    var p2 = root + d * len + up * len * Range(rng, 0.35f, 0.6f);
                    TubeG(b, root + up * s * 0.005f, p1, r, r * 0.9f, c, 3);
                    if (rng.NextDouble() < 0.45)
                        for (int k = -1; k <= 1; k += 2)
                        {
                            var q = p2 + Vector3.Cross(d, up) * (k * len * 0.14f);
                            TubeG(b, p1, q, r * 0.85f, r * 0.75f, c, 4);
                            G3Cup(b, rng, q, (q - p1).normalized, r * 2.4f, spor, c, false, true);
                        }
                    else
                    {
                        TubeG(b, p1, p2, r * 0.9f, r * 0.8f, c, 4);
                        G3Cup(b, rng, p2, (p2 - p1).normalized, r * 2.6f, spor, c, false, true);
                    }
                }
                return;
            }
            if (kind == 7) // Remyophyton: creeping rhizome, delicate forking uprights with tiny cups
            {
                var d = Around(a0);
                var a = root - d * s * 0.3f; var e = root + d * s * 0.3f;
                var mid = root + Vector3.Cross(d, up) * s * 0.06f;
                var c0 = Tone(green, 0.85f);
                TubeG(b, a + up * s * 0.006f, mid + up * s * 0.006f, s * 0.011f, s * 0.011f, c0, 4);
                TubeG(b, mid + up * s * 0.006f, e + up * s * 0.006f, s * 0.011f, s * 0.01f, c0, 4);
                for (int i = 0, n = rng.Next(3, 6); i < n; i++)
                {
                    float t = (i + 0.5f) / n;
                    var foot = (t < 0.5f ? Vector3.Lerp(a, mid, t * 2f) : Vector3.Lerp(mid, e, t * 2f - 1f)) + up * s * 0.008f;
                    float H = s * Range(rng, 0.5f, 0.85f);
                    float r = s * 0.013f;
                    var c = Vary(rng, green, 0.07f);
                    var lean = (up + Around(Turn(rng)) * Range(rng, 0.05f, 0.25f)).normalized;
                    var p1 = foot + lean * H * 0.5f;
                    TubeG(b, foot, p1, r, r * 0.95f, c, 4);
                    G3Fork(b, rng, p1, lean, H * 0.28f, r * 0.9f, rng.NextDouble() < 0.5 ? 2 : 1, Turn(rng), c, spor, 7);
                }
                return;
            }
            int axes = kind == 4 || kind == 6 ? rng.Next(4, 7) : kind == 0 ? rng.Next(2, 5) : rng.Next(3, 5);
            for (int i = 0; i < axes; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0.02f, 0.18f);
                float H = s * Range(rng, 0.75f, 1.05f) * (kind == 2 ? 1.3f : kind == 0 ? 1.1f : kind == 3 ? 0.85f : kind == 6 ? 0.75f : 0.85f);
                float r = H * (kind == 2 ? 0.016f : kind == 3 ? 0.017f : kind == 4 || kind == 6 ? 0.024f : 0.017f);
                var c = Vary(rng, green, 0.07f);
                if (kind == 4 || kind == 6) // gametophyte uprights topped by a cup or disc
                {
                    var lean = (up + d * Range(rng, 0.05f, 0.25f)).normalized;
                    var top = foot + lean * H;
                    var mid = Vector3.Lerp(foot, top, 0.5f) + Around(Turn(rng)) * H * 0.03f;
                    TubeG(b, foot - up * H * 0.02f, mid, r * 1.1f, r, c, 5);
                    if (kind == 4 && rng.NextDouble() < 0.25) // forked near the top: two cups
                    {
                        var side = Vector3.Cross(lean, up).normalized;
                        for (int k = -1; k <= 1; k += 2)
                        {
                            var q = top + side * (k * H * 0.12f);
                            TubeG(b, mid, q, r, r * 0.95f, c, 5);
                            G3Cup(b, rng, q, (q - mid).normalized, r * 3.2f, spor, c, false);
                        }
                        continue;
                    }
                    TubeG(b, mid, top, r, r * 1.05f, c, 5);
                    G3Cup(b, rng, top, (top - mid).normalized, r * (kind == 6 ? 5f : 3.6f), spor, c, kind == 6);
                    continue;
                }
                var lean2 = (up + d * Range(rng, 0.05f, kind == 3 ? 0.6f : 0.22f)).normalized;
                if (kind == 3) // creeping first, then up
                {
                    var bend = foot + (d + up * 0.15f).normalized * H * 0.3f;
                    TubeG(b, foot + up * s * 0.005f, bend, r, r, c, 4);
                    foot = bend;
                    lean2 = (up + d * 0.35f).normalized;
                }
                var p1 = foot + lean2 * H * 0.4f;
                G3Stem(b, rng, foot - up * H * 0.02f, p1, r, c, kind == 3);
                if (kind == 2) G3Ridges(b, foot, p1, r, c);
                int forks = kind == 0 ? (rng.NextDouble() < 0.6 ? 1 : 2) : 2;
                G3Fork(b, rng, p1, lean2, H * 0.6f / (forks + 0.4f), r * 0.95f, forks, Turn(rng), c, spor, kind);
            }
        }

        static void G3Stem(Builder b, System.Random rng, Vector3 from, Vector3 to, float r, Color c, bool sinuous)
        {
            if (sinuous)
            {
                var mid = Vector3.Lerp(from, to, 0.5f) + Around(Turn(rng)) * (to - from).magnitude * 0.1f;
                TubeG(b, from, mid, r, r * 0.97f, c, 4);
                TubeG(b, mid, to, r * 0.97f, r * 0.95f, c, 4);
            }
            else TubeG(b, from, to, r, r * 0.95f, c, 4);
        }


        // Devonian-Carboniferous leafless or tiny-leaved branching plants (mi-g3). `s` = Horsetail / GroundFern scale.
        //   0 Hyenia elegans (Schweitzer 1972; Fairon-Demaret & Berry): a creeping rhizome sending up 3-6 slender
        //     shoots densely set with helical, upward-angled appendages that fork 1-2 times (~1/6 the shoot);
        //     near the tops, fertile appendages with paired, recurved elongate sporangia
        //   1 Trimerophyton robustius (Hopping 1956; Kasper & Andrews 1972): a stout main axis to ~1 m with helical
        //     laterals that split into three, each forking again 2-3 times into drooping clusters of fusiform sporangia
        //   2 Stauropteris oldhamia (Surange 1952; Taylor et al. 2009): a leafless, finely branched bush, every axis
        //     bearing its branches in opposite pairs, pair after pair at right angles (four ranks), the finest
        //     tips ending in tiny round sporangia
        //   3 Eophyllophyton bellum (Hao & Beck 1993): a few cm high; slender forking axes bearing helically set
        //     tiny fan leaves (wedge-shaped, cut 2-3 times into narrow lobes); fertile leaves with paired
        //     sporangia in their cup
        static void AddG3Devonian(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var green = Vary(rng, Color.Lerp(L(Color.white), new Color(0.42f, 0.55f, 0.3f), 0.5f), 0.05f);
            var spor = TryColor(plant.fruit, out var fc) ? Color.Lerp(fc, new Color(0.6f, 0.4f, 0.18f), 0.25f) : new Color(0.7f, 0.5f, 0.22f);
            float a0 = Turn(rng);
            if (kind == 0)
            {
                var d = Around(a0);
                var a = root - d * s * 0.3f; var e = root + d * s * 0.3f;
                TubeG(b, a + up * s * 0.004f, e + up * s * 0.004f, s * 0.012f, s * 0.011f, Tone(green, 0.7f), 4);
                for (int i = 0, n = rng.Next(3, 5); i < n; i++)
                {
                    var foot = Vector3.Lerp(a, e, (i + Range(rng, 0.2f, 0.8f)) / n);
                    float H = s * Range(rng, 0.65f, 1f);
                    float r = s * 0.012f;
                    var top = foot + (up + Around(Turn(rng)) * Range(rng, 0.05f, 0.18f)).normalized * H;
                    TubeG(b, foot, top, r, r * 0.6f, Tone(green, 0.88f), 4);
                    float az = Turn(rng);
                    for (int k = 0, nk = rng.Next(12, 15); k < nk; k++)
                    {
                        float h = 0.18f + 0.8f * k / nk;
                        az += 2.39996f;
                        var at = Vector3.Lerp(foot, top, h);
                        var o = (Around(az) + up * 1.3f).normalized;
                        float len = H * Range(rng, 0.2f, 0.26f);
                        var m = at + o * len * 0.45f;
                        Sliver(b, at, m, r * 1.6f, green);
                        bool fert = h > 0.6f && rng.NextDouble() < 0.5;
                        for (int f = -1; f <= 1; f += 2)
                        {
                            var od = (o + Vector3.Cross(o, up).normalized * (f * 0.45f) + up * 0.2f).normalized;
                            var q = m + od * len * 0.55f;
                            if (fert)
                            {
                                Sliver(b, m, q, r * 1.1f, green);
                                Bead(b, q - up * len * 0.08f, new Vector3(r * 0.8f, len * 0.13f, r * 0.8f), Vary(rng, spor, 0.06f), (od - up * 1.4f).normalized, 0);
                            }
                            else Sliver(b, m, q, r * 1.4f, Tone(green, 1.06f));
                        }
                    }
                }
                return;
            }
            if (kind == 1)
            {
                for (int t = 0, nt = rng.Next(1, 3); t < nt; t++)
                {
                    var foot = root + Around(a0 + t * 2.5f) * s * (t == 0 ? 0f : 0.25f);
                    float H = s * Range(rng, 1.1f, 1.4f) * (t == 0 ? 1f : 0.75f);
                    float r = s * 0.018f;
                    var top = foot + (up + Around(Turn(rng)) * 0.06f).normalized * H;
                    TubeG(b, foot - up * H * 0.02f, top, r, r * 0.45f, Tone(green, 0.85f), 5);
                    float az = Turn(rng);
                    for (int i = 0, n = rng.Next(4, 6); i < n; i++)
                    {
                        float h = 0.3f + 0.65f * i / n;
                        az += 2.39996f;
                        var at = Vector3.Lerp(foot, top, h);
                        var o = (Around(az) + up * 0.7f).normalized;
                        float len = H * 0.24f * (1.2f - h * 0.5f);
                        var e = at + o * len;
                        TubeG(b, at, e, r * 0.45f, r * 0.35f, green, 4);
                        for (int k = 0; k < 3; k++) // trifurcation
                        {
                            var kd = (o + Around(az + (k - 1) * 1.3f) * 0.6f + up * 0.35f).normalized;
                            var q = e + kd * len * 0.45f;
                            TubeG(b, e, q, r * 0.32f, r * 0.26f, green, 3);
                            bool fert = h > 0.4f && rng.NextDouble() < 0.6;
                            for (int f = -1; f <= 1; f += 2)
                            {
                                var fd = (kd + Vector3.Cross(kd, up).normalized * (f * 0.5f)).normalized;
                                var w = q + fd * len * 0.28f;
                                Sliver(b, q, w, r * 0.7f, green);
                                if (fert) // a drooping cluster of fusiform sporangia
                                    for (int c = 0; c < 2; c++)
                                    {
                                        var cd = (-up * 1.2f + fd * 0.5f + Around(az + c * 3.1f) * 0.35f).normalized;
                                        Bead(b, w + cd * len * 0.13f, new Vector3(r * 0.42f, len * 0.15f, r * 0.42f), Vary(rng, spor, 0.07f), cd, 0);
                                    }
                            }
                        }
                    }
                }
                return;
            }
            if (kind == 2)
            {
                for (int t = 0, nt = rng.Next(1, 3); t < nt; t++)
                {
                    var foot = root + Around(a0 + t * 2.3f) * s * (t == 0 ? 0f : 0.15f);
                    float H = s * Range(rng, 0.7f, 0.95f);
                    var dir = (up + Around(Turn(rng)) * 0.15f).normalized;
                    G3Stauro(b, rng, foot, dir, H, s * 0.018f, 3, Turn(rng), green, spor);
                }
                return;
            }
            // Eophyllophyton
            for (int t = 0, nt = rng.Next(3, 6); t < nt; t++)
            {
                var d = Around(a0 + t * 2.39996f);
                var foot = root + d * s * Range(rng, 0.02f, 0.15f);
                float H = s * Range(rng, 0.45f, 0.65f);
                float r = s * 0.008f;
                var lean = (up + d * Range(rng, 0.1f, 0.35f)).normalized;
                var mid = foot + lean * H * 0.5f;
                TubeG(b, foot, mid, r, r * 0.9f, Tone(green, 0.85f), 4);
                for (int f = -1; f <= 1; f += 2)
                {
                    var fd = (lean + Vector3.Cross(lean, up).normalized * (f * 0.4f)).normalized;
                    var top = mid + fd * H * 0.5f;
                    TubeG(b, mid, top, r * 0.85f, r * 0.6f, Tone(green, 0.85f), 3);
                    float az = Turn(rng);
                    var ax = top - foot;
                    for (int k = 0; k < 6; k++)
                    {
                        float h = 0.2f + 0.8f * k / 6f;
                        az += 2.39996f;
                        var at = k < 3 ? Vector3.Lerp(foot, mid, 0.4f + h) : Vector3.Lerp(mid, top, (k - 3) / 3f + 0.15f);
                        var o = (Around(az) + up * 0.5f).normalized;
                        float ll = H * 0.3f;
                        G3Fan(b, at, o, ll, ll * 0.9f, 3, Vary(rng, Tone(green, 1.08f), 0.06f));
                        if (h > 0.5f && rng.NextDouble() < 0.4)
                            Bead(b, at + o * ll * 0.45f + up * ll * 0.12f, new Vector3(ll * 0.1f, ll * 0.14f, ll * 0.1f), Vary(rng, spor, 0.06f), o, 0);
                    }
                }
            }
        }

        // a small wedge-shaped leaf cut into `lobes` narrow lobes, from `at` along `dir`
        static void G3Fan(Builder b, Vector3 at, Vector3 dir, float len, float width, int lobes, Color c)
        {
            dir.Normalize();
            var side = Vector3.Cross(Vector3.up, dir);
            side = side.sqrMagnitude < 1e-4f ? Vector3.right : side.normalized;
            var neck = at + dir * len * 0.4f;
            Sheet(b, at, neck + side * width * 0.12f, neck - side * width * 0.12f, c);
            for (int k = 0; k < lobes; k++)
            {
                float x0 = (k / (float)lobes - 0.5f), x1 = ((k + 0.85f) / lobes - 0.5f), xm = (x0 + x1) * 0.5f;
                var tip = at + dir * len * (0.92f + 0.08f * Mathf.Cos(xm * 3f)) + side * width * xm * 1.1f + Vector3.up * len * 0.05f;
                var tip0 = tip - side * width * (x1 - x0) * 0.35f; var tip1 = tip + side * width * (x1 - x0) * 0.35f;
                Sheet(b, neck + side * width * x0 * 0.3f, neck + side * width * x1 * 0.3f, tip1, Tone(c, k % 2 == 0 ? 1f : 0.94f));
                Sheet(b, neck + side * width * x0 * 0.3f, tip1, tip0, Tone(c, k % 2 == 0 ? 1.03f : 0.97f));
            }
        }

        // Stauropteris: an axis with opposite pairs of branches, each pair turned 90 degrees from the last
        static void G3Stauro(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor)
        {
            var to = from + dir * len;
            if (depth == 0)
            {
                Sliver(b, from, to, r * 2.2f, c);
                if (rng.NextDouble() < 0.4) Bead(b, to, new Vector3(r * 2.2f, r * 2.2f, r * 2.2f), Vary(rng, spor, 0.08f), dir, 0);
                return;
            }
            TubeG(b, from, to, r, r * 0.7f, Tone(c, 0.9f), depth >= 2 ? 4 : 3);
            int pairs = depth == 3 ? 3 : depth == 2 ? 2 : 1;
            for (int k = 0; k < pairs; k++)
            {
                float h = 0.3f + 0.65f * k / pairs;
                var at = Vector3.Lerp(from, to, h);
                var side = Around(plane + k * 1.5708f);
                side = (side - dir * Vector3.Dot(side, dir)).normalized;
                for (int f = -1; f <= 1; f += 2)
                {
                    var bd = (dir * 0.9f + side * f).normalized;
                    G3Stauro(b, rng, at, (bd + Vector3.up * 0.25f).normalized, len * (depth == 3 ? 0.42f : 0.5f) * (1.1f - h * 0.4f), r * 0.62f, depth - 1, plane + 0.8f, c, spor);
                }
            }
        }


        // Devonian simple thalloid liverworts (mi-g3), lying flat in overlapping, dichotomously forking ribbons
        // with a raised midrib (costa). `r` = Moss scale.
        //   0 Metzgeriothallus sharonae (Hernick et al. 2008, Givetian, Cairo NY): narrow ribbons ~1-2 mm wide,
        //     forking 3 times, a distinct thick costa, lamina one cell thick (pale and thin), like living Metzgeria
        //   1 Pallaviciniites devonicus (Hueber 1961; Schuster 1966, Frasnian NY): broader ribbons with a costa and
        //     wide wavy wings (Pallavicinia-like), forking only 1-2 times
        static void AddG3Thalloid(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant, int kind)
        {
            var green = Vary(rng, L(new Color(1f, 1f, 0.92f)), 0.05f);
            float a0 = Turn(rng);
            for (int i = 0, n = kind == 0 ? rng.Next(5, 7) : rng.Next(4, 6); i < n; i++)
            {
                float a = a0 + i * 2.39996f;
                var foot = root + Around(a + 1.6f) * r * Range(rng, 0.05f, 0.45f) + Vector3.up * 0.008f * r * i;
                float len = r * (kind == 0 ? Range(rng, 0.3f, 0.4f) : Range(rng, 0.42f, 0.55f));
                float w = r * (kind == 0 ? Range(rng, 0.08f, 0.1f) : Range(rng, 0.16f, 0.2f));
                G3Thallus(b, rng, foot, Around(a + Range(rng, -0.4f, 0.4f)), len, w, kind == 0 ? 2 : (rng.NextDouble() < 0.5 ? 1 : 2),
                          Tone(green, Range(rng, 0.9f, 1.08f)), kind == 0 ? 0.42f : 0.5f, kind == 1);
            }
        }

        static void G3Thallus(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float width, int levels, Color c, float spread, bool wavy)
        {
            var up = Vector3.up;
            dir.y = 0f; dir.Normalize();
            var side = new Vector3(-dir.z, 0f, dir.x);
            int seg = levels == 0 ? 2 : 1;
            float lift = levels == 0 ? 0.16f : 0.04f;
            Vector3 P(float t) => foot + dir * len * t + up * len * lift * t * t;
            float W(float t) => width * 0.5f * (0.75f + 0.25f * Mathf.Sin(Mathf.PI * Mathf.Min(1f, t * 1.2f)));
            var costa = Tone(c, 0.72f);
            for (int i = 0; i < seg; i++)
            {
                float t0 = i / (float)seg, t1 = (i + 1) / (float)seg;
                var p0 = P(t0); var p1 = P(t1);
                for (int k = -1; k <= 1; k += 2)
                {
                    float wv0 = wavy ? width * 0.12f * Mathf.Sin(t0 * 9f + k) : 0f, wv1 = wavy ? width * 0.12f * Mathf.Sin(t1 * 9f + k) : 0f;
                    var e0 = p0 + side * (k * W(t0)) + up * wv0;
                    var e1 = p1 + side * (k * W(t1)) + up * wv1;
                    Sheet(b, p0 + up * width * 0.06f, e0, e1, Tone(c, k < 0 ? 1.05f : 0.96f));
                    Sheet(b, p0 + up * width * 0.06f, e1, p1 + up * width * 0.06f, Tone(c, k < 0 ? 1.02f : 0.94f));
                }
                Sliver(b, p0 + up * width * 0.08f, p1 + up * width * 0.08f, width * 0.16f, costa); // the costa
            }
            var end = P(1f);
            if (levels > 0)
            {
                float s = spread * Range(rng, 0.85f, 1.15f), tw = Range(rng, -0.12f, 0.12f);
                for (int k = -1; k <= 1; k += 2)
                    G3Thallus(b, rng, end - dir * width * 0.2f, Quaternion.AngleAxis((k * s + tw) * Mathf.Rad2Deg, up) * dir,
                              len * Range(rng, 0.75f, 0.92f), width * 0.92f, levels - 1, Tone(c, Range(rng, 1f, 1.05f)), spread, wavy);
                return;
            }
            // a rounded, slightly notched tip
            var tip = end + dir * width * 0.4f;
            for (int k = -1; k <= 1; k += 2)
                Sheet(b, end + side * (k * W(1f)), end + dir * width * 0.35f + side * (k * width * 0.3f), tip - side * (k * width * 0.02f), Tone(c, 1.06f));
            Sheet(b, end - side * W(1f), end + side * W(1f), tip, Tone(c, 1.04f));
        }


        // Slender forking bennettitalean shrubs (mi-g3). `s` = Bennettitalean scale (0.8 x cell).
        //   0 Wielandiella angustifolia (Nathorst 1909 restoration; Rhaetian, Sweden): a thin stem forking
        //     dichotomously 2-3 times; at every fork a tuft of narrow Anomozamites leaves (short blunt segments)
        //     and, in the fork, a small short-stalked flower (an ovulate cone in a cup of bracts)
        //   1 Williamsoniella coronata (Thomas 1915; Bajocian, Yorkshire): the same slender forking habit, but the
        //     leaves are simple, entire, strap-shaped Nilssoniopteris with a midrib, and the small bisexual
        //     flowers on stalks among them carry a crown of ~12 upturned microsporophylls round a central cone
        static void AddG3Wielandiella(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = L(new Color(0.25f, 0.43f, 0.2f));
            var bark = new Color(0.36f, 0.3f, 0.22f);
            var flower = TryColor(plant.blossom, out var bc) ? bc : new Color(0.9f, 0.7f, 0.4f);
            float H = s * Range(rng, 0.16f, 0.22f);
            float r = s * 0.0065f;
            var lean = (up + Around(Turn(rng)) * 0.08f).normalized;
            var top = root + lean * H * 0.45f;
            TubeG(b, root - up * 0.005f * s, top, r * 1.25f, r, bark, 5);
            G3WielFork(b, rng, top, lean, H * 0.3f, r * 0.85f, rng.NextDouble() < 0.7 ? 2 : 3, Turn(rng), leaf, bark, flower, s, kind);
        }

        static void G3WielFork(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float r, int depth, float plane, Color leaf, Color bark, Color flower, float s, int kind)
        {
            var up = Vector3.up;
            // the leaf tuft at the fork
            int nl = kind == 0 ? rng.Next(4, 6) : rng.Next(5, 8);
            float a0 = Turn(rng);
            for (int i = 0; i < nl; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                float l = s * Range(rng, 0.05f, 0.065f) * (depth == 0 ? 0.9f : 1f);
                var c = Vary(rng, leaf, 0.07f);
                if (kind == 0) // a long narrow Anomozamites leaf, its short segments drawn as faint cross-bands
                {
                    var d = (az * Mathf.Cos(0.55f) + up * Mathf.Sin(0.55f) * Range(rng, 0.7f, 1.3f)).normalized;
                    Blade(b, at, d, l * 1.5f, l * 0.11f, l * 0.3f, c, LeafCut.Strap);
                }
                else
                {
                    var d = (az * Mathf.Cos(0.6f) + up * Mathf.Sin(0.6f) * Range(rng, 0.7f, 1.3f)).normalized;
                    Blade(b, at, d, l * 1.1f, l * 0.16f, l * 0.25f, c, LeafCut.Strap);
                    Sliver(b, at + up * l * 0.01f, at + d * l * 0.95f + Vector3.down * l * 0.15f, l * 0.02f, Tone(c, 0.75f)); // the midrib
                }
            }
            // the flower in the fork
            if (depth > 0 || rng.NextDouble() < 0.5)
            {
                var fd = (up * 1.6f + Around(plane + 1.57f) * 0.4f).normalized;
                var fc = at + fd * s * (kind == 0 ? 0.022f : 0.012f);
                TubeG(b, at, fc, r * 0.55f, r * 0.5f, bark, 4);
                float R = s * 0.006f;
                if (kind == 0)
                {
                    Cup(b, rng, fc, fd, R * 1.2f, R * 1.4f, 7, 0.3f, Vary(rng, Color.Lerp(flower, bark, 0.35f), 0.05f));
                    Bead(b, fc + fd * R * 1.2f, new Vector3(R * 0.9f, R * 1.4f, R * 0.9f), Vary(rng, flower, 0.06f), fd, 0);
                }
                else
                {
                    var (u, v) = Across(fd);
                    for (int k = 0; k < 10; k++) // the crown of microsporophylls
                    {
                        float a = k * Mathf.PI * 2f / 10f;
                        var rad = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                        Sliver(b, fc + rad * R * 0.4f, fc + rad * R * 1.3f + fd * R * 2.2f, R * 0.55f, Vary(rng, flower, 0.07f));
                    }
                    Bead(b, fc + fd * R * 0.9f, new Vector3(R * 0.6f, R * 1.1f, R * 0.6f), Tone(flower, 0.75f), fd, 0);
                }
            }
            if (depth == 0) return;
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.55f, 0.75f))).normalized;
                d = (d + up * 0.25f).normalized;
                var to = at + d * len;
                TubeG(b, at, to, r, r * 0.85f, bark, 4);
                G3WielFork(b, rng, to, d, len * Range(rng, 0.75f, 0.9f), r * 0.8f, depth - 1, plane + 1.5708f + Range(rng, -0.4f, 0.4f), leaf, bark, flower, s, kind);
            }
        }


        // Late Palaeozoic-Mesozoic ground ferns and seed ferns drawn from the shared GFrond (mi-g3). `s` = GroundFern scale.
        //   0 Eusphenopteris (Lyginopteridales; van Amerom 1975): long, low-arching tripinnate fronds of small,
        //     rounded, lobed (sphenopteroid) pinnules, scrambling over each other; small seeds at some pinna tips
        //   1 Corynepteris (Zygopteridales; Galtier & Scott): a small tangled fern of low fronds, pinnae close-set
        //     with toothed Alloiopteris pinnules, rings of 5-7 synangial sporangia under the fertile pinnae
        //   2 Ankyropteris (Zygopteridales): a creeping-scrambling rhizome with spaced, upright, finely
        //     bipinnate fronds whose pinnae stand in four rows (two planes), aphlebiae at the frond bases
        //   3 Emplectopteris triangularis (Cathaysian seed fern, Halle 1927): broad, triangular bipinnate fronds of
        //     blunt tongue-shaped pinnules; oval seeds borne on the pinnule surfaces
        //   4 Eboracia lobifolia (Dicksoniaceae; Thomas 1911): tufted bipinnate fronds, pinnules oblong and lobed,
        //     fertile pinnae contracted with marginal sori
        //   5 Onychiopsis psilotoides (Stokes & Webb): tufts of erect, finely dissected fronds of narrow linear
        //     segments (like Onychium), the fertile ones of pod-like segments
        //   6 Rhacopteris (Early Carboniferous; Kidston): once-pinnate fronds with alternate fan- or rhomb-shaped
        //     pinnae deeply cut into narrow lobes along a slender rachis, fertile pinnae as sporangial tufts
        static void AddG3Fern(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Color.Lerp(L(FernGreen), L(FernLight), Range(rng, 0.4f, 0.75f));
            var stalk = Tone(leaf, 0.75f);
            var spore = TryColor(plant.fruit, out var fc) ? fc : new Color(0.72f, 0.42f, 0.18f);
            float a0 = Turn(rng);
            if (kind == 2) // rhizome with spaced upright fronds
            {
                var d = Around(a0);
                var a = root - d * s * 0.35f; var e = root + d * s * 0.35f;
                Rod(b, a + up * s * 0.01f, e + up * s * 0.01f, s * 0.018f, s * 0.016f, new Color(0.3f, 0.24f, 0.16f), stalk, false);
                for (int i = 0, n = rng.Next(3, 5); i < n; i++)
                {
                    var foot = Vector3.Lerp(a, e, (i + 0.5f) / n) + up * s * 0.015f;
                    var az = Around(a0 + Mathf.PI * 0.5f * ((i & 1) == 0 ? 1f : -1f) + Range(rng, -0.4f, 0.4f));
                    float L = s * Range(rng, 0.55f, 0.75f);
                    var c = Vary(rng, leaf, 0.06f);
                    GFrond(b, foot, az, L, Range(rng, 1.05f, 1.3f), 0.12f, 0.15f, 5, 0.3f, 0.5f, 3, 0.22f, false, c, stalk, 0.2f, spore, 0.8f);
                    // the second plane of pinnae (quadriseriate), set at right angles
                    var side = Vector3.Cross(up, az).normalized;
                    GFrond(b, foot + up * L * 0.2f, (az + side * 0.01f).normalized, L * 0.8f, Range(rng, 1.2f, 1.4f), 0.08f, 0.2f, 3, 0.22f, 0.5f, 2, 0.22f, false, Tone(c, 0.94f), stalk, 0f, spore, 0.8f);
                    for (int k = -1; k <= 1; k += 2) // aphlebiae: small dissected leaflets at the frond base
                        G3Fan(b, foot + up * L * 0.03f, (side * k + az * 0.3f + up * 0.4f).normalized, L * 0.12f, L * 0.1f, 4, Tone(c, 0.9f));
                }
                return;
            }
            int nf = kind switch { 0 => rng.Next(3, 5), 1 => rng.Next(4, 6), 3 => rng.Next(3, 5), 4 => rng.Next(4, 6), 5 => rng.Next(6, 9), _ => rng.Next(5, 8) };
            if (kind == 3) nf = rng.Next(2, 4); // (mi-g4) Emplectopteris: 2-3 broad fronds (drawn larger), tile budget
            for (int i = 0; i < nf; i++)
            {
                float t = nf > 1 ? i / (float)(nf - 1) : 0f;
                var az = Around(a0 + i * 2.39996f);
                var foot = root + az * s * 0.03f + up * s * 0.01f;
                var c = Vary(rng, leaf, 0.07f);
                bool fert = rng.NextDouble() < 0.35;
                switch (kind)
                {
                    case 0: // long low arching scramblers, lacy tripinnate (pinnae of lobed pinnules)
                    {
                        float L = s * Range(rng, 0.95f, 1.25f);
                        GFrond(b, foot, az, L, Range(rng, 0.45f, 0.75f), Range(rng, 0.35f, 0.5f), 0.1f, 6, 0.3f, 0.45f, 4, 0.22f, false, c, stalk, 0f, spore, 0.8f);
                        if (fert) Bead(b, foot + az * L * 0.55f + up * L * 0.12f, new Vector3(L * 0.018f, L * 0.025f, L * 0.018f), Vary(rng, spore, 0.06f), up, 0);
                        break;
                    }
                    case 1: // low tangled small fronds, close-set toothed pinnae
                    {
                        float L = s * Range(rng, 0.5f, 0.7f);
                        GFrond(b, foot, az, L, Range(rng, 0.5f, 0.9f), 0.25f, 0.08f, 6, 0.28f, 0.35f, 3, 0.22f, false, c, stalk, fert ? 0.3f : 0f, spore, 0.85f);
                        break;
                    }
                    case 3: // broad triangular fronds, tongue pinnules, seeds on them
                    {
                        float L = s * Range(rng, 0.9f, 1.15f);
                        GFrond(b, foot, az, L, Mathf.Lerp(0.6f, 1f, t) + Range(rng, -0.1f, 0.1f), 0.25f, 0.12f, 4, 0.45f, 0.35f, 4, 0.17f, true, c, stalk, 0f, spore, 1f);
                        if (fert)
                            for (int k = 0; k < 3; k++)
                            {
                                var sp = foot + (az * Mathf.Cos(0.7f) + up * Mathf.Sin(0.7f)) * L * (0.35f + 0.18f * k) + Vector3.Cross(up, az).normalized * L * 0.12f * (k % 2 == 0 ? 1f : -1f);
                                Bead(b, sp, new Vector3(L * 0.018f, L * 0.012f, L * 0.025f), Vary(rng, spore, 0.06f), up, 0);
                            }
                        break;
                    }
                    case 4: // tufted bipinnate, oblong lobed pinnules, fertile contracted
                    {
                        float L = s * Range(rng, 0.7f, 0.9f);
                        GFrond(b, foot, az, L, Mathf.Lerp(0.75f, 1.15f, t) + Range(rng, -0.1f, 0.1f), 0.22f, 0.15f, 6, 0.3f, 0.5f, 3, 0.22f, true, c, stalk, fert ? 0.35f : 0f, spore, 0.75f);
                        break;
                    }
                    case 5: // erect finely dissected, narrow linear segments
                    {
                        float L = s * Range(rng, 0.6f, 0.8f);
                        GFrond(b, foot, az, L, Mathf.Lerp(1f, 1.35f, t) + Range(rng, -0.1f, 0.1f), 0.12f, 0.2f, 9, 0.26f, 0.75f, 0, 0.06f, false, Tone(c, 1.06f), stalk, fert ? 0.3f : 0f, spore, 0.7f);
                        break;
                    }
                    default: // Rhacopteris: once-pinnate, alternate fan pinnae on a slender rachis
                    {
                        float L = s * Range(rng, 0.7f, 0.95f);
                        float rise = Mathf.Lerp(0.7f, 1.1f, t) + Range(rng, -0.1f, 0.1f), arch = 0.25f;
                        var d0 = az * Mathf.Cos(rise) + up * Mathf.Sin(rise);
                        Vector3 P(float u) => foot + d0 * (L * u) + Vector3.down * (arch * L * u * u);
                        Rod(b, P(0f), P(0.5f), L * 0.012f, L * 0.009f, stalk, stalk, false);
                        Rod(b, P(0.5f), P(1f), L * 0.009f, L * 0.005f, stalk, stalk, false);
                        var side = Vector3.Cross(up, az).normalized;
                        for (int k = 0; k < 8; k++)
                        {
                            float u = 0.15f + 0.85f * k / 8f;
                            int sg = (k & 1) == 0 ? 1 : -1;
                            var tan = (P(u + 0.02f) - P(u)).normalized;
                            var pd = (side * sg + tan * 0.6f).normalized;
                            float pl = L * 0.27f * (1f - 0.45f * u);
                            if (fert && u > 0.65f) Bead(b, P(u) + pd * pl * 0.4f, new Vector3(pl * 0.18f, pl * 0.25f, pl * 0.18f), Vary(rng, spore, 0.07f), up, 0);
                            else G3Fan(b, P(u), pd, pl, pl * 0.95f, 4, Tone(c, sg > 0 ? 1.03f : 0.97f));
                        }
                        break;
                    }
                }
            }
            if (kind == 1) // synangia: little rings of sporangia under the fertile fronds, seen as dots near the foot
                for (int k = 0, n = rng.Next(2, 4); k < n; k++)
                {
                    var p = root + Around(Turn(rng)) * s * Range(rng, 0.15f, 0.3f) + up * s * 0.04f;
                    for (int q = 0; q < 5; q++)
                        Bead(b, p + Around(q * 1.2566f) * s * 0.012f, new Vector3(s * 0.009f, s * 0.013f, s * 0.009f), Vary(rng, spore, 0.07f), up, 0);
                }
        }


        // Permian-Triassic lycopsids and a Devonian zosterophyll (mi-g3). `s` = Clubmoss scale.
        //   0 Lycopodiopsis derbyi (Renault 1890; Faria et al. 2009; Paraná Basin, Guadalupian): an unbranched
        //     stem forking dichotomously 1-2 times near the top, clothed in rhomboid leaf cushions that shrink
        //     toward the tips; short needle leaves in tufts at the branch ends; terminal cones (inferred)
        //   1 Annalepis zeilleri (Fliche 1910; Grauvogel-Stamm & Lugardon 2001; Kustatscher et al. 2010): an
        //     Isoetes-like isoetalean: a short lobed corm with a dense tuft of long, narrow, quill leaves, the outer
        //     ones with broad spoon-shaped sporophyll bases each carrying an oval sporangium
        //   2 Adoketophyton subverticillatum (Li & Edwards 1992; Posongchong Fm., Yunnan): smooth slender axes
        //     forking 2-3 times, each fertile tip a compact strobilus of sub-whorled fan bracts in four rows,
        //     a kidney sporangium in the axil of each
        static void AddG3Lycopsid(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, Color.Lerp(L(LycopsidLeaf), new Color(0.45f, 0.6f, 0.28f), 0.45f), 0.06f);
            var spor = TryColor(plant.fruit, out var fc) ? fc : new Color(0.85f, 0.65f, 0.3f);
            float a0 = Turn(rng);
            if (kind == 0)
            {
                var bark = new Color(0.46f, 0.48f, 0.32f);
                float H = s * Range(rng, 1.3f, 1.7f), r = H * 0.045f;
                var fork = root + (up + Around(Turn(rng)) * 0.04f).normalized * H * Range(rng, 0.6f, 0.72f);
                CushionTrunk(b, rng, root - up * 0.01f * s, fork, r * 1.2f, r * 0.85f, 7, 9, 0.2f, Vary(rng, bark, 0.05f));
                G3LycoFork(b, rng, fork, up, H * 0.2f, r * 0.85f, rng.NextDouble() < 0.5 ? 1 : 2, Turn(rng), leaf, bark, spor);
                return;
            }
            if (kind == 1)
            {
                Bead(b, root + up * s * 0.02f, new Vector3(s * 0.07f, s * 0.045f, s * 0.07f), new Color(0.42f, 0.36f, 0.24f), up, 0); // the corm
                int n = rng.Next(16, 22);
                for (int i = 0; i < n; i++)
                {
                    float t = i / (float)(n - 1);
                    var az = Around(a0 + i * 2.39996f);
                    float rise = Mathf.Lerp(0.55f, 1.4f, t) + Range(rng, -0.1f, 0.1f);
                    var d = (az * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                    var foot = root + az * s * 0.04f + up * s * 0.04f;
                    float l = s * Range(rng, 0.65f, 0.9f) * Mathf.Lerp(0.8f, 1f, t);
                    Blade(b, foot, d, l, s * 0.035f, l * Mathf.Lerp(0.35f, 0.1f, t), Vary(rng, leaf, 0.07f), LeafCut.Strap);
                    if (t < 0.45f) // outer sporophylls: a spoon-shaped base with its sporangium
                    {
                        var sb = foot + d * s * 0.03f;
                        Blade(b, foot, d, s * 0.11f, s * 0.07f, 0f, Tone(leaf, 0.85f), LeafCut.Obovate);
                        Bead(b, sb + d * s * 0.03f + up * s * 0.012f, new Vector3(s * 0.022f, s * 0.012f, s * 0.032f), Vary(rng, spor, 0.07f), up, 0);
                    }
                }
                return;
            }
            // Adoketophyton
            var green = Color.Lerp(L(Rhynia), L(new Color(0.55f, 0.62f, 0.32f)), 0.45f);
            for (int i = 0, n = rng.Next(2, 4); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0.02f, 0.15f);
                float H = s * Range(rng, 0.8f, 1.05f);
                float r = H * 0.018f;
                var lean = (up + d * Range(rng, 0.05f, 0.25f)).normalized;
                var p1 = foot + lean * H * 0.4f;
                G3Stem(b, rng, foot - up * H * 0.02f, p1, r, Vary(rng, green, 0.06f), false);
                G3AdoFork(b, rng, p1, lean, H * 0.3f, r * 0.9f, rng.NextDouble() < 0.3 ? 2 : 1, Turn(rng), Vary(rng, green, 0.06f), spor, leaf);
            }
        }

        static void G3AdoFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor, Color bract)
        {
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.3f, 0.5f))).normalized;
                var td = (d + Vector3.up * 0.6f).normalized;
                var to = from + (d + td).normalized * len;
                G3Stem(b, rng, from, to, r, c, false);
                if (depth > 1) { G3AdoFork(b, rng, to, td, len * 0.85f, r * 0.9f, depth - 1, plane + 1.5708f, c, spor, bract); continue; }
                if (rng.NextDouble() < 0.25) continue; // a sterile tip
                // the strobilus: tiers of four fan bracts, each with a kidney sporangium
                var (u, v) = Across(td);
                float sl = len * 0.9f;
                for (int q = 0; q < 5; q++)
                {
                    var at = to + td * sl * (q + 0.5f) / 5f;
                    float sp = q * 0.785f;
                    for (int w = 0; w < 4; w += 2)
                    {
                        float a = sp + (w + (q & 1)) * 1.5708f;
                        var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                        var bd = (o + td * 0.9f).normalized;
                        var bs = Vector3.Cross(bd, td).normalized * r * 1.3f;
                        Sheet(b, at - bs, at + bs, at + bd * r * 3.6f, Vary(rng, Tone(bract, 1.05f), 0.06f));
                        Bead(b, at + o * r * 1.3f + td * r * 0.6f, new Vector3(r * 1.1f, r * 0.75f, r * 0.9f), Vary(rng, spor, 0.07f), td, 0);
                    }
                }
            }
        }

        // Lycopodiopsis crowns: a fork into cushioned branches, each ending in a tuft of needle leaves and a cone
        static void G3LycoFork(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float r, int depth, float plane, Color leaf, Color bark, Color spor)
        {
            var up = Vector3.up;
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.45f, 0.65f))).normalized;
                var to = at + d * len;
                CushionTrunk(b, rng, at, to, r, r * 0.8f, 6, 3, 0.12f, Vary(rng, bark, 0.05f));
                if (depth > 1) { G3LycoFork(b, rng, to, (d + up * 0.4f).normalized, len * 0.85f, r * 0.8f, depth - 1, plane + 1.5708f, leaf, bark, spor); continue; }
                // the leafy tip: whorls of short needles round the last stretch
                var tip = to + (d + up * 0.6f).normalized * len * 0.6f;
                TubeG(b, to, tip, r * 0.8f, r * 0.5f, Tone(leaf, 0.8f), 5);
                var ax = tip - to;
                var (u, v) = Across(ax.normalized);
                for (int q = 0; q < 7; q++)
                {
                    var p = to - ax * 0.35f + ax * (q / 5f);
                    for (int w = 0; w < 7; w++)
                    {
                        float a = w * 0.898f + q * 0.45f;
                        var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                        Sliver(b, p, p + (o + ax.normalized * 0.7f).normalized * len * 0.55f, r * 0.6f, Vary(rng, leaf, 0.07f));
                    }
                }
                if (rng.NextDouble() < 0.7) // a terminal cone
                    Bead(b, tip + ax.normalized * len * 0.18f, new Vector3(r * 0.9f, len * 0.22f, r * 0.9f), Vary(rng, spor, 0.06f), ax.normalized, 0);
            }
        }


        // Permian-Cretaceous seed-plant shrubs and a herbaceous conifer (mi-g3). `s` = Shrub scale (0.045 x cell).
        //   0 Phylladoderma (Peltaspermales/Cardiolepidaceae; Meyen 1987; Permian Russia): a low shrub of a few
        //     stout shoots, each crowned by a spiral rosette of long, entire, strap-shaped leaves (to ~20-30 cm,
        //     parallel-veined, blunt), with small ovulate cones (Cardiolepis) among them
        //   1 Pachypteris papillosa (Harris 1964; Jurassic, Yorkshire; a corystosperm of salt marshes): a woody,
        //     spreading shrub whose shoots end in stiff bipinnate fronds of small thick, narrow pinnules
        //   2 Pentoxylon sahnii (Srivastava 1946; Sahni 1948; Rajmahal, India): a shrub of long shoots bearing
        //     knobby short shoots, each a tuft of thick strap Nipaniophyllum leaves (~7 cm, blunt, midrib), and
        //     stalked mulberry-like seed clusters (Carnoconites) red-brown when ripe
        //   3 Aethophyllum stipulare (Grauvogel-Stamm 1978; Grès à Voltzia, Vosges): a herbaceous conifer ~1 m,
        //     a single straight stem densely clothed in long narrow needle leaves, branching only at the top
        //     into a few short shoots tipped with small cones
        static void AddG3SeedShrub(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(new Color(0.3f, 0.47f, 0.22f)), 0.05f);
            var bark = new Color(0.36f, 0.3f, 0.22f);
            var fruit = TryColor(plant.fruit, out var fc) ? fc : new Color(0.6f, 0.35f, 0.25f);
            float a0 = Turn(rng);
            if (kind == 3)
            {
                for (int t = 0, nt = rng.Next(2, 4); t < nt; t++)
                {
                    var foot = root + Around(a0 + t * 2.6f) * s * (t == 0 ? 0f : 0.12f);
                    float H = s * Range(rng, 0.8f, 1.05f) * (t == 0 ? 1f : 0.8f);
                    var top = foot + (up + Around(Turn(rng)) * 0.05f).normalized * H;
                    TubeG(b, foot, top, s * 0.016f, s * 0.01f, Tone(leaf, 0.75f), 4);
                    var (u, v) = Across(up);
                    for (int q = 0; q < 12; q++) // needle leaves all along, longest low down
                    {
                        var p = Vector3.Lerp(foot, top, 0.05f + 0.85f * q / 12f);
                        for (int w = 0; w < 4; w++)
                        {
                            float a = w * 1.5708f + q * 0.7f;
                            var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                            float ll = H * Mathf.Lerp(0.3f, 0.16f, q / 12f);
                            Sliver(b, p, p + (o + up * 0.9f).normalized * ll, s * 0.024f, Vary(rng, leaf, 0.07f));
                        }
                    }
                    for (int k = 0, nk = rng.Next(3, 5); k < nk; k++) // the cone-bearing top shoots
                    {
                        var d = (Around(a0 + k * 2.1f) * 0.6f + up).normalized;
                        var e = top + d * H * 0.14f;
                        TubeG(b, top, e, s * 0.006f, s * 0.005f, Tone(leaf, 0.8f), 3);
                        Bead(b, e + d * H * 0.03f, new Vector3(s * 0.016f, H * 0.045f, s * 0.016f), Vary(rng, fruit, 0.07f), d, 0);
                    }
                }
                return;
            }
            int shoots = kind == 0 ? rng.Next(2, 4) : kind == 1 ? rng.Next(4, 6) : rng.Next(3, 5);
            for (int i = 0; i < shoots; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                float tilt = kind == 1 ? Range(rng, 0.5f, 0.95f) : Range(rng, 0.15f, 0.5f);
                var dir = (up * Mathf.Cos(tilt) + az * Mathf.Sin(tilt)).normalized;
                float len = s * (kind == 0 ? Range(rng, 0.25f, 0.4f) : kind == 1 ? Range(rng, 0.35f, 0.5f) : Range(rng, 0.5f, 0.7f));
                var foot = root + az * s * 0.02f;
                var top = foot + dir * len;
                TubeG(b, foot - up * s * 0.01f, top, s * (kind == 0 ? 0.03f : 0.02f), s * 0.014f, Vary(rng, bark, 0.06f), 5);
                if (kind == 0)
                {
                    for (int k = 0, n = rng.Next(9, 13); k < n; k++)
                    {
                        float t = k / (float)(n - 1);
                        var la = Around(a0 + i + k * 2.39996f);
                        var d = (la * Mathf.Cos(Mathf.Lerp(0.3f, 1.1f, t)) + up * Mathf.Sin(Mathf.Lerp(0.3f, 1.1f, t))).normalized;
                        Blade(b, top, d, s * Range(rng, 0.38f, 0.5f), s * 0.055f, s * 0.12f, Vary(rng, leaf, 0.07f), LeafCut.Strap);
                    }
                    if (rng.NextDouble() < 0.6)
                        Bead(b, top + up * s * 0.06f, new Vector3(s * 0.025f, s * 0.045f, s * 0.025f), Vary(rng, fruit, 0.07f), up, 0);
                    continue;
                }
                if (kind == 1)
                {
                    var side = Vector3.Cross(up, az).normalized;
                    for (int k = 0; k < 2; k++) // stiff fronds of small thick pinnules at the shoot end
                    {
                        var fa = (az + side * ((k - 0.5f) * 1.2f)).normalized;
                        GFrond(b, top, fa, s * Range(rng, 0.28f, 0.36f), Range(rng, 0.4f, 0.8f), 0.12f, 0.08f, 6, 0.24f, 0.6f, 3, 0.22f, true,
                               Vary(rng, Tone(leaf, 0.85f), 0.06f), Tone(bark, 1.1f), 0f, fruit, 0.8f);
                    }
                    continue;
                }
                // Pentoxylon: knobby short shoots along the long shoot, each a tuft of strap leaves
                for (int k = 0; k < 4; k++)
                {
                    var p = Vector3.Lerp(foot, top, 0.35f + 0.65f * k / 3f);
                    var o = (Around(a0 + i * 1.3f + k * 2.2f) + up * 0.6f).normalized;
                    var ss = p + o * s * 0.04f;
                    TubeG(b, p, ss, s * 0.012f, s * 0.011f, Tone(bark, 0.9f), 4);
                    for (int w = 0; w < 6; w++)
                    {
                        var d = (Around(a0 + w * 1.047f + k) + up * 1.1f).normalized;
                        Blade(b, ss, d, s * Range(rng, 0.12f, 0.16f), s * 0.03f, s * 0.03f, Vary(rng, leaf, 0.07f), LeafCut.Strap);
                    }
                    if (rng.NextDouble() < 0.4) // a stalked mulberry-like seed cluster
                    {
                        var fd = (o - up * 0.6f).normalized;
                        var fe = ss + fd * s * 0.05f;
                        TubeG(b, ss, fe, s * 0.004f, s * 0.004f, Tone(bark, 1.1f), 3);
                        Bead(b, fe, new Vector3(s * 0.022f, s * 0.03f, s * 0.022f), Vary(rng, fruit, 0.07f), fd, 1);
                    }
                }
            }
        }

        // Leptocycas gracilis (Delevoryas & Hope 1971; Late Triassic, North Carolina): a slender cycad, the stem
        // ~1.5 m tall and only ~5 cm thick (much slimmer than living cycads), bare below and roughened by old
        // leaf bases, crowned by a loose rosette of ~8-12 pinnate Pseudoctenis leaves with long linear leaflets,
        // a small cone in the centre. `s` = Cycad scale (0.8 x cell).
        static void AddG3Leptocycas(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(new Color(0.24f, 0.44f, 0.2f)), 0.05f);
            var cone = TryColor(plant.fruit, out var fc) ? fc : new Color(0.7f, 0.5f, 0.25f);
            float H = s * Range(rng, 0.17f, 0.22f), r = H * 0.035f;
            var top = root + (up + Around(Turn(rng)) * 0.05f).normalized * H;
            CushionTrunk(b, rng, root - up * 0.01f * s, top, r * 1.2f, r, 7, 10, 0.18f, Vary(rng, CycadTrunk, 0.05f));
            int n = rng.Next(8, 12);
            float a0 = Turn(rng);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1);
                var az = Around(a0 + i * 2.39996f);
                float l = s * Range(rng, 0.1f, 0.13f);
                W4ZamitesLeaf(b, top + az * r * 0.5f, az, l, Mathf.Lerp(0.25f, 0.95f, t) + Range(rng, -0.1f, 0.1f), Mathf.Lerp(0.45f, 0.15f, t),
                              11, l * 0.26f, Vary(rng, leaf, 0.07f));
            }
            Bead(b, top + up * H * 0.06f, new Vector3(r * 1.1f, H * 0.08f, r * 1.1f), Vary(rng, cone, 0.06f), up, 0);
        }

        // Sanmiguelia lewisii (Brown 1956; Cornet 1986, 1989; Late Triassic, Colorado and Texas): a herb or low
        // plant ~1 m, a short stout stem bearing helically set, large, broadly elliptic, strongly pleated (plicate)
        // leaves ~25-40 cm with a clasping sheath, like a Veratrum or a palm seedling, and short spikes of
        // flowers/ovules on the upper stem. `size` = cell size x m (Reed scale).
        static void AddG3Sanmiguelia(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(new Color(0.34f, 0.5f, 0.24f)), 0.05f);
            var fruit = TryColor(plant.fruit, out var fc) ? fc : new Color(0.75f, 0.55f, 0.3f);
            for (int t = 0, nt = rng.Next(1, 3); t < nt; t++)
            {
                var foot = root + Around(Turn(rng)) * size * (t == 0 ? 0f : 0.03f);
                float H = size * Range(rng, 0.09f, 0.12f) * (t == 0 ? 1f : 0.8f);
                var top = foot + up * H;
                TubeG(b, foot, top, size * 0.004f, size * 0.003f, Tone(leaf, 0.8f), 5);
                float a0 = Turn(rng);
                for (int k = 0, n = rng.Next(6, 9); k < n; k++)
                {
                    float h = 0.1f + 0.75f * k / n;
                    var at = Vector3.Lerp(foot, top, h);
                    var az = Around(a0 + k * 2.39996f);
                    float rise = Mathf.Lerp(0.35f, 0.9f, h);
                    var d = (az * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                    float L = size * Range(rng, 0.075f, 0.095f) * (1.1f - 0.4f * h);
                    G3Plicate(b, at, d, L, L * 0.55f, Vary(rng, leaf, 0.06f));
                }
                for (int k = 0, n = rng.Next(1, 3); k < n; k++) // short fertile spikes at the top
                {
                    var d = (up * 1.5f + Around(a0 + k * 3f)).normalized;
                    var e = top + d * H * 0.25f;
                    TubeG(b, top, e, size * 0.0015f, size * 0.0012f, Tone(leaf, 0.85f), 3);
                    for (int q = 0; q < 4; q++)
                        Bead(b, Vector3.Lerp(top, e, 0.4f + 0.2f * q) + Around(q * 1.6f) * size * 0.002f, new Vector3(size * 0.0025f, size * 0.003f, size * 0.0025f), Vary(rng, fruit, 0.07f), d, 0);
                }
            }
        }

        // a broad elliptic leaf folded into lengthwise pleats, from `at` along `dir`
        static void G3Plicate(Builder b, Vector3 at, Vector3 dir, float len, float width, Color c)
        {
            dir.Normalize();
            var side = Vector3.Cross(Vector3.up, dir);
            side = side.sqrMagnitude < 1e-4f ? Vector3.right : side.normalized;
            var face = Vector3.Cross(dir, side).normalized; if (face.y < 0f) face = -face;
            const int pleats = 6, rows = 4;
            for (int r = 0; r < rows; r++)
            {
                float t0 = r / (float)rows, t1 = (r + 1) / (float)rows;
                float w0 = Mathf.Sin(Mathf.PI * Mathf.Lerp(0.06f, 1f, t0)) * width * 0.5f, w1 = Mathf.Sin(Mathf.PI * Mathf.Lerp(0.06f, 1f, t1)) * width * 0.5f;
                var p0 = at + dir * len * t0 + Vector3.down * len * 0.25f * t0 * t0;
                var p1 = at + dir * len * t1 + Vector3.down * len * 0.25f * t1 * t1;
                for (int k = 0; k < pleats; k++)
                {
                    float x0 = -1f + 2f * k / pleats, x1 = -1f + 2f * (k + 1) / pleats;
                    float z0 = (k & 1) == 0 ? 0f : 1f, z1 = (k & 1) == 0 ? 1f : 0f; // ridge, valley, ridge...
                    var a0 = p0 + side * w0 * x0 + face * w0 * 0.12f * z0; var a1 = p0 + side * w0 * x1 + face * w0 * 0.12f * z1;
                    var b0 = p1 + side * w1 * x0 + face * w1 * 0.12f * z0; var b1 = p1 + side * w1 * x1 + face * w1 * 0.12f * z1;
                    var col = Tone(c, (k & 1) == 0 ? 1.06f : 0.9f);
                    Sheet(b, a0, a1, b1, col);
                    Sheet(b, a0, b1, b0, col);
                }
            }
        }

        // a few raised ribs along an axis (Huvenia's ridged axes)
        static void G3Ridges(Builder b, Vector3 from, Vector3 to, float r, Color c)
        {
            var (u, v) = Across(to - from);
            for (int k = 0; k < 3; k++)
            {
                var o = (u * Mathf.Cos(k * 2.094f) + v * Mathf.Sin(k * 2.094f)) * r * 0.85f;
                TubeG(b, from + o, to + o, r * 0.3f, r * 0.28f, Tone(c, 0.9f), 3);
            }
        }

        // a gametangiophore: a shallow cup with a lobed rim (or a flat disc), dotted with gametangia
        static void G3Cup(Builder b, System.Random rng, Vector3 at, Vector3 axis, float r, Color spor, Color stem, bool disc, bool small = false)
        {
            axis = (axis + Vector3.up * 1.2f).normalized;
            var rim = Color.Lerp(stem, spor, 0.45f);
            Cup(b, rng, at - axis * r * 0.1f, axis, r, r * (disc ? 0.18f : 0.55f), disc ? 9 : small ? 5 : 7, disc ? 0.25f : 0.35f, Vary(rng, rim, 0.05f));
            Bead(b, at + axis * r * (disc ? 0.05f : 0.12f), new Vector3(r * 0.75f, r * 0.12f, r * 0.75f), Tone(spor, 0.95f), axis, 0);
            var (u, v) = Across(axis);
            for (int k = 0, n = disc ? 6 : small ? 0 : 4; k < n; k++) // antheridia / archegonia: little beads on the upper face
            {
                float a = k * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var p = at + axis * r * (disc ? 0.12f : 0.2f) + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * r * Range(rng, 0.3f, 0.55f);
                Bead(b, p, new Vector3(r * 0.13f, r * 0.13f, r * 0.13f), Vary(rng, spor, 0.1f), axis, 0);
            }
        }

        static void G3Fork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float plane, Color c, Color spor, int kind)
        {
            var side = Around(plane);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + side * (k * Range(rng, 0.3f, 0.48f))).normalized;
                var td = (d + Vector3.up * 0.6f).normalized;
                var to = from + (d + td).normalized * len;
                G3Stem(b, rng, from, to, r, c, kind == 3);
                if (kind == 2 && depth <= 2) // Huvenia: spindle sporangia on short pads along the upper axes, held upright
                {
                    var at = Vector3.Lerp(from, to, Range(rng, 0.35f, 0.7f));
                    var o = Vector3.Cross(td, side).normalized * (rng.NextDouble() < 0.5 ? 1f : -1f);
                    var sd = (td * 1.6f + o * 0.5f).normalized;
                    Bead(b, at + o * r * 1.2f + sd * r * 2.6f, new Vector3(r * 1.25f, r * 3.2f, r * 1.25f), Vary(rng, spor, 0.07f), sd, 0);
                }
                if (kind == 3 && depth <= 2 && rng.NextDouble() < 0.75) // Stockmansella: single lateral ellipsoid sporangia, angled out
                {
                    var at = Vector3.Lerp(from, to, Range(rng, 0.3f, 0.8f));
                    var o = Around(Turn(rng));
                    var sd = (td + o * 0.9f).normalized;
                    Bead(b, at + sd * r * 2.8f, new Vector3(r * 1.7f, r * 3.1f, r * 1.7f), Vary(rng, spor, 0.07f), sd, 0);
                }
                if (depth > 1)
                {
                    G3Fork(b, rng, to, td, len * Range(rng, 0.78f, 0.92f), r * 0.9f, depth - 1, plane + 1.5708f + Range(rng, -0.4f, 0.4f), c, spor, kind);
                    continue;
                }
                switch (kind)
                {
                    case 0: // Yarravia: a synangium of 5-6 oblong sporangia fused round the tip
                    {
                        var (u, v) = Across(td);
                        int n = 5;
                        float ring = r * 1.3f;
                        var col = Vary(rng, spor, 0.06f);
                        for (int q = 0; q < n; q++)
                        {
                            float a = q * Mathf.PI * 2f / n;
                            var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                            Bead(b, to + td * r * 3.4f + o * ring, new Vector3(r * 1.05f, r * 3.6f, r * 1.05f), Tone(col, q % 2 == 0 ? 1f : 0.9f), (td + o * 0.08f).normalized, 0);
                        }
                        break;
                    }
                    case 4: case 7: // gametophyte tip cup
                        G3Cup(b, rng, to, td, r * 3.2f, spor, c, false, kind == 7);
                        break;
                    case 1: // Renalia: a kidney sporangium, wider than tall, the pale dehiscence slit round its rim
                    {
                        float kr = r * 3.6f;
                        var c0 = Vary(rng, spor, 0.07f);
                        Bead(b, to + td * kr * 0.75f, new Vector3(kr * 1.35f, kr * 0.85f, kr * 0.8f), c0, td, 0);
                        Bead(b, to + td * kr * 0.75f, new Vector3(kr * 1.42f, kr * 0.16f, kr * 0.86f), Color.Lerp(c0, Color.white, 0.4f), td, 0);
                        break;
                    }
                    case 9: // Renalia's sterile tips: a small hook
                    {
                        var hk = to + td * len * 0.25f;
                        TubeG(b, to, hk, r, r * 0.8f, c, 4);
                        TubeG(b, hk, hk + (side * k * 0.7f - Vector3.up * 0.7f).normalized * len * 0.15f, r * 0.8f, r * 0.5f, c, 4);
                        break;
                    }
                    case 2: case 3: // sterile pointed tip
                        Bead(b, to + td * r * 0.9f, new Vector3(r * 0.8f, r * 1.8f, r * 0.8f), Tone(c, 1.05f), td, 0);
                        break;
                }
            }
        }
    

        // Early Cretaceous herbs known from Jehol, Crato and Portuguese/Swedish mesofossil flowers (mi-g4).
        // `s` = Flower scale (cell size x m; a herb stem ~0.08-0.15 s). Whole-plant habit is inferred for the
        // mesofossils from their living relatives (dossiers tools/dossiers/plants/<id>.md):
        //   0 Canrightia resinifera (Friis & Pedersen 2010; stem Chloranthaceae): a Chloranthus-like herb, a jointed
        //     stem topped by a whorl of four broad toothed leaves and a few slender spikes of tiny apetalous flowers
        //   1 Leefructus mirus (Sun et al. 2011, Yixian): a small herb, long-stalked deeply three-lobed leaves and one
        //     fruit of five follicles in a star on a long peduncle, small perianth scars below it
        //   2 Hyrcantha decussata (Leng & Friis 2003; Dilcher et al. 2007): slender stems forking in opposite pairs,
        //     each branch tipped by a small flower or a fruit of 3-4 carpels joined at the base
        //   3 Callianthus dilae (Wang & Zheng 2009, Yixian): leafy shoots with small flowers in terminal clusters
        //   4 Silvianthemum suecicum (Friis 1990): tiny five-parted white flowers (5 sepals, 5 petals, glandular
        //     hairs); habit inferred as a saxifrage-like rosette herb with branched cymes
        //   5 Teixeiraea lusitanica (von Balthazar et al. 2005; Ranunculales): many spiral tepals and stamens on a
        //     short axis; drawn as an anemone-like herb with lobed basal leaves
        //   6 Klitzschophyllites flabellatus (Crato): slender stems with small fan-shaped leaves, veins spreading from
        //     the base, tiny flowers and fruits at the tips
        static void AddG4CretHerb(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var leaf = Vary(rng, HerbLeaf, 0.05f);
            var stem = Vary(rng, HerbStem, 0.05f);
            float a0 = Turn(rng);
            switch (kind)
            {
                case 0: // Canrightia
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                    {
                        var foot = Spread(rng, root, 0.035f * s);
                        float H = Range(rng, 0.1f, 0.15f) * s;
                        var top = Stem(b, rng, foot, H, 0.0032f * s, 0.08f, stem);
                        var node = Vector3.Lerp(foot, top, 0.5f); // a pair of scale leaves at the joint
                        float a = a0 + i * 1.3f;
                        Blade(b, node, Around(a) + up * 0.5f, 0.018f * s, 0.006f * s, 0.002f * s, leaf);
                        Blade(b, node, Around(a + Mathf.PI) + up * 0.5f, 0.018f * s, 0.006f * s, 0.002f * s, leaf);
                        for (int k = 0; k < 4; k++) // the whorl of four broad toothed leaves
                            Blade(b, top, Around(a + 0.78f + k * 1.5708f) + up * 0.12f, Range(rng, 0.06f, 0.075f) * s, 0.032f * s, 0.012f * s,
                                  Vary(rng, leaf, 0.06f), LeafCut.Ovate, true);
                        for (int k = 0, ns = rng.Next(1, 4); k < ns; k++) // slender spikes of tiny flowers
                        {
                            var sd = (up * 2.2f + Around(a + k * 2.1f)).normalized;
                            var s0 = top + sd * 0.008f * s;
                            var s1 = top + sd * Range(rng, 0.06f, 0.08f) * s;
                            AddLimb(b, top, s1, 0.0015f * s, 0.001f * s, stem);
                            for (int q = 0; q < 9; q++) // tiny apetalous flowers in a spiral up the spike
                            {
                                var o = Around(a + q * 2.39996f);
                                Bead(b, Vector3.Lerp(s0 + sd * 0.01f * s, s1, q / 8f) + o * 0.003f * s, Vector3.one * 0.0042f * s * (1f - 0.04f * q),
                                     Vary(rng, petal, 0.05f), o + up * 0.5f, 0);
                            }
                        }
                    }
                    break;
                case 1: // Leefructus
                {
                    for (int k = 0, n = rng.Next(4, 6); k < n; k++) // long-stalked, deeply three-lobed leaves
                    {
                        var az = Around(a0 + k * 2.39996f);
                        var d = (az + up * Range(rng, 1.2f, 2f)).normalized;
                        var pe = root + d * Range(rng, 0.06f, 0.09f) * s;
                        AddLimb(b, root, pe, 0.0018f * s, 0.0012f * s, stem);
                        var fwd = (az + up * 0.15f).normalized;
                        var sd = Vector3.Cross(up, az).normalized;
                        for (int l = -1; l <= 1; l++)
                            Blade(b, pe, (fwd + sd * l * 0.9f).normalized, (l == 0 ? 0.045f : 0.036f) * s, 0.014f * s, 0.006f * s,
                                  Vary(rng, leaf, 0.05f), LeafCut.Obovate, true);
                    }
                    for (int i = 0, n = rng.Next(1, 3); i < n; i++) // one fruit on a long peduncle per shoot
                    {
                        var top = Stem(b, rng, Spread(rng, root, 0.02f * s), Range(rng, 0.13f, 0.17f) * s, 0.0022f * s, 0.12f, stem);
                        if (i == 1) // a second shoot still in flower (inferred: buttercup-like)
                        {
                            Cup(b, rng, top, up, 0.02f * s, 0.008f * s, 5, 0.15f, Vary(rng, petal, 0.04f));
                            AddGem(b, top + up * 0.005f * s, Vector3.one * 0.006f * s, new Color(0.55f, 0.6f, 0.25f), up);
                            continue;
                        }
                        for (int k = 0; k < 5; k++) // five follicles in a star, tips curving up
                        {
                            var o = Around(a0 + k * 1.2566f);
                            var d = (o + up * 0.9f).normalized;
                            Bead(b, top + d * 0.011f * s, new Vector3(0.0045f * s, 0.012f * s, 0.0045f * s), Vary(rng, new Color(0.5f, 0.52f, 0.28f), 0.06f), d, 0);
                        }
                        for (int k = 0; k < 5; k++) // perianth scars / shrivelled tepals
                            Sheet(b, top, top + Around(a0 + 0.6f + k * 1.2566f) * 0.009f * s - up * 0.004f * s,
                                  top + Around(a0 + 1.0f + k * 1.2566f) * 0.009f * s - up * 0.004f * s, Tone(petal, 0.7f));
                    }
                    break;
                }
                case 2: // Hyrcantha: decussate forking
                    for (int i = 0, n = rng.Next(1, 3); i < n; i++)
                    {
                        var foot = Spread(rng, root, 0.03f * s);
                        var top = Stem(b, rng, foot, Range(rng, 0.07f, 0.1f) * s, 0.0026f * s, 0.06f, stem);
                        G4Fork(b, rng, top, up, 0.05f * s, 0.0018f * s, a0 + i, 3, stem, petal, s);
                    }
                    break;
                case 3: // Callianthus: leafy shoots, small flowers clustered at the top
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                    {
                        var foot = Spread(rng, root, 0.03f * s);
                        var top = Stem(b, rng, foot, Range(rng, 0.09f, 0.13f) * s, 0.003f * s, 0.12f, stem);
                        for (int k = 0; k < 6; k++)
                        {
                            var at = Vector3.Lerp(foot, top, 0.2f + 0.13f * k);
                            Blade(b, at, Around(a0 + i + k * 2.39996f) + up * 0.45f, Range(rng, 0.03f, 0.04f) * s, 0.008f * s, 0.004f * s, Vary(rng, leaf, 0.06f));
                        }
                        for (int k = 0, nf = rng.Next(3, 6); k < nf; k++)
                        {
                            var o = Around(a0 + k * 2.39996f);
                            var fp = top + o * Range(rng, 0.006f, 0.014f) * s + up * Range(rng, 0f, 0.012f) * s;
                            AddLimb(b, top, fp, 0.0009f * s, 0.0008f * s, stem);
                            var face = (up + o * 0.5f).normalized;
                            Cup(b, rng, fp, face, 0.009f * s, 0.004f * s, 5, 0.2f, Vary(rng, petal, 0.04f));
                            AddGem(b, fp + face * 0.003f * s, Vector3.one * 0.0028f * s, GoldHeart, face);
                        }
                    }
                    break;
                case 4: // Silvianthemum: a rosette and branched cymes of tiny five-petalled flowers
                {
                    LeafRosette(b, rng, root, rng.Next(7, 10), 0.03f * s, 0.016f * s, 0.15f, 0.003f * s, leaf, LeafCut.Obovate);
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                    {
                        var top = Stem(b, rng, Spread(rng, root, 0.012f * s), Range(rng, 0.07f, 0.1f) * s, 0.0018f * s, 0.15f, stem);
                        for (int k = 0, nf = rng.Next(4, 7); k < nf; k++)
                        {
                            var o = Around(a0 + i + k * 2.39996f);
                            var fp = top + o * Range(rng, 0.01f, 0.022f) * s + up * Range(rng, -0.004f, 0.01f) * s;
                            AddLimb(b, top, fp, 0.0008f * s, 0.0007f * s, stem);
                            var face = (up + o * 0.4f).normalized;
                            Cup(b, rng, fp, face, 0.008f * s, 0.002f * s, 5, 0.35f, Vary(rng, petal, 0.03f));
                            AddGem(b, fp + face * 0.002f * s, Vector3.one * 0.0025f * s, new Color(0.75f, 0.78f, 0.45f), face);
                        }
                    }
                    break;
                }
                case 5: // Teixeiraea: anemone-like, many spiral tepals
                {
                    for (int k = 0, n = rng.Next(5, 7); k < n; k++)
                    {
                        var az = Around(a0 + k * 2.39996f);
                        var sd = Vector3.Cross(up, az).normalized;
                        var pe = root + (az + up * 1.2f).normalized * 0.035f * s;
                        AddLimb(b, root, pe, 0.0014f * s, 0.001f * s, stem);
                        for (int l = -1; l <= 1; l++)
                            Blade(b, pe, (az + sd * l * 0.8f).normalized, 0.03f * s, 0.01f * s, 0.006f * s, Vary(rng, leaf, 0.05f), LeafCut.Lance, true);
                    }
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                    {
                        var top = Stem(b, rng, Spread(rng, root, 0.025f * s), Range(rng, 0.08f, 0.13f) * s, 0.0024f * s, 0.18f, stem);
                        var face = (up + Around(Turn(rng)) * 0.25f).normalized;
                        Cup(b, rng, top, face, 0.022f * s, 0.006f * s, 7, 0.3f, Vary(rng, petal, 0.04f));
                        Cup(b, rng, top + face * 0.002f * s, face, 0.015f * s, 0.008f * s, 9, 0.1f, Vary(rng, Tone(petal, 1.05f), 0.04f));
                        FlowerBall(b, rng, top + face * 0.005f * s, 0.0055f * s, 14, 0.0018f * s, new Color(0.9f, 0.78f, 0.3f), -0.1f);
                    }
                    break;
                }
                default: // Klitzschophyllites: slender stems with small fan-shaped leaves
                    for (int i = 0, n = rng.Next(3, 5); i < n; i++)
                    {
                        var foot = Spread(rng, root, 0.03f * s);
                        var top = Stem(b, rng, foot, Range(rng, 0.08f, 0.12f) * s, 0.0018f * s, 0.18f, stem);
                        for (int k = 0; k < 6; k++)
                        {
                            var at = Vector3.Lerp(foot, top, 0.18f + 0.14f * k);
                            var d = (Around(a0 + i * 1.7f + k * Mathf.PI) + up * 0.7f).normalized;
                            FanLeaf(b, at, d, 0.008f * s, Range(rng, 0.016f, 0.022f) * s * (1.1f - 0.08f * k), 0.75f, 6, 0.003f * s, Vary(rng, leaf, 0.06f));
                        }
                        for (int k = 0, nf = rng.Next(2, 4); k < nf; k++)
                        {
                            var o = Around(a0 + k * 2.1f);
                            var fp = top + (o * 0.6f + up).normalized * 0.01f * s;
                            AddLimb(b, top, fp, 0.0007f * s, 0.0006f * s, stem);
                            Bead(b, fp, new Vector3(0.003f * s, 0.0045f * s, 0.003f * s), Vary(rng, petal, 0.06f), (fp - top).normalized, 0);
                        }
                    }
                    break;
            }
        }

        // Hyrcantha's forking: each tip divides into an opposite pair, the pairs turned 90 degrees at each level
        // (decussate); the last tips carry a small flower or a fruit of 3-4 carpels joined at the base
        static void G4Fork(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float r, float a, int depth, Color stem, Color petal, float s)
        {
            if (depth == 0)
            {
                if (rng.NextDouble() < 0.4)
                {
                    Cup(b, rng, at, dir, 0.007f * s, 0.003f * s, 4, 0.25f, Vary(rng, petal, 0.04f));
                    AddGem(b, at + dir * 0.002f * s, Vector3.one * 0.0022f * s, new Color(0.7f, 0.66f, 0.4f), dir);
                }
                else
                    for (int k = 0, n = rng.Next(3, 5); k < n; k++)
                    {
                        var d = (dir * 1.2f + Around(a + k * 6.283f / n)).normalized;
                        Bead(b, at + d * 0.005f * s, new Vector3(0.0022f * s, 0.006f * s, 0.0022f * s), Vary(rng, new Color(0.55f, 0.5f, 0.3f), 0.06f), d, 0);
                    }
                return;
            }
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (Vector3.up * 1.1f + Around(a) * k).normalized;
                var e = at + d * len * Range(rng, 0.85f, 1.1f);
                AddLimb(b, at, e, r, r * 0.8f, stem);
                if (depth == 2) Blade(b, at, (Around(a + 1.5708f * k) + Vector3.up * 0.4f), 0.022f * s, 0.006f * s, 0.003f * s, Vary(rng, HerbLeaf, 0.06f));
                G4Fork(b, rng, e, d, len * 0.7f, r * 0.8f, a + 1.5708f, depth - 1, stem, petal, s);
            }
        }

        // Crato and Potomac magnoliid shrubs (mi-g4). `s` = Shrub scale (0.045 x cell; the generic shrub stands ~1.8 s).
        // Woody stems branching from the base into leafy twigs of simple elliptic leaves, with flowers at the twig ends:
        //   0 Araripia florifera (Mohr & Eklund 2003; Laurales/Calycanthaceae-like): opposite elliptic leaves, cream flowers
        //     of many spirally set strap tepals round a cup (after Calycanthus)
        //   1 Endressinia brasiliana (Mohr & Bernardes-de-Oliveira 2004; Magnoliales, near Eupomatia): alternate leaves,
        //     flowers on short side shoots, a flat cup of many stamens ringed by petal-like staminodes
        //   2 Virginianthus calycanthoides (Friis et al. 1994; Calycanthaceae): a sweetshrub, opposite leaves, dark red
        //     flowers of many narrow spiral tepals, the outer spreading, the inner erect
        static void AddG4MagShrub(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(new Color(0.27f, 0.45f, 0.2f)), 0.05f);
            var bark = new Color(0.4f, 0.32f, 0.24f);
            var petal = TryColor(plant.blossom, out var bl) ? bl : new Color(0.9f, 0.85f, 0.7f);
            petal.a = 1f;
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(4, 7); i < n; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                float tilt = Range(rng, 0.2f, 0.6f);
                var dir = (up * Mathf.Cos(tilt) + az * Mathf.Sin(tilt)).normalized;
                float len = s * Range(rng, 1.9f, 2.5f);
                var foot = root + az * s * 0.05f;
                var mid = foot + dir * len * 0.5f;
                var top = foot + (dir + az * 0.15f).normalized * len;
                TubeG(b, foot - up * s * 0.02f, mid, s * 0.045f, s * 0.032f, Vary(rng, bark, 0.06f), 5);
                TubeG(b, mid, top, s * 0.032f, s * 0.016f, Vary(rng, bark, 0.06f), 4);
                // two or three twigs from the upper half, each leafy to its tip
                for (int t = 0, nt = rng.Next(3, 5); t < nt; t++)
                {
                    var tf = Vector3.Lerp(foot, top, Range(rng, 0.3f, 0.85f));
                    var td = (up * 0.7f + Around(a0 + i * 2.4f + t * 2.1f)).normalized;
                    var te = tf + td * s * Range(rng, 0.6f, 0.85f);
                    TubeG(b, tf, te, s * 0.016f, s * 0.009f, Tone(bark, 1.1f), 3);
                    G4LeafyTwig(b, rng, tf, te, s, leaf, kind != 1, 4);
                    G4MagFlower(b, rng, te, (td + up).normalized, s, petal, kind);
                }
                G4LeafyTwig(b, rng, mid, top, s, leaf, kind != 1, 5);
                G4MagFlower(b, rng, top, (dir + up).normalized, s, petal, kind);
            }
        }

        static void G4LeafyTwig(Builder b, System.Random rng, Vector3 from, Vector3 to, float s, Color leaf, bool opposite, int nodes)
        {
            var axis = (to - from).normalized;
            float a = Turn(rng);
            for (int k = 0; k < nodes; k++)
            {
                var p = Vector3.Lerp(from, to, 0.15f + 0.8f * k / nodes);
                a += opposite ? 1.5708f : 2.39996f;
                for (int sgn = opposite ? -1 : 1; sgn <= 1; sgn += 2)
                {
                    var o = Around(a) * sgn;
                    var d = (o + axis * 0.5f + Vector3.up * 0.15f).normalized;
                    Blade(b, p, d, s * Range(rng, 0.5f, 0.64f), s * 0.18f, s * 0.1f, Vary(rng, leaf, 0.07f), LeafCut.Ovate);
                }
            }
        }

        static void G4MagFlower(Builder b, System.Random rng, Vector3 at, Vector3 face, float s, Color petal, int kind)
        {
            if (kind == 1) // Endressinia: flat cup, staminodes and a boss of stamens
            {
                Cup(b, rng, at, face, s * 0.16f, s * 0.035f, 8, 0.25f, Vary(rng, petal, 0.04f));
                FlowerBall(b, rng, at + face * s * 0.04f, s * 0.065f, 9, s * 0.022f, new Color(0.88f, 0.75f, 0.35f), 0.2f);
                return;
            }
            Cup(b, rng, at, face, s * 0.17f, s * 0.07f, 9, 0.5f, Vary(rng, petal, 0.05f));          // outer tepals, spreading
            Cup(b, rng, at + face * s * 0.01f, face, s * 0.085f, s * 0.11f, 8, 0.05f, Vary(rng, Tone(petal, 0.85f), 0.05f)); // inner, erect
        }
    

        // Azolla (mi-g4): the mosquito fern's floating mats, drawn as fewer, larger fronds than the shared AddAzolla
        // (tile 40.8k -> about half). Each plant is a small triangular-pinnate frond, ~1-2.5 cm: a main axis with
        // two side branches, each a double row of overlapping rounded leaflets, green to red-brown. `size` = cell x m.
        static void AddG4Azolla(Builder b, System.Random rng, Vector3 root, float size, Color tint, float cell)
        {
            var red = Color.Lerp(AzollaRed, tint, 0.4f);
            for (int p = rng.Next(2, 4); p > 0; p--)
            {
                var patch = root + new Vector3(Range(rng, -0.05f, 0.05f), 0f, Range(rng, -0.05f, 0.05f)) * size;
                float spread = Range(rng, 0.028f, 0.04f) * size;
                var mat = Color.Lerp(new Color(0.5f, 0.66f, 0.28f), Color.Lerp(new Color(0.74f, 0.36f, 0.36f), red, 0.3f), Range(rng, 0f, 0.85f)); // each mat its own shade, bright green to pink-red (photos), not the dark tint
                for (int f = rng.Next(4, 6); f > 0; f--)
                {
                    float a = Turn(rng), d = Mathf.Sqrt((float)rng.NextDouble()) * spread;
                    var at = patch + new Vector3(Mathf.Cos(a) * d, 0.0056f * cell, Mathf.Sin(a) * d); // (above CreatePlantGround's SinkBase line, 0.005 x cell, or the leaflets' rims are pulled down into spikes)
                    var col = Vary(rng, mat, 0.08f);
                    var axis = Around(Turn(rng));
                    var across = Vector3.Cross(Vector3.up, axis);
                    for (int br = 0; br < 3; br++) // the main axis and two side branches
                    {
                        var o = br == 0 ? at : at + axis * 0.008f * size * br;
                        var ax = br == 0 ? axis : (axis + across * (br == 1 ? 1.1f : -1.1f)).normalized;
                        var ac = Vector3.Cross(Vector3.up, ax);
                        int n = br == 0 ? 6 : 4;
                        float len = (br == 0 ? 0.026f : 0.015f) * size;
                        for (int k = 0; k < n; k++)
                        {
                            float t = k / (n - 1f);
                            var lp = o + ax * t * len + ac * ((k % 2 == 0 ? 1f : -1f) * 0.0036f * size);
                            float r = Mathf.Lerp(0.0062f, 0.0038f, t) * size;
                            Disc(b, lp + Vector3.up * 0.0004f * size * (k + br), r, Tone(col, Range(rng, 0.92f, 1.06f)));
                        }
                    }
                }
            }
        }

        // Cladium, sawgrass (mi-g4; C. jamaicense, C. mariscus): a dense tussock of long, stiff, keeled leaves 1-3 m,
        // finely saw-toothed, grey- to yellow-green, arching outward; a few taller culms carrying a loose, much-branched
        // panicle of clustered red-brown spikelets in its upper half. `size` = cell x m (Reed scale).
        static void AddG4Sawgrass(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, Color.Lerp(L(Color.white), new Color(0.42f, 0.58f, 0.28f), 0.6f), 0.05f);
            var spk = new Color(0.64f, 0.42f, 0.22f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(10, 14); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                GrassBlade(b, root + d * size * Range(rng, 0f, 0.015f), d, size * Range(rng, 0.13f, 0.2f), Range(rng, 0.15f, 0.55f),
                           size * 0.008f, Tone(leaf, Range(rng, 0.85f, 1.1f)));
            }
            for (int i = 0, n = rng.Next(1, 3); i < n; i++)
            {
                var foot = root + Around(Turn(rng)) * size * 0.008f;
                float H = size * Range(rng, 0.2f, 0.25f);
                var dir = (up + Around(Turn(rng)) * 0.08f).normalized;
                var top = foot + dir * H;
                AddLimb(b, foot, top, size * 0.0022f, size * 0.0012f, Tone(leaf, 0.85f));
                for (int k = 0; k < 5; k++) // panicle branches from the upper half, each with clusters of spikelets
                {
                    float t = 0.5f + 0.11f * k;
                    var at = Vector3.Lerp(foot, top, t);
                    var bd = (up * 1.3f + Around(a0 + i + k * 2.39996f)).normalized;
                    float bl = H * Mathf.Lerp(0.2f, 0.08f, k / 4f);
                    var be = at + bd * bl;
                    AddLimb(b, at, be, size * 0.0009f, size * 0.0006f, Tone(leaf, 0.9f));
                    Blade(b, at, (bd + Around(a0 + k) * 0.6f).normalized, bl * 0.9f, size * 0.003f, bl * 0.2f, Tone(leaf, 0.95f), LeafCut.Strap); // the bract
                    for (int q = 0; q < 3; q++)
                    {
                        var cp = Vector3.Lerp(at, be, 0.45f + 0.27f * q) + Around(Turn(rng)) * size * 0.004f;
                        for (int g = 0; g < 2; g++)
                            Bead(b, cp + Around(g * 3.1f + q) * size * 0.0025f, new Vector3(size * 0.0022f, size * 0.0035f, size * 0.0022f),
                                 Vary(rng, spk, 0.08f), up, 0);
                    }
                }
            }
        }

        // Zingiberopsis (mi-g4; Hickey & Peterson 1978): a large ginger known from leaves 40-60 cm long and 8-14 cm wide
        // with a strong midrib and close parallel veins. Drawn after the living gingers (Alpinia, Zingiber): a clump of
        // leafy pseudostems, each with two ranks of broad lanceolate leaves arching out, and (inferred) a red
        // flower cone at the foot of some. `s` = Flower scale.
        static void AddG4Zingiberopsis(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var leaf = Vary(rng, new Color(0.26f, 0.48f, 0.2f), 0.05f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(4, 7); i < n; i++)
            {
                var az = Around(a0 + i * 2.39996f);
                var foot = root + az * s * Range(rng, 0f, 0.04f);
                float H = s * Range(rng, 0.2f, 0.3f);
                var top = foot + (up + az * 0.12f).normalized * H;
                TubeG(b, foot, top, s * 0.0065f, s * 0.004f, Tone(leaf, 0.85f), 5);
                float plane = a0 + i * 0.4f; // two ranks in one plane per shoot
                for (int k = 0; k < 6; k++)
                {
                    float t = 0.35f + 0.13f * k;
                    var at = Vector3.Lerp(foot, top, Mathf.Min(t, 1f));
                    var d = (Around(plane + (k % 2 == 0 ? 0f : Mathf.PI)) + up * Mathf.Lerp(0.5f, 1.2f, k / 5f)).normalized;
                    float len = s * Range(rng, 0.13f, 0.17f) * (k == 5 ? 0.7f : 1f);
                    Blade(b, at, d, len, len * 0.22f, len * 0.3f, Vary(rng, leaf, 0.07f), LeafCut.Lance);
                }
            }
            for (int i = 0, n = rng.Next(0, 3); i < n; i++) // a red cone-like spike at the foot (inferred, as in Zingiber)
            {
                var d = (up * 2f + Around(Turn(rng))).normalized;
                var c = root + Around(Turn(rng)) * s * 0.04f + d * s * 0.04f;
                AddLimb(b, root, c, s * 0.002f, s * 0.002f, Tone(leaf, 0.8f));
                Bead(b, c + d * s * 0.015f, new Vector3(s * 0.009f, s * 0.022f, s * 0.009f), Vary(rng, petal, 0.05f), d, 1);
            }
        }
    

        // Orchids (mi-g4), each drawn from photos (or, for the two pollinarium fossils, from their nearest living
        // relatives). `s` = Flower scale (cell x m). Kinds:
        //   0 Phalaenopsis amabilis, moth orchid: 3-5 broad, thick, elliptic leaves in a low two-ranked rosette, an arching
        //     spike of 6-10 large flat white flowers (two broad round petals, three narrower sepals, a small yellow-marked lip)
        //   1 Cypripedium calceolus, lady's slipper: leafy stems with 3-4 broad pleated ovate leaves, one or two flowers on top,
        //     a swollen yellow slipper lip under maroon-brown twisted petals and sepals
        //   2 Ophrys apifera, bee orchid: a basal rosette of grey-green lanceolate leaves, a stem of 3-6 spaced flowers with
        //     three spreading pink sepals, tiny green petals and a velvety brown bee-like lip
        //   3 Meliorchis caribea (Goodyerinae, after Goodyera): a rosette of ovate dark leaves, a single upright spike of
        //     small white hairy flowers in a spiral
        //   4 Succinanthera baltica (pollinia only; after a small terrestrial epidendroid): two broad basal leaves and a
        //     raceme of small pale pink flowers
        static void AddG4Orchid(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var leaf = Vary(rng, kind == 2 ? HerbGrey : HerbLeaf, 0.05f);
            var stem = Vary(rng, HerbStem, 0.05f);
            float a0 = Turn(rng);
            switch (kind)
            {
                case 0:
                {
                    for (int k = 0, n = rng.Next(3, 6); k < n; k++) // two-ranked thick leaves, spreading and drooping
                        Blade(b, root + up * 0.004f * s * k, Around(a0 + (k % 2) * Mathf.PI + k * 0.25f) + up * 0.15f,
                              Range(rng, 0.1f, 0.13f) * s, 0.045f * s, 0.03f * s, Vary(rng, Tone(leaf, 0.9f), 0.06f), LeafCut.Obovate);
                    for (int i = 0, ns = rng.Next(1, 3); i < ns; i++) // the arching spike
                    {
                        var out_ = Around(a0 + Mathf.PI * 0.5f + i * 2.6f);
                        Vector3 P(float t) => root + up * (0.17f * s * Mathf.Sin(t * 1.7f)) + out_ * (0.13f * s * t * t);
                        for (int q = 0; q < 6; q++)
                            AddLimb(b, P(q / 6f), P((q + 1) / 6f), 0.0024f * s, 0.0018f * s, Tone(stem, 0.8f));
                        var flat = Vector3.Cross(up, out_).normalized * (rng.NextDouble() < 0.5 ? 1f : -1f);
                        for (int f = 0, nf = rng.Next(4, 7); f < nf; f++) // flowers hang along the arch, all facing one way
                        {
                            float t = 0.5f + 0.5f * f / nf;
                            var at = P(t) - up * 0.012f * s;
                            var face = (flat + out_ * 0.35f + Around(a0 + f * 2.3f) * 0.15f).normalized;
                            G4OrchidFlower(b, at + face * 0.006f * s, face, 0.033f * s, Vary(rng, petal, 0.03f), Vary(rng, petal, 0.03f), new Color(0.95f, 0.75f, 0.3f), 0);
                        }
                    }
                    break;
                }
                case 1:
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                    {
                        var foot = Spread(rng, root, 0.03f * s);
                        var top = Stem(b, rng, foot, Range(rng, 0.12f, 0.16f) * s, 0.0032f * s, 0.08f, stem);
                        for (int k = 0; k < 4; k++)
                        {
                            var at = Vector3.Lerp(foot, top, 0.15f + 0.2f * k);
                            Blade(b, at, Around(a0 + i + k * 2.6f) + up * 0.9f, Range(rng, 0.055f, 0.07f) * s, 0.026f * s, 0.012f * s,
                                  Vary(rng, leaf, 0.06f), LeafCut.Ovate);
                        }
                        var face = (Around(a0 + i * 1.9f) + up * 0.2f).normalized;
                        G4OrchidFlower(b, top + face * 0.006f * s, face, 0.03f * s, new Color(0.42f, 0.18f, 0.1f), new Color(0.38f, 0.16f, 0.1f), Vary(rng, petal, 0.04f), 1);
                    }
                    break;
                case 2:
                {
                    LeafRosette(b, rng, root, rng.Next(4, 7), 0.05f * s, 0.014f * s, 0.25f, 0.008f * s, leaf);
                    for (int i = 0, n = rng.Next(1, 3); i < n; i++)
                    {
                        var foot = Spread(rng, root, 0.015f * s);
                        var top = Stem(b, rng, foot, Range(rng, 0.12f, 0.17f) * s, 0.0022f * s, 0.06f, stem);
                        for (int f = 0, nf = rng.Next(2, 5); f < nf; f++)
                        {
                            var at = Vector3.Lerp(foot, top, 0.45f + 0.55f * f / nf);
                            var face = (Around(a0 + f * 2.4f) + up * 0.1f).normalized;
                            Blade(b, at, face + up * 0.8f, 0.018f * s, 0.006f * s, 0.002f * s, leaf); // the bract
                            G4OrchidFlower(b, at + face * 0.01f * s, face, 0.018f * s, Vary(rng, petal, 0.04f), new Color(0.5f, 0.62f, 0.3f), new Color(0.36f, 0.22f, 0.12f), 2);
                        }
                    }
                    break;
                }
                case 3:
                {
                    var dark = new Color(0.18f, 0.32f, 0.16f);
                    LeafRosette(b, rng, root, rng.Next(5, 8), 0.035f * s, 0.018f * s, 0.12f, 0.004f * s, dark, LeafCut.Ovate);
                    for (int i = 0, n = rng.Next(1, 3); i < n; i++)
                    {
                        var foot = Spread(rng, root, 0.01f * s);
                        var top = Stem(b, rng, foot, Range(rng, 0.09f, 0.12f) * s, 0.0018f * s, 0.05f, stem);
                        for (int f = 0; f < 12; f++)
                        {
                            var o = Around(a0 + f * 0.9f);
                            var at = Vector3.Lerp(foot, top, 0.5f + 0.5f * f / 12f) + o * 0.004f * s;
                            Bead(b, at, new Vector3(0.0025f * s, 0.0038f * s, 0.0025f * s), Vary(rng, petal, 0.04f), (o + up * 0.6f).normalized, 0);
                        }
                    }
                    break;
                }
                default:
                {
                    for (int k = 0; k < 2; k++)
                        Blade(b, root, Around(a0 + k * Mathf.PI) + up * 0.35f, 0.06f * s, 0.026f * s, 0.01f * s, leaf, LeafCut.Ovate);
                    for (int i = 0, n = rng.Next(1, 3); i < n; i++)
                    {
                        var top = Stem(b, rng, Spread(rng, root, 0.01f * s), Range(rng, 0.1f, 0.13f) * s, 0.002f * s, 0.06f, stem);
                        var foot = top - up * 0.06f * s;
                        for (int f = 0, nf = rng.Next(5, 8); f < nf; f++)
                        {
                            var at = Vector3.Lerp(foot, top, f / (float)nf);
                            var face = (Around(a0 + f * 2.4f) + up * 0.2f).normalized;
                            G4OrchidFlower(b, at + face * 0.006f * s, face, 0.012f * s, Vary(rng, petal, 0.04f), Vary(rng, petal, 0.04f), Tone(petal, 0.8f), 0);
                        }
                    }
                    break;
                }
            }
        }

        // A thin oval petal from `at` along `dir`, its flat side toward `face`
        static void G4Petal(Builder b, Vector3 at, Vector3 dir, Vector3 face, float len, float wid, Color c)
        {
            dir.Normalize();
            Bead(b, at + dir * len * 0.5f, new Vector3(wid * 0.5f, len * 0.5f, len * 0.05f), c, Quaternion.LookRotation(face, dir), 0);
        }

        // One orchid flower at `at` facing `face`, `r` the sepal length: a dorsal sepal up, two lateral sepals down and
        // out, two petals to the sides, and the lip below: 0 a small flat lip, 1 a swollen slipper, 2 a round brown bee
        static void G4OrchidFlower(Builder b, Vector3 at, Vector3 face, float r, Color sepal, Color petal, Color lip, int lipKind)
        {
            face.Normalize();
            var side = Vector3.Cross(Vector3.up, face);
            side = side.sqrMagnitude < 1e-4f ? Vector3.right : side.normalized;
            var u = Vector3.Cross(face, side).normalized;
            float pw = lipKind == 0 ? 0.55f : lipKind == 1 ? 0.14f : 0.12f, pl = lipKind == 2 ? 0.45f : lipKind == 1 ? 1.15f : 0.95f;
            if (lipKind == 0) // broad, rounded, flat-spread segments (moth orchid): thin ovals, not pointed blades
            {
                G4Petal(b, at, u + face * 0.2f, face, r, r * 0.55f, sepal);
                G4Petal(b, at, -u * 0.85f + side * 0.6f + face * 0.2f, face, r * 0.9f, r * 0.45f, Tone(sepal, 0.97f));
                G4Petal(b, at, -u * 0.85f - side * 0.6f + face * 0.2f, face, r * 0.9f, r * 0.45f, Tone(sepal, 0.97f));
                G4Petal(b, at, side + u * 0.2f + face * 0.2f, face, r * 1.05f, r * 0.95f, petal);
                G4Petal(b, at, -side + u * 0.2f + face * 0.2f, face, r * 1.05f, r * 0.95f, petal);
                G4Petal(b, at + face * r * 0.1f, -u + face * 0.6f, face, r * 0.6f, r * 0.35f, Color.Lerp(sepal, lip, 0.5f));
                Bead(b, at + face * r * 0.12f, Vector3.one * r * 0.12f, lip, face, 0);
                return;
            }
            Blade(b, at, u + face * 0.25f, r, r * (lipKind == 1 ? 0.3f : 0.36f), 0f, sepal, LeafCut.Ovate);
            Blade(b, at, -u * 0.8f + side * 0.75f + face * 0.25f, r * 0.95f, r * 0.3f, 0f, Tone(sepal, 0.97f), LeafCut.Ovate);
            Blade(b, at, -u * 0.8f - side * 0.75f + face * 0.25f, r * 0.95f, r * 0.3f, 0f, Tone(sepal, 0.97f), LeafCut.Ovate);
            Blade(b, at, side + u * 0.15f + face * 0.3f, r * pl, r * pw, lipKind == 1 ? r * 0.3f : 0f, petal, lipKind == 0 ? LeafCut.Obovate : LeafCut.Strap);
            Blade(b, at, -side + u * 0.15f + face * 0.3f, r * pl, r * pw, lipKind == 1 ? r * 0.3f : 0f, petal, lipKind == 0 ? LeafCut.Obovate : LeafCut.Strap);
            switch (lipKind)
            {
                case 1:
                    Bead(b, at - u * r * 0.35f + face * r * 0.28f, new Vector3(r * 0.28f, r * 0.26f, r * 0.38f), lip, face, 1);
                    break;
                case 2:
                    Bead(b, at - u * r * 0.25f + face * r * 0.2f, new Vector3(r * 0.3f, r * 0.42f, r * 0.26f), lip, u, 0);
                    Bead(b, at - u * r * 0.15f + face * r * 0.38f, new Vector3(r * 0.12f, r * 0.1f, r * 0.06f), new Color(0.85f, 0.7f, 0.35f), u, 0);
                    break;
                default:
                    Blade(b, at, -u + face * 0.5f, r * 0.55f, r * 0.22f, 0f, Color.Lerp(sepal, lip, 0.6f), LeafCut.Obovate);
                    Bead(b, at + face * r * 0.08f, Vector3.one * r * 0.1f, lip, face, 0);
                    break;
            }
        }
    

        // Modern dry-land and wetland plants drawn from photos (mi-g4). Scales as their forms give them (see the cases).
        // Lavender (Lavandula angustifolia; Kew POWO): a dense rounded mound 40-80 cm of narrow grey-green leaves on woody
        // bases, overtopped by many long, straight, leafless stalks each ending in a slender spike of violet whorled flowers.
        // `s` = Shrub scale (the generic shrub stands ~1.8 s).
        static void AddG4Lavender(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var grey = Vary(rng, L(new Color(0.62f, 0.7f, 0.56f)), 0.05f);
            var petal = TryColor(plant.blossom, out var bl) ? bl : new Color(0.6f, 0.47f, 0.82f);
            petal.a = 1f;
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(36, 48); i < n; i++) // the leafy mound: short shoots of needle-like leaves
            {
                float t = Mathf.Sqrt((float)rng.NextDouble());
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * 0.45f * t;
                var dir = (up * Mathf.Lerp(2.2f, 0.7f, t) + d).normalized;
                var tip = foot + dir * s * Range(rng, 0.8f, 1.1f);
                for (int k = 0; k < 5; k++)
                {
                    var at = Vector3.Lerp(foot, tip, 0.2f + 0.2f * k);
                    Sliver(b, at, at + (dir + Around(a0 + i + k * 2.1f) * 0.6f).normalized * s * 0.4f, s * 0.08f, Vary(rng, grey, 0.08f));
                }
            }
            for (int i = 0, n = rng.Next(16, 24); i < n; i++) // the long flower stalks
            {
                float t = Mathf.Sqrt((float)rng.NextDouble());
                var d = Around(a0 + 0.5f + i * 2.39996f);
                var foot = root + d * s * 0.5f * t + up * s * 0.6f;
                var dir = (up * 1.6f + d * (0.2f + 0.8f * t)).normalized;
                var top = foot + dir * s * Range(rng, 1.3f, 1.7f);
                AddLimb(b, foot, top, s * 0.016f, s * 0.012f, Tone(grey, 0.9f));
                for (int k = 0; k < 6; k++) // whorls of flowers up the spike, a gap below
                {
                    var at = Vector3.Lerp(top - dir * s * 0.45f, top, k / 5f);
                    Bead(b, at, new Vector3(s * 0.055f, s * 0.06f, s * 0.055f) * (1f - 0.08f * k), Vary(rng, petal, 0.06f), dir, 0);
                }
            }
        }

        // Joshua tree (Yucca brevifolia; Wikipedia, NPS): a tree-yucca 5-12 m, a stout trunk shaggy with dead leaves forking
        // a few times into thick arms, each tipped by a dense ball-like rosette of short (15-35 cm), stiff, dagger-shaped
        // blue-green leaves, the older ones hanging dead below; greenish-white flower panicles on some tips.
        // `s` = Succulent scale (0.18 x cell x m; the generic rosette has radius s).
        static void AddG4JoshuaTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, L(new Color(0.48f, 0.58f, 0.4f)), 0.05f);
            var dead = new Color(0.55f, 0.46f, 0.34f);
            var bark = new Color(0.42f, 0.36f, 0.3f);
            var bloom = TryColor(plant.blossom, out var bl) ? bl : new Color(0.92f, 0.9f, 0.78f);
            float H = s * Range(rng, 1.3f, 1.8f), r = s * 0.14f;
            var fork = root + (up + Around(Turn(rng)) * 0.08f).normalized * H * 0.55f;
            G4ShaggyLimb(b, rng, root - up * 0.02f * s, fork, r, r * 0.85f, bark, dead, s);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                var d = Around(a0 + i * 6.283f / n + Range(rng, -0.3f, 0.3f));
                var mid = fork + (d * 1.2f + up * 0.6f).normalized * H * Range(rng, 0.22f, 0.3f);
                G4ShaggyLimb(b, rng, fork, mid, r * 0.8f, r * 0.65f, bark, dead, s);
                var tips = new List<Vector3>();
                if (rng.NextDouble() < 0.75) // a second fork on most arms
                    for (int k = -1; k <= 1; k += 2)
                    {
                        var e = mid + (d * 0.7f + Vector3.Cross(up, d) * 0.8f * k + up * 0.8f).normalized * H * Range(rng, 0.16f, 0.24f);
                        G4ShaggyLimb(b, rng, mid, e, r * 0.6f, r * 0.5f, bark, dead, s);
                        tips.Add(e);
                    }
                else
                {
                    var e = mid + (d * 0.3f + up).normalized * H * Range(rng, 0.15f, 0.22f);
                    G4ShaggyLimb(b, rng, mid, e, r * 0.6f, r * 0.5f, bark, dead, s);
                    tips.Add(e);
                }
                foreach (var tip in tips)
                {
                    for (int k = 0; k < 22; k++) // a ball of stiff daggers
                    {
                        float y = 1f - 1.6f * k / 21f;
                        var o = (Around(a0 + k * 2.39996f) * Mathf.Sqrt(Mathf.Max(0f, 1f - y * y)) + up * y).normalized;
                        Sliver(b, tip, tip + o * s * Range(rng, 0.3f, 0.4f), s * 0.05f, Vary(rng, leaf, 0.07f));
                    }
                    if (rng.NextDouble() < 0.35) // a creamy flower panicle
                        Bead(b, tip + up * s * 0.2f, new Vector3(s * 0.07f, s * 0.13f, s * 0.07f), Vary(rng, bloom, 0.05f), up, 1);
                }
            }
        }

        // A woody limb wrapped in a skirt of dead, down-pointing leaves (Joshua tree)
        static void G4ShaggyLimb(Builder b, System.Random rng, Vector3 from, Vector3 to, float r0, float r1, Color bark, Color dead, float s)
        {
            TubeG(b, from, to, r0, r1, Vary(rng, bark, 0.05f), 6);
            var axis = (to - from).normalized;
            var (u, v) = Across(axis);
            int rings = Mathf.Max(2, Mathf.RoundToInt((to - from).magnitude / (s * 0.14f)));
            for (int q = 0; q < rings; q++)
            {
                var p = Vector3.Lerp(from, to, (q + 0.5f) / rings);
                float rr = Mathf.Lerp(r0, r1, (q + 0.5f) / rings);
                for (int w = 0; w < 6; w++)
                {
                    float a = w * 1.047f + q * 0.5f;
                    var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    Sliver(b, p + o * rr, p + o * rr * 1.6f - axis * s * 0.12f, s * 0.035f, Vary(rng, dead, 0.08f));
                }
            }
        }

        // Ocotillo (Fouquieria splendens): 6-30 long, straight, unbranched, spiny cane-like stems 2-6 m fanning up from a
        // short base like an inverted cone, clothed in small leaves after rain, each tipped by a dense panicle of scarlet
        // tubular flowers 10-25 cm long. `s` = Shrub scale.
        static void AddG4Ocotillo(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var cane = Vary(rng, new Color(0.46f, 0.44f, 0.34f), 0.05f);
            var leaf = Vary(rng, L(new Color(0.4f, 0.56f, 0.28f)), 0.06f);
            var red = TryColor(plant.blossom, out var bl) ? bl : new Color(0.9f, 0.2f, 0.12f);
            red.a = 1f;
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(10, 16); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                float tilt = Range(rng, 0.15f, 0.55f);
                var dir = (up * Mathf.Cos(tilt) + d * Mathf.Sin(tilt)).normalized;
                float len = s * Range(rng, 2.2f, 3.2f);
                var foot = root + d * s * 0.06f;
                var mid = foot + dir * len * 0.5f + d * len * 0.03f; // a slight outward bow
                var top = foot + dir * len;
                TubeG(b, foot - up * s * 0.02f, mid, s * 0.03f, s * 0.024f, cane, 4);
                TubeG(b, mid, top, s * 0.024f, s * 0.012f, cane, 4);
                for (int k = 0; k < 7; k++) // little leaf tufts along the cane
                {
                    var at = Vector3.Lerp(foot, top, 0.15f + 0.1f * k);
                    Blade(b, at, (Around(a0 + i + k * 2.4f) + dir).normalized, s * 0.14f, s * 0.05f, s * 0.02f, Vary(rng, leaf, 0.07f), LeafCut.Obovate);
                }
                if (rng.NextDouble() < 0.75) // the scarlet flower panicle at the tip
                {
                    TubeG(b, top, top + dir * s * 0.22f, s * 0.05f, s * 0.025f, Vary(rng, red, 0.06f), 5);
                    Bead(b, top + dir * s * 0.24f, new Vector3(s * 0.03f, s * 0.05f, s * 0.03f), Tone(red, 1.05f), dir, 0);
                }
            }
        }

        // Living stones (Lithops): each plant a pair of thick, fused, half-buried leaves 1.5-3 cm across, flat-topped and
        // split by a fissure, tan to grey with darker translucent "windows" and dots on top; clumps of a few heads; a
        // white or yellow daisy-like flower from the fissure in autumn. `s` = Succulent scale.
        static void AddG4Lithops(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var body = Vary(rng, Color.Lerp(L(Color.white), new Color(0.72f, 0.64f, 0.52f), 0.4f), 0.06f);
            var window = Tone(Color.Lerp(body, new Color(0.45f, 0.42f, 0.36f), 0.6f), 1f);
            var flower = TryColor(plant.blossom, out var bl) ? bl : new Color(0.97f, 0.94f, 0.85f);
            flower.a = 1f;
            for (int i = 0, n = rng.Next(3, 7); i < n; i++)
            {
                var c = root + Around(Turn(rng)) * s * Range(rng, 0f, 0.28f);
                float R = s * Range(rng, 0.1f, 0.14f);
                float a = Turn(rng);
                var across = Around(a);
                var col = Vary(rng, body, 0.05f);
                for (int k = -1; k <= 1; k += 2) // the two half-domes either side of the fissure
                {
                    var hc = c + across * R * 0.48f * k + up * R * 0.35f;
                    Bead(b, hc, new Vector3(R * 0.5f, R * 0.75f, R * 0.95f), col, Quaternion.LookRotation(Vector3.Cross(across, up), up), 1);
                    Bead(b, hc + up * R * 0.62f, new Vector3(R * 0.36f, R * 0.14f, R * 0.7f), window, Quaternion.LookRotation(Vector3.Cross(across, up), up), 0);
                }
                if (rng.NextDouble() < 0.3)
                    AddFlowerHead(b, rng, c + up * R * 1.2f, R * 0.7f, Vary(rng, flower, 0.03f), GoldHeart, up);
            }
        }

        // Yellow flag (Iris pseudacorus): flat fans of stiff sword-shaped leaves 0.5-1.5 m, edge-on to each other, and
        // stems a little shorter carrying 2-4 bright yellow flowers, each with three broad drooping falls (brown-veined),
        // three small upright standards and three style arms. `size` = Reed scale (cell x m).
        static void AddG4YellowFlag(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant)
        {
            var up = Vector3.up;
            var leaf = Vary(rng, new Color(0.36f, 0.54f, 0.3f), 0.05f);
            var yellow = TryColor(plant.blossom, out var bl) ? bl : new Color(0.95f, 0.82f, 0.12f);
            yellow.a = 1f;
            float a0 = Turn(rng);
            for (int f = 0, nf = rng.Next(2, 4); f < nf; f++) // fans of leaves, each in its own plane
            {
                var foot = root + Around(a0 + f * 2.2f) * size * Range(rng, 0f, 0.025f);
                var plane = Around(a0 + f * 1.3f);
                for (int k = 0, nk = rng.Next(5, 8); k < nk; k++)
                {
                    float spread = (k - (nk - 1) * 0.5f) * 0.18f;
                    var d = (up + plane * spread).normalized;
                    var tip = foot + d * size * Range(rng, 0.15f, 0.21f) * (1f - Mathf.Abs(spread) * 0.6f);
                    var side = Vector3.Cross(plane, up).normalized * 0f + plane; // blades face across the fan
                    float w = size * 0.008f;
                    var m = Vector3.Lerp(foot, tip, 0.55f) + plane * spread * size * 0.01f;
                    var col = Vary(rng, leaf, 0.06f);
                    Sheet(b, foot - side * w, foot + side * w, m + side * w * 0.9f, col);
                    Sheet(b, foot - side * w, m + side * w * 0.9f, m - side * w * 0.9f, col);
                    Sheet(b, m - side * w * 0.9f, m + side * w * 0.9f, tip, Tone(col, 1.05f));
                }
            }
            for (int i = 0, n = rng.Next(2, 4); i < n; i++)
            {
                var foot = root + Around(Turn(rng)) * size * 0.015f;
                var top = foot + (up + Around(Turn(rng)) * 0.06f).normalized * size * Range(rng, 0.14f, 0.18f);
                AddLimb(b, foot, top, size * 0.0025f, size * 0.0018f, Tone(leaf, 0.9f));
                for (int k = 0, nfl = rng.Next(1, 3); k < nfl; k++)
                {
                    var at = k == 0 ? top : Vector3.Lerp(foot, top, 0.8f) + Around(Turn(rng)) * size * 0.012f;
                    if (k > 0) AddLimb(b, Vector3.Lerp(foot, top, 0.75f), at, size * 0.0015f, size * 0.0012f, Tone(leaf, 0.9f));
                    float r = size * 0.034f, ta = Turn(rng);
                    for (int p = 0; p < 3; p++)
                    {
                        var o = Around(ta + p * 2.094f);
                        G4Petal(b, at, o + up * 0.15f - up * 0.5f, (up + o * 0.3f).normalized, r, r * 0.6f, Vary(rng, yellow, 0.04f));                 // the falls
                        G4Petal(b, at, Around(ta + 1.047f + p * 2.094f) * 0.35f + up, Around(ta + 1.047f + p * 2.094f), r * 0.55f, r * 0.22f, Tone(yellow, 0.95f)); // standards
                    }
                    Bead(b, at + up * r * 0.05f, Vector3.one * r * 0.15f, Tone(yellow, 0.85f), up, 0);
                }
            }
        }

        // Golden barrel cactus (Echinocactus grusonii): a globe to 60 cm+, 21-37 sharp ribs closely set with stout golden-yellow
        // spines (3-5 cm) that make the whole plant look golden, a woolly yellow crown and a ring of small yellow flowers.
        // The shared barrel puts 5 bead spines per rib; here spines are thin slivers in clusters along each rib crest,
        // cheaper and far more of them. `h` = Barrel scale (0.2 x cell x m).
        static void AddG4GoldenBarrel(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var up = Vector3.up;
            var green = Shade(rng, L(new Color(0.36f, 0.52f, 0.28f)), 0.05f);
            var gold = new Color(0.97f, 0.86f, 0.46f);
            float r = h * 0.55f;
            var pts = new List<Vector3> { root - up * 0.01f, root + up * h * 0.25f, root + up * h * 0.55f, root + up * h * 0.75f };
            var radii = new List<float> { r * 0.8f, r, r * 0.98f, r * 0.82f };
            int ribs = rng.Next(22, 28);
            SmoothTube(b, pts, radii, Gradient(green * 0.9f, green * 1.05f, pts.Count), true, 48, 0.16f, ribs);
            float rEnd = r * 0.82f;
            for (int k = 0; k < ribs; k++)
            {
                float a = k * Mathf.PI * 2f / ribs;
                var d = new Vector3(-Mathf.Sin(a), 0f, -Mathf.Cos(a)); // a rib crest (as SmoothTube turns its rings; see RibSpines)
                var side = Vector3.Cross(up, d);
                for (int j = 0; j < 9; j++)
                {
                    Vector3 p, n;
                    if (j < 5) // areoles down the side, on the crest of the profile
                    {
                        float y = Mathf.Lerp(0.12f, 0.72f, j / 4f);
                        float rr = y < 0.25f ? Mathf.Lerp(0.8f, 1f, y / 0.25f) : y < 0.55f ? Mathf.Lerp(1f, 0.98f, (y - 0.25f) / 0.3f) : Mathf.Lerp(0.98f, 0.82f, (y - 0.55f) / 0.2f);
                        p = root + up * h * y + d * r * rr * 1.14f;
                        n = (d + up * 0.25f).normalized;
                    }
                    else // and over the dome
                    {
                        float phi = (j - 4.5f) / 4.5f * Mathf.PI * 0.45f;
                        p = root + up * (h * 0.75f + rEnd * Mathf.Sin(phi)) + d * rEnd * Mathf.Cos(phi) * 1.14f;
                        n = (d * Mathf.Cos(phi) + up * (Mathf.Sin(phi) + 0.3f)).normalized;
                    }
                    for (int q = -1; q <= 1; q++) // a radiating cluster of stout golden spines
                        Sliver(b, p, p + (n + side * q * 0.7f).normalized * h * 0.17f, h * 0.035f, Vary(rng, gold, 0.06f));
                }
            }
            Bead(b, root + up * (h * 0.75f + rEnd * 0.92f), new Vector3(r * 0.32f, h * 0.06f, r * 0.32f), new Color(0.95f, 0.85f, 0.45f), up, 1); // the woolly crown
            var flower = TryColor(plant.blossom, out var bl) ? bl : gold;
            for (int k = 0, n = rng.Next(0, 6); k < n; k++)
            {
                var o = Around(k * 1.2566f + Turn(rng) * 0.1f);
                Cup(b, rng, root + up * (h * 0.75f + rEnd * 0.9f) + o * r * 0.3f, (up + o * 0.4f).normalized, r * 0.12f, r * 0.08f, 8, 0.3f, flower);
            }
        }

        // Syntrichia caninervis (desert moss; Zander 1993; Wu et al.): low cushions and turfs 0.5-2 cm tall of crowded
        // shoots, each a little rosette of tongue-shaped leaves with a long white hair-point; dark green when wet, the
        // hairs giving dry cushions a frosted whitish-brown look. `s` = Moss scale (0.04 x cell x m).
        static void AddG4DesertMoss(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            var green = Vary(rng, new Color(0.36f, 0.42f, 0.22f), 0.06f);
            var hair = new Color(0.88f, 0.86f, 0.8f);
            for (int c = 0, nc = rng.Next(2, 4); c < nc; c++)
            {
                var cc = root + Around(Turn(rng)) * s * Range(rng, 0f, 0.8f);
                float cr = s * Range(rng, 0.45f, 0.7f);
                Bead(b, cc + up * cr * 0.05f, new Vector3(cr * 1.05f, cr * 0.35f, cr * 1.05f), Vary(rng, Tone(green, 1.1f), 0.06f), up, 1); // the cushion's body
                for (int i = 0, n = rng.Next(7, 11); i < n; i++)
                {
                    float t = Mathf.Sqrt((float)rng.NextDouble());
                    var foot = cc + Around(Turn(rng)) * cr * t;
                    float h = s * 0.3f * (1f - 0.6f * t * t);
                    var top = foot + up * (h + cr * 0.3f * (1f - t * t));
                    var col = Vary(rng, Color.Lerp(green, new Color(0.45f, 0.38f, 0.24f), Range(rng, 0f, 0.5f)), 0.06f);
                    float a = Turn(rng);
                    for (int k = 0; k < 4; k++)
                    {
                        var d = (Around(a + k * 1.5708f) + up * 0.9f).normalized;
                        var e = top + d * s * 0.14f;
                        Sliver(b, top - up * h * 0.4f, e, s * 0.07f, col);
                        Sliver(b, e, e + d * s * 0.1f, s * 0.02f, Vary(rng, hair, 0.05f)); // the white hair point
                    }
                }
            }
        }
    

        // Tank bromeliads (mi-g4), from photos: a rosette of broad, arching strap leaves holding water, and
        //   0 Guzmania lingulata (scarlet star): glossy plain green leaves, a low star of long scarlet bracts spreading
        //     from the centre with small white flowers in the middle
        //   1 Aechmea fasciata (urn plant): stiff, broad grey-green leaves banded silver, in an upright urn; a pink pyramidal
        //     head of spiny bracts on a stout stalk, small blue flowers among them
        //   2 Vriesea splendens (flaming sword): leaves crossbanded dark purple, a tall flat red sword-shaped spike of
        //     two-ranked overlapping bracts on a stalk
        // `s` = Flower scale.
        static void AddG4Tank(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var leaf = kind == 1 ? new Color(0.46f, 0.56f, 0.46f) : new Color(0.24f, 0.46f, 0.2f);
            float a0 = Turn(rng);
            int n = rng.Next(12, 16);
            for (int k = 0; k < n; k++)
            {
                float t = k / (n - 1f);
                var d = Around(a0 + k * 2.39996f);
                float rise = kind == 1 ? Mathf.Lerp(1.0f, 2.2f, t) : Mathf.Lerp(0.6f, 1.6f, t); // an upright vase
                float len = s * Mathf.Lerp(0.14f, 0.1f, t);
                var c = Vary(rng, leaf, 0.05f);
                if (kind == 2 && k % 2 == 0) c = Color.Lerp(c, new Color(0.3f, 0.16f, 0.2f), 0.55f); // the dark crossbands, leaf by leaf
                if (kind == 1 && k % 3 == 0) c = Color.Lerp(c, new Color(0.82f, 0.84f, 0.8f), 0.35f); // silvery bands
                Blade(b, root + up * 0.004f * s, (d + up * rise).normalized, len, s * (kind == 1 ? 0.03f : 0.024f), len * 0.3f, c, LeafCut.Strap);
            }
            switch (kind)
            {
                case 0:
                {
                    var c0 = root + up * 0.05f * s;
                    for (int k = 0; k < 14; k++)
                    {
                        float t = k / 13f;
                        var d = (Around(a0 + 1f + k * 2.39996f) + up * Mathf.Lerp(0.25f, 1.3f, t)).normalized;
                        Blade(b, c0 + up * 0.02f * s * t, d, s * Mathf.Lerp(0.075f, 0.04f, t), s * 0.016f, s * 0.008f, Vary(rng, petal, 0.05f), LeafCut.Lance);
                    }
                    FlowerBall(b, rng, c0 + up * 0.022f * s, 0.006f * s, 8, 0.0025f * s, new Color(0.96f, 0.94f, 0.85f), 0.2f);
                    break;
                }
                case 1:
                {
                    var foot = root + up * 0.02f * s;
                    var h0 = foot + up * 0.08f * s;
                    AddLimb(b, foot, h0, 0.006f * s, 0.006f * s, Tone(petal, 0.8f));
                    for (int k = 0; k < 30; k++) // a pyramid of spiny pink bracts
                    {
                        float t = k / 29f;
                        var at = h0 + up * 0.055f * s * t;
                        var o = Around(a0 + k * 2.39996f);
                        float rr = 0.034f * s * (1f - 0.7f * t);
                        Sliver(b, at, at + (o * 1.2f + up * 0.7f).normalized * rr * 1.4f, rr * 0.7f, Vary(rng, petal, 0.06f));
                        if (k % 4 == 0) Bead(b, at + o * rr * 0.5f, Vector3.one * 0.0022f * s, new Color(0.35f, 0.35f, 0.75f), o, 0);
                    }
                    break;
                }
                default:
                {
                    var foot = root + up * 0.02f * s;
                    var dir = (up + Around(Turn(rng)) * 0.06f).normalized;
                    var h0 = foot + dir * 0.08f * s;
                    AddLimb(b, foot, h0, 0.0045f * s, 0.004f * s, Tone(leaf, 0.85f));
                    var face = Around(a0);
                    G4Petal(b, h0, dir, face, 0.11f * s, 0.032f * s, Vary(rng, petal, 0.04f));           // the flat sword
                    G4Petal(b, h0, dir, Vector3.Cross(up, face), 0.105f * s, 0.008f * s, Tone(petal, 0.85f)); // its thickness, edge-on
                    break;
                }
            }
        }

        // Nepenthes (tropical pitcher plants): a climbing, zigzag stem with alternate lance-shaped leaves; each midrib runs
        // into a tendril that coils and hangs a pitcher: lower pitchers squat and resting on the ground, upper ones
        // funnel-shaped on curled tendrils, green to red with a ribbed peristome and a lid. `s` = Flower scale.
        static void AddG4Nepenthes(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var leaf = Vary(rng, new Color(0.34f, 0.52f, 0.22f), 0.05f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(1, 3); i < n; i++)
            {
                var p = root + Around(a0 + i * 3f) * 0.02f * s;
                var lean = Around(a0 + i * 3f + 0.5f);
                for (int k = 0; k < 6; k++) // zigzag climbing stem, a leaf and a pitcher at each node
                {
                    var q = p + (up + lean * 0.25f + Around(a0 + k * 2f) * 0.15f).normalized * 0.035f * s;
                    AddLimb(b, p, q, 0.003f * s, 0.0025f * s, Tone(leaf, 0.8f));
                    var d = Around(a0 + i + k * 2.6f);
                    var lt = q + (d + up * 0.1f).normalized * 0.05f * s;
                    Blade(b, q, d + up * 0.1f, 0.05f * s, 0.014f * s, 0.006f * s, Vary(rng, leaf, 0.06f), LeafCut.Lance);
                    if (k % 2 == 0 || k == 0)
                    {
                        var hang = lt + d * 0.01f * s - up * (k == 0 ? 0.03f : 0.02f) * s;
                        AddLimb(b, lt, hang + up * 0.03f * s, 0.0012f * s, 0.0012f * s, Tone(leaf, 0.9f)); // the tendril
                        G4Pitcher(b, rng, hang, 0.032f * s, Color.Lerp(new Color(0.55f, 0.62f, 0.28f), petal, Range(rng, 0.4f, 0.9f)), d);
                    }
                    p = q;
                }
            }
        }

        static void G4Pitcher(Builder b, System.Random rng, Vector3 foot, float h, Color c, Vector3 face)
        {
            var up = Vector3.up;
            c = Vary(rng, c, 0.06f);
            Bead(b, foot + up * h * 0.3f, new Vector3(h * 0.28f, h * 0.32f, h * 0.28f), c, up, 1);                        // the swollen base
            TubeG(b, foot + up * h * 0.45f, foot + up * h * 0.95f, h * 0.22f, h * 0.24f, Tone(c, 1.04f), 7);            // the upper tube
            Bead(b, foot + up * h * 0.97f, new Vector3(h * 0.27f, h * 0.05f, h * 0.27f), Tone(c, 0.7f), up, 0);           // the ribbed peristome
            var lidAt = foot + up * h * 1.0f - face * h * 0.2f;
            G4Petal(b, lidAt, (up * 1.2f + face * 0.6f).normalized, -face, h * 0.4f, h * 0.38f, Tone(c, 1.1f));        // the lid
        }

        // Wild emmer (Triticum dicoccoides): tufts of 3-8 culms 60-100+ cm, flat leaves, and a flattened two-rowed ear
        // 6-10 cm of 10-20 spikelets with long rough awns 10-15 cm, the ear nodding a little, straw-gold when ripe.
        // Smooth cordgrass's hybrid, common cordgrass (Spartina anglica): dense clumps of stiff, erect grey-green culms 30-130 cm,
        // leaves spreading at an angle with sharp tips, and 2-6 long narrow spikes held erect against the top of the culm.
        // `size` = Grass scale (cell x m).
        static void AddG4Grass(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, int kind)
        {
            var up = Vector3.up;
            var straw = Color.Lerp(L(Color.white), new Color(0.84f, 0.8f, 0.5f), 0.5f);
            var green = kind == 0 ? new Color(0.46f, 0.58f, 0.3f) : new Color(0.5f, 0.6f, 0.38f);
            float a0 = Turn(rng);
            for (int i = 0, n = kind == 0 ? rng.Next(3, 6) : rng.Next(7, 11); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * size * Range(rng, 0f, kind == 0 ? 0.01f : 0.018f);
                float H = size * (kind == 0 ? Range(rng, 0.12f, 0.16f) : Range(rng, 0.09f, 0.13f));
                var lean = (up + d * (kind == 0 ? Range(rng, 0.08f, 0.25f) : Range(rng, 0.02f, 0.1f))).normalized;
                var top = foot + lean * H;
                AddLimb(b, foot, top, size * 0.0016f, size * 0.0011f, Vary(rng, kind == 0 ? Color.Lerp(green, straw, 0.4f) : green, 0.05f));
                for (int k = 0; k < (kind == 0 ? 3 : 4); k++)
                {
                    var at = Vector3.Lerp(foot, top, 0.12f + 0.2f * k);
                    var ld = (Around(a0 + i + k * 2.6f) + up * (kind == 0 ? 0.6f : 0.75f)).normalized;
                    Blade(b, at, ld, H * (kind == 0 ? 0.35f : 0.42f), size * (kind == 0 ? 0.004f : 0.003f), H * (kind == 0 ? 0.12f : 0.03f), Vary(rng, green, 0.07f), LeafCut.Lance);
                }
                if (kind == 0) // the two-rowed awned ear, nodding a little
                {
                    var ed = (lean + d * 0.35f).normalized;
                    var side = Vector3.Cross(up, ed).normalized;
                    for (int q = 0; q < 8; q++)
                    {
                        var at = top + ed * size * 0.006f * q;
                        var sd = side * (q % 2 == 0 ? 1f : -1f);
                        var c = Vary(rng, straw, 0.06f);
                        Bead(b, at + sd * size * 0.0028f, new Vector3(size * 0.0024f, size * 0.005f, size * 0.0036f), c, (ed + sd * 0.4f).normalized, 0);
                        Sliver(b, at + ed * size * 0.003f, at + (ed + sd * 0.15f).normalized * size * 0.05f, size * 0.0012f, Tone(c, 1.05f)); // the awn
                    }
                }
                else // erect narrow spikes against the culm top
                    for (int q = 0, nq = rng.Next(2, 5); q < nq; q++)
                    {
                        var o = Around(a0 + i + q * 2.1f);
                        var s0 = top - lean * H * 0.05f * q;
                        var s1 = s0 + (lean + o * 0.12f).normalized * H * 0.2f;
                        TubeG(b, s0, s1, size * 0.0016f, size * 0.0008f, Vary(rng, Color.Lerp(straw, green, 0.15f), 0.06f), 3);
                    }
            }
        }

        // Purple loosestrife (Lythrum salicaria): a bushy clump of 4-8 upright square stems 0.5-1.5 m with opposite
        // lance-shaped leaves, the upper third a dense spike of magenta six-petalled flowers in whorls. `s` = Flower scale.
        static void AddG4Loosestrife(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var leaf = Vary(rng, HerbLeaf, 0.05f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(4, 7); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0f, 0.025f);
                var dir = (up + d * Range(rng, 0.05f, 0.2f)).normalized;
                float H = s * Range(rng, 0.17f, 0.24f);
                var top = foot + dir * H;
                AddLimb(b, foot, top, s * 0.0028f, s * 0.0018f, Tone(leaf, 0.85f));
                for (int k = 0; k < 5; k++) // opposite leaf pairs, turning at each node
                {
                    var at = Vector3.Lerp(foot, top, 0.12f + 0.1f * k);
                    var o = Around(a0 + i + k * 1.5708f);
                    Blade(b, at, o + up * 0.35f, s * 0.035f, s * 0.008f, s * 0.004f, Vary(rng, leaf, 0.06f));
                    Blade(b, at, -o + up * 0.35f, s * 0.035f, s * 0.008f, s * 0.004f, Vary(rng, leaf, 0.06f));
                }
                for (int k = 0; k < 14; k++) // the flower spike: whorls of magenta flowers, tapering
                {
                    float t = k / 13f;
                    var at = Vector3.Lerp(foot, top, 0.62f + 0.38f * t);
                    var o = Around(a0 + k * 2.39996f);
                    float rr = s * Mathf.Lerp(0.007f, 0.003f, t);
                    Bead(b, at + o * rr, new Vector3(rr, rr * 0.7f, rr), Vary(rng, petal, 0.06f), (o + up * 0.5f).normalized, 0);
                }
            }
        }

        // Stemless gentian (Gentiana acaulis): a flat rosette of glossy elliptic leaves and, on stalks only a few cm,
        // huge upright deep-blue trumpets 5-7 cm with five pointed flaring lobes, green-spotted inside. `s` = Flower scale.
        static void AddG4Gentian(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            for (int r = 0, nr = rng.Next(2, 4); r < nr; r++)
            {
                var c = Spread(rng, root, 0.035f * s);
                LeafRosette(b, rng, c, rng.Next(6, 9), 0.04f * s, 0.018f * s, 0.12f, 0.002f * s, Color.Lerp(HerbLeaf, HerbDark, 0.4f), LeafCut.Ovate);
                for (int i = 0, n = rng.Next(1, 3); i < n; i++)
                {
                    var foot = c + Around(Turn(rng)) * 0.006f * s;
                    var top = foot + (up + Around(Turn(rng)) * 0.12f).normalized * Range(rng, 0.012f, 0.022f) * s;
                    AddLimb(b, foot, top, 0.0025f * s, 0.0025f * s, HerbStem);
                    var dir = (up + Around(Turn(rng)) * 0.2f).normalized;
                    Cup(b, rng, top, dir, 0.018f * s, 0.045f * s, 5, 0.45f, Vary(rng, petal, 0.04f));
                    Cup(b, rng, top, dir, 0.012f * s, 0.03f * s, 5, 0.05f, Tone(petal, 0.75f)); // the deep throat
                }
            }
        }

        // Rafflesia arnoldii: the shared corpse-lily flower (HerbRafflesia) plus the round, cabbage-like brown buds that
        // swell for months on the host's roots before opening (photos: refs/rafflesia/04). `s` = Flower scale.
        static void AddG4Rafflesia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            HerbRafflesia(b, rng, root, s, petal);
            for (int i = 0, n = rng.Next(1, 3); i < n; i++)
            {
                var at = root + Around(Turn(rng)) * s * Range(rng, 0.11f, 0.15f);
                float r = s * Range(rng, 0.025f, 0.038f);
                Bead(b, at + Vector3.up * r * 0.6f, new Vector3(r, r * 0.85f, r), new Color(0.32f, 0.2f, 0.16f), Vector3.up, 1);
                Bead(b, at + Vector3.up * r * 1.3f, new Vector3(r * 0.45f, r * 0.2f, r * 0.45f), new Color(0.5f, 0.24f, 0.18f), Vector3.up, 0);
            }
        }
    

        // Trumpet pitchers (Sarracenia; photos of S. leucophylla, flava, rubra, purpurea): a clump of 5-10 slender, erect,
        // funnel-shaped pitchers 30-90 cm, narrow at the foot and flaring to the mouth, green with red veins (white-netted
        // tops in leucophylla), each with an upright, wavy hood leaning over the mouth; a few nodding, umbrella-styled flowers
        // on taller leafless stalks. `s` = Flower scale.
        static void AddG4Sarracenia(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var green = new Color(0.52f, 0.64f, 0.28f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(6, 10); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0.005f, 0.03f);
                float h = s * Range(rng, 0.14f, 0.22f);
                var dir = (up + d * Range(rng, 0.04f, 0.14f)).normalized;
                var mid = foot + dir * h * 0.55f;
                var top = foot + dir * h;
                var c = Vary(rng, green, 0.06f);
                var rim = Color.Lerp(c, petal, Range(rng, 0.35f, 0.75f));
                TubeG(b, foot, mid, s * 0.0025f, s * 0.006f, c, 6);
                TubeG(b, mid, top, s * 0.006f, s * 0.013f, Color.Lerp(c, rim, 0.5f), 7);
                Bead(b, top, new Vector3(s * 0.0135f, s * 0.002f, s * 0.0135f), Tone(rim, 0.85f), dir, 0); // the rolled lip
                G4Petal(b, top - d * s * 0.01f, (dir * 1.2f + d * 0.25f).normalized, d, s * 0.03f, s * 0.026f, Vary(rng, rim, 0.05f)); // the hood
            }
            for (int i = 0, n = rng.Next(1, 3); i < n; i++) // nodding flowers above the pitchers
            {
                var foot = root + Around(Turn(rng)) * s * 0.015f;
                var top = foot + (up + Around(Turn(rng)) * 0.08f).normalized * s * Range(rng, 0.22f, 0.27f);
                AddLimb(b, foot, top, s * 0.0018f, s * 0.0015f, Tone(green, 0.85f));
                var hang = top + Vector3.down * s * 0.008f + Around(Turn(rng)) * s * 0.006f;
                AddLimb(b, top, hang, s * 0.0015f, s * 0.0015f, Tone(green, 0.85f));
                Cup(b, rng, hang, Vector3.down, s * 0.016f, s * 0.012f, 5, 0.15f, Vary(rng, petal, 0.05f));
            }
        }

        // Pineapple (Ananas comosus): a rosette about a metre across of 30-40 long, stiff, arching, channelled grey-green
        // leaves edged with spines, reddish at the base in some forms; from its heart a stout stalk carries the single
        // fruit (a cone of fused fruitlets, green ripening gold) under its own crown of short leaves. `s` = Flower scale.
        static void AddG4Pineapple(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var leaf = new Color(0.4f, 0.54f, 0.34f);
            float a0 = Turn(rng);
            for (int k = 0, n = rng.Next(22, 28); k < n; k++)
            {
                float t = k / (n - 1f);
                var d = Around(a0 + k * 2.39996f);
                var c = Vary(rng, Color.Lerp(leaf, new Color(0.5f, 0.36f, 0.36f), Range(rng, 0f, 0.3f)), 0.05f);
                float len = s * Mathf.Lerp(0.15f, 0.1f, t);
                Blade(b, root + up * 0.004f * s, (d + up * Mathf.Lerp(0.55f, 1.6f, t)).normalized, len, s * 0.012f, len * 0.35f, c, LeafCut.Lance);
            }
            if (rng.NextDouble() < 0.85) BromeliadFruit(b, rng, root + up * 0.02f * s, s * 1.25f, petal);
        }

        // Barnebyanthus buchananensis (Crepet & Taylor 1986/ Eocene Claiborne Fm.): only the flower is known: a small
        // papilionoid pea flower ~1 cm, a broad upright standard over two wings and a keel. The plant is unknown; drawn as
        // a low legume herb (the general look of the papilionoids' herbs): stems of pinnate leaves with oval leaflets and
        // short racemes of yellow pea flowers. `s` = Flower scale.
        static void AddG4PeaHerb(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            var leaf = Vary(rng, HerbLeaf, 0.05f);
            float a0 = Turn(rng);
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                var d = Around(a0 + i * 2.39996f);
                var foot = root + d * s * Range(rng, 0f, 0.02f);
                var dir = (up + d * Range(rng, 0.25f, 0.6f)).normalized;
                float H = s * Range(rng, 0.09f, 0.14f);
                var top = foot + dir * H;
                AddLimb(b, foot, top, s * 0.0018f, s * 0.0013f, Tone(leaf, 0.85f));
                for (int k = 0; k < 3; k++) // pinnate leaves: a rachis with paired oval leaflets
                {
                    var at = Vector3.Lerp(foot, top, 0.25f + 0.22f * k);
                    var ld = (Around(a0 + i + k * 2.5f) + up * 0.3f).normalized;
                    var le = at + ld * s * 0.04f;
                    AddLimb(b, at, le, s * 0.0008f, s * 0.0006f, leaf);
                    var side = Vector3.Cross(up, ld).normalized;
                    for (int q = 0; q < 3; q++)
                    {
                        var p = Vector3.Lerp(at, le, 0.35f + 0.3f * q);
                        for (int sg = -1; sg <= 1; sg += 2)
                            Blade(b, p, side * sg + up * 0.3f, s * 0.011f, s * 0.006f, s * 0.001f, Vary(rng, leaf, 0.05f), LeafCut.Ovate);
                    }
                }
                for (int q = 0; q < 5; q++) // a short raceme of pea flowers
                {
                    var at = top + dir * s * 0.007f * q;
                    var o = Around(a0 + q * 2.2f + i);
                    var face = (o + up * 0.2f).normalized;
                    var c = Vary(rng, petal, 0.05f);
                    G4Petal(b, at + face * s * 0.002f, (up + o * 0.2f).normalized, face, s * 0.012f, s * 0.011f, c);                 // the standard
                    Bead(b, at + face * s * 0.006f - up * s * 0.002f, new Vector3(s * 0.003f, s * 0.0025f, s * 0.005f), Tone(c, 0.9f), face, 0); // wings and keel
                }
            }
        }
    }
}
