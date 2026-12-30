using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Under-layer species (plants.json layer "under": seabed, lakebed and cave algae, water plants,
    // microbial builds and fungi) drawn after their own dossiers (tools/dossiers/plants/<id>.md), by
    // plant id, instead of their form's shared shape. AddUnderPlant (UnderMeshes.cs) asks
    // AddUnderSpeciesShape first; an id not listed here falls through to the form's shape, so the
    // other species of the form are unchanged.
    //   `size` is the cell size and `m` AddUnderPlant's per-plant multiplier (plant.size, scale,
    //   the water-bed era zoom and age boosts, FungusScale for fungi and the random spread);
    //   `s` = size * 0.05 * m is the shared shapes' "typical clump size" (UnderFlora.cs). As there,
    //   the species' tint is its actual colour.
    public static partial class MapFeatureMeshes
    {
        static bool AddUnderSpeciesShape(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, float m)
        {
            var c = plant.Tint;
            float s = size * 0.05f * m;
            return UnderWaterSpecies(b, rng, root, size, s, plant, c) || UnderFungusSpecies(b, rng, root, size, s, plant, c);
        }

        // ---- Algae, water plants, cyanobacteria and other microbial builds ----
        static bool UnderWaterSpecies(Builder b, System.Random rng, Vector3 root, float size, float s, PlantDefinition plant, Color c)
        {
            switch (plant.id)
            {
                case "stromatolites": UWStromatolites(b, rng, root, s, c); return true;
                case "thrombolites":  UWThrombolites(b, rng, root, s, c); return true;
                case "ediacaran_matground":      UWMatground(b, rng, root, s, c); return true;
                case "cambrian_lake_mats":       UWLakeMat(b, rng, root, s, c); return true;
                case "rock_crust_cyanobacteria": UWRockCrust(b, rng, root, s, c); return true;
                case "beggiatoa":                UWSulphurMat(b, rng, root, s, c, lawn: false); return true;
                case "thioploca":                UWSulphurMat(b, rng, root, s, c, lawn: true); return true;
                case "chara":                    UWCharophyte(b, rng, root, s, c, nitella: false); return true;
                case "nitella":                  UWCharophyte(b, rng, root, s, c, nitella: true); return true;
                case "spirogyra":                UWSpirogyra(b, rng, root, s, c); return true;
                case "botryococcus":             UWBotryococcus(b, rng, root, s, c); return true;
                case "tasmanites":               UWTasmanites(b, rng, root, s, c); return true;
                case "discoaster":               UWNannoplankton(b, rng, root, s, c, coccosphere: false); return true;
                case "emiliania":                UWNannoplankton(b, rng, root, s, c, coccosphere: true); return true;
                case "isoetes":                  UWQuillwort(b, rng, root, s, c); return true;
                case "girvanella":               UWGirvanella(b, rng, root, s, c); return true;
                case "solenopora":               UWSolenopora(b, rng, root, s, c); return true;
                case "pachytheca":               UWPachytheca(b, rng, root, s, c); return true;
                case "halimeda":                 UWHalimeda(b, rng, root, s, c); return true;
                case "reinschia":                UWReinschia(b, rng, root, s, c); return true;
                case "permocalculus":            UWPermocalculus(b, rng, root, s, c); return true;
                case "tubiphytes":               UWTubiphytes(b, rng, root, s, c); return true;
                case "receptaculites":           UWReceptaculites(b, rng, root, s, c); return true;
                case "caulerpa":                 UWCaulerpa(b, rng, root, s, c); return true;
                case "giant_kelp":               UWGiantKelp(b, rng, root, s, c); return true;
                case "posidonia":                UWSeagrass(b, rng, root, s, c, 0); return true;
                case "zostera":                  UWSeagrass(b, rng, root, s, c, 1); return true;
                case "thalassia":                UWSeagrass(b, rng, root, s, c, 2); return true;
                case "sargassum":                UWSargassum(b, rng, root, s, c); return true;
                case "laminaria":                UWOarweed(b, rng, root, s, c); return true;
                case "nereocystis":              UWBullKelp(b, rng, root, s, c); return true;
                case "potamogeton":              UWPondweed(b, rng, root, s, c); return true;
                case "nelumbo":                  UWLotus(b, rng, root, s, c); return true;
                case "ceratophyllum":            UWHornwort(b, rng, root, s, c); return true;
                case "primochara":               UWCharophyte(b, rng, root, s, c, nitella: false); return true; // known from gyrogonites; drawn as a Chara-like stonewort
                case "parka":                    UWParka(b, rng, root, s, c); return true;
                case "nematothallus":            UWNematothallus(b, rng, root, s, c); return true;
                case "cymodocea":                UWCymodocea(b, rng, root, s, c); return true;
                case "thalassodendron":          UWThalassodendron(b, rng, root, s, c); return true;
                case "enhalus":                  UWEnhalus(b, rng, root, s, c); return true;
                case "phyllospadix":             UWSurfgrass(b, rng, root, s, c); return true;
                case "halophila":                UWHalophila(b, rng, root, s, c); return true;
                case "vallisneria":              UWTapeGrass(b, rng, root, s, c); return true;
                case "durvillaea":               UWDurvillaea(b, rng, root, s, c); return true;
                case "ecklonia":                 UWEcklonia(b, rng, root, s, c); return true;
                case "undaria":                  UWUndaria(b, rng, root, s, c); return true;
                case "alaria":                   UWAlaria(b, rng, root, s, c); return true;
                case "victoria":                 UWVictoria(b, rng, root, s, c); return true;
                case "codium":                   UWCodium(b, rng, root, s, c); return true;
                case "padina":                   UWPadina(b, rng, root, s * 1.4f, c); return true;
                case "corallina":                UWCorallina(b, rng, root, s, c); return true;
                case "coralline_algae":          UWCorallineCrust(b, rng, root, s, c); return true;
                case "elodea":                   UWWaterweed(b, rng, root, s, c, 0); return true;
                case "hydrilla":                 UWWaterweed(b, rng, root, s, c, 1); return true;
                case "najas":                    UWWaterweed(b, rng, root, s, c, 2); return true;
                case "myriophyllum":             UWWaterweed(b, rng, root, s, c, 3); return true;
                case "utricularia":              UWBladderwort(b, rng, root, s, c); return true;
                case "stratiotes":               UWWaterSoldier(b, rng, root, s, c); return true;
                case "echinodorus":              UWAmazonSword(b, rng, root, s, c); return true;
                case "cryptocoryne":             UWWaterTrumpet(b, rng, root, s, c); return true;
                case "fontinalis":               UWWaterMoss(b, rng, root, s, c); return true;
                case "aegagropila":              UWMarimo(b, rng, root, s, c); return true;
                // living red, green and brown seaweeds (batch 7)
                case "porphyra":                 UWNori(b, rng, root, s, c); return true;
                case "halymenia":                UWHalymenia(b, rng, root, s, c); return true;
                case "delesseria_sanguinea":     UWDelesseria(b, rng, root, s, c); return true;
                case "palmaria_palmata":         UWDulse(b, rng, root, s, c); return true;
                case "chondrus":                 UWIrishMoss(b, rng, root, s, c); return true;
                case "gracilaria":               UWGracilaria(b, rng, root, s, c); return true;
                case "asparagopsis":             UWAsparagopsis(b, rng, root, s, c); return true;
                case "plocamium_cartilagineum":  UWPlocamium(b, rng, root, s, c); return true;
                case "jania":                    UWJania(b, rng, root, s, c); return true;
                case "amphiroa":                 UWAmphiroa(b, rng, root, s, c); return true;
                case "valonia":                  UWValonia(b, rng, root, s, c); return true;
                case "caulerpa_racemosa":        UWCaulerpa(b, rng, root, s, c, only: 1); return true;
                case "caulerpa_taxifolia":       UWCaulerpa(b, rng, root, s, c, only: 0); return true;
                case "bryopsis":                 UWBryopsis(b, rng, root, s, c); return true;
                case "penicillus":               UWPenicillus(b, rng, root, s, c); return true;
                case "udotea":                   UWUdotea(b, rng, root, s, c); return true;
                case "cladophora_rupestris":     UWCladoRupestris(b, rng, root, s, c); return true;
                case "cladophora_glomerata":     UWCladoGlomerata(b, rng, root, s, c); return true;
                case "pediastrum_boryanum":      UWPediastrum(b, rng, root, s, c); return true;
                case "hormosira":                UWHormosira(b, rng, root, s, c); return true;
                case "trapa":                    UWWaterChestnut(b, rng, root, s, c); return true;
                case "cabomba":                  UWDissected(b, rng, root, s, c, 0); return true;
                case "ranunculus_aquatilis":     UWDissected(b, rng, root, s, c, 1); return true;
                case "ludwigia":                 UWRedStems(b, rng, root, s, c, 0); return true;
                case "rotala":                   UWRedStems(b, rng, root, s, c, 1); return true;
                case "alternanthera":            UWRedStems(b, rng, root, s, c, 2); return true;
                case "montsechia":               UWMontsechia(b, rng, root, s, c); return true;
                case "nelumbites":               UWNelumbites(b, rng, root, s, c); return true;
                case "thalassocharis":           UWThalassodendron(b, rng, root, s, c); return true; // known from stems ringed with leaf scars: drawn after Thalassodendron
                case "anchicodium":              UWPhylloid(b, rng, root, s, c, 0); return true;
                case "ivanovia":                 UWPhylloid(b, rng, root, s, c, 1); return true;
                case "eugonophyllum":            UWPhylloid(b, rng, root, s, c, 2); return true;
                case "archaeolithophyllum":      UWPhylloid(b, rng, root, s, c, 3); return true;
                case "calcifolium":              UWPhylloid(b, rng, root, s, c, 4); return true;
                // fossil stoneworts known mainly from gyrogonites: the Chara body, each genus's egg case
                case "aclistochara":             UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 1); return true;
                case "palaeochara":              UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 1); return true;
                case "stellatochara":            UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 2); return true;
                case "moellerina":               UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 3); return true;
                case "trochiliscus":             UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 4); return true;
                case "sycidium":                 UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 5); return true;
                case "eochara":                  UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 8); return true;
                case "clavator":                 UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 6, spines: true); return true;
                case "atopochara":               UWCharophyte(b, rng, root, s, c, nitella: false, gyro: 7, spines: true); return true;
                case "palaeonitella":            UWCharophyte(b, rng, root, s, c, nitella: true); return true; // Rhynie chert: ecorticate, Nitella-like; no egg cases known
                // dasyclads: one parametric builder, each genus's settings in UWDasyKinds
                case "acetabularia": case "neomeris": case "cymopolia": case "mizzia": case "diplopora":
                case "teutloporella": case "physoporella": case "gyroporella": case "macroporella": case "aloisalthella_sulcata":
                case "actinoporella": case "salpingoporella": case "palaeodasycladus": case "anthracoporella": case "epimastopora":
                case "koninckopora": case "rhabdoporella": case "cyclocrinites": case "coelosphaeridium":
                    UWDasyclad(b, rng, root, s, c, UWDasyKinds[plant.id]); return true;
                // ---- batch 9: calcimicrobes and microbial encrusters ----
                case "epiphyton": case "renalcis": case "tarthinia": case "angulocellularia": case "botomaella":
                case "cayeuxia": case "proaulopora": case "hedstroemia": case "garwoodia":
                    UW9Bush(b, rng, root, s, c, UW9BushKinds[plant.id]); return true;
                case "rothpletzella": case "sphaerocodium": case "lithocodium": case "bacinella": case "archaeolithoporella":
                case "aphralysia": case "wetheredella": case "pseudovermiporella": case "thaumatoporella":
                    UW9Crust(b, rng, root, s, c, UW9CrustKinds[plant.id]); return true;
                case "nuia":     UW9Rods(b, rng, root, s, c, nuia: true); return true;
                case "issinella": UW9Rods(b, rng, root, s, c, nuia: false); return true;
                case "marpolia": UW9Marpolia(b, rng, root, s, c); return true;
                case "morania":  UW9Morania(b, rng, root, s, c); return true;
                // ---- batch 10: early Palaeozoic and Ediacaran macroalgae ----
                case "flabellophyton": case "doushantuophyton": case "konglingiphyton": case "thallophyca":
                case "margaretia": case "yuknessia": case "dalyia": case "waputikia": case "bosworthia": case "sinocylindra": case "wahpia":
                case "buthotrephis": case "medusaegraptus": case "chaetocladus": case "inopinatella": case "dimorphosiphon": case "palaeoporella":
                case "thalassocystis": case "leveillites": case "orestovia": case "vermiporella": case "beresella": case "donezella":
                    UW10Tuft(b, rng, root, s, c, UW10Kinds[plant.id]); return true;
                case "vendotaenia":      UW10Ribbons(b, rng, root, s, c, coil: false); return true;
                case "fuxianospira":     UW10Ribbons(b, rng, root, s, c, coil: true); return true;
                case "wengania":         UW10Wengania(b, rng, root, s, c); return true;
                case "dictyophycus":     UW10Dictyophycus(b, rng, root, s, c); return true;
                case "drydenia":         UW10Drydenia(b, rng, root, s, c); return true;
                case "hungerfordia":     UW10Hungerfordia(b, rng, root, s, c); return true;
                case "protosalvinia":    UW10Protosalvinia(b, rng, root, s, c); return true;
                case "apidium":          UWDasyclad(b, rng, root, s, c, UW10Apidium); return true;
                case "ischadites":       UW10Ischadites(b, rng, root, s, c); return true;
                case "fisherites":       UWReceptaculites(b, rng, root, s, c, dome: 1.9f, pitted: true); return true; // a domed receptaculitid bun, pits between the plates
                case "gloeocapsomorpha": UW10Gloeocapsomorpha(b, rng, root, s, c); return true;
                case "gymnocodium":      UW10Chains(b, rng, root, s, c, ovulites: false); return true;
                case "ovulites":         UW10Chains(b, rng, root, s, c, ovulites: true); return true;
                default:
                    return false;
            }
        }

        // ---- Water helpers (UW…) ----

        // A smooth surface through a grid of points P[i, j] (i across, j along; `wrap` joins the
        // last column to the first), coloured C[i, j]. Normals come from the grid, turned by `sign`
        // (+1: cross(dP/di, dP/dj) points out of the surface, -1: the other way); faces are wound
        // to match. Rows that shrink to a point (a pole) are fine.
        static void UWGrid(Builder b, Vector3[,] P, Color[,] C, bool wrap, float sign)
        {
            int nu = P.GetLength(0), nv = P.GetLength(1);
            var idx = new int[nu, nv];
            var nrm = new Vector3[nu, nv];
            for (int i = 0; i < nu; i++)
                for (int j = 0; j < nv; j++)
                {
                    int i0 = wrap ? (i - 1 + nu) % nu : Mathf.Max(i - 1, 0), i1 = wrap ? (i + 1) % nu : Mathf.Min(i + 1, nu - 1);
                    int j0 = Mathf.Max(j - 1, 0), j1 = Mathf.Min(j + 1, nv - 1);
                    var du = P[i1, j] - P[i0, j];
                    if (du.sqrMagnitude < 1e-14f) { int jn = j == 0 ? 1 : j - 1; du = P[i1, jn] - P[i0, jn]; } // a pole
                    var n = Vector3.Cross(du, P[i, j1] - P[i, j0]) * sign;
                    nrm[i, j] = n.sqrMagnitude > 1e-16f ? n.normalized : Vector3.up;
                }
            for (int j = 0; j < nv; j++) // a pole's copies share one normal (the mean of the ring next to it), or it shades as a star
            {
                bool pole = true;
                for (int i = 1; i < nu && pole; i++) pole = (P[i, j] - P[0, j]).sqrMagnitude < 1e-14f;
                if (!pole || nv < 2) continue;
                int jn = j == 0 ? 1 : j - 1;
                var sum = Vector3.zero;
                for (int i = 0; i < nu; i++) sum += nrm[i, jn];
                for (int i = 0; i < nu; i++) nrm[i, j] = sum.sqrMagnitude > 1e-12f ? sum.normalized : nrm[i, j];
            }
            for (int i = 0; i < nu; i++)
                for (int j = 0; j < nv; j++)
                    idx[i, j] = b.AddVertex(P[i, j], nrm[i, j], C[i, j]);
            void Tri(int ia, int ja, int ib, int jb, int ic, int jc)
            {
                Vector3 pa = P[ia, ja], pb = P[ib, jb], pc = P[ic, jc];
                var n = Vector3.Cross(pb - pa, pc - pa);
                if (n.sqrMagnitude < 1e-18f) return; // collapsed at a pole
                if (Vector3.Dot(n, nrm[ia, ja] + nrm[ib, jb] + nrm[ic, jc]) >= 0f) b.AddRawTri(idx[ia, ja], idx[ib, jb], idx[ic, jc]);
                else b.AddRawTri(idx[ia, ja], idx[ic, jc], idx[ib, jb]);
            }
            for (int i = 0; i < (wrap ? nu : nu - 1); i++)
            {
                int k = (i + 1) % nu;
                for (int j = 0; j < nv - 1; j++) { Tri(i, j, k, j, k, j + 1); Tri(i, j, k, j + 1, i, j + 1); }
            }
        }

        // A lumpy solid of revolution about the vertical through `foot`: `nv` rows up its profile,
        // prof(t) = (radius, height) for t 0 (foot) .. 1 (crown, radius 0); `bump(angle, t)` pushes the
        // surface out (or in) that far along the profile's normal - sideways on the flanks, upward on
        // the crown, so lumps don't streak into the pole; `col(angle, t, y)` its colour. Closed at the
        // crown, open at the foot.
        static void UWLathe(Builder b, Vector3 foot, int nu, int nv, System.Func<float, Vector2> prof,
                            System.Func<float, float, float> bump, System.Func<float, float, float, Color> col)
        {
            var P = new Vector3[nu, nv];
            var C = new Color[nu, nv];
            for (int j = 0; j < nv; j++)
            {
                float t = j / (nv - 1f), dt = 0.5f / (nv - 1f);
                var rh = prof(t);
                var tan = prof(Mathf.Min(t + dt, 1f)) - prof(Mathf.Max(t - dt, 0f));
                var pn = new Vector2(tan.y, -tan.x).normalized; // the profile's outward normal (radius, height)
                if (j == nv - 1) pn = new Vector2(0f, 1f);
                for (int i = 0; i < nu; i++)
                {
                    float a = i * Mathf.PI * 2f / nu, d = bump(a, t);
                    float r = Mathf.Max(rh.x + d * pn.x, 0f), h = rh.y + d * pn.y;
                    P[i, j] = foot + new Vector3(Mathf.Cos(a) * r, h, Mathf.Sin(a) * r);
                    C[i, j] = col(a, t, rh.y);
                }
            }
            UWGrid(b, P, C, true, -1f);
        }

        // A thin, irregular sheet lying on the bed round `centre` (mats, films): `nv` rings out to the
        // rim, radius R × rim(angle); height(x, z, t) above the bed (t 0 centre .. 1 rim), colour
        // col(x, z, t, h). `edge` > 0 adds a skirt down from the rim to the bed, coloured
        // skirt(depth 0..1), so the sheet's cut edge shows its layers.
        static void UWSheet(Builder b, Vector3 centre, float R, int nu, int nv, System.Func<float, float> rim,
                            System.Func<float, float, float, float> height, System.Func<float, float, float, float, Color> col,
                            int edge = 0, System.Func<float, Color> skirt = null)
        {
            int rows = nv + edge;
            var P = new Vector3[nu, rows];
            var C = new Color[nu, rows];
            for (int i = 0; i < nu; i++)
            {
                float a = i * Mathf.PI * 2f / nu, ra = R * rim(a);
                float x = 0f, z = 0f, h = 0f;
                for (int j = 0; j < nv; j++)
                {
                    float t = j / (nv - 1f), rr = ra * Mathf.Pow(t, 0.85f);
                    x = Mathf.Cos(a) * rr; z = Mathf.Sin(a) * rr;
                    h = height(x, z, t);
                    P[i, j] = centre + new Vector3(x, h, z);
                    C[i, j] = col(x, z, t, h);
                }
                for (int e = 1; e <= edge; e++) // the cut edge, straight down, a hair wider at the foot
                {
                    float d = e / (float)edge, grow = 1f + 0.015f * d;
                    P[i, nv - 1 + e] = centre + new Vector3(x * grow, h * (1f - d) - 0.0005f * R * d, z * grow);
                    C[i, nv - 1 + e] = skirt(d);
                }
            }
            UWGrid(b, P, C, true, 1f);
        }

        // A close-up build (the encyclopedia specimen), not a map tile: CreateUnderDetail sets
        // maxBlobDetail 0 while it builds a tile and 1 after; fineDetail is on in both
        static bool UWCloseUp => maxBlobDetail > 0;

        static float UWNoise(float x, float z, float seed) => Mathf.PerlinNoise(seed + x, seed * 0.7f + z);
        // 3D-ish noise about 0 (-0.5..0.5): three axis-plane samples, so it has no swirl or grain on a dome
        static float UWNoise3(float x, float y, float z, float seed)
            => (Mathf.PerlinNoise(seed + x, seed * 0.7f + y) + Mathf.PerlinNoise(seed * 1.3f + y + 17f, z) + Mathf.PerlinNoise(z + 31f, seed * 0.4f + x)) / 3f - 0.5f;
        // ridged noise: 1 along a network of thin crests, 0 between them (wrinkles, crack lines)
        static float UWRidge(float x, float z, float seed) => 1f - Mathf.Abs(2f * Mathf.PerlinNoise(seed + x, seed * 0.7f + z) - 1f);

        // Stromatolites (living ones at Shark Bay; the Precambrian ones the same in form): a
        // cluster of knobbly, flat-topped clubs and domes of laminated limestone, about as tall as
        // wide, narrowing a little to the foot and swelling under a rounded, slightly cracked top.
        // The sides show fine growth layers, the top is the living mat: dark olive to black.
        static void UWStromatolites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var stone = new Color(Stromatolite.r * stromatoliteTint.r, Stromatolite.g * stromatoliteTint.g, Stromatolite.b * stromatoliteTint.b);
            var mat = new Color(0.20f, 0.21f, 0.15f) * stromatoliteTint;
            float R0 = 0.8f * s;
            for (int n = rng.Next(2, 5); n > 0; n--)
            {
                // kept close to root (relative to each club's own radius): this cluster's final span
                // gets resized again right after by the species' own PlantSpan, which would amplify a
                // wider scatter well past the seabed floor's locally-fitted area (HexGrid.Seabed)
                var foot = root + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * R0 * 0.05f;
                bool dome = rng.NextDouble() < 0.3; // a low, smooth subtidal dome among the clubs
                float R = R0 * Range(rng, 0.4f, 0.75f), H = R * (dome ? Range(rng, 0.8f, 1.1f) : Range(rng, 1.5f, 2.4f)), seed = Range(rng, 0f, 100f);
                float lobes = rng.Next(2, 4), lobePhase = Range(rng, 0f, 6.3f), lobeAmp = Range(rng, 0.04f, 0.12f);
                float tone = Range(rng, 0.85f, 1.1f);
                float knobs = dome ? 0.35f : Range(rng, 0.7f, 1f); // intertidal clubs are knobbly, subtidal domes smoother
                float neck = dome ? 0.9f : 0.7f;
                Vector2 Prof(float t)
                {
                    // club: narrower foot, widest at 0.7 of the height, then a rounded shoulder to a low dome
                    if (t < 0.55f) { float u = t / 0.55f; return new Vector2(R * Mathf.Lerp(neck, 1f, Mathf.Sin(u * Mathf.PI * 0.5f)), H * 0.7f * u); }
                    float v = (t - 0.55f) / 0.45f, ang = v * Mathf.PI * 0.5f;
                    return new Vector2(R * Mathf.Cos(ang), H * (0.7f + 0.3f * Mathf.Sin(ang)));
                }
                UWLathe(b, foot - Vector3.up * 0.02f * H, 40, 22, Prof,
                    (a, t) =>
                    {
                        // knobs from the surface point itself (not the angle), so they don't streak into the crown
                        var pr = Prof(t);
                        float x = Mathf.Cos(a) * pr.x / R, z = Mathf.Sin(a) * pr.x / R, y = pr.y / R;
                        float k1 = 2f * UWNoise3(x * 2.4f, y * 2.4f, z * 2.4f, seed);
                        float k2 = 2f * UWNoise3(x * 7f, y * 7f, z * 7f, seed + 31f);
                        // a third, finer octave: small crumbly bumps on top of the two broad ones, so
                        // the surface doesn't read as one smooth wavy lump at a glance
                        float k3 = 2f * UWNoise3(x * 16f, y * 16f, z * 16f, seed + 59f);
                        // lumps push outward on the sides and upward on the crown: the radius alone can't do that at the pole
                        float w = pr.x / R;
                        return R * (lobeAmp * Mathf.Sin(lobes * a + lobePhase) * w
                                  + knobs * (0.14f * k1 + 0.1f * k2 + 0.035f * k3) * Mathf.Lerp(0.5f, 1f, w));
                    },
                    (a, t, y) =>
                    {
                        float lam = 0.9f + 0.1f * Mathf.Sin(y / H * 38f + 2f * UWNoise(a, t, seed)); // growth layers
                        float fineLam = 0.96f + 0.04f * Mathf.Sin(y / H * 95f + 3f * UWNoise(a, t, seed + 13f)); // finer laminae between the coarse ones
                        float top = Mathf.SmoothStep(0f, 1f, (t - 0.55f) / 0.25f);
                        float w = Prof(t).x / R;
                        float mottle = 1f + UWNoise3(Mathf.Cos(a) * w * 3f, y / R * 3f, Mathf.Sin(a) * w * 3f, seed + 7f);
                        float fineMottle = 1f + 0.5f * UWNoise3(Mathf.Cos(a) * w * 9f, y / R * 9f, Mathf.Sin(a) * w * 9f, seed + 41f);
                        var side = stone * tone * lam * fineLam * Mathf.Lerp(0.55f, 0.85f, t);
                        var crown = mat * tone * mottle * fineMottle; // the living mat, patchy
                        return Color.Lerp(side, crown, top);
                    });
            }
        }

        // Thrombolites (living ones at Lake Clifton, WA): crowded, rounded heads of porous limestone,
        // as tall as wide or lower, often mushroom-like, narrowing at the neck under a swollen cap;
        // the surface is clotted (lumps and pits, no layers), pale buff-grey, olive-green where the
        // living mat covers the submerged sides.
        static void UWThrombolites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float R0 = 0.65f * s;
            var pale = Color.Lerp(c, new Color(0.92f, 0.9f, 0.83f), 0.85f);
            var mat = Color.Lerp(c, new Color(0.42f, 0.46f, 0.26f), 0.5f);
            for (int n = rng.Next(1, 4); n > 0; n--)
            {
                // kept close to root (relative to each head's own radius): this cluster's final span
                // gets resized again right after by the species' own PlantSpan, which would amplify a
                // wider scatter well past the seabed floor's locally-fitted area (HexGrid.Seabed)
                var foot = root + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * R0 * 0.05f;
                float R = R0 * Range(rng, 0.45f, 0.85f), H = R * Range(rng, 0.9f, 1.5f), seed = Range(rng, 0f, 100f);
                float neck = Range(rng, 0.7f, 0.9f), tone = Range(rng, 0.9f, 1.08f);
                float lobes = rng.Next(2, 5), lobePhase = Range(rng, 0f, 6.3f), lobeAmp = Range(rng, 0.03f, 0.08f);
                Vector2 Prof(float t)
                {
                    // foot, pinched neck at 0.35 of the height, cap widest at 0.6, then a full rounded crown
                    if (t < 0.5f)
                    {
                        float u = t / 0.5f;
                        float r = u < 0.5f ? Mathf.Lerp(0.85f, neck, u / 0.5f) : Mathf.Lerp(neck, 1.05f, Mathf.Sin((u - 0.5f) / 0.5f * Mathf.PI * 0.5f));
                        return new Vector2(R * r, H * 0.6f * u);
                    }
                    float ang = (t - 0.5f) / 0.5f * Mathf.PI * 0.5f;
                    return new Vector2(R * 1.05f * Mathf.Cos(ang), H * (0.6f + 0.4f * Mathf.Sin(ang)));
                }
                float Clot(float x, float y, float z) // lumps (+) and pits (-) a fraction of the head across
                    => 2f * UWNoise3(x * 4f, y * 4f, z * 4f, seed + 11f);
                bool small = R < 0.6f * R0; // small heads need fewer facets
                UWLathe(b, foot - Vector3.up * 0.02f * H, small ? 14 : 26, small ? 9 : 14, Prof,
                    (a, t) =>
                    {
                        var pr = Prof(t);
                        float w = pr.x / R, x = Mathf.Cos(a) * w, z = Mathf.Sin(a) * w, y = pr.y / R;
                        float big = UWNoise3(x * 2.5f, y * 2.5f, z * 2.5f, seed);
                        return R * (lobeAmp * Mathf.Sin(lobes * a + lobePhase) * w + 0.1f * big + 0.09f * Clot(x, y, z));
                    },
                    (a, t, y) =>
                    {
                        var pr = Prof(t);
                        float w = pr.x / R, cl = Clot(Mathf.Cos(a) * w, y / R, Mathf.Sin(a) * w);
                        float crown = Mathf.SmoothStep(0f, 1f, (t - 0.45f) / 0.35f);
                        var col = Color.Lerp(mat, pale, crown * 0.85f + 0.15f) * tone;
                        return col * (0.78f + 0.4f * Mathf.Clamp01(cl + 0.5f)) * Mathf.Lerp(0.7f, 1f, t); // pits darker
                    });
            }
        }

        // A lobed outline for a mat patch: 1 ± lobes and wobble round the rim
        static System.Func<float, float> UWLobes(System.Random rng, float amount)
        {
            float seed = Range(rng, 0f, 100f), k = rng.Next(3, 6), ph = Range(rng, 0f, 6.3f);
            return a => 1f + amount * (0.2f * Mathf.Sin(k * a + ph) + 1.3f * (Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.1f, seed + Mathf.Sin(a) * 1.1f) - 0.5f)
                                        + 0.5f * (Mathf.PerlinNoise(seed + 7f + Mathf.Cos(a) * 3f, seed + Mathf.Sin(a) * 3f) - 0.5f));
        }

        // A fine, wavy thread from `from` (filaments, hairs, sheaths): a flat two-sided strip
        static void UWThread(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float w, Color c0, Color c1, int segs = 4, float wander = 0.8f)
        {
            var spine = Spine(rng, from, dir, len, segs, Random3(rng) * 0.6f, wander);
            AddBlade(b, spine, Halves(spine, Random3(rng), Range(rng, 1f, 3f), t => w * (1f - 0.5f * t)), c0, c1, BladeUnder, 2);
        }

        // Ediacaran matground: a tough, leathery microbial film sealing the sea floor, its surface
        // puckered into the 'elephant skin' network of small ridges and dimples; here and there its
        // edge is torn and curled up, showing the layers (olive mat over grey sand-bound layers).
        static void UWMatground(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var olive = new Color(0.47f, 0.47f, 0.30f);
            for (int n = rng.Next(1, 3); n > 0; n--)
            {
                var at = root + Jitter(rng, s * 0.8f) + Vector3.up * 0.002f * s;
                float R = s * Range(rng, 1.2f, 1.8f), seed = Range(rng, 0f, 100f), th = 0.025f * s;
                float curlAt = Range(rng, 0f, 6.3f), curl = Range(rng, 0.1f, 0.3f) * s;
                var rim = UWLobes(rng, 0.35f);
                float Wrinkle(float x, float z) // the elephant-skin network: thin crests round dimples, two scales
                    => 0.7f * Mathf.Pow(UWRidge(x / R * 3.2f, z / R * 3.2f, seed), 3f) + 0.3f * Mathf.Pow(UWRidge(x / R * 6f, z / R * 6f, seed + 5f), 3f);
                UWSheet(b, at, R, 56, 20, rim,
                    (x, z, t) =>
                    {
                        float a = Mathf.Atan2(z, x), d = Mathf.DeltaAngle(a * Mathf.Rad2Deg, curlAt * Mathf.Rad2Deg) / 60f;
                        float lift = curl * Mathf.Exp(-d * d) * Mathf.SmoothStep(0f, 1f, (t - 0.75f) / 0.25f); // a torn edge rolling up
                        return th * (0.5f + 1.6f * Wrinkle(x, z)) * Mathf.Min(1f, (1f - t) * 8f + 0.3f) + lift;
                    },
                    (x, z, t, h) =>
                    {
                        float w = Wrinkle(x, z);
                        float patch = 0.85f + 0.3f * Mathf.PerlinNoise(seed + x / R * 2f, seed + z / R * 2f);
                        return olive * patch * Mathf.Lerp(0.62f, 1.25f, w);
                    },
                    edge: 3, skirt: d => Color.Lerp(olive * 0.8f, new Color(0.55f, 0.53f, 0.47f), d));
            }
        }

        // Freshwater microbial mat: a slimy, bright-green carpet of cyanobacteria on the lake bed,
        // lumpy, with little tufts and pinnacles and bubbles of oxygen caught in it; its cut edge
        // shows the layers: green on top, then purple (sulphur bacteria), then grey-black mud.
        static void UWLakeMat(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var green = Color.Lerp(c, new Color(0.35f, 0.6f, 0.25f), 0.35f);
            var purple = new Color(0.45f, 0.25f, 0.38f);
            for (int n = rng.Next(1, 3); n > 0; n--)
            {
                var at = root + Jitter(rng, s * 0.8f) + Vector3.up * 0.002f * s;
                float R = s * Range(rng, 1f, 1.5f), seed = Range(rng, 0f, 100f), th = 0.05f * s;
                var rim = UWLobes(rng, 0.4f);
                float Bump(float x, float z) => Mathf.PerlinNoise(seed + x / R * 3f, seed + z / R * 3f);
                UWSheet(b, at, R, 36, 12, rim,
                    (x, z, t) => th * (0.6f + 0.8f * Bump(x, z)) * Mathf.Min(1f, (1f - t) * 6f + 0.5f),
                    (x, z, t, h) => green * (0.75f + 0.45f * Bump(x, z)) * Mathf.Lerp(1.05f, 0.85f, t),
                    edge: 4, skirt: d => d < 0.3f ? green * 0.7f : d < 0.65f ? purple : new Color(0.22f, 0.2f, 0.18f));
                for (int k = rng.Next(2, 4); k > 0; k--) // pinnacles and tufts: a few, not a thicket
                {
                    float a = Range(rng, 0f, 6.3f), r = Range(rng, 0f, 0.7f) * R * rim(a);
                    float x = Mathf.Cos(a) * r, z = Mathf.Sin(a) * r, h0 = th * (0.6f + 0.8f * Bump(x, z));
                    float ph = Range(rng, 0.08f, 0.2f) * s, pr = ph * Range(rng, 0.35f, 0.6f);
                    UWLathe(b, at + new Vector3(x, h0 * 0.6f, z), 8, 5, t => new Vector2(pr * Mathf.Pow(1f - t, 0.8f), ph * t),
                            (aa, t) => 0f, (aa, t, y) => green * Mathf.Lerp(0.8f, 1.15f, t));
                }
                for (int k = rng.Next(3, 6); k > 0; k--) // oxygen bubbles caught in the slime
                {
                    float a = Range(rng, 0f, 6.3f), r = Range(rng, 0f, 0.8f) * R * rim(a);
                    float x = Mathf.Cos(a) * r, z = Mathf.Sin(a) * r;
                    Bead(b, at + new Vector3(x, th * (0.6f + 0.8f * Bump(x, z)) + 0.01f * s, z), Vector3.one * Range(rng, 0.02f, 0.04f) * s,
                         Color.Lerp(green, Color.white, 0.7f), Vector3.up);
                }
            }
        }

        // Rock-crust cyanobacteria: not a mat on the bed but a stain on the stone - a pale boulder
        // or slab whose top and sides are blackened by a thin, dark olive-black crust (sunscreen
        // pigment), flaked off in patches to the bare rock, with dark streaks running down the
        // sides where water drains ('ink stripes').
        static void UWRockCrust(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var rock = new Color(0.72f, 0.66f, 0.56f);
            var crust = Color.Lerp(c, new Color(0.2f, 0.21f, 0.19f), 0.6f);
            for (int n = rng.Next(1, 3); n > 0; n--)
            {
                var foot = root + Jitter(rng, s * 0.7f);
                float R = s * Range(rng, 0.6f, 1.1f), seed = Range(rng, 0f, 100f);
                var scale = new Vector3(R, R * Range(rng, 0.55f, 0.9f), R * Range(rng, 0.7f, 1f));
                float turn = Range(rng, 0f, 360f);
                UWBoulder(b, foot - Vector3.up * 0.15f * scale.y, scale, turn, seed, (p, n) =>
                {
                    // p: the point on the unit rock, n: its outward normal
                    float flake = UWNoise3(p.x * 2.5f, p.y * 2.5f, p.z * 2.5f, seed + 9f);       // where the crust has flaked off
                    float stripe = Mathf.PerlinNoise(seed + Mathf.Atan2(p.z, p.x) * 3.5f, 0.5f);  // dark runs down the sides
                    float cover = Mathf.SmoothStep(1f, 0f, (flake - 0.07f) / 0.05f) * Mathf.SmoothStep(0f, 1f, (n.y - 0.1f) / 0.4f); // on the lit top
                    if (n.y < 0.6f) cover = Mathf.Max(cover, Mathf.SmoothStep(0f, 1f, (stripe - 0.55f) / 0.08f) * Mathf.SmoothStep(-0.6f, 0f, p.y));
                    var bare = rock * (0.88f + 0.24f * Mathf.PerlinNoise(seed + p.x * 5f, seed + p.z * 5f + p.y * 3f));
                    return Color.Lerp(bare, crust * (0.8f + 0.35f * Mathf.PerlinNoise(seed + p.x * 8f, p.z * 8f + p.y * 4f)), cover);
                });
            }
        }

        // A boulder: a finely divided ball pushed in and out by 3D noise into rounded facets and
        // knobs, scaled to `scale`, turned `turn` degrees; col(point on the unit rock, normal) its colour
        static void UWBoulder(Builder b, Vector3 centre, Vector3 scale, float turn, float seed, System.Func<Vector3, Vector3, Color> col, int n = 9)
        {
            // a cube's six faces, each an n x n grid, pushed out onto the ball (even cells, no poles)
            var rot = Quaternion.AngleAxis(turn, Vector3.up);
            Vector3 Unit(Vector3 d)
            {
                d.Normalize();
                float lump = 0.34f * UWNoise3(d.x * 1.5f, d.y * 1.5f, d.z * 1.5f, seed) + 0.1f * UWNoise3(d.x * 4.5f, d.y * 4.5f, d.z * 4.5f, seed + 4f);
                var u = d * (1f + lump);
                if (u.y < -0.2f) u.y = -0.2f; // a flat-ish underside, sunk in the ground
                return u;
            }
            Vector3[] axes = { Vector3.right, Vector3.left, Vector3.up, Vector3.down, Vector3.forward, Vector3.back };
            foreach (var ax in axes)
            {
                var e1 = Mathf.Abs(ax.y) > 0.5f ? Vector3.right : Vector3.up;
                var e2 = Vector3.Cross(ax, e1);
                var P = new Vector3[n + 1, n + 1];
                var C = new Color[n + 1, n + 1];
                for (int i = 0; i <= n; i++)
                    for (int j = 0; j <= n; j++)
                    {
                        float x = Mathf.Tan((i / (float)n * 2f - 1f) * Mathf.PI * 0.25f), y = Mathf.Tan((j / (float)n * 2f - 1f) * Mathf.PI * 0.25f);
                        var d = ax + e1 * x + e2 * y;
                        var u = Unit(d);
                        P[i, j] = centre + rot * Vector3.Scale(u, scale);
                        // the colour needs a normal: from the neighbours on the ball
                        float h = 0.02f;
                        var du = (Unit(d + e1 * h) - Unit(d - e1 * h)) / h; // (scaled up: Normalize zeroes tiny vectors)
                        var dv = (Unit(d + e2 * h) - Unit(d - e2 * h)) / h;
                        var nn = Vector3.Cross(Vector3.Scale(du, scale), Vector3.Scale(dv, scale)).normalized;
                        if (Vector3.Dot(nn, u) < 0f) nn = -nn;
                        C[i, j] = col(u, rot * nn);
                    }
                // orientation: cross(dP/di, dP/dj) is along cross(e1, e2) = ax-ish: outward
                UWGrid(b, P, C, false, Vector3.Dot(Vector3.Cross(e1, e2), ax) > 0f ? 1f : -1f);
            }
        }

        // Filamentous sulphur bacteria on dark, sulphide-rich mud. Beggiatoa: thin, lobed, cottony
        // white patches, fluffy at the edge where loose threads wave and lie over the mud, sometimes
        // yellowish in the middle. Thioploca (lawn): a slimy olive-grey film on the mud with a dense
        // lawn of whitish threads (sheaths holding bundles of filaments) standing up out of it,
        // several from one point.
        static void UWSulphurMat(Builder b, System.Random rng, Vector3 root, float s, Color c, bool lawn)
        {
            var white = Color.Lerp(c, Color.white, 0.15f);
            var slime = new Color(0.36f, 0.37f, 0.3f);
            for (int n = lawn ? 1 : rng.Next(2, 4); n > 0; n--)
            {
                var at = root + Jitter(rng, s * (lawn ? 0.4f : 1f)) + Vector3.up * 0.002f * s;
                float R = s * (lawn ? Range(rng, 1.1f, 1.5f) : Range(rng, 0.6f, 1.1f)), seed = Range(rng, 0f, 100f);
                var rim = UWLobes(rng, lawn ? 0.3f : 0.6f);
                float Fluff(float x, float z) => Mathf.PerlinNoise(seed + x / R * 7f, seed + z / R * 7f);
                if (lawn)
                    UWSheet(b, at, R, 32, 8, rim,
                        (x, z, t) => 0.02f * s * (0.5f + Fluff(x, z)) * Mathf.Min(1f, (1f - t) * 5f + 0.3f),
                        (x, z, t, h) => Color.Lerp(slime, white, 0.25f * Fluff(x, z)) * Mathf.Lerp(1f, 0.8f, t));
                else
                    UWSheet(b, at, R, 36, 9, rim,
                        (x, z, t) => 0.012f * s * (0.4f + 1.2f * Fluff(x, z)) * Mathf.Min(1f, (1f - t) * 6f + 0.2f),
                        (x, z, t, h) =>
                        {
                            float core = Mathf.SmoothStep(0.5f, 0f, t) * Mathf.PerlinNoise(seed + 3f + x / R * 2f, z / R * 2f);
                            var col = Color.Lerp(white, new Color(0.92f, 0.82f, 0.5f), 0.5f * core); // a yellowish heart
                            return col * (0.85f + 0.2f * Fluff(x, z)) * Mathf.Lerp(1f, 0.8f, t * t);
                        });
                // the threads
                int threads = lawn ? rng.Next(170, 210) : rng.Next(30, 44);
                for (int k = 0; k < threads; k++)
                {
                    float a = Range(rng, 0f, 6.3f), t = lawn ? Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.95f : Range(rng, 0.75f, 1.05f);
                    var p = at + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * R * rim(a) * t + Vector3.up * 0.008f * s;
                    var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    if (lawn)
                    {
                        int bundle = rng.NextDouble() < 0.4 ? rng.Next(2, 4) : 1; // several sheaths from one point
                        for (int q = 0; q < bundle; q++)
                            UWThread(b, rng, p, Vector3.up + Random3(rng) * 0.5f, s * Range(rng, 0.12f, 0.3f), s * 0.011f,
                                     white * 0.8f, white * Range(rng, 1f, 1.12f), 4, 0.9f);
                    }
                    else
                        UWThread(b, rng, p, outward + Vector3.up * Range(rng, 0.1f, 0.5f) + Random3(rng) * 0.4f, s * Range(rng, 0.12f, 0.3f), s * 0.014f,
                                 white, white * 0.95f, 4, 1.2f);
                }
            }
        }

        // Stoneworts. Chara: stiff, upright, jointed stems crusted with lime (grey-green), with dense
        // whorls of 7-10 unforked branchlets at every node, curving in toward the stem, so the top
        // of each shoot is a compact 'fox-tail' head; tiny bract cells at the branchlet joints and
        // orange oogonia on them. Nitella: no cortex and little lime, so glassy bright green and
        // lax; long bare internodes and fewer, spreading whorls of 6-7 branchlets that fork once or
        // twice into fine tips, crowded into small heads at the shoot ends.
        //   Fossil genera reuse this body: `gyro` > 0 draws the egg cases as that genus's gyrogonite
        //   (UWGyrogonite kinds), `spines` adds the Clavatoraceae's spine-cell rosettes at the nodes.
        static void UWCharophyte(Builder b, System.Random rng, Vector3 root, float s, Color c, bool nitella, int gyro = 0, bool spines = false)
        {
            float h = 1.7f * s;
            var stemC = nitella ? c * 0.8f : Color.Lerp(c * 0.75f, new Color(0.7f, 0.72f, 0.62f), 0.25f);
            var leafC = nitella ? c * 1.08f : Color.Lerp(c, new Color(0.8f, 0.82f, 0.7f), 0.35f); // Chara's lime crust
            var orange = new Color(0.9f, 0.45f, 0.12f);
            for (int i = rng.Next(1, 3); i > 0; i--) // few shoots a clump: the tile holds many clumps
            {
                var foot = root + Jitter(rng, 0.25f * h);
                int nodes = nitella ? rng.Next(4, 6) : UWCloseUp ? rng.Next(6, 8) : rng.Next(5, 7);
                float H = h * Range(rng, 0.8f, 1.15f), lean = nitella ? 0.35f : 0.15f;
                var dir = (Vector3.up + Random3(rng) * lean).normalized;
                var bendTo = Random3(rng) * (nitella ? 0.5f : 0.2f);
                // the nodes: internodes shorter toward the tip (Nitella's stay long lower down)
                var pts = new List<Vector3> { foot };
                float sum = 0f;
                for (int k = 0; k < nodes; k++) sum += Mathf.Pow(nitella ? 0.72f : 0.8f, k);
                for (int k = 0; k < nodes; k++)
                {
                    dir = (dir + bendTo / nodes + Random3(rng) * 0.05f).normalized;
                    pts.Add(pts[pts.Count - 1] + dir * H * Mathf.Pow(nitella ? 0.72f : 0.8f, k) / sum);
                }
                AddStem(b, pts.ToArray(), (nitella ? 0.009f : 0.0095f) * h, (nitella ? 0.007f : 0.0075f) * h, stemC * 0.85f, stemC); // Chara: slender (iNat photos)
                for (int k = 1; k < pts.Count; k++)
                {
                    var tan = (pts[k] - pts[k - 1]).normalized;
                    var u = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                    float t = k / (float)nodes;
                    int n = nitella ? 6 : rng.Next(7, 10);
                    float L = h * (nitella ? Range(rng, 0.22f, 0.28f) * (1f - 0.45f * t) : Range(rng, 0.27f, 0.32f) * (1f - 0.3f * t)); // Chara's branchlets outreach the internode (photos)
                    float spin = Range(rng, 0f, 360f);
                    if (!nitella) Bead(b, pts[k], Vector3.one * 0.016f * h, stemC * 0.9f, tan); // the node
                    if (spines && UWCloseUp) // Clavatoraceae (form-genus Clavatoraxis): a rosette of short spine cells round the node
                        for (int q = 0; q < 10; q++)
                        {
                            var sd = (Quaternion.AngleAxis(q * 36f + spin * 0.5f, tan) * u - tan * 0.35f).normalized;
                            AddLimb(b, pts[k] + sd * 0.012f * h, pts[k] + sd * 0.05f * h, 0.004f * h, 0.0008f * h, stemC * 1.05f);
                        }
                    for (int w = 0; w < n; w++)
                    {
                        var radial = Quaternion.AngleAxis(spin + w * 360f / n + Range(rng, -8f, 8f), tan) * u;
                        float width = (nitella ? 0.0065f : 0.009f) * h;
                        if (!nitella)
                        {
                            // out at about 45-60 degrees, bending up and a little in toward the tip
                            var d = (radial + tan * Range(rng, 0.45f, 0.75f)).normalized;
                            var br = Spine(rng, pts[k], d, L, UWCloseUp ? 3 : 2, (tan - radial * 0.3f) * 0.6f, 0.1f);
                            AddBlade(b, br, Halves(br, Vector3.Cross(tan, radial), 1.2f, x => width * (1f - 0.5f * x)), leafC * 0.9f, leafC * 1.08f, BladeUnder, 2);
                            if (t < 0.85f && rng.NextDouble() < (gyro > 0 && UWCloseUp ? 0.09 : 0.12)) // an orange oogonium at a branchlet joint
                            {
                                if (gyro > 0) UWGyrogonite(b, br[1] + Vector3.up * 0.012f * h, (br[2] - br[1]).normalized, 0.016f * h, gyro, UWCloseUp);
                                else Bead(b, br[1] + Vector3.up * 0.008f * h, new Vector3(0.011f, 0.016f, 0.011f) * h, orange, (br[2] - br[1]).normalized);
                            }
                        }
                        else
                        {
                            // spreading out and a little up, then forking into two (sometimes again) fine tips
                            var d = (radial + tan * Range(rng, 0.35f, 0.7f)).normalized;
                            var seg1 = Spine(rng, pts[k], d, L * 0.55f, 2, tan * 0.2f, 0.1f);
                            var across = Vector3.Cross(tan, radial);
                            AddBlade(b, seg1, Halves(seg1, across, 0.5f, x => width), leafC * 0.85f, leafC, BladeUnder, 2);
                            var fork = seg1[seg1.Length - 1];
                            var d1 = (seg1[2] - seg1[1]).normalized;
                            for (int f = -1; f <= 1; f += 2)
                            {
                                var d2 = (Quaternion.AngleAxis(f * Range(rng, 18f, 30f), across) * d1 + tan * 0.15f).normalized;
                                var tip = Spine(rng, fork, d2, L * Range(rng, 0.35f, 0.5f), 1, tan * 0.15f, 0.15f);
                                AddBlade(b, tip, Halves(tip, across, 0.5f, x => width * (1f - 0.6f * x)), leafC, leafC * 1.12f, BladeUnder, 2);
                            }
                        }
                    }
                }
            }
        }

        // A fossil stonewort's egg case (gyrogonite), radius r along `axis`, drawn a few times life size
        // so the ornament reads in the encyclopedia. kind: 1 Charales, 5 cells spiralling to the left
        // (sinistral); 2 the same with a star-shaped apex (Stellatochara); 3 Moellerina, many (~11)
        // cells wound to the right (dextral, as in all Palaeozoic Moellerinales); 4 Trochiliscus, ~9 cells spiralling to the right (dextral); 5 Sycidium,
        // ~18 straight vertical ribs, fig-like; 6 Clavator, a utricle of fan-shaped ridges spreading
        // from the base, bilaterally symmetric; 7 Atopochara, a utricle in three matching sectors;
        // 8 Eochara, ~7 sinistral cells (count inferred). Lime-white, the sutures darker.
        static void UWGyrogonite(Builder b, Vector3 at, Vector3 axis, float r, int kind, bool close)
        {
            int nu = close ? 26 : 6, nv = close ? 34 : 4; // enough rows for the 8-12 spiral ridges seen side-on (Treatise figs)
            var x = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
            var z = Vector3.Cross(axis, x);
            var lime = new Color(0.86f, 0.8f, 0.62f);
            var P = new Vector3[nu, nv];
            var C = new Color[nu, nv];
            for (int i = 0; i < nu; i++)
            {
                float a = i * Mathf.PI * 2f / nu;
                for (int j = 0; j < nv; j++)
                {
                    float t = j / (nv - 1f), env = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(Mathf.PI * t)), 0.6f); // pole to pole, rounded ellipsoid (Treatise figs)
                    float wave = 0f, R = r * (kind >= 6 ? 1.1f : 0.85f), H = r * (kind == 5 ? 1.05f : kind >= 6 ? 1.1f : 1.25f);
                    switch (kind)
                    {
                        case 3: wave = Mathf.Cos(11 * (a - 2.6f * Mathf.PI * t)); break; // many right-handed cells, low-angle
                        case 1: case 2: case 8:
                            {
                                int n = kind == 8 ? 7 : 5;
                                wave = Mathf.Cos(n * (a + 3f * Mathf.PI * t)); // left-handed spiral, ~1.5 turns: 7-9 low-angle ridges side-on
                                if (kind == 2 && t > 0.8f) wave = Mathf.Lerp(wave, Mathf.Cos(5f * a), (t - 0.8f) * 5f) * 1.6f; // star at the top
                                break;
                            }
                        case 4: wave = Mathf.Cos(9 * (a - 2.4f * Mathf.PI * t)); break; // right-handed spiral
                        case 5: wave = Mathf.Cos(18 * a); break;
                        case 6: wave = Mathf.Cos(14 * a * (0.6f + 0.4f * t) + 3f * Mathf.Cos(a)) * (0.4f + t); R *= 1f + 0.12f * Mathf.Cos(2f * a); break;
                        case 7: wave = Mathf.Cos(15 * a) * 0.7f; R *= 1f + 0.18f * Mathf.Cos(3f * a) * env; break;
                    }
                    float rib = Mathf.Sqrt(Mathf.Clamp01(0.5f + 0.5f * wave)); // rounded cells, sharp sutures between them
                    float rr = R * env * (0.82f + 0.18f * rib); // deep sutures, so the cell pattern shows
                    P[i, j] = at + axis * (H * (t - 0.5f) * 2f) + (x * Mathf.Cos(a) + z * Mathf.Sin(a)) * rr;
                    C[i, j] = lime * Mathf.Lerp(0.72f, 1.05f, rib);
                }
            }
            UWGrid(b, P, C, true, 1f);
        }

        // Spirogyra ('pond scum'): long, unbranched, slippery threads that lie combed together in
        // silky skeins, bright yellow-green, the skeins billowing up off the bed into loose,
        // bubble-buoyed clouds where oxygen gets caught in them.
        static void UWSpirogyra(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var green = Color.Lerp(c, new Color(0.62f, 0.82f, 0.3f), 0.3f);
            for (int k = rng.Next(2, 4); k > 0; k--)
            {
                float a = Range(rng, 0f, 6.3f), len = s * Range(rng, 2f, 3f), lift = s * Range(rng, 0.25f, 0.6f);
                var along = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var side = new Vector3(-along.z, 0f, along.x);
                var start = root + Jitter(rng, s * 0.5f) - along * len * 0.5f;
                float wave = Range(rng, 1.5f, 2.5f), ph = Range(rng, 0f, 6.3f), spread = s * Range(rng, 0.25f, 0.4f);
                // the skein's course: wavy on the bed, rising into a billow in the middle
                Vector3 Course(float t) => start + along * len * t + side * Mathf.Sin(t * wave * Mathf.PI + ph) * len * 0.12f
                                         + Vector3.up * (lift * Mathf.Pow(Mathf.Sin(t * Mathf.PI), 2f) + 0.01f * s);
                for (int i = rng.Next(34, 44); i > 0; i--)
                {
                    float off = Range(rng, -1f, 1f), up = Range(rng, 0f, 1f), t0 = Range(rng, 0f, 0.25f), t1 = Range(rng, 0.75f, 1f);
                    float wob = Range(rng, 0f, 6.3f), wf = Range(rng, 3f, 6f);
                    const int segs = 9;
                    var spine = new Vector3[segs + 1];
                    for (int q = 0; q <= segs; q++)
                    {
                        float t = Mathf.Lerp(t0, t1, q / (float)segs);
                        float bulge = Mathf.Sin(t * Mathf.PI); // the strands fan out where the skein billows
                        spine[q] = Course(t) + side * (off * spread * (0.4f + bulge) + Mathf.Sin(t * wf * 6.3f + wob) * spread * 0.15f)
                                 + Vector3.up * (up * lift * 0.6f * bulge);
                    }
                    var col = Shade(rng, green, 0.12f);
                    AddBlade(b, spine, Halves(spine, Vector3.up, Range(rng, 1f, 4f), t => s * 0.012f), col * 0.9f, col * 1.1f, BladeUnder, 2);
                }
                for (int i = rng.Next(4, 8); i > 0; i--) // oxygen bubbles caught in the billow
                {
                    float t = Range(rng, 0.3f, 0.7f);
                    Bead(b, Course(t) + side * Range(rng, -1f, 1f) * spread + Vector3.up * Range(rng, 0f, 0.5f) * lift,
                         Vector3.one * s * Range(rng, 0.025f, 0.045f), Color.Lerp(green, Color.white, 0.75f), Vector3.up);
                }
            }
        }

        // Botryococcus: drifting colonies (drawn hugely magnified, as the Plankton form does): lumpy,
        // grape-like clusters of lobes, each lobe a mound of the golden-brown oily matrix with small
        // green, pear-shaped cells set in its surface all round; lobes joined by matrix strands.
        static void UWBotryococcus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float r = 2.5f * s; // the Plankton form's spread
            var oil = new Color(0.72f, 0.56f, 0.24f);
            var cell = Color.Lerp(c, new Color(0.45f, 0.7f, 0.25f), 0.4f);
            int cells = UWCloseUp ? 12 : 2;
            // the encyclopedia specimen shows one or two big colonies close up; a tile, single small ones
            for (int k = UWCloseUp ? rng.Next(1, 3) : rng.Next(2, 5); k > 0; k--)
            {
                float R = r * (UWCloseUp ? Range(rng, 0.15f, 0.2f) : Range(rng, 0.07f, 0.11f));
                // kept close to root (R, not r: r can be 10x R, so Range(..)*r scattered and
                // drifted colonies a wildly unrealistic distance sideways and up, same bug as
                // UWTasmanites/UWNannoplankton - and the final PlantSpan resize amplifies it again)
                var at = root + Jitter(rng, UWCloseUp ? 0.4f * r : 0.05f * r) + Vector3.up * (UWCloseUp ? Range(rng, 0.3f, 0.5f) * r : Range(rng, 1.5f, 4f) * R);
                var prev = at;
                for (int l = UWCloseUp ? rng.Next(4, 6) : 3; l > 0; l--)
                {
                    var lobe = prev + Random3(rng).normalized * R * Range(rng, 0.9f, 1.3f);
                    float lr = R * Range(rng, 0.45f, 0.65f);
                    if (UWCloseUp) AddLimb(b, prev, lobe, lr * 0.3f, lr * 0.3f, oil * 0.9f); // the joining strand
                    Bead(b, lobe, new Vector3(1f, Range(rng, 0.75f, 1f), 1f) * lr, Shade(rng, oil, 0.08f), Random3(rng), UWCloseUp ? 1 : 0);
                    for (int q = 0; q < cells; q++) // cells half sunk round the lobe, pointing out
                    {
                        var d = Random3(rng).normalized;
                        Bead(b, lobe + d * lr * 0.95f, new Vector3(0.24f, 0.34f, 0.24f) * lr, Shade(rng, cell, 0.1f), d);
                    }
                    prev = lobe;
                }
            }
        }

        // Tasmanites: the tough, thick-walled resting cysts (phycomata) of a prasinophyte - smooth
        // amber-brown spheres, darker at the rim, finely pitted with pores, some split open along
        // a slit where the cells escaped; a few drift, most have sunk and lie on the bed, some of
        // those squashed flat (as they are in oil shale). Drawn hugely magnified (Plankton form).
        static void UWTasmanites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float r = 2.5f * s;
            var amber = Color.Lerp(c, new Color(0.78f, 0.5f, 0.2f), 0.4f);
            // fewer at map scale, and scattered much less far from root: the old full r (plus
            // b.ScaleFrom's own further resize by the species' span right after) could throw a
            // "sunk" cyst well past the seabed's fitted area, where the floor's quadratic fit is
            // only an approximation - it reads as floating there, especially on the terraced floor
            for (int k = UWCloseUp ? rng.Next(1, 4) : rng.Next(2, 4); k > 0; k--)
            {
                bool sunk = rng.NextDouble() < 0.6;
                float R = r * (UWCloseUp ? Range(rng, 0.1f, 0.15f) : Range(rng, 0.05f, 0.09f));
                // a drifting cyst hovers a few of its own radii above the mud, not a chunk of the
                // whole cluster's spread (r): r is 10-20x R, so the old Range(..) * r floated a
                // "drifting" cyst a wildly unrealistic distance above the bed, cluster spread or not
                var at = root + Jitter(rng, UWCloseUp ? 0.5f * r : 0.05f * r) + Vector3.up * (sunk ? R * 0.5f : Range(rng, 1.5f, 4f) * R);
                var squash = sunk && rng.NextDouble() < 0.5 ? new Vector3(1f, 0.45f, 1f) : Vector3.one;
                var up = sunk ? Vector3.up : Random3(rng).normalized;
                var col = Shade(rng, amber, 0.1f);
                // the wall: a smooth ball, its colour darker toward the silhouette's rim is left to the
                // shading, finely pitted with pores (even at map scale, where it's cheap: no extra
                // vertices, just a per-vertex colour); a split as a dark lens across the top, close up only
                var (dirs, faces) = Icosphere(UWCloseUp ? 2 : 1);
                var idx = new int[dirs.Length];
                var rot = Quaternion.FromToRotation(Vector3.up, up);
                for (int i = 0; i < dirs.Length; i++)
                {
                    var d = dirs[i];
                    float pore = Mathf.PerlinNoise(d.x * 9f + 3f, d.z * 9f + d.y * 5f) > 0.72f ? 0.7f : 1f;
                    var p = rot * Vector3.Scale(d * R, squash);
                    idx[i] = b.AddVertex(at + p, (rot * new Vector3(d.x / squash.x, d.y / squash.y, d.z / squash.z)).normalized,
                                         col * pore * Mathf.Lerp(0.8f, 1.05f, 0.5f + 0.5f * d.y));
                }
                for (int f = 0; f < faces.Length; f += 3) b.AddSharedTri(idx[faces[f]], idx[faces[f + 1]], idx[faces[f + 2]], at);
                if (UWCloseUp && rng.NextDouble() < 0.4) // a split (the pylome-like rupture): too fine to read at map scale
                    Bead(b, at + rot * Vector3.up * R * squash.y * 0.97f, new Vector3(0.55f, 0.06f, 0.1f) * R, col * 0.35f, up);
            }
        }

        // A closed, flat body (a plate, a segment, a lens) round `centre`, turned by `rot`: `nu`
        // columns round, `nv` rings out to the rim at R × rim(angle); top(a, t) and bottom(a, t) its
        // height above and depth below the mid-plane (t 0 centre .. 1 rim; give 0 at t 1 for a sharp
        // edge); `swirl` turns the rings by swirl × t² radians (curved arms); col(a, t, top) the colour.
        static void UWLens(Builder b, Vector3 centre, Quaternion rot, float R, int nu, int nv, System.Func<float, float> rim,
                           System.Func<float, float, float> top, System.Func<float, float, float> bottom,
                           System.Func<float, float, bool, Color> col, float swirl = 0f)
        {
            for (int side = 0; side < 2; side++)
            {
                bool up = side == 0;
                var P = new Vector3[nu, nv];
                var C = new Color[nu, nv];
                for (int i = 0; i < nu; i++)
                {
                    float a = i * Mathf.PI * 2f / nu, ra = R * rim(a);
                    for (int j = 0; j < nv; j++)
                    {
                        float t = j / (nv - 1f), aa = a + swirl * t * t;
                        float h = up ? top(a, t) : -bottom(a, t);
                        P[i, j] = centre + rot * new Vector3(Mathf.Cos(aa) * ra * t, h, Mathf.Sin(aa) * ra * t);
                        C[i, j] = col(a, t, up);
                    }
                }
                UWGrid(b, P, C, true, up ? 1f : -1f);
            }
        }

        // A pale drift of calcareous ooze on the bed (coccolith and nannofossil ooze): a low,
        // soft-edged, slightly rippled cream sheet, finely speckled
        static void UWOoze(Builder b, System.Random rng, Vector3 at, float R, Color c, int nu, int nv)
        {
            float seed = Range(rng, 0f, 100f), ang = Range(rng, 0f, 6.3f);
            var dir = new Vector2(Mathf.Cos(ang), Mathf.Sin(ang));
            var rim = UWLobes(rng, 0.45f);
            UWSheet(b, at, R, nu, nv, rim,
                (x, z, t) => R * (0.05f + 0.012f * Mathf.Sin((x * dir.x + z * dir.y) / R * 14f + 3f * UWNoise(x / R, z / R, seed))) * (1f - t * t),
                (x, z, t, h) => c * (0.84f + 0.1f * h / (0.06f * R) + 0.12f * Mathf.PerlinNoise(seed + x / R * 9f, z / R * 9f)) * Mathf.Lerp(1f, 0.9f, t));
        }

        // Calcareous nannoplankton, drawn hugely magnified (each a few hundredths of a millimetre):
        // what shows at map scale is the pale ooze their remains build on the deep-sea floor, with a
        // few of the cells/plates on and above it blown up so they can be told apart.
        //  - Discoaster (coccosphere false): star- or rosette-shaped calcite plates, 5-7 slender,
        //    slightly curved arms (D. brouweri, D. surculus) or many short ones round a wide centre
        //    (D. multiradiatus), a raised knob in the middle and a keel along each arm.
        //  - Emiliania huxleyi: the coccosphere, a ball armoured with 10-20 overlapping oval
        //    placoliths, each a rimmed shield of radial ribs (slits between them) round an open,
        //    grilled centre; loose coccoliths litter the ooze.
        static void UWNannoplankton(Builder b, System.Random rng, Vector3 root, float s, Color c, bool coccosphere)
        {
            float r = 2.5f * s; // the Plankton form's spread
            var calcite = Color.Lerp(c, Color.white, 0.25f);
            var ooze = Color.Lerp(c, new Color(0.8f, 0.78f, 0.72f), 0.45f);
            bool close = UWCloseUp;
            UWOoze(b, rng, root + Jitter(rng, 0.2f * r) + Vector3.up * 0.002f * s, r * (close ? Range(rng, 0.55f, 0.75f) : Range(rng, 0.8f, 1f)), ooze, close ? 40 : 16, close ? 10 : 4);
            int n = close ? (coccosphere ? rng.Next(2, 4) : rng.Next(3, 5)) : coccosphere ? 1 : rng.Next(2, 4);
            for (int k = 0; k < n; k++)
            {
                bool drift = k == 0 ? !close && rng.NextDouble() < 0.5 : rng.NextDouble() < 0.35;
                float R = r * (close ? Range(rng, 0.17f, 0.24f) : Range(rng, 0.24f, 0.3f)); // bigger on the map tile, to read at all
                var at = root + Jitter(rng, 0.5f * r);
                // a drifting one hovers a few of its own radii above the ooze, not a share of the
                // whole cluster's spread (r): r can be many times R, so Range(..) * r could drift it
                // an unrealistic distance up, cluster spread or not (same fix as UWTasmanites)
                if (coccosphere)
                {
                    at.y += drift ? Range(rng, 2f, 5f) * R : R * 0.85f;
                    UWCoccosphere(b, rng, at, R, calcite, close);
                }
                else
                {
                    var rot = drift ? Quaternion.FromToRotation(Vector3.up, (Vector3.up + Random3(rng) * 0.8f).normalized) * Quaternion.AngleAxis(Range(rng, 0f, 360f), Vector3.up)
                                    : Quaternion.Euler(Range(rng, -6f, 6f), Range(rng, 0f, 360f), Range(rng, -6f, 6f));
                    at.y += drift ? Range(rng, 2f, 5f) * R : 0.06f * r;
                    UWDiscoasterStar(b, rng, at, rot, R, Shade(rng, calcite, 0.06f), close);
                }
            }
            if (coccosphere) // loose coccoliths shed on the ooze
                for (int k = close ? rng.Next(6, 10) : rng.Next(1, 3); k > 0; k--)
                {
                    var at = root + Jitter(rng, 0.55f * r) + Vector3.up * 0.055f * r;
                    UWCoccolith(b, rng, at, Quaternion.Euler(Range(rng, -15f, 15f), Range(rng, 0f, 360f), Range(rng, -15f, 15f)),
                                r * Range(rng, 0.035f, 0.05f), Shade(rng, calcite, 0.05f), close);
                }
        }

        // One Discoaster plate (see UWNannoplankton)
        static void UWDiscoasterStar(Builder b, System.Random rng, Vector3 at, Quaternion rot, float R, Color col, bool close)
        {
            bool rosette = rng.NextDouble() < 0.2;
            if (!rosette)
            {
                // slender arms of even width, slightly curved, each ending in a small fork; a knob in the middle
                int na = rng.Next(5, 8), det = close ? 1 : 0;
                float bend = Range(rng, -0.25f, 0.25f), spin = Range(rng, 0f, 360f);
                float w = R * Range(rng, 0.09f, 0.12f), th = R * 0.06f;
                Bead(b, at + rot * Vector3.up * th * 0.6f, new Vector3(R * 0.2f, th * 2.4f, R * 0.2f), col, rot, det);
                for (int k = 0; k < na; k++)
                {
                    var arm = Quaternion.AngleAxis(spin + k * 360f / na, Vector3.up);
                    var d = rot * arm * Vector3.right;
                    var side = rot * arm * Vector3.forward;
                    var tip = at + d * R * 0.9f + side * bend * R * 0.25f;
                    var mid = at + d * R * 0.45f + side * bend * R * 0.08f;
                    var dir = (tip - at).normalized;
                    // looking along cross(arm, up) puts the bead's x axis along the arm
                    Bead(b, mid, new Vector3(R * 0.5f, th * 1.4f, w), col * 1.02f, Quaternion.LookRotation(Vector3.Cross(dir, rot * Vector3.up).normalized, rot * Vector3.up), det);
                    for (int f = -1; f <= 1; f += 2) // the forked tip
                    {
                        var fd = (dir + Vector3.Cross(rot * Vector3.up, dir) * f * 0.9f).normalized;
                        Bead(b, tip + fd * w * 0.9f, new Vector3(w * 0.55f, th * 1.1f, w * 1.2f), col * 0.98f,
                             Quaternion.LookRotation(fd, rot * Vector3.up), det);
                    }
                }
                return;
            }
            int arms = rng.Next(14, 20);
            float core = 0.55f, sharp = 3f;
            float swirl = 0f;
            System.Func<float, float> rim = a => core + (1f - core) * Mathf.Pow(Mathf.Abs(Mathf.Cos(arms * a * 0.5f)), sharp);
            float Arm(float a) => Mathf.Pow(Mathf.Abs(Mathf.Cos(arms * a * 0.5f)), 2f * sharp); // 1 on each arm's centreline
            float Boss(float t) => Mathf.Exp(-t * t / (rosette ? 0.12f : 0.03f));
            UWLens(b, at, rot, R, arms * (close ? 8 : 4), close ? 6 : 3, rim,
                (a, t) => R * (0.22f * Boss(t) + (0.05f + 0.05f * Arm(a)) * (1f - t) + 0.008f),
                (a, t) => R * (0.08f * Boss(t) + 0.04f * (1f - t) + 0.006f),
                (a, t, top) => col * (top ? Mathf.Lerp(0.88f, 1.04f, Arm(a)) * (1f - 0.08f * Boss(t)) : 0.82f),
                swirl);
        }

        // One coccosphere of Emiliania (see UWNannoplankton): a ball of overlapping placoliths
        static void UWCoccosphere(Builder b, System.Random rng, Vector3 at, float R, Color col, bool close)
        {
            Bead(b, at, Vector3.one * R * 0.84f, col * 0.82f, Vector3.up, 1); // the cell under the plates
            int plates = close ? 16 : 9;
            var turn = Quaternion.Euler(Range(rng, 0f, 360f), Range(rng, 0f, 360f), Range(rng, 0f, 360f));
            for (int k = 0; k < plates; k++)
            {
                // spread evenly over the ball (a Fibonacci spiral), then jiggled; curved to its surface, overlapping
                float y = 1f - 2f * (k + 0.5f) / plates, rr = Mathf.Sqrt(1f - y * y), ph = k * 2.39996f;
                var d = (turn * new Vector3(Mathf.Cos(ph) * rr, y, Mathf.Sin(ph) * rr) + Random3(rng) * 0.08f).normalized;
                var rot = Quaternion.FromToRotation(Vector3.up, d) * Quaternion.AngleAxis(Range(rng, 0f, 360f), Vector3.up);
                UWCoccolith(b, rng, at + d * R * Range(rng, 0.9f, 0.97f), rot, R * (close ? 0.66f : 0.8f) * Range(rng, 0.92f, 1.05f), Shade(rng, col, 0.05f), close, R);
            }
        }

        // One placolith: an oval shield (1.3 : 1) of radial ribs with slits between them, a raised
        // collar round an open, grilled centre; domed to sit on the ball
        static void UWCoccolith(Builder b, System.Random rng, Vector3 at, Quaternion rot, float R, Color col, bool close, float ball = 0f)
        {
            int ribs = close ? 18 : 10;
            System.Func<float, float> rim = a => 1f / Mathf.Sqrt(Mathf.Pow(Mathf.Cos(a) / 1.3f, 2f) + Mathf.Pow(Mathf.Sin(a), 2f)) * 0.82f;
            float Collar(float t) => Mathf.Exp(-Mathf.Pow((t - 0.42f) / 0.1f, 2f));
            float Rib(float a) => Mathf.Pow(Mathf.Abs(Mathf.Cos(ribs * a * 0.5f)), 0.7f);
            float Sag(float a, float t) { if (ball <= 0f) return 0f; float x = t * R * rim(a); return x * x / (2f * ball); } // curved to the cell
            UWLens(b, at, rot, R, ribs, close ? 5 : 3, rim,
                (a, t) => R * (0.1f * (1f - t * t) + 0.12f * Collar(t) - (t < 0.3f ? 0.06f : 0f) + 0.03f * Rib(a) * Mathf.Clamp01((t - 0.45f) * 3f)) - Sag(a, t),
                (a, t) => R * 0.05f * (1f - t) + Sag(a, t),
                (a, t, top) =>
                {
                    if (!top) return col * 0.8f;
                    float slit = t > 0.5f ? Mathf.Lerp(0.72f, 1.04f, Rib(a)) : 1f;
                    return col * slit * (t < 0.3f ? 0.78f : 1f) * (1f + 0.06f * Collar(t));
                });
        }

        // Quillwort (Isoetes lacustris and kin): a rosette of 15-40 stiff, round, awl-shaped quills
        // from a short, bulb-like corm half sunk in the lake mud; the inner quills stand up, the
        // outer ones arch out and down, so from above it is a starburst. Quills dark to bright green,
        // pale, swollen and whitish at the base (the spore cases sit there); pale roots spread out.
        static void UWQuillwort(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float h = 1.8f * s; // the Seagrass form's shoot height
            bool close = UWCloseUp;
            var green = Color.Lerp(c, new Color(0.3f, 0.5f, 0.22f), 0.35f);
            var pale = new Color(0.86f, 0.85f, 0.72f);
            for (int p = close ? 1 : rng.Next(1, 3); p > 0; p--)
            {
                var foot = root + (p > 1 || !close ? Jitter(rng, 0.35f * h) : Vector3.zero);
                float H = h * Range(rng, 0.75f, 1.1f), cr = 0.07f * H;
                Bead(b, foot + Vector3.up * cr * 0.25f, new Vector3(cr * 1.2f, cr * 0.8f, cr * 1.2f), pale * 0.9f, Vector3.up, close ? 1 : 0); // the corm
                int n = close ? rng.Next(26, 34) : rng.Next(14, 19);
                float spin = Range(rng, 0f, 6.3f);
                var tone = Shade(rng, green, 0.08f);
                for (int k = 0; k < n; k++)
                {
                    float f = k / (float)n;                      // 0 inner (upright) .. 1 outer (spreading)
                    float a = spin + k * 2.39996f;               // spiral, like the real rosette
                    var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float tilt = Mathf.Lerp(0.1f, 1.3f, f) + Range(rng, -0.1f, 0.15f); // how far it leans out at the base
                    float L = H * Range(rng, 0.65f, 1f) * Mathf.Lerp(1f, 0.85f, f);
                    float arch = Mathf.Lerp(0.15f, 0.9f, f);       // outer quills droop toward the tip
                    int segs = close ? 6 : 3;
                    var pts = new List<Vector3>();
                    var radii = new List<float>();
                    var cols = new Color[segs + 1];
                    var start = foot + outward * cr * 0.6f + Vector3.up * cr * 0.4f;
                    for (int q = 0; q <= segs; q++)
                    {
                        float t = q / (float)segs;
                        float lean = tilt + arch * t * t * 1.4f;   // the angle from vertical grows along the quill
                        // integrate a curve: x along outward, y up
                        float ang = Mathf.Min(lean, 2.2f);
                        pts.Add(q == 0 ? start : pts[q - 1] + (outward * Mathf.Sin(ang) + Vector3.up * Mathf.Cos(ang)) * L / segs);
                        radii.Add(0.028f * H * (q == 0 ? 1.6f : Mathf.Lerp(1.1f, 0.25f, t)));
                        cols[q] = q == 0 ? pale : Color.Lerp(Color.Lerp(pale, tone * 1.15f, 0.6f), tone * 0.85f, Mathf.Sqrt(t)) * Range(rng, 0.95f, 1.05f);
                    }
                    for (int q = 1; q < pts.Count; q++) if (pts[q].y < foot.y + 0.01f * H) pts[q] = new Vector3(pts[q].x, foot.y + 0.01f * H, pts[q].z);
                    SmoothTube(b, pts, radii, cols, false, close ? 6 : 4);
                }
                if (close) // pale roots fanning out over the mud
                    for (int k = rng.Next(6, 10); k > 0; k--)
                    {
                        float a = Range(rng, 0f, 6.3f);
                        var d = new Vector3(Mathf.Cos(a), -0.15f, Mathf.Sin(a));
                        UWThread(b, rng, foot + Vector3.up * 0.01f * H, d, H * Range(rng, 0.3f, 0.5f), 0.012f * H, pale * 0.8f, pale * 0.7f, 3, 0.5f);
                    }
            }
        }

        // Girvanella: what shows of it on a sea floor is its oncoids - buff to grey, egg- or
        // pebble-shaped nodules (1-10 cm) rolled about and wrapped layer on layer in its tangled,
        // calcified tubes - scattered on the bed; a broken one shows the onion-like layers round a
        // shell-fragment nucleus. Close up, the tangle of tubes is drawn (hugely magnified) on top.
        static void UWGirvanella(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var buff = Color.Lerp(c, new Color(0.78f, 0.72f, 0.6f), 0.3f);
            var tube = Color.Lerp(buff, Color.white, 0.25f);
            float R0 = 0.55f * s;
            int n = close ? rng.Next(4, 7) : rng.Next(3, 5);
            for (int k = 0; k < n; k++)
            {
                float R = R0 * Range(rng, 0.45f, 0.9f), seed = Range(rng, 0f, 100f);
                // kept close to root (relative to each oncoid's own radius): this cluster's final
                // span gets resized again right after by the species' own PlantSpan, which would
                // amplify a wider scatter well past the seabed floor's locally-fitted area
                var at = root + Jitter(rng, 0.05f * R0);
                var scale = new Vector3(R, R * Range(rng, 0.55f, 0.7f), R * Range(rng, 0.65f, 0.85f));
                float turn = Range(rng, 0f, 360f);
                var tone = Shade(rng, buff, 0.1f);
                if (k == 0 && (close || rng.NextDouble() < 0.4)) // a broken one: the cut face shows the layers round the nucleus
                {
                    float H = scale.y * 0.9f, ell = scale.z / scale.x;
                    float rings = close ? Range(rng, 5f, 7f) : 2.5f;
                    float side = close ? 0.25f : 0.4f; // the share of the rows on the rounded side; the rest cross the cut face
                    UWLathe(b, at - Vector3.up * 0.1f * H, close ? 32 : 14, close ? 30 : 8,
                        t => t < side ? new Vector2(R * Mathf.Sin(Mathf.Lerp(0.6f, 1f, t / side) * Mathf.PI * 0.5f), H * Mathf.Sin(t / side * Mathf.PI * 0.5f))
                                      : new Vector2(R * (1f - (t - side) / (1f - side)), H),
                        (a, t) => R * 0.03f * UWNoise3(Mathf.Cos(a) * 3f, t * 3f, Mathf.Sin(a) * 3f, seed) * (t < side ? 1f : 0f),
                        (a, t, y) =>
                        {
                            if (t < side) return tone * Mathf.Lerp(0.7f, 0.95f, t / side);
                            float rr = 1f - (t - side) / (1f - side); // 1 at the rim .. 0 at the centre
                            if (rr < 0.18f) return tone * 0.45f; // the nucleus, a dark shell scrap
                            float band = 0.5f + 0.5f * Mathf.Sin(rr * rings * Mathf.PI * 2f * (1f + 0.12f * Mathf.Cos(2f * a)) + UWNoise(Mathf.Cos(a) * 1.5f + rr * 2f, Mathf.Sin(a) * 1.5f, seed) * 3.5f);
                            return Color.Lerp(tone * 0.62f, tone * 1.15f, band);
                        });
                    continue;
                }
                UWBoulder(b, at + Vector3.up * scale.y * 0.35f, scale, turn, seed, (p, nn) =>
                {
                    // the tangled-thread texture: a network of fine pale crests over the buff ball
                    float w = UWRidge(p.x * 4f + p.y * 2f, p.z * 4f - p.y * 2f, seed + 3f);
                    return tone * (0.82f + 0.25f * Mathf.Pow(w, 4f)) * Mathf.Lerp(0.75f, 1.05f, 0.5f + 0.5f * nn.y);
                }, close ? 6 : 3);
                if (close) // the calcified tubes, magnified: a loose tangle draped over the top
                    for (int q = rng.Next(10, 14); q > 0; q--)
                    {
                        var pts = new List<Vector3>();
                        var radii = new List<float>();
                        float a0 = Range(rng, 0f, 6.3f), el = Range(rng, 0.2f, 1.2f), da = Range(rng, -1f, 1f), de = Range(rng, -0.4f, 0.4f);
                        float wf = Range(rng, 0.45f, 0.8f); // gentle meanders, not zigzags
                        for (int j = 0; j < 14; j++)
                        {
                            float aa = a0 + da * j * 0.12f + 0.25f * Mathf.Sin(j * wf + a0), ee = Mathf.Clamp(el + de * j * 0.12f + 0.12f * Mathf.Cos(j * wf * 1.3f), 0.05f, 1.45f);
                            var d = new Vector3(Mathf.Cos(aa) * Mathf.Cos(ee), Mathf.Sin(ee), Mathf.Sin(aa) * Mathf.Cos(ee));
                            pts.Add(at + Vector3.up * scale.y * 0.35f + Quaternion.AngleAxis(turn, Vector3.up) * Vector3.Scale(d, scale) * 1.02f);
                            radii.Add(0.03f * R);
                        }
                        SmoothTube(b, pts, radii, Gradient(tube, tube * 0.92f, pts.Count), true, 4);
                    }
            }
        }

        // Solenopora (type species S. spongioides: a chaetetid demosponge, Riding 2004): rounded,
        // lumpy, cabbage-like heads and low crusts of limestone, hand- to head-sized, built of
        // countless fine, tightly packed upright tubes; the sides show the growth bands like tree
        // rings, the top is finely pitted with the tube openings and knobbed with small mamelons.
        // Pinkish-grey (S. jurassica keeps a beetroot-red colour), the tint muted toward stone.
        static void UWSolenopora(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var stone = Color.Lerp(c, new Color(0.72f, 0.68f, 0.64f), 0.5f);
            float R0 = 0.7f * s;
            for (int n = close ? rng.Next(2, 4) : rng.Next(1, 3); n > 0; n--)
            {
                var foot = root + Jitter(rng, R0 * 1.2f);
                bool crust = rng.NextDouble() < 0.3; // a low, spreading crust instead of a head
                float R = R0 * (crust ? Range(rng, 0.8f, 1.1f) : Range(rng, 0.5f, 0.85f)), H = R * (crust ? Range(rng, 0.3f, 0.45f) : Range(rng, 0.8f, 1.15f));
                float seed = Range(rng, 0f, 100f), tone = Range(rng, 0.9f, 1.08f), bands = Range(rng, 9f, 14f);
                int lobes = rng.Next(3, 6); float lph = Range(rng, 0f, 6.3f);
                Vector2 Prof(float t) // a narrow foot swelling to a full, rounded head
                {
                    float ang = t * Mathf.PI * 0.5f;
                    float r = R * (t < 0.35f ? Mathf.Lerp(0.75f, 1f, Mathf.Sin(t / 0.35f * Mathf.PI * 0.5f)) : Mathf.Cos((t - 0.35f) / 0.65f * Mathf.PI * 0.5f));
                    float h = H * (t < 0.35f ? 0.55f * t / 0.35f : 0.55f + 0.45f * Mathf.Sin((t - 0.35f) / 0.65f * Mathf.PI * 0.5f));
                    return new Vector2(r, h);
                }
                float Mamelon(float x, float y, float z) => 6f * UWNoise3(x * 5.5f, y * 5.5f, z * 5.5f, seed + 5f); // small knobs (about -1..1)
                UWLathe(b, foot - Vector3.up * 0.03f * H, close ? 48 : 14, close ? 24 : 7, Prof,
                    (a, t) =>
                    {
                        var pr = Prof(t);
                        float w = pr.x / R, x = Mathf.Cos(a) * w, z = Mathf.Sin(a) * w, y = pr.y / R;
                        float big = UWNoise3(x * 2f, y * 2f, z * 2f, seed);
                        return R * (0.09f * Mathf.Sin(lobes * a + lph) * w + 0.16f * big + (close ? 0.06f : 0.04f) * Mamelon(x, y, z) * Mathf.SmoothStep(0f, 1f, t / 0.4f));
                    },
                    (a, t, y) =>
                    {
                        var pr = Prof(t);
                        float w = pr.x / R;
                        float top = Mathf.SmoothStep(0f, 1f, (t - 0.55f) / 0.3f);
                        float band = 0.84f + 0.18f * Mathf.Sin(y / H * bands * Mathf.PI * 2f + 2f * UWNoise(Mathf.Cos(a), Mathf.Sin(a), seed)); // growth bands
                        float pore = close ? (Mathf.PerlinNoise(seed + Mathf.Cos(a) * w * 40f, Mathf.Sin(a) * w * 40f + y / R * 20f) > 0.62f ? 0.8f : 1f) : 1f; // tube openings
                        float knob = 0.84f + 0.28f * Mathf.Clamp01(Mamelon(Mathf.Cos(a) * w, y / R, Mathf.Sin(a) * w) + 0.5f); // knob tops lighter, hollows darker
                        return stone * tone * Mathf.Lerp(band, pore * knob * 1.05f, top) * Mathf.Lerp(0.72f, 1f, t);
                    });
            }
        }

        // Pachytheca: small, smooth, firm spheres (1-6 mm; drawn magnified) lying in drifts on the
        // river or lagoon bed; each is a rind of fine tubes radiating to the surface round a core of
        // loosely tangled tubes, so a broken one shows a mottled centre ringed by a radially
        // striped rind. Fossils are dark, coalified; the living colour (olive-green) is inferred.
        static void UWPachytheca(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float R0 = 0.16f * s * (close ? 1.6f : 1.3f);
            int n = close ? rng.Next(6, 9) : rng.Next(4, 7);
            for (int k = 0; k < n; k++)
            {
                float R = R0 * Range(rng, 0.7f, 1.2f);
                var at = root + Jitter(rng, close ? 4f * R0 : 6f * R0);
                var col = Shade(rng, c, 0.12f);
                if (k == 0 && (close || rng.NextDouble() < 0.35)) // a broken sphere, cut face up
                {
                    float side = close ? 0.3f : 0.45f, seed = Range(rng, 0f, 100f), spokes = close ? 48f : 16f;
                    var core = Color.Lerp(col, new Color(0.75f, 0.72f, 0.55f), 0.45f);
                    UWLathe(b, at - Vector3.up * 0.45f * R, close ? 48 : 12, close ? 14 : 5, // the lower half, sunk in the silt

                        t => t < side ? new Vector2(R * Mathf.Sin(Mathf.Lerp(0.3f, 1f, t / side) * Mathf.PI * 0.5f), 0.9f * R * Mathf.Sin(t / side * Mathf.PI * 0.5f))
                                      : new Vector2(R * (1f - (t - side) / (1f - side)), 0.9f * R),
                        (a, t) => 0f,
                        (a, t, y) =>
                        {
                            if (t < side) return col * Mathf.Lerp(0.65f, 0.95f, t / side);
                            float rr = 1f - (t - side) / (1f - side);
                            if (rr > 0.55f) // the rind: radial tubes
                                return col * (0.85f + 0.2f * Mathf.Pow(Mathf.Abs(Mathf.Cos(a * spokes * 0.5f)), 3f)) * (rr > 0.95f ? 0.8f : 1.05f);
                            return core * (0.8f + 0.35f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * rr * 9f, Mathf.Sin(a) * rr * 9f)); // the tangled core
                        });
                    continue;
                }
                // a whole sphere, half sunk in the silt; its surface finely dotted with the tube ends
                var (dirs, faces) = Icosphere(close ? 2 : 1);
                var idx = new int[dirs.Length];
                var c0 = at + Vector3.up * R * 0.55f;
                for (int i = 0; i < dirs.Length; i++)
                {
                    var d = dirs[i];
                    float dot = close && Mathf.PerlinNoise(d.x * 12f + 5f, d.z * 12f + d.y * 7f) > 0.68f ? 0.82f : 1f;
                    idx[i] = b.AddVertex(c0 + d * R, d, col * dot * Mathf.Lerp(0.7f, 1.05f, 0.5f + 0.5f * d.y));
                }
                for (int f = 0; f < faces.Length; f += 3) b.AddSharedTri(idx[faces[f]], idx[faces[f + 1]], idx[faces[f + 2]], c0);
            }
        }

        // Halimeda (H. tuna, H. opuntia, H. discoidea): a small, stiff, cactus-like clump from a
        // bulb-like holdfast: branching chains of flat, coin- to kidney-shaped segments (1-2.5 cm),
        // each joined to the next by a short pale node, forking in twos and threes into a loose fan;
        // bright to yellow-green, the lime-stiffened rims paler, older lower segments whitish.
        static void UWHalimeda(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var green = Color.Lerp(c, new Color(0.55f, 0.88f, 0.22f), 0.6f);
            float seg0 = 0.24f * s;
            int budget = close ? 44 : 26;
            Bead(b, root + Vector3.up * seg0 * 0.2f, new Vector3(seg0 * 0.45f, seg0 * 0.35f, seg0 * 0.45f), Color.Lerp(green, Lime, 0.6f) * 0.8f, Vector3.up, close ? 1 : 0); // holdfast
            var queue = new Queue<(Vector3 p, Vector3 dir, Vector3 face, float r, int depth)>();
            float spin = Range(rng, 0f, 360f);
            for (int k = rng.Next(3, 6), i = 0; i < k; i++)
            {
                var out1 = Quaternion.AngleAxis(spin + i * 360f / k + Range(rng, -25f, 25f), Vector3.up) * Vector3.right;
                var dir = (Vector3.up * Range(rng, 1.2f, 2.2f) + out1).normalized;
                queue.Enqueue((root + Vector3.up * seg0 * 0.3f, dir, Vector3.Cross(dir, Vector3.Cross(out1, Vector3.up)).normalized, seg0 * Range(rng, 0.85f, 1f), 0));
            }
            while (queue.Count > 0 && budget > 0)
            {
                var (p, dir, face, r, depth) = queue.Dequeue();
                budget--;
                // the segment: a flat kidney, its notch at the joint below
                var centre = p + dir * r * 0.85f;
                var rot = Quaternion.LookRotation(dir, face);
                float t0 = depth / 5f;
                var col = Shade(rng, Color.Lerp(green, Lime * 0.95f, Mathf.Clamp01(0.45f - t0) * 0.5f), 0.07f); // older (lower) segments paler
                UWLens(b, centre, rot, r, close ? 16 : 10, close ? 4 : 3,
                    a => (1f + 0.15f * Mathf.Cos(a) * Mathf.Cos(a)) * (1f - 0.22f * Mathf.Exp(-Mathf.Pow(Mathf.DeltaAngle(a * Mathf.Rad2Deg, -90f) / 25f, 2f))),
                    (a, t) => 0.07f * r * (1f - t * t) + 0.004f * r,
                    (a, t) => 0.07f * r * (1f - t * t) + 0.004f * r,
                    (a, t, top) => Color.Lerp(col, Color.Lerp(col, Lime, 0.5f), Mathf.SmoothStep(0.7f, 1f, t)) * (top ? 1f : 0.85f));
                if (depth >= 5) continue;
                // the next segment(s) from the top edge: mostly one, sometimes a fork of two or three in the segment's plane
                int kids = rng.NextDouble() < (depth < 3 ? 0.5 : 0.3) ? (rng.NextDouble() < 0.3 ? 3 : 2) : 1;
                var across = rot * Vector3.right;
                for (int q = 0; q < kids; q++)
                {
                    float fan = kids == 1 ? Range(rng, -12f, 12f) : Mathf.Lerp(-32f, 32f, q / (kids - 1f)) + Range(rng, -6f, 6f);
                    var nd = (Quaternion.AngleAxis(fan, face) * dir + Vector3.up * 0.2f).normalized;
                    if (nd.y < 0.35f) nd = (nd + Vector3.up * (0.35f - nd.y) * 1.5f).normalized; // stiff: the chains don't droop
                    var nf = Quaternion.AngleAxis(Range(rng, -25f, 25f), nd) * face; // each segment twists a little on its node
                    var tipP = centre + dir * r * 0.8f; // the next segment overlaps a little, like stacked coins
                    if (close) Bead(b, tipP, Vector3.one * r * 0.08f, Color.Lerp(green, Lime, 0.6f), nd); // the pale node
                    queue.Enqueue((tipP, nd, Vector3.Cross(nd, Vector3.Cross(nf, nd)).normalized, r * Range(rng, 0.88f, 1f), depth + 1));
                }
            }
        }

        // Reinschia: colonies (drawn hugely magnified; under 1 mm) like Botryococcus but hollow - a
        // rounded, often dented and crinkled sac of waxy, golden-yellow matrix whose wall is made of
        // radiating cups, each holding a cell, so the surface is a honeycomb of shallow pits, with
        // a wider mouth into the hollow; some drift, most have sunk and lie on the lake mud, many
        // squashed flat (as they are in torbanite).
        static void UWReinschia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float r = 2.5f * s; // the Plankton form's spread
            bool close = UWCloseUp;
            var wax = Color.Lerp(c, new Color(0.85f, 0.7f, 0.25f), 0.35f);
            var (cups, _) = Icosphere(close ? 1 : 0);
            float w = close ? 0.22f : 0.4f; // a cup's angular radius
            int nu = close ? 56 : 14, nv = close ? 28 : 8;
            for (int k = close ? rng.Next(2, 4) : rng.Next(2, 4); k > 0; k--)
            {
                bool sunk = rng.NextDouble() < 0.65;
                float R = r * (close ? Range(rng, 0.22f, 0.3f) : Range(rng, 0.12f, 0.17f));
                var squash = sunk && rng.NextDouble() < 0.5 ? new Vector3(1.1f, 0.5f, 1f) : new Vector3(1f, Range(rng, 0.8f, 0.95f), 1.05f);
                var at = root + Jitter(rng, 0.6f * r) + Vector3.up * (sunk ? R * squash.y * 0.85f : Range(rng, 0.35f, 0.9f) * r);
                var rot = Quaternion.Euler(Range(rng, -30f, 30f), Range(rng, 0f, 360f), Range(rng, -30f, 30f));
                var mouth = Random3(rng).normalized;
                float seed = Range(rng, 0f, 100f);
                var col = Shade(rng, wax, 0.1f);
                var P = new Vector3[nu, nv];
                var C = new Color[nu, nv];
                for (int i = 0; i < nu; i++)
                for (int j = 0; j < nv; j++)
                {
                    float th = j / (nv - 1f) * Mathf.PI, ph = i * Mathf.PI * 2f / nu;
                    var d = new Vector3(Mathf.Sin(th) * Mathf.Cos(ph), Mathf.Cos(th), Mathf.Sin(th) * Mathf.Sin(ph));
                    float pit = 0f;
                    foreach (var cu in cups)
                    {
                        float ang = Mathf.Acos(Mathf.Clamp(Vector3.Dot(d, cu), -1f, 1f)) / w;
                        if (ang < 1f) pit = Mathf.Max(pit, 1f - ang * ang);
                    }
                    float mo = Mathf.Clamp01(1f - Mathf.Acos(Mathf.Clamp(Vector3.Dot(d, mouth), -1f, 1f)) / 0.55f); // the mouth into the hollow
                    float dent = 0.12f * UWNoise3(d.x * 2f, d.y * 2f, d.z * 2f, seed) * 2f; // the crinkled, dented sac
                    float rr = 1f + dent - (close ? 0.14f : 0.1f) * pit - 0.5f * mo * mo;
                    P[i, j] = at + rot * Vector3.Scale(d * R * rr, squash);
                    C[i, j] = col * (1f - 0.45f * pit) * (1f - 0.65f * mo) * Mathf.Lerp(0.8f, 1.05f, 0.5f + 0.5f * d.y);
                }
                UWGrid(b, P, C, true, 1f);
            }
        }

        // Permocalculus (Gymnocodiaceae, fossil only): a small, dense, rounded bush of lime-crusted,
        // cylindrical to barrel-shaped segments a few mm long, joined end to end and forking in twos
        // again and again (the living look-alike is the calcified red alga Galaxaura); dull pink to
        // rose, the lime giving it a chalky bloom, paler at the tips. Shape and colour inferred
        // from the fossil segments and Galaxaura.
        static void UWPermocalculus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var rose = Color.Lerp(c, new Color(0.8f, 0.55f, 0.58f), 0.25f);
            float L0 = (close ? 0.3f : 0.36f) * s, r0 = (close ? 0.075f : 0.095f) * s; // the tile's bushes: fewer, stouter segments
            int maxDepth = close ? 5 : 3, sides = close ? 7 : 4;
            void Seg(Vector3 p, Vector3 dir, Vector3 plane, float L, float r, int depth)
            {
                var end = p + dir * L;
                var pts = new List<Vector3> { p, p + dir * L * 0.5f, end };
                var radii = new List<float> { r * 0.72f, r, r * 0.8f }; // barrel-shaped, pinched at the joints
                float tt = depth / (float)maxDepth;
                var col = Shade(rng, Color.Lerp(rose * 0.85f, Color.Lerp(rose, Lime, 0.3f), tt), 0.06f);
                bool tip = depth >= maxDepth;
                SmoothTube(b, pts, radii, Gradient(col * 0.92f, col, 3), tip, sides);
                if (tip) return;
                // fork in two, in a plane turned about 90 degrees from the last fork; a straight extra segment now and then
                if (rng.NextDouble() < 0.2 && depth > 0)
                {
                    Seg(end, (dir + Random3(rng) * 0.15f + Vector3.up * 0.1f).normalized, plane, L * 0.9f, r * 0.95f, depth + 1);
                    return;
                }
                var next = Vector3.Cross(dir, plane).normalized;
                float spread = Range(rng, 18f, 28f);
                for (int f = -1; f <= 1; f += 2)
                {
                    var d = Quaternion.AngleAxis(f * spread, plane) * dir;
                    d = (d + Vector3.up * 0.3f).normalized; // a rounded bush: tips turn up
                    Seg(end, d, next, L * Range(rng, 0.85f, 0.95f), r * 0.92f, depth + 1);
                }
            }
            for (int k = close ? rng.Next(3, 5) : rng.Next(2, 4); k > 0; k--)
            {
                float a = Range(rng, 0f, 6.3f);
                var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = (Vector3.up * Range(rng, 1.2f, 2f) + outward).normalized;
                Seg(root + outward * 0.05f * s, dir, Vector3.Cross(dir, outward).normalized, L0 * Range(rng, 0.85f, 1.1f), r0, 0);
            }
        }

        // Tubiphytes (Shamovella obscura), a reef-binding problematicum: dark, fine-grained lime
        // grown in irregular knobs and short, stubby fingers a few mm across, each round a central
        // tube, crusting over and binding the pale sponges, shells and bryozoans of Permian reefs
        // (Capitan Reef). Drawn as a pale, upright reef sponge half smothered by the knobbly, dark
        // grey-brown crust, with fingers budding off it; colours from the reef rock (inferred).
        static void UWTubiphytes(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var dark = Color.Lerp(c, new Color(0.3f, 0.28f, 0.25f), 0.85f);
            var host = Color.Lerp(c, new Color(0.9f, 0.86f, 0.76f), 0.5f);
            for (int n = close ? rng.Next(1, 3) : 1; n > 0; n--)
            {
                var foot = root + Jitter(rng, 0.4f * s);
                float H = s * Range(rng, 1.1f, 1.5f), R = H * Range(rng, 0.15f, 0.19f), seed = Range(rng, 0f, 100f);
                float crust = Range(rng, 0.55f, 0.8f); // how far up the crust reaches
                // the host sponge with the crust over its lower part: one lathe, the crust a lumpy swelling
                float Cr(float a, float t) => Mathf.SmoothStep(1f, 0f, (t - crust) / 0.12f + 0.4f * UWNoise(Mathf.Cos(a) * 2f, Mathf.Sin(a) * 2f, seed));
                UWLathe(b, foot - Vector3.up * 0.03f * H, close ? 30 : 12, close ? 16 : 6,
                    t => new Vector2(R * (t < 0.85f ? Mathf.Lerp(1.15f, 0.85f, t) : 0.85f * Mathf.Cos((t - 0.85f) / 0.15f * Mathf.PI * 0.5f)), H * (t < 0.85f ? t : 0.85f + 0.15f * Mathf.Sin((t - 0.85f) / 0.15f * Mathf.PI * 0.5f))),
                    (a, t) =>
                    {
                        float x = Mathf.Cos(a), z = Mathf.Sin(a);
                        return R * Cr(a, t) * (0.25f + 0.3f * (0.5f + 2f * UWNoise3(x * 2.5f, t * 6f, z * 2.5f, seed + 4f)) + 0.25f * (0.5f + 2f * UWNoise3(x * 5f, t * 14f, z * 5f, seed + 9f)));
                    },
                    (a, t, y) =>
                    {
                        float k = Cr(a, t);
                        var crustC = dark * (0.8f + 0.4f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * 4f, t * 9f));
                        return Color.Lerp(host * (t > 0.95f ? 0.75f : 1f), crustC, k); // the sponge's osculum at the top, darker
                    });
                // stubby fingers budding off the crust, each with its tube opening at the end
                for (int f = close ? rng.Next(14, 20) : rng.Next(5, 8); f > 0; f--)
                {
                    float a = Range(rng, 0f, 6.3f), t = Range(rng, 0.1f, crust * 0.95f);
                    var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var p0 = foot + outward * R * 1.25f + Vector3.up * H * t;
                    var d = (outward + Vector3.up * Range(rng, 0.1f, 0.7f) + Random3(rng) * 0.5f).normalized;
                    float L = H * Range(rng, 0.08f, 0.16f), fr = R * Range(rng, 0.26f, 0.38f);
                    var mid = p0 + d * L * 0.5f + Random3(rng) * L * 0.15f;
                    var end = mid + (d + Random3(rng) * 0.4f).normalized * L * 0.5f;
                    SmoothTube(b, new List<Vector3> { p0 - d * fr, mid, end }, new List<float> { fr * 1.2f, fr * 0.9f, fr * 1.1f },
                               Gradient(dark * 0.9f, dark * 1.05f, 3), false, close ? 8 : 4);
                    Bead(b, end, Vector3.one * fr * 1.1f, dark * 1.05f, d, close ? 1 : 0); // the knobbed tip
                    if (close) Bead(b, end + d * fr * 0.95f, new Vector3(fr * 0.4f, fr * 0.12f, fr * 0.4f), dark * 0.35f, d); // the tube's opening
                }
            }
        }

        // Receptaculites ('sunflower coral', a receptaculitid of unresolved affinity): a broad,
        // low saucer- to pear-shaped body up to ~30 cm across, half sunk in the bed, with a shallow
        // dish on top; its wall is a mosaic of small diamond-shaped plates set in two families of
        // crossing spirals, like the seeds of a sunflower head, the plates smallest at the centre.
        // Buff-grey (the fossils' colour; the living colour is unknown).
        // `dome` > 1: a taller, rounder bun (Fisherites) with less sunk in the mud; `pitted`: dark seams read as the pits between the plates
        static void UWReceptaculites(Builder b, System.Random rng, Vector3 root, float s, Color c, float dome = 1f, bool pitted = false)
        {
            bool close = UWCloseUp;
            var buff = Color.Lerp(c, new Color(0.74f, 0.7f, 0.62f), 0.3f);
            for (int n = close ? rng.Next(1, 3) : 1; n > 0; n--)
            {
                var foot = root + Jitter(rng, 0.5f * s);
                float R = s * Range(rng, 0.75f, 1f), H = R * Range(rng, 0.32f, 0.45f) * dome, seed = Range(rng, 0f, 100f);
                float dish = Range(rng, 0.12f, 0.22f) * H / (dome * dome); // the hollow on top
                Vector2 Prof(float t)
                {
                    // sunk foot, swelling to the widest at 40%, rounding over the shoulder, then down into the dish
                    if (t < 0.45f) { float u = t / 0.45f; return new Vector2(R * Mathf.Lerp(0.7f, 1f, Mathf.Sin(u * Mathf.PI * 0.5f)), H * 0.55f * u); }
                    if (t < 0.7f) { float u = (t - 0.45f) / 0.25f; return new Vector2(R * Mathf.Lerp(1f, 0.72f, u * u), H * (0.55f + 0.45f * Mathf.Sin(u * Mathf.PI * 0.5f))); }
                    float v = (t - 0.7f) / 0.3f;
                    return new Vector2(R * 0.72f * (1f - v), H - dish * Mathf.Sin(v * Mathf.PI * 0.5f));
                }
                // the body, its colour that of the seams between the plates
                var o = foot - Vector3.up * 0.25f * H / dome;
                UWLathe(b, o, close ? 40 : 18, close ? 16 : 8, Prof, (a, t) => 0f,
                    (a, t, y) => buff * (pitted ? 0.3f : 0.62f) * Mathf.Lerp(0.8f, 1f, Mathf.Clamp01(t * 2f)));
                // the plates: a low, four-sided diamond round each point of a sunflower (Vogel)
                // spiral, so they fall into crossing spiral rows and shrink toward the centre; the
                // spiral runs on past the rim and down the sides
                int seeds = close ? 420 : 70, total = (int)(seeds * (pitted ? 1.3f : 0.97f)); // pitted: the plates run on down the sides
                float spacing = Mathf.Sqrt(Mathf.PI / seeds) * R;
                float TopT(float rho) // the profile's t whose radius is rho × R, on the top (0.45..1, radius falling)
                {
                    float lo = 0.45f, hi = 1f;
                    for (int it = 0; it < 14; it++) { float mid = (lo + hi) * 0.5f; if (Prof(mid).x / R > rho) lo = mid; else hi = mid; }
                    return (lo + hi) * 0.5f;
                }
                for (int i = 0; i < total; i++)
                {
                    float rho = Mathf.Sqrt((i + 0.5f) / seeds), a = i * 2.39996f;
                    float t = rho <= 1f ? TopT(rho) : Mathf.Max(0.08f, 0.45f - (rho - 1f) * 3f);
                    var pr = Prof(t);
                    var tan2 = Prof(Mathf.Min(t + 0.01f, 1f)) - Prof(Mathf.Max(t - 0.01f, 0f));
                    var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var along = (outward * tan2.x + Vector3.up * tan2.y).normalized;      // up the profile
                    var round = new Vector3(-outward.z, 0f, outward.x);                    // round the body
                    var nrm = Vector3.Cross(round, along).normalized;
                    if (Vector3.Dot(nrm, outward * 0.3f + Vector3.up) < 0f) nrm = -nrm;
                    var p = o + outward * pr.x + Vector3.up * pr.y;
                    // on the top the plates are spaced evenly as seen from above, so stretch them up the slope
                    float slope = rho <= 1f ? 1f / Mathf.Max(0.6f, Mathf.Abs(nrm.y)) : 0.8f;
                    if (rho > 0.97f) p -= nrm * spacing * 0.15f; // round the shoulder: tucked in, not sticking out
                    float dr = spacing * (pitted ? 0.55f : 0.62f) * slope, dt = spacing * (pitted ? 0.55f : 0.62f), h = spacing * (pitted ? 0.2f : 0.12f);
                    var col = buff * Range(rng, 0.9f, 1.1f) * (0.92f + 0.16f * Mathf.PerlinNoise(seed + outward.x * rho * 3f, outward.z * rho * 3f));
                    int top = b.AddVertex(p + nrm * h, nrm, col * 1.05f);
                    var corners = new[] { p + along * dr, p + round * dt, p - along * dr, p - round * dt };
                    var cn = new[] { (nrm + along * 0.6f).normalized, (nrm + round * 0.6f).normalized, (nrm - along * 0.6f).normalized, (nrm - round * 0.6f).normalized };
                    var ci = new int[4];
                    for (int q = 0; q < 4; q++) ci[q] = b.AddVertex(corners[q], cn[q], col * 0.88f);
                    for (int q = 0; q < 4; q++) b.AddSharedTri(top, ci[q], ci[(q + 1) % 4], p - nrm * spacing);
                }
            }
        }

        // Caulerpa: a single giant cell drawn as a creeping green runner (stolon) wandering over the
        // sand, tufts of pale root-like rhizoids under it, and upright fronds rising every few cm.
        // The fronds are the species': C. taxifolia's flat feathers (a midrib with two rows of
        // curved, upturned pinnules, like a yew shoot), the sea grapes' (C. racemosa,
        // C. lentillifera) stalks crowded with glossy green beads, or C. prolifera's plain,
        // stalked straps. A clump shows one kind; bright grass-green.
        static void UWCaulerpa(Builder b, System.Random rng, Vector3 root, float s, Color c, int only = -1)
        {
            bool close = UWCloseUp;
            var green = Color.Lerp(c, only == 1 ? new Color(0.55f, 0.75f, 0.32f) : new Color(0.3f, 0.66f, 0.22f), 0.35f);
            double roll = rng.NextDouble();
            int kind = only >= 0 ? only : roll < 0.5 ? 0 : roll < 0.8 ? 1 : 2; // 0 feather (C. taxifolia), 1 grapes (C. racemosa), 2 strap
            float a0 = Range(rng, 0f, 6.3f), len = s * Range(rng, 2f, 2.8f);
            var run = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var side = new Vector3(-run.z, 0f, run.x);
            var start = root - run * len * 0.5f + Jitter(rng, 0.2f * s);
            float wave = Range(rng, 1f, 2f), ph = Range(rng, 0f, 6.3f);
            int nodes = close ? 16 : 7;
            var path = new List<Vector3>();
            var radii = new List<float>();
            for (int k = 0; k <= nodes; k++)
            {
                float t = k / (float)nodes;
                path.Add(start + run * len * t + side * Mathf.Sin(t * wave * Mathf.PI + ph) * len * 0.15f + Vector3.up * 0.025f * s);
                radii.Add(0.018f * s);
            }
            SmoothTube(b, path, radii, Gradient(green * 0.8f, green * 0.85f, path.Count), true, close ? 6 : 3); // the runner
            int fronds = only == 1 ? (close ? rng.Next(9, 12) : rng.Next(5, 7)) : only == 0 ? (close ? rng.Next(15, 19) : rng.Next(6, 9)) // sea grapes: fewer, heavier stalks; killer alga: a crowded meadow
                       : close ? rng.Next(11, 15) : rng.Next(5, 7);
            for (int f = 0; f < fronds; f++)
            {
                float t = (f + Range(rng, 0.2f, 0.8f)) / fronds;
                int k = Mathf.Clamp(Mathf.RoundToInt(t * nodes), 0, nodes);
                var at = path[k];
                if (close) // rhizoids: a pale tuft under the runner
                    for (int q = 0; q < 3; q++)
                        UWThread(b, rng, at, (Random3(rng) * 0.6f - Vector3.up * 0.3f + side * Range(rng, -1f, 1f)).normalized, 0.15f * s, 0.008f * s,
                                 new Color(0.85f, 0.85f, 0.75f), new Color(0.75f, 0.72f, 0.6f), 2, 0.5f);
                float H = s * Range(rng, 0.7f, 1.2f) * (only == 0 ? 1.5f : 1f); // C. taxifolia's fronds stand 5-60 cm
                var up = (Vector3.up + side * Range(rng, -0.25f, 0.25f) + run * Range(rng, -0.2f, 0.2f)).normalized;
                if (!close) up = (up + side * (rng.NextDouble() < 0.5 ? -1f : 1f) * Range(rng, 0.5f, 0.9f)).normalized; // on the map the fronds lean and sway, so they show from above
                var spine = Spine(rng, at, up, H, close ? 6 : 4, side * Range(rng, -0.3f, 0.3f), 0.1f);
                var col = Shade(rng, green, 0.08f);
                var face = Vector3.Cross(up, Vector3.up).sqrMagnitude > 1e-4f ? Vector3.Cross(up, Vector3.up).normalized : side;
                if (Random3(rng).x > 0f) face = Quaternion.AngleAxis(Range(rng, -60f, 60f), Vector3.up) * side; // fronds face different ways
                switch (kind)
                {
                    case 0: // feather: a midrib with two rows of upturned pinnules
                        AddStem(b, spine, 0.016f * s, 0.008f * s, col * 0.85f, col);
                        if (close)
                        {
                            int pairs = 18;
                            for (int q = 2; q < pairs; q++)
                            {
                                float u = q / (float)pairs;
                                int si = Mathf.Min((int)(u * (spine.Length - 1)), spine.Length - 2);
                                var p = Vector3.Lerp(spine[si], spine[si + 1], u * (spine.Length - 1) - si);
                                var tan = (spine[si + 1] - spine[si]).normalized;
                                float pl = H * 0.13f * Mathf.Min(1f, (1f - u) * 4f + 0.25f); // even, shortening only near the tip
                                for (int sgn = -1; sgn <= 1; sgn += 2)
                                {
                                    var d = (face * sgn + tan * 0.7f).normalized;
                                    var pin = Spine(rng, p, d, pl, 2, tan * 0.4f, 0.05f);
                                    AddBlade(b, pin, Halves(pin, Vector3.Cross(d, face).normalized, 0f, x => 0.03f * s * (1f - 0.6f * x)), col, col * 1.1f, BladeUnder, 2);
                                }
                            }
                        }
                        else // the far version: the feather as one comb-edged blade
                            AddBlade(b, spine, Halves(spine, face, 0f, x => H * 0.13f * Mathf.Sin(Mathf.Clamp01(x * 1.2f) * Mathf.PI * 0.85f + 0.2f) * (0.7f + 0.3f * Mathf.Abs(Mathf.Sin(x * 30f)))),
                                     col, col * 1.1f, BladeUnder, 3);
                        break;
                    case 1: // sea grapes: a stalk crowded with glossy beads
                        AddStem(b, spine, 0.016f * s, 0.01f * s, col * 0.85f, col);
                        int beads = only == 1 ? (close ? 15 : 5) : close ? 26 : 8;
                        for (int q = 0; q < beads; q++)
                        {
                            float u = Mathf.Lerp(0.2f, 1f, q / (beads - 1f));
                            int si = Mathf.Min((int)(u * (spine.Length - 1)), spine.Length - 2);
                            var p = Vector3.Lerp(spine[si], spine[si + 1], u * (spine.Length - 1) - si);
                            var d = Quaternion.AngleAxis(q * 137.5f, (spine[si + 1] - spine[si]).normalized) * face;
                            float br = s * (close ? 0.045f : 0.06f) * (only == 1 ? 1.35f : 1f); // sea grapes: crowded beads 2-6 mm on a 2-5 cm stalk
                            Bead(b, p + d * br * 1.1f, Vector3.one * br, Color.Lerp(col, Color.white, 0.12f) * Range(rng, 0.95f, 1.1f), d, close ? 1 : 0);
                        }
                        break;
                    default: // a plain, stalked strap, wavy-edged
                        AddBlade(b, spine, Halves(spine, face, Range(rng, 0f, 0.5f), x => x < 0.2f ? 0.012f * s : H * 0.13f * Mathf.Sin(Mathf.Clamp01((x - 0.2f) / 0.8f) * Mathf.PI * 0.85f + 0.25f)),
                                 col, col * 1.1f, BladeUnder, 3, close ? 0.15f : 0f, 3f);
                        break;
                }
            }
        }

        // A kelp blade from `at` along `dir`, dragged by the current `flow`: lance-shaped, its
        // surface wrinkled across (ruffle) and its margin finely toothed on a close-up; `len` long,
        // `w` its widest half-width, at `waist` (0..1) of its length
        static void UWKelpBlade(Builder b, System.Random rng, Vector3 at, Vector3 dir, Vector3 flow, float len, float w, Color col,
                                bool close, float waist = 0.35f, float droop = 0.5f, float ruffle = 0.35f, int segs = 0)
        {
            int n = segs > 0 ? segs : close ? 7 : 4;
            var spine = Spine(rng, at, dir, len, n, flow * 0.9f - Vector3.up * droop, 0.25f);
            var across = Vector3.Cross(dir, flow);
            if (across.sqrMagnitude < 1e-6f) across = Vector3.Cross(dir, Vector3.right);
            float teeth = Range(rng, 20f, 30f);
            AddBlade(b, spine, Halves(spine, across.normalized, Range(rng, -0.9f, 0.9f), t =>
                     {
                         float f = t < waist ? Mathf.Sin(t / waist * Mathf.PI * 0.5f) : Mathf.Cos((t - waist) / (1f - waist) * Mathf.PI * 0.5f);
                         float tooth = close ? 1f - 0.08f * Mathf.Abs(Mathf.Sin(t * teeth)) : 1f;
                         return w * Mathf.Max(0.08f, f) * tooth;
                     }),
                     t => Color.Lerp(col * 0.88f, col * 1.12f, t), BladeUnder, close ? 4 : 2, close ? ruffle : 0f, close ? 5f : 2f, 0.05f, Range(rng, 0f, 6.3f));
        }

        // Giant kelp (Macrocystis pyrifera): a cone of branched haptera on the rock, from which
        // several long, slender stipes rise side by side, each set all the way up with wrinkled,
        // toothed, lance-shaped golden-brown blades on one side, every blade on a small gas bulb
        // (pneumatocyst); the upper stipes turn over with the current into a trailing canopy.
        static void UWGiantKelp(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 8f * s;
            var gold = Color.Lerp(c, new Color(0.66f, 0.52f, 0.2f), 0.3f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var side = new Vector3(-flow.z, 0f, flow.x);
            // the holdfast: a low cone of many branched, root-like haptera
            Bead(b, root + Vector3.up * 0.025f * h, new Vector3(0.05f, 0.035f, 0.05f) * h, gold * 0.5f, Vector3.up, close ? 1 : 0);
            for (int k = close ? 14 : 6; k > 0; k--)
            {
                float q = Range(rng, 0f, 6.3f);
                var d = new Vector3(Mathf.Cos(q), Range(rng, -0.9f, -0.4f), Mathf.Sin(q));
                var top = root + Vector3.up * Range(rng, 0.02f, 0.05f) * h;
                var hap = Spine(rng, top, d, 0.07f * h, close ? 4 : 2, Vector3.down * 0.5f, 0.4f);
                hap[hap.Length - 1].y = Mathf.Max(hap[hap.Length - 1].y, root.y - 0.005f * h);
                AddStem(b, hap, 0.008f * h, 0.004f * h, gold * 0.45f, gold * 0.5f);
            }
            int fronds = close ? rng.Next(4, 7) : rng.Next(2, 4);
            for (int f = 0; f < fronds; f++)
            {
                // the stipe: up, then over into the current along the top
                float H = h * Range(rng, 0.75f, 1.05f), over = h * Range(rng, 0.25f, 0.45f), bendAt = Range(rng, 0.65f, 0.8f);
                var lean = side * Range(rng, -0.12f, 0.12f) + flow * Range(rng, 0f, 0.1f);
                int segs = close ? 20 : 10;
                var pts = new Vector3[segs + 1];
                var foot = root + Vector3.up * 0.04f * h + Jitter(rng, 0.02f * h);
                float wob = Range(rng, 0f, 6.3f);
                for (int k = 0; k <= segs; k++)
                {
                    float t = k / (float)segs;
                    float up = t < bendAt ? t / bendAt : 1f;
                    float along = t < bendAt ? 0f : (t - bendAt) / (1f - bendAt);
                    pts[k] = foot + Vector3.up * (H * (up * 0.9f + 0.1f * Mathf.Sin(along * 1.6f))) + lean * H * up
                           + flow * (over * along * along * 0.4f + over * along * 0.6f + H * 0.08f * up * up)
                           + side * Mathf.Sin(t * 5f + wob) * 0.015f * h;
                }
                AddStem(b, pts, 0.004f * h, 0.0026f * h, gold * 0.6f, gold * 0.8f); // thinner stipe
                // the blades, one per node above the lowest, mostly on one side, the youngest short at the tip
                float sideSign = rng.NextDouble() < 0.5 ? -1f : 1f;
                int blades = close ? 16 : 7;
                for (int k = 0; k < blades; k++)
                {
                    float t = Mathf.Lerp(0.08f, 0.97f, (k + Range(rng, 0.2f, 0.8f)) / blades);
                    float fi = t * segs;
                    int i0 = Mathf.Min((int)fi, segs - 1);
                    var p = Vector3.Lerp(pts[i0], pts[i0 + 1], fi - i0);
                    var tan = (pts[i0 + 1] - pts[i0]).normalized;
                    var out1 = Vector3.Cross(tan, flow);
                    if (out1.sqrMagnitude < 1e-4f) out1 = side;
                    out1 = out1.normalized * (rng.NextDouble() < 0.8 ? sideSign : -sideSign);
                    var bulb = p + out1 * 0.008f * h;
                    float youth = Mathf.Clamp01((1f - t) * 6f); // blades at the growing tip are small
                    Bead(b, bulb, new Vector3(0.007f, 0.011f, 0.007f) * h * Mathf.Lerp(0.6f, 1f, youth), gold * 1.15f, tan + out1, 0); // (small and mostly behind the blades: an icosahedron is enough)
                    var dir = (out1 * 0.7f + tan * 0.6f + flow * 0.5f).normalized;
                    // half the old blade, not cut down to a strictly real-world share of h
                    UWKelpBlade(b, rng, bulb, dir, flow, h * Range(rng, 0.085f, 0.12f) * Mathf.Lerp(0.35f, 1f, youth),
                                h * Range(rng, 0.011f, 0.015f), Shade(rng, gold, 0.08f), close);
                }
            }
        }

        // Seagrass patch: shoots along a buried rhizome, each a flat fan of strap leaves rising
        // from a sheath, the leaves of a shoot of different ages (the outer ones longest, oldest,
        // their tips browned and crusted with epiphytes), all combed one way by the current.
        //   kind 0 Posidonia oceanica: tall (to ~1 m) 1 cm ribbons, 5-8 a shoot, from a stout
        //          shoot wrapped in the brown fibrous remains of old sheaths; dense, bright green
        //   kind 1 Zostera marina: long, narrow (3-8 mm), limp ribbons, 3-6 a shoot, lying over
        //   kind 2 Thalassia testudinum: shorter (~30 cm), stiff, upright straps ~1 cm wide with
        //          rounded tips, 2-5 a shoot, on a thick rhizome
        static void UWSeagrass(Builder b, System.Random rng, Vector3 root, float s, Color c, int kind)
        {
            bool close = UWCloseUp;
            float h = s * (kind == 0 ? 2.4f : kind == 1 ? 2.1f : 1.6f);
            var green = Color.Lerp(c, kind == 1 ? new Color(0.3f, 0.55f, 0.2f) : new Color(0.38f, 0.62f, 0.22f), 0.3f);
            var brown = new Color(0.45f, 0.36f, 0.2f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var run = Quaternion.AngleAxis(Range(rng, -50f, 50f), Vector3.up) * new Vector3(-flow.z, 0f, flow.x);
            int shoots = close ? rng.Next(7, 10) : kind == 0 ? rng.Next(4, 6) : kind == 1 ? rng.Next(5, 7) : rng.Next(6, 9); // the small ones in more shoots
            float spread = h * (kind == 2 ? 0.55f : 0.45f);
            // the rhizome: a creeping, rooted runner just at the surface of the sand (seen on a close-up)
            if (close)
            {
                var rz = new List<Vector3>();
                var rr = new List<float>();
                for (int k = 0; k <= 8; k++)
                {
                    float t = k / 8f;
                    rz.Add(root + run * (t - 0.5f) * spread * 2.2f + flow * Mathf.Sin(t * 5f) * 0.04f * h + Vector3.up * 0.005f * h);
                    rr.Add((kind == 1 ? 0.006f : 0.011f) * h);
                }
                SmoothTube(b, rz, rr, Gradient(brown * 0.9f, brown * 1.1f, rz.Count), true, 5);
            }
            for (int i = 0; i < shoots; i++)
            {
                var foot = root + run * Range(rng, -1f, 1f) * spread + flow * Range(rng, -0.25f, 0.25f) * spread;
                var fan = Quaternion.AngleAxis(Range(rng, -35f, 35f), Vector3.up) * flow; // leaves of a shoot fan out in one plane, across this
                var across = Vector3.Cross(Vector3.up, fan).normalized;
                int leaves = kind == 0 ? rng.Next(5, 8) : kind == 1 ? rng.Next(3, 6) : rng.Next(2, 5);
                if (!close && kind != 2) leaves = Mathf.Max(2, leaves - 1);
                float sheathH = h * (kind == 0 ? 0.1f : kind == 1 ? 0.07f : 0.05f);
                // the sheath (Posidonia: a shaggy brown collar of old sheath fibres)
                Bead(b, foot + Vector3.up * sheathH * 0.5f, new Vector3(kind == 0 ? 0.03f : 0.016f, 0.5f * sheathH / h, kind == 0 ? 0.022f : 0.012f) * h,
                     kind == 0 ? brown * 0.8f : Color.Lerp(green, brown, 0.4f), Vector3.up, close ? 1 : 0);
                var top = foot + Vector3.up * sheathH;
                float shootLen = h * Range(rng, 0.7f, 1.15f);
                for (int k = 0; k < leaves; k++)
                {
                    float age = leaves == 1 ? 0.5f : k / (leaves - 1f); // 0 youngest (inner), 1 oldest (outer)
                    float offs = (k - (leaves - 1) * 0.5f) / Mathf.Max(1f, leaves - 1f);
                    float len = shootLen * Mathf.Lerp(0.45f, 1f, Mathf.Sqrt(age)) * Range(rng, 0.85f, 1.1f);
                    float w = h * (kind == 1 ? 0.011f : 0.02f) * Range(rng, 0.9f, 1.1f) * (close ? 1f : 1.6f); // a map leaf is drawn wider, or it vanishes
                    float stiff = kind == 2 ? 0.25f : kind == 0 ? 0.6f : 1f; // how far it lies over with the flow
                    var d = (Vector3.up + across * offs * 0.35f + fan * Range(rng, 0f, 0.2f)).normalized;
                    var bend = fan * stiff * Range(rng, 0.9f, 1.6f) - Vector3.up * stiff * 0.5f + Random3(rng) * 0.2f;
                    var spine = Spine(rng, top + across * offs * w * 0.8f, d, len, close ? 8 : 5, bend, 0.12f);
                    var leafC = Shade(rng, green, 0.08f) * Mathf.Lerp(1.12f, 0.92f, age);
                    float tipBrown = kind == 2 ? 0.25f * age : 0.55f * age; // old leaves brown and crusted toward the tip
                    float bluntTip = kind == 2 ? 0.92f : 0.97f;
                    AddBlade(b, spine, Halves(spine, across, Range(rng, -0.6f, 0.6f) * (kind == 2 ? 0.4f : 1f),
                                              t => w * (t < bluntTip ? 1f : Mathf.Sqrt(Mathf.Max(0f, 1f - (t - bluntTip) / (1f - bluntTip))))),
                             t => Color.Lerp(leafC, brown * 1.1f, Mathf.Clamp01((t - 1f + tipBrown) / Mathf.Max(0.01f, tipBrown)) * 0.85f),
                             BladeUnder, close ? 3 : 2, close ? 0.05f : 0f, 2f, close ? 0.08f : 0f);
                }
            }
        }

        // Sargassum: a small disc holdfast and a short stalk, then one or two long, wiry main axes
        // set alternately with side branches; along these, narrow lance-shaped, toothed leaves with
        // a midrib and, on short stalks in their axils, clusters of small round air bladders like
        // berries. Golden to olive brown, the whole plant buoyed upright and swaying.
        static void UWSargassum(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 6.5f * s;
            var gold = Color.Lerp(c, new Color(0.62f, 0.46f, 0.18f), 0.35f);
            var berry = Color.Lerp(gold, new Color(0.8f, 0.6f, 0.25f), 0.4f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            Bead(b, root + Vector3.up * 0.01f * h, new Vector3(0.035f, 0.012f, 0.035f) * h, gold * 0.5f, Vector3.up, close ? 1 : 0); // the holdfast disc
            int axes = rng.Next(2, 4);
            for (int ax = 0; ax < axes; ax++)
            {
                float H = h * Range(rng, 0.75f, 1.05f);
                var axis = Spine(rng, root + Vector3.up * 0.01f * h, (Vector3.up + Random3(rng) * 0.25f + flow * 0.15f).normalized, H,
                                 close ? 12 : 6, flow * Range(rng, 0.3f, 0.7f), 0.25f);
                AddStem(b, axis, 0.009f * h, 0.005f * h, gold * 0.6f, gold * 0.75f);
                int laterals = close ? rng.Next(7, 10) : rng.Next(3, 5);
                for (int k = 0; k < laterals; k++)
                {
                    float t = Mathf.Lerp(0.12f, 0.95f, (k + Range(rng, 0.2f, 0.8f)) / laterals);
                    float fi = t * (axis.Length - 1);
                    int i0 = Mathf.Min((int)fi, axis.Length - 2);
                    var p = Vector3.Lerp(axis[i0], axis[i0 + 1], fi - i0);
                    var tan = (axis[i0 + 1] - axis[i0]).normalized;
                    var radial = Quaternion.AngleAxis(k * 150f + Range(rng, -20f, 20f), tan) * Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                    float L = h * Range(rng, 0.25f, 0.38f) * Mathf.Lerp(1f, 0.5f, t);
                    var lat = Spine(rng, p, (radial + tan * 0.9f).normalized, L, close ? 4 : 2, tan * 0.4f, 0.3f);
                    AddStem(b, lat, 0.0045f * h, 0.003f * h, gold * 0.65f, gold * 0.75f);
                    int leaves = close ? 4 : 3;
                    for (int q = 0; q < leaves; q++)
                    {
                        float u = (q + 0.6f) / leaves;
                        float fj = u * (lat.Length - 1);
                        int j0 = Mathf.Min((int)fj, lat.Length - 2);
                        var lp = Vector3.Lerp(lat[j0], lat[j0 + 1], fj - j0);
                        var lt = (lat[j0 + 1] - lat[j0]).normalized;
                        var off = Quaternion.AngleAxis(q * 137f + Range(rng, -25f, 25f), lt) * Vector3.Cross(lt, radial).normalized;
                        if (off.sqrMagnitude < 1e-4f) off = radial;
                        // the leaf: narrow, lance-shaped, toothed
                        var ld = (off + lt * 0.8f).normalized;
                        float ll = h * Range(rng, 0.09f, 0.13f), lw = h * (close ? 0.014f : 0.022f);
                        var leaf = Spine(rng, lp, ld, ll, close ? 5 : 3, Random3(rng) * 0.3f + tan * 0.2f, 0.15f);
                        float teeth = Range(rng, 14f, 20f);
                        AddBlade(b, leaf, Halves(leaf, Vector3.Cross(ld, off).normalized, Range(rng, -0.5f, 0.5f),
                                 x => lw * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.05f, x), 0.7f)) * (close ? 1f - 0.25f * Mathf.Abs(Mathf.Sin(x * teeth)) : 1f)),
                                 Shade(rng, gold, 0.08f) * 0.95f, gold * 1.1f, BladeUnder, close ? 3 : 2, 0f, 2f, close ? 0.1f : 0f);
                        // the bladders: a few small round berries on short stalks beside the leaf
                        int berries = close ? rng.Next(1, 3) : (q % 2 == 0 ? 1 : 0);
                        for (int r = 0; r < berries; r++)
                        {
                            var bd = (-off * 0.6f + lt * 0.6f + Random3(rng) * 0.5f).normalized;
                            var bp = lp + bd * 0.022f * h;
                            Bead(b, bp + bd * 0.008f * h, Vector3.one * h * (close ? 0.012f : 0.02f), Shade(rng, berry, 0.07f), bd, close ? 1 : 0);
                        }
                    }
                }
            }
        }

        // A kelp's branched holdfast: a dome of claw-like haptera gripping the rock
        static void UWHaptera(Builder b, System.Random rng, Vector3 root, float r, Color col, bool close)
        {
            Bead(b, root + Vector3.up * 0.35f * r, new Vector3(0.55f, 0.45f, 0.55f) * r, col, Vector3.up, close ? 1 : 0);
            for (int k = close ? 10 : 5; k > 0; k--)
            {
                float q = Range(rng, 0f, 6.3f);
                var d = new Vector3(Mathf.Cos(q), Range(rng, -1.1f, -0.5f), Mathf.Sin(q));
                var hap = Spine(rng, root + Vector3.up * Range(rng, 0.4f, 0.8f) * r, d, r * Range(rng, 1f, 1.5f), close ? 3 : 2, Vector3.down * 0.6f, 0.3f);
                hap[hap.Length - 1].y = Mathf.Max(hap[hap.Length - 1].y, root.y);
                AddStem(b, hap, 0.14f * r, 0.08f * r, col * 0.9f, col);
            }
        }

        // Oarweed (Laminaria digitata): a branched holdfast; a smooth, stiff, oval stipe about as
        // long as the blade; a broad, glossy, leathery blade, palm-shaped at its base and split into
        // many strap-like fingers that stream with the current. Dark olive to chestnut brown.
        static void UWOarweed(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 6f * s;
            var brown = Color.Lerp(c, new Color(0.5f, 0.36f, 0.14f), 0.3f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = root + Jitter(rng, 0.1f * h);
                UWHaptera(b, rng, foot, 0.05f * h, brown * 0.55f, close);
                var stipe = Spine(rng, foot + Vector3.up * 0.04f * h, (Vector3.up + Random3(rng) * 0.15f).normalized, h * Range(rng, 0.3f, 0.42f), close ? 6 : 3, flow * 0.2f, 0.05f);
                AddStem(b, stipe, 0.022f * h, 0.015f * h, brown * 0.6f, brown * 0.75f);
                var top = stipe[stipe.Length - 1];
                var tan = (top - stipe[stipe.Length - 2]).normalized;
                var across = Vector3.Cross(tan, flow);
                across = across.sqrMagnitude > 1e-4f ? across.normalized : Vector3.right;
                var down = (tan + flow * 0.9f).normalized; // the blade lies over with the current
                // the palm: the undivided base of the blade
                float palm = h * Range(rng, 0.14f, 0.2f), pw = h * 0.2f;
                var pSpine = Spine(rng, top, down, palm, close ? 4 : 2, flow * 0.3f, 0.05f);
                AddBlade(b, pSpine, Halves(pSpine, across, 0f, t => Mathf.Lerp(0.02f * h, pw, Mathf.Sqrt(t))), brown * 0.85f, brown, BladeUnder, close ? 5 : 3, 0f, 1f, -0.15f);
                var palmTop = pSpine[pSpine.Length - 1];
                var pd = (palmTop - pSpine[pSpine.Length - 2]).normalized;
                int n = close ? rng.Next(7, 10) : rng.Next(5, 7);
                for (int k = 0; k < n; k++) // the fingers, side by side across the palm's top edge, spreading a little
                {
                    float f = (k + 0.5f) / n - 0.5f;
                    var start = palmTop + across * f * 2f * pw * 0.95f;
                    var d = (pd + across * f * 0.8f + Random3(rng) * 0.08f).normalized;
                    float len = h * Range(rng, 0.65f, 0.9f) * (1f - 0.35f * Mathf.Abs(f) * 2f);
                    float w = pw / n * Range(rng, 1.5f, 1.9f); // broad straps that touch and overlap, as in the real blade
                    var fs = Spine(rng, start, d, len, close ? 8 : 4, flow * Range(rng, 0.4f, 0.9f) - Vector3.up * 0.5f + Random3(rng) * 0.25f, 0.2f);
                    AddBlade(b, fs, Halves(fs, across, Range(rng, -0.35f, 0.35f), t => w * (t < 0.85f ? 1f : Mathf.Sqrt(Mathf.Max(0.05f, (1f - t) / 0.15f)))),
                             t => Color.Lerp(brown * 0.95f, brown * 1.15f, t), BladeUnder, close ? 3 : 2, close ? 0.2f : 0f, 2.5f, 0f, Range(rng, 0f, 6.3f));
                }
            }
        }

        // Bull kelp (Nereocystis luetkeana): a small holdfast and a single, very long, whip-like
        // stipe, thin below and swelling into a hollow tube that ends in one round gas float; from
        // the float sprout two bunches of long, thin ribbon blades that stream away with the
        // current at the surface. Golden to olive brown.
        static void UWBullKelp(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 7f * s;
            var brown = Color.Lerp(c, new Color(0.6f, 0.46f, 0.18f), 0.3f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var side = new Vector3(-flow.z, 0f, flow.x);
            UWHaptera(b, rng, root, 0.035f * h, brown * 0.5f, close);
            float H = h * Range(rng, 0.8f, 1f);
            // the stipe: rising and leaning a little downstream, the top swinging over with the drag
            int segs = close ? 16 : 8;
            var pts = new List<Vector3>();
            var radii = new List<float>();
            float wob = Range(rng, 0f, 6.3f);
            for (int k = 0; k <= segs; k++)
            {
                float t = k / (float)segs;
                pts.Add(root + Vector3.up * (0.03f * h + H * t) + flow * H * 0.25f * t * t + side * Mathf.Sin(t * 4f + wob) * 0.02f * h);
                radii.Add(h * Mathf.Lerp(0.005f, 0.014f, t * t * t)); // whip-thin below, swelling toward the float
            }
            SmoothTube(b, pts, radii, Gradient(brown * 0.6f, brown * 0.85f, pts.Count), false, close ? 8 : 5);
            var top = pts[pts.Count - 1];
            float fr = 0.035f * h;
            var floatC = top + (pts[segs] - pts[segs - 1]).normalized * fr * 0.8f;
            Bead(b, floatC, new Vector3(1f, 1.15f, 1f) * fr, brown * 1.05f, (pts[segs] - pts[segs - 1]).normalized, close ? 2 : 1); // the float
            int blades = close ? rng.Next(14, 20) : rng.Next(6, 9);
            for (int k = 0; k < blades; k++)
            {
                float sgn = k % 2 == 0 ? 1f : -1f; // two bunches, one each side of the float
                var start = floatC + side * sgn * fr * 0.6f + Vector3.up * fr * 0.3f;
                var d = (flow + side * sgn * Range(rng, 0.1f, 0.5f) + Vector3.up * Range(rng, -0.1f, 0.3f)).normalized;
                float len = h * Range(rng, 0.4f, 0.65f), w = h * Range(rng, 0.016f, 0.024f) * (close ? 1f : 1.4f);
                var bs = Spine(rng, start, d, len, close ? 10 : 5, flow * 0.6f - Vector3.up * Range(rng, 0.2f, 0.8f) + side * sgn * Range(rng, 0f, 0.4f), 0.35f);
                AddBlade(b, bs, Halves(bs, Vector3.Cross(d, Vector3.up).sqrMagnitude > 1e-4f ? Vector3.Cross(d, Vector3.up).normalized : side, Range(rng, -1.5f, 1.5f),
                                       t => w * Mathf.Lerp(0.3f, 1f, Mathf.Min(1f, t * 5f)) * (1f - 0.7f * t * t)),
                         t => Color.Lerp(brown * 0.95f, brown * 1.15f, t), BladeUnder, close ? 3 : 2, close ? 0.4f : 0f, 4f, 0f, Range(rng, 0f, 6.3f));
            }
        }

        static readonly Color UWPetalBack = new(0.92f, 0.92f, 0.92f); // a petal is nearly as bright on its back

        // A flat leaf lying at the water surface (or a lotus pad held above it): a disc of radius R
        // round `centre`, `notch` cutting a slit to the centre (water lily) or none, `cup` lifting the
        // rim (+) or the centre (-), `wave` ruffling the edge; stalk joining from below at the centre
        static void UWPad(Builder b, System.Random rng, Vector3 centre, float R, Color col, int nu, int nv, float cup, float wave, float ellipse = 1f, float turn = 0f)
        {
            float ph = Range(rng, 0f, 6.3f), waves = rng.Next(5, 9);
            var rot = Quaternion.AngleAxis(turn * Mathf.Rad2Deg, Vector3.up);
            var P = new Vector3[nu, nv];
            var C = new Color[nu, nv];
            for (int i = 0; i < nu; i++)
            {
                float a = i * Mathf.PI * 2f / nu;
                for (int j = 0; j < nv; j++)
                {
                    float t = j / (nv - 1f), r = R * t;
                    float y = cup * R * t * t + wave * R * t * t * t * Mathf.Sin(a * waves + ph);
                    P[i, j] = centre + rot * new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r * ellipse);
                    float vein = 1f - 0.06f * Mathf.Pow(Mathf.Abs(Mathf.Sin(a * 11f)), 8f) * t; // radiating veins
                    C[i, j] = col * Mathf.Lerp(1.08f, 0.94f, t) * vein;
                }
            }
            // both faces: the top, then the same grid wound the other way, a little darker
            UWGrid(b, P, C, true, -1f);
            var C2 = new Color[nu, nv];
            for (int i = 0; i < nu; i++) for (int j = 0; j < nv; j++) { C2[i, j] = C[i, j] * 0.8f; C2[i, j].a = 1f; }
            UWGrid(b, P, C2, true, 1f);
        }

        // Pondweed (Potamogeton; drawn after the floating-leaved kinds such as P. natans): slender,
        // little-branched stems rising from a creeping rhizome in the mud, set with translucent,
        // narrow, lance-shaped submerged leaves; at the surface, oval leathery floating leaves on
        // long stalks, and above them a short, dense spike of small greenish flowers.
        static void UWPondweed(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 3f * s;
            var green = Color.Lerp(c, new Color(0.45f, 0.62f, 0.25f), 0.3f);
            var sub = Color.Lerp(green, new Color(0.62f, 0.6f, 0.3f), 0.35f); // submerged leaves: paler, bronzy
            var pad = Color.Lerp(green, new Color(0.3f, 0.48f, 0.2f), 0.4f);
            int stems = close ? rng.Next(3, 5) : rng.Next(2, 4);
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Jitter(rng, 0.15f * h);
                float H = h * Range(rng, 0.85f, 1.05f);
                var stem = Spine(rng, foot, (Vector3.up + Random3(rng) * 0.15f).normalized, H, close ? 8 : 4, Random3(rng) * 0.4f, 0.25f);
                AddStem(b, stem, 0.008f * h, 0.006f * h, green * 0.75f, green * 0.85f);
                // submerged leaves, alternate, narrow and lance-shaped
                int subs = close ? 6 : 3;
                for (int k = 0; k < subs; k++)
                {
                    float t = (k + 0.6f) / (subs + 1f);
                    float fi = t * (stem.Length - 1);
                    int i0 = Mathf.Min((int)fi, stem.Length - 2);
                    var p = Vector3.Lerp(stem[i0], stem[i0 + 1], fi - i0);
                    var tan = (stem[i0 + 1] - stem[i0]).normalized;
                    var out1 = Quaternion.AngleAxis(k * 180f + Range(rng, -30f, 30f), tan) * Vector3.Cross(tan, Vector3.right).normalized;
                    var d = (out1 + tan * 0.7f).normalized;
                    float L = h * Range(rng, 0.15f, 0.22f), w = h * (close ? 0.016f : 0.024f);
                    var ls = Spine(rng, p, d, L, close ? 5 : 2, -Vector3.up * 0.4f, 0.1f);
                    AddBlade(b, ls, Halves(ls, Vector3.Cross(d, out1).normalized, Range(rng, -0.4f, 0.4f), x => w * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.04f, x), 0.8f))),
                             sub * 0.9f, sub * 1.1f, BladeUnder, close ? 3 : 2, close ? 0.15f : 0f, 3f, 0.05f);
                }
                // floating leaves at the surface on long stalks, spreading out from the stem top
                var top = stem[stem.Length - 1];
                int pads = close ? rng.Next(3, 6) : rng.Next(2, 4);
                for (int k = 0; k < pads; k++)
                {
                    float a = Range(rng, 0f, 6.3f);
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float R = h * Range(rng, 0.1f, 0.14f);
                    var at = new Vector3(top.x, foot.y + H + 0.02f * h, top.z) + dir * Range(rng, 0.12f, 0.22f) * h;
                    var stalk = new[] { top, Vector3.Lerp(top, at, 0.5f) + Vector3.up * 0.02f * h, at - dir * R * 0.9f };
                    AddStem(b, stalk, 0.004f * h, 0.004f * h, green * 0.8f, green * 0.8f);
                    UWPad(b, rng, at, R, Shade(rng, pad, 0.06f), close ? 14 : 7, close ? 4 : 2, 0.03f, close ? 0.02f : 0f, 0.5f, a);
                }
                // the flower spike, standing just clear of the water
                if (rng.NextDouble() < (close ? 0.8 : 0.5))
                {
                    var sp0 = new Vector3(top.x, foot.y + H, top.z);
                    var sp1 = sp0 + Vector3.up * 0.12f * h;
                    AddLimb(b, top, sp0, 0.005f * h, 0.005f * h, green * 0.8f);
                    AddLimb(b, sp0, sp1, 0.006f * h, 0.006f * h, green * 0.85f);
                    int fl = close ? 12 : 4;
                    for (int q = 0; q < fl; q++)
                    {
                        float u = (q + 0.5f) / fl;
                        var dq = Quaternion.AngleAxis(q * 137f, Vector3.up) * Vector3.right;
                        Bead(b, Vector3.Lerp(sp0 + Vector3.up * 0.04f * h, sp1, u) + dq * 0.009f * h, Vector3.one * 0.011f * h,
                             Color.Lerp(green, new Color(0.55f, 0.45f, 0.3f), 0.4f), dq, 0);
                    }
                }
            }
        }

        // Sacred lotus (Nelumbo nucifera): from a rhizome in the mud, round, unnotched leaves up to
        // ~80 cm wide, held peltately on their stalk (attached at the centre) and dished like a
        // shallow funnel with a wavy rim, some lying on the water, most raised high above it on
        // prickly stalks; taller stalks carry large pink flowers of many broad, cupped petals round
        // a flat-topped yellow-green seed head (which ripens into the brown 'shower-head' pod).
        static void UWLotus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 3f * s;
            var leaf = Color.Lerp(c, new Color(0.44f, 0.62f, 0.5f), 0.5f); // glaucous blue-green in photos
            var pink = new Color(1f, 0.66f, 0.78f); // clear light pink (photos); read mauve when darker
            var pale = new Color(0.98f, 0.88f, 0.9f);
            var pod = new Color(0.8f, 0.78f, 0.35f);
            float tallest = 0f;
            int leaves = close ? rng.Next(4, 6) : rng.Next(7, 11); // on the map a stand is a dense mat of raised leaves
            for (int i = 0; i < leaves; i++)
            {
                var foot = root + Jitter(rng, (close ? 0.15f : 0.3f) * h);
                bool floating = i == 0 && rng.NextDouble() < 0.6;
                float H = floating ? h * 0.55f : h * Range(rng, 0.7f, 1f);
                var dir = (Vector3.up + Random3(rng) * 0.25f).normalized;
                var stalk = Spine(rng, foot, dir, H, close ? 6 : 3, Random3(rng) * 0.3f, 0.1f);
                AddStem(b, stalk, 0.011f * h, 0.009f * h, leaf * 0.7f, leaf * 0.8f);
                float R = h * Range(rng, 0.16f, 0.22f);
                // a raised leaf tilts a little and is dished; a floating one lies flat
                UWPad(b, rng, stalk[stalk.Length - 1], R, Shade(rng, leaf, 0.06f), close ? 32 : 12, close ? 7 : 3,
                      floating ? 0.04f : Range(rng, 0.18f, 0.28f), close ? 0.05f : 0.03f);
                if (close) Bead(b, stalk[stalk.Length - 1] + Vector3.up * 0.004f * h, new Vector3(0.018f, 0.004f, 0.018f) * h, leaf * 1.15f, Vector3.up, 0); // the pale navel
                tallest = Mathf.Max(tallest, stalk[stalk.Length - 1].y - root.y);
            }
            int flowers = close ? rng.Next(1, 3) : rng.Next(1, 3);
            for (int i = 0; i < flowers; i++)
            {
                var foot = root + Jitter(rng, 0.1f * h);
                var top = foot + Vector3.up * (tallest + Range(rng, 0.1f, 0.2f) * h) + Jitter(rng, 0.06f * h);
                AddStem(b, new[] { foot, Vector3.Lerp(foot, top, 0.5f) + Jitter(rng, 0.02f * h), top }, 0.009f * h, 0.008f * h, leaf * 0.7f, leaf * 0.8f);
                float r = h * Range(rng, 0.09f, 0.12f);
                bool bud = rng.NextDouble() < 0.25;
                // the seed head: a flat-topped cone with its seeds sunk in the top
                if (!bud)
                {
                    AddLimb(b, top, top + Vector3.up * 0.3f * r, 0.12f * r, 0.22f * r, pod * 0.85f);
                    Bead(b, top + Vector3.up * 0.3f * r, new Vector3(0.23f, 0.04f, 0.23f) * r, pod, Vector3.up, close ? 1 : 0);
                    if (close)
                        for (int k = 0; k < 16; k++) // the stamens: a golden fringe round the head
                        {
                            float a = k * Mathf.PI * 2f / 16f;
                            var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                            AddLimb(b, top + d * 0.15f * r + Vector3.up * 0.05f * r, top + d * 0.32f * r + Vector3.up * 0.28f * r, 0.012f * r, 0.02f * r, new Color(0.95f, 0.8f, 0.3f));
                        }
                }
                // the petals: two or three rings of broad, cupped petals, pale at the base, pink to the tip
                float turn = Range(rng, 0f, 6.3f);
                int rings = close ? 3 : 2;
                for (int ring = 0; ring < rings; ring++)
                {
                    int n = close ? (ring == 0 ? 9 : 8) : 6;
                    float open = bud ? 0.12f : ring == 0 ? 0.85f : ring == 1 ? 0.5f : 0.25f; // outer rings open widest
                    for (int k = 0; k < n; k++)
                    {
                        float a = turn + (k + ring * 0.5f) * Mathf.PI * 2f / n;
                        var radial = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                        var d = (Vector3.up * (1.2f - open) + radial * open).normalized;
                        float L = r * (ring == 0 ? 1f : 0.92f);
                        var ps = Spine(rng, top + radial * 0.08f * r, d, L, close ? 5 : 3, Vector3.up * 0.6f - radial * 0.2f, 0.05f);
                        AddBlade(b, ps, Halves(ps, Vector3.Cross(Vector3.up, radial), 0f, x => L * 0.36f * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.05f, x), 0.75f))),
                                 t => Color.Lerp(pale, pink, Mathf.SmoothStep(0.2f, 1f, t)), UWPetalBack, close ? 3 : 2, 0f, 1f, close ? -0.35f : 0f);
                    }
                }
            }
        }

        // Rigid hornwort (Ceratophyllum demersum): rootless, free-floating or loosely anchored
        // stems, branching now and then, ringed with dense whorls of stiff, dark green leaves
        // forked once or twice into fine, toothed segments; the whorls crowd toward each tip into a
        // bushy 'fox tail', the lower stem barer.
        static void UWHornwort(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.6f * s;
            var green = Color.Lerp(c, new Color(0.36f, 0.6f, 0.22f), 0.45f);
            int stems = close ? rng.Next(3, 5) : rng.Next(2, 4);
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Jitter(rng, 0.2f * h) + Vector3.up * 0.02f * h;
                float H = h * Range(rng, 0.75f, 1.05f);
                var spine = Spine(rng, foot, (Vector3.up + Random3(rng) * 0.35f).normalized, H, close ? 12 : 6, Random3(rng) * 0.6f, 0.3f);
                AddStem(b, spine, 0.007f * h, 0.006f * h, green * 0.7f, green * 0.85f);
                int whorls = close ? 12 : 6;
                for (int k = 0; k < whorls; k++)
                {
                    float t = Mathf.Pow((k + 1f) / whorls, 0.6f); // crowded toward the tip
                    float fi = t * (spine.Length - 1);
                    int i0 = Mathf.Min((int)fi, spine.Length - 2);
                    var p = Vector3.Lerp(spine[i0], spine[i0 + 1], Mathf.Min(1f, fi - i0));
                    var tan = (spine[i0 + 1] - spine[i0]).normalized;
                    var u = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                    int n = close ? 9 : 6;
                    float L = h * Range(rng, 0.14f, 0.18f) * Mathf.Lerp(1f, 0.65f, t * t); // long leaves: the bushy fox tail is ~1/4 as wide as long
                    float spin = k * 23f + Range(rng, 0f, 40f);
                    var col = Shade(rng, green, 0.06f) * Mathf.Lerp(0.85f, 1.1f, t);
                    for (int w = 0; w < n; w++)
                    {
                        var radial = Quaternion.AngleAxis(spin + w * 360f / n, tan) * u;
                        var d = (radial + tan * Range(rng, 0.4f, 0.8f)).normalized;
                        var across = Vector3.Cross(tan, radial);
                        float wd = h * (close ? 0.0035f : 0.007f);
                        if (!close) // far: one stiff, upcurved needle
                        {
                            var ps = Spine(rng, p, d, L, 2, tan * 0.6f, 0.1f);
                            AddBlade(b, ps, Halves(ps, across, 0f, x => wd * (1f - 0.6f * x)), col * 0.9f, col, BladeUnder, 2);
                            continue;
                        }
                        // close: the leaf forks once, then each arm again, the segments fine and toothed
                        var s1 = Spine(rng, p, d, L * 0.4f, 1, tan * 0.3f, 0.05f);
                        AddBlade(b, s1, Halves(s1, across, 0f, x => wd), col * 0.9f, col, BladeUnder, 2);
                        var f1 = s1[s1.Length - 1];
                        for (int a = -1; a <= 1; a += 2)
                        {
                            var d2 = (Quaternion.AngleAxis(a * 22f, across) * d + tan * 0.15f).normalized;
                            var s2 = Spine(rng, f1, d2, L * 0.3f, 1, tan * 0.2f, 0.05f);
                            AddBlade(b, s2, Halves(s2, across, 0f, x => wd * 0.9f), col * 0.95f, col, BladeUnder, 2);
                            var f2 = s2[s2.Length - 1];
                            for (int e = -1; e <= 1; e += 2)
                            {
                                var d3 = (Quaternion.AngleAxis(e * 15f, across) * d2 + tan * 0.1f).normalized;
                                var s3 = Spine(rng, f2, d3, L * 0.3f, 1, tan * 0.2f, 0.05f);
                                AddBlade(b, s3, Halves(s3, across, 0f, x => wd * 0.8f * (1f - 0.7f * x)), col, col * 1.08f, BladeUnder, 2);
                            }
                        }
                    }
                }
            }
        }

        // Parka decipiens (Silurian-Devonian streptophyte alga, Coleochaete-like): flat, round to
        // oval discs a few cm across, a single layer of cells under a cuticle-like skin, lying
        // on the bed of a shallow pool; the surface is crowded with small, round spore packets
        // (sporangia, ~1 mm), packed like cobbles, largest in the middle and smaller toward the
        // thin, slightly wavy edge. Colour inferred (the fossils are black-brown films): green.
        static void UWParka(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var green = Color.Lerp(c, new Color(0.42f, 0.55f, 0.25f), 0.3f);
            for (int n = close ? rng.Next(2, 4) : rng.Next(2, 4); n > 0; n--)
            {
                var at = root + Jitter(rng, s * 0.6f) + Vector3.up * 0.003f * s;
                float R = s * Range(rng, 0.3f, 0.55f), seed = Range(rng, 0f, 100f), th = 0.05f * R;
                float cell = R / Range(rng, 7f, 9f); // spore-packet spacing
                var rim = UWLobes(rng, 0.12f);
                // a cobble pattern: 1 on the packets, 0 in the seams between them
                float Packet(float x, float z)
                {
                    float u = x / cell, v = z / cell * 1.1547f; // hexagonal-ish: offset every other row
                    float row = Mathf.Floor(v);
                    u += (row % 2f) * 0.5f;
                    float fu = u - Mathf.Floor(u) - 0.5f, fv = v - row - 0.5f;
                    float d = Mathf.Sqrt(fu * fu + fv * fv) * 2f;
                    return Mathf.Clamp01(1f - d * d);
                }
                UWSheet(b, at, R, close ? 72 : 18, close ? 26 : 5, rim,
                    (x, z, t) => th * (1f - t * t) + (close ? 0.06f * R * (1f - 0.5f * t) * Packet(x, z) * Mathf.Min(1f, (1f - t) * 6f) : 0f),
                    (x, z, t, hh) =>
                    {
                        float p = close ? Packet(x, z) : 0.5f;
                        float patch = 0.9f + 0.2f * Mathf.PerlinNoise(seed + x / R * 3f, seed + z / R * 3f);
                        return green * patch * Mathf.Lerp(0.7f, 1.12f, p) * Mathf.Lerp(1f, 0.85f, t);
                    },
                    edge: close ? 2 : 0, skirt: d => green * 0.6f);
            }
        }

        // Nematothallus (Silurian-Devonian nematophyte; Edwards et al. 2013): thin, leathery,
        // lobed sheets lying on damp ground, a cuticle-like skin marked with a fine net of cell
        // outlines over a felt of interwoven tubes of two sizes, the wide ones with ring-like
        // (banded) thickenings; where a lobe has torn or curled up its edge shows the tangle of
        // tubes beneath. Not a microbial mat. Colour inferred: dull olive-brown.
        static void UWNematothallus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var olive = Color.Lerp(c, new Color(0.36f, 0.34f, 0.2f), 0.35f);
            var tube = new Color(0.62f, 0.56f, 0.4f);
            int sheets = close ? rng.Next(3, 5) : rng.Next(2, 4);
            for (int n = 0; n < sheets; n++)
            {
                var at = root + Jitter(rng, s * 0.7f) + Vector3.up * (0.004f + 0.006f * n) * s; // overlapping, one over another
                float R = s * Range(rng, 0.45f, 0.8f), seed = Range(rng, 0f, 100f), th = 0.025f * R;
                float curlAt = Range(rng, 0f, 6.3f), curl = Range(rng, 0.35f, 0.55f) * R;
                var rim = UWLobes(rng, 0.45f);
                float Lift(float x, float z, float t)
                {
                    float a = Mathf.Atan2(z, x), d = Mathf.DeltaAngle(a * Mathf.Rad2Deg, curlAt * Mathf.Rad2Deg) / 50f;
                    return curl * Mathf.Exp(-d * d) * Mathf.SmoothStep(0f, 1f, (t - 0.6f) / 0.4f);
                }
                UWSheet(b, at, R, close ? 64 : 16, close ? 20 : 5, rim,
                    (x, z, t) => th * (0.6f + 0.8f * UWNoise(x / R * 3f, z / R * 3f, seed)) * Mathf.Min(1f, (1f - t) * 6f + 0.4f) + Lift(x, z, t),
                    (x, z, t, hh) =>
                    {
                        float net = close ? Mathf.Pow(UWRidge(x / R * 14f, z / R * 14f, seed), 6f) : 0f; // the cuticle's cell outlines
                        float patch = 0.85f + 0.3f * Mathf.PerlinNoise(seed + x / R * 2f, seed + z / R * 2f);
                        return olive * patch * (1f + 0.25f * net) * Mathf.Lerp(1f, 0.8f, t);
                    },
                    edge: close ? 3 : 1, skirt: d => Color.Lerp(olive * 0.8f, tube * 0.8f, d));
                // the tube felt, showing at the curled-up edge
                var dirOut = new Vector3(Mathf.Cos(curlAt), 0f, Mathf.Sin(curlAt));
                var edgeAt = at + dirOut * R * rim(curlAt) * 0.97f + Vector3.up * curl * 0.15f; // under the lifted lip, spilling out over the bed
                int tubes = close ? rng.Next(10, 16) : 3;
                for (int k = 0; k < tubes; k++)
                {
                    bool wide = k % 3 == 0;
                    var from = edgeAt + Vector3.Cross(Vector3.up, dirOut) * Range(rng, -0.3f, 0.3f) * R + Vector3.down * Range(rng, 0f, 0.1f) * curl;
                    var d = (dirOut + Vector3.down * Range(rng, 0.05f, 0.25f) + Random3(rng) * 0.6f).normalized;
                    float len = R * Range(rng, 0.25f, 0.45f);
                    if (close && wide) // a wide tube with banded thickenings
                    {
                        var sp = Spine(rng, from, d, len, 8, Random3(rng) * 0.6f, 0.4f);
                        var pts = new List<Vector3>(sp);
                        var radii = new List<float>();
                        for (int q = 0; q < sp.Length; q++) radii.Add(0.02f * R * (q % 2 == 0 ? 1.25f : 0.9f));
                        SmoothTube(b, pts, radii, Gradient(tube * 0.9f, tube, pts.Count), true, 6);
                    }
                    else UWThread(b, rng, from, d, len, (close ? 0.009f : 0.015f) * R, tube * 0.85f, tube, close ? 4 : 2, 0.9f);
                }
            }
        }

        // ---- Batch 4: seagrasses, kelps and water plants ----

        // A seagrass strap leaf from `from`, rising along `dir` and arching over with `bend`: `len`
        // long, half-width `w`, flat (cup < 0: margins rolled in), the tip rounded over its last
        // (1 - blunt); the last `brownTip` of its length browning (old leaves)
        static void UWStrap(Builder b, System.Random rng, Vector3 from, Vector3 dir, Vector3 bend, Vector3 across, float len, float w,
                            Color col, float brownTip, bool close, float blunt = 0.94f, float twist = 0.6f, float cup = 0f, int segs = 0)
        {
            var spine = Spine(rng, from, dir, len, segs > 0 ? segs : close ? 9 : 4, bend, 0.1f);
            var brown = new Color(0.46f, 0.38f, 0.2f);
            AddBlade(b, spine, Halves(spine, across, Range(rng, -twist, twist),
                                      t => w * (t < blunt ? Mathf.Lerp(0.75f, 1f, Mathf.Min(1f, t * 8f)) : Mathf.Sqrt(Mathf.Max(0f, 1f - (t - blunt) / (1f - blunt))))),
                     t => Color.Lerp(col * Mathf.Lerp(0.9f, 1.08f, t), brown, brownTip > 0f ? Mathf.Clamp01((t - 1f + brownTip) / brownTip) * 0.8f : 0f),
                     BladeUnder, close ? 3 : 2, 0f, 2f, close ? cup : 0f);
        }

        // A creeping rhizome or runner lying on the sand from `start` along `run`: `nodes` internodes,
        // radius r; on a close-up, thin roots from each node. Returns the node points (drawn or not).
        static Vector3[] UWRhizome(Builder b, System.Random rng, Vector3 start, Vector3 run, float len, int nodes, float r, Color col, bool close, bool draw)
        {
            var side = new Vector3(-run.z, 0f, run.x);
            var pts = new List<Vector3>();
            var rr = new List<float>();
            float ph = Range(rng, 0f, 6.3f);
            for (int k = 0; k <= nodes; k++)
            {
                float t = k / (float)nodes;
                pts.Add(start + run * len * t + side * Mathf.Sin(t * 3.5f + ph) * 0.07f * len + Vector3.up * r * 0.7f);
                rr.Add(r);
            }
            if (draw)
            {
                SmoothTube(b, pts, rr, Gradient(col * 0.9f, col * 1.05f, pts.Count), true, close ? 6 : 4);
                if (close)
                    for (int k = 1; k < nodes; k++) // roots from the nodes, into the sand
                    {
                        var d = (Vector3.down * 0.3f + side * Range(rng, -1f, 1f) + run * Range(rng, -0.3f, 0.3f)).normalized;
                        UWThread(b, rng, pts[k], d, r * Range(rng, 5f, 9f), r * 0.35f, col * 0.95f, col * 1.1f, 3, 0.5f);
                    }
            }
            return pts.ToArray();
        }

        // A coiled flower stalk (tape grass, Enhalus): a corkscrew from `foot`, `H` high, `turns`
        // turns tightening upward from radius r; returns the top
        static Vector3 UWSpiralStalk(Builder b, Vector3 foot, float H, float turns, float r, float w, Color col)
        {
            int n = Mathf.Max(8, (int)(turns * 10f));
            var pts = new Vector3[n + 1];
            for (int k = 0; k <= n; k++)
            {
                float t = k / (float)n, a = t * turns * Mathf.PI * 2f, rr = r * Mathf.Lerp(1f, 0.35f, t);
                pts[k] = foot + new Vector3(Mathf.Cos(a) * rr, H * t, Mathf.Sin(a) * rr);
            }
            AddStem(b, pts, w, w * 0.8f, col * 0.85f, col);
            return pts[n];
        }

        // Cymodocea (drawn after C. nodosa): a creeping, pinkish-brown rhizome in the sand, rooted at
        // each node, sending up from the nodes short upright shoots: a pale, flattened leaf sheath
        // and from it a fan of 2-4 narrow (2-4 mm) leaves 10-40 cm long, all in one plane, gently
        // sickle-curved, with rounded, finely toothed tips. Fresh light green; the shoots stand
        // spaced in rows along the runners, sparser and more upright than eelgrass.
        static void UWCymodocea(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 1.9f * s;
            var green = Color.Lerp(c, new Color(0.45f, 0.68f, 0.3f), 0.3f);
            var rhiz = new Color(0.62f, 0.45f, 0.38f);
            var sheathC = new Color(0.8f, 0.76f, 0.62f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            int runners = close ? 2 : rng.Next(2, 4);
            for (int r = 0; r < runners; r++)
            {
                var run = Quaternion.AngleAxis(Range(rng, -40f, 40f) + r * 160f, Vector3.up) * new Vector3(-flow.z, 0f, flow.x);
                int nodes = close ? 5 : 3;
                var node = UWRhizome(b, rng, root + run * 0.05f * h + Jitter(rng, 0.08f * h), run, h * 0.75f, nodes, 0.011f * h, rhiz, close, close);
                for (int k = 1; k <= nodes; k++)
                {
                    var foot = node[k];
                    float sh = h * Range(rng, 0.07f, 0.11f);
                    var fan = Quaternion.AngleAxis(Range(rng, -30f, 30f), Vector3.up) * flow;
                    var across = Vector3.Cross(Vector3.up, fan).normalized;
                    Bead(b, foot + Vector3.up * sh * 0.5f, new Vector3(0.012f * h, sh * 0.55f, 0.007f * h), sheathC, Vector3.up, 0); // the sheath
                    int leaves = rng.Next(2, 5);
                    float L = h * Range(rng, 0.8f, 1.25f);
                    for (int q = 0; q < leaves; q++)
                    {
                        float age = leaves == 1 ? 0.5f : q / (leaves - 1f), off = q - (leaves - 1) * 0.5f;
                        var d = (Vector3.up + across * off * 0.18f).normalized;
                        var bend = fan * Range(rng, 0.5f, 0.9f) + across * off * 0.25f - Vector3.up * 0.2f;
                        UWStrap(b, rng, foot + Vector3.up * sh, d, bend, across, L * Mathf.Lerp(0.55f, 1f, age), h * 0.012f * (close ? 1f : 1.8f),
                                Shade(rng, green, 0.06f), 0.3f * age, close, 0.95f, 0.3f);
                    }
                }
            }
        }

        // Thalassodendron (drawn after T. ciliatum): a stout, woody, dark rhizome on rock or coral
        // rubble sends up erect, wiry stems 10-65 cm tall, ringed with the scars of fallen leaves and
        // now and then forked; each ends in a flat fan of 6-9 sickle-curved strap leaves (6-13 mm
        // wide, 6-15 cm long), the outer ones the oldest, with rounded, toothed tips - like little
        // underwater palm trees.
        static void UWThalassodendron(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.2f * s;
            var green = Color.Lerp(c, new Color(0.42f, 0.62f, 0.3f), 0.3f);
            var wood = new Color(0.34f, 0.25f, 0.17f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var run = Quaternion.AngleAxis(Range(rng, -50f, 50f), Vector3.up) * new Vector3(-flow.z, 0f, flow.x);
            int nodes = close ? 5 : 3;
            var node = UWRhizome(b, rng, root - run * 0.3f * h, run, 0.6f * h, nodes, 0.015f * h, wood, close, close);
            for (int k = close ? 1 : 0; k <= nodes; k++)
            {
                float H = h * Range(rng, 0.3f, 0.55f);
                var stem = Spine(rng, node[k], (Vector3.up + Random3(rng) * 0.15f + flow * 0.1f).normalized, H, close ? 12 : 3, Random3(rng) * 0.25f + flow * 0.15f, 0.1f);
                UWWoodyStem(b, stem, 0.011f * h, 0.008f * h, wood, close);
                UWLeafFan(b, rng, stem[stem.Length - 1], (stem[stem.Length - 1] - stem[stem.Length - 2]).normalized, flow, h, green, close);
                if (close && rng.NextDouble() < 0.45) // a fork from part way up
                {
                    var at = stem[stem.Length / 2];
                    var fork = Spine(rng, at, (Vector3.up + Random3(rng) * 0.6f).normalized, H * Range(rng, 0.3f, 0.45f), 6, Random3(rng) * 0.3f, 0.1f);
                    UWWoodyStem(b, fork, 0.008f * h, 0.007f * h, wood, close);
                    UWLeafFan(b, rng, fork[fork.Length - 1], (fork[fork.Length - 1] - fork[fork.Length - 2]).normalized, flow, h * 0.85f, green, close);
                }
            }
        }

        // A wiry, dark stem, ringed pale and dark with old leaf scars on a close-up
        static void UWWoodyStem(Builder b, Vector3[] stem, float r0, float r1, Color wood, bool close)
        {
            var radii = new List<float>();
            var cols = new Color[stem.Length];
            for (int k = 0; k < stem.Length; k++)
            {
                radii.Add(Mathf.Lerp(r0, r1, k / (stem.Length - 1f)));
                cols[k] = close && k % 2 == 1 ? wood * 1.35f : wood * Mathf.Lerp(0.8f, 1f, k / (stem.Length - 1f));
            }
            SmoothTube(b, new List<Vector3>(stem), radii, cols, true, close ? 6 : 4);
        }

        // A flat fan of sickle-curved strap leaves crowning a stem (Thalassodendron): the youngest
        // upright in the middle, the older ones curving out and down to both sides
        static void UWLeafFan(Builder b, System.Random rng, Vector3 top, Vector3 up, Vector3 flow, float h, Color green, bool close)
        {
            var plane = Quaternion.AngleAxis(Range(rng, -40f, 40f), Vector3.up) * flow; // the fan opens in this vertical plane
            var across = Vector3.Cross(Vector3.up, plane).normalized;
            Bead(b, top + up * 0.025f * h, new Vector3(0.014f, 0.03f, 0.008f) * h, green * 0.7f, up, close ? 1 : 0); // the overlapping sheaths
            int n = close ? rng.Next(6, 10) : 5;
            for (int q = 0; q < n; q++)
            {
                float u = q / (n - 1f) * 2f - 1f, age = Mathf.Abs(u);
                var d = (up + plane * u * 1.1f).normalized;
                var bend = plane * u * 0.9f - Vector3.up * age * 0.9f + flow * 0.3f;
                UWStrap(b, rng, top + up * 0.045f * h, d, bend, across, h * Range(rng, 0.3f, 0.4f) * Mathf.Lerp(0.7f, 1f, age), h * (close ? 0.02f : 0.03f),
                        Shade(rng, green, 0.05f) * Mathf.Lerp(1.1f, 0.9f, age), 0.25f * age, close, 0.9f, 0.15f, 0f, close ? 6 : 3);
            }
        }

        // Enhalus acoroides, the giant among seagrasses: a thick rhizome shaggy with the persistent
        // black fibres of old leaf sheaths; from it shoots of 2-5 very long (30-150 cm), broad
        // (1.25-1.75 cm), thick strap leaves with in-rolled margins, rising stiffly and lying over
        // with the current at the top; dark green, the tips browned. Each shoot stands in a shaggy
        // black beard of bristles; the female flower rises on a long, coiled stalk.
        static void UWEnhalus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.8f * s;
            var green = Color.Lerp(c, new Color(0.3f, 0.48f, 0.22f), 0.35f);
            var black = new Color(0.1f, 0.09f, 0.08f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var run = Quaternion.AngleAxis(Range(rng, -50f, 50f), Vector3.up) * new Vector3(-flow.z, 0f, flow.x);
            int shoots = rng.Next(3, 5);
            var node = UWRhizome(b, rng, root - run * 0.25f * h, run, 0.5f * h, shoots - 1, 0.02f * h, black * 2.2f, close, close);
            for (int i = 0; i < shoots; i++)
            {
                var foot = node[i];
                var fan = Quaternion.AngleAxis(Range(rng, -30f, 30f), Vector3.up) * flow;
                var across = Vector3.Cross(Vector3.up, fan).normalized;
                for (int k = close ? 40 : 12; k > 0; k--) // the beard of black fibres
                {
                    float q = Range(rng, 0f, 6.3f);
                    var o = new Vector3(Mathf.Cos(q), 0f, Mathf.Sin(q));
                    UWThread(b, rng, foot + o * 0.012f * h, (Vector3.up * Range(rng, 0.6f, 1.5f) + o).normalized, h * Range(rng, 0.1f, 0.2f),
                             h * (close ? 0.0025f : 0.006f), black, black * 1.4f, close ? 4 : 2, 0.6f);
                }
                Bead(b, foot + Vector3.up * 0.04f * h, new Vector3(0.022f, 0.045f, 0.014f) * h, Color.Lerp(green, black, 0.5f), Vector3.up, close ? 1 : 0);
                int leaves = close ? rng.Next(3, 6) : 3;
                for (int q = 0; q < leaves; q++)
                {
                    float age = q / (leaves - 1f), off = q - (leaves - 1) * 0.5f;
                    var d = (Vector3.up + across * off * 0.12f).normalized;
                    var bend = fan * Range(rng, 0.7f, 1.1f) + across * off * 0.15f - Vector3.up * 0.25f;
                    UWStrap(b, rng, foot + Vector3.up * 0.07f * h, d, bend, across, h * Range(rng, 0.75f, 1.1f) * Mathf.Lerp(0.6f, 1f, age),
                            h * (close ? 0.02f : 0.028f), Shade(rng, green, 0.06f), 0.35f * age, close, 0.96f, 0.5f, -0.3f, close ? 12 : 5);
                }
            }
            if (close) // a female flower: a coiled stalk with a bud between two hairy bracts
            {
                var top = UWSpiralStalk(b, node[0] + Vector3.up * 0.02f * h, h * 0.45f, 3f, 0.02f * h, 0.004f * h, green * 0.8f);
                Bead(b, top + Vector3.up * 0.02f * h, new Vector3(0.016f, 0.035f, 0.016f) * h, Color.Lerp(green, new Color(0.5f, 0.42f, 0.3f), 0.5f), Vector3.up, 1);
            }
        }

        // Surfgrass (Phyllospadix, drawn after P. scouleri and P. torreyi): dense, bright emerald
        // tufts on bare rock in the surf zone, the roots wedged in its crevices; very narrow (2-4 mm)
        // leaves up to 1-2 m long pour over the rock and stream away with the surge like long hair.
        // The rock is grey, with pink crusts of coralline algae between the tufts.
        static void UWSurfgrass(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.2f * s;
            var green = Color.Lerp(c, new Color(0.3f, 0.68f, 0.26f), 0.45f); // bright emerald in photos
            var rock = new Color(0.4f, 0.4f, 0.4f);
            var pink = new Color(0.82f, 0.55f, 0.6f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            float R = h * Range(rng, 0.3f, 0.38f), seed = Range(rng, 0f, 100f), turn = Range(rng, 0f, 360f);
            var scale = new Vector3(R, R * Range(rng, 0.55f, 0.7f), R * Range(rng, 0.75f, 0.95f));
            var centre = root + Vector3.up * 0.15f * scale.y;
            var rot = Quaternion.AngleAxis(turn, Vector3.up);
            UWBoulder(b, centre, scale, turn, seed, (p, n) =>
            {
                float crust = UWNoise3(p.x * 2.5f, p.y * 2.5f, p.z * 2.5f, seed + 5f); // patches of pink coralline crust
                var bare = rock * (0.85f + 0.3f * Mathf.PerlinNoise(seed + p.x * 6f, p.z * 6f + p.y * 4f));
                return Color.Lerp(bare, pink, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.06f, 0.12f, crust)) * 0.75f);
            }, close ? 9 : 5);
            int tufts = close ? 9 : 5;
            for (int t = 0; t < tufts; t++)
            {
                float q = t * 2.4f + Range(rng, -0.4f, 0.4f), rr = Range(rng, 0.1f, 0.7f);
                var e = new Vector3(Mathf.Cos(q) * rr, Mathf.Sqrt(1f - rr * rr), Mathf.Sin(q) * rr);
                var at = centre + rot * Vector3.Scale(e * 0.85f, scale);
                var outward = (rot * Vector3.Scale(e, new Vector3(1f / scale.x, 1f / scale.y, 1f / scale.z))).normalized;
                for (int k = close ? 30 : 6; k > 0; k--)
                {
                    var d = (outward + Vector3.up * 0.3f + flow * 0.4f + Random3(rng) * 0.25f).normalized;
                    var spine = Spine(rng, at, d, h * Range(rng, 0.8f, 1.35f), close ? 10 : 5, flow * Range(rng, 2.5f, 3.5f) - Vector3.up * Range(rng, 1.2f, 1.8f), 0.25f);
                    for (int j = 1; j < spine.Length; j++) // pour over the rock, not through it, and lie on the bed
                    {
                        var l = Quaternion.Inverse(rot) * (spine[j] - centre);
                        var u = new Vector3(l.x / scale.x, l.y / scale.y, l.z / scale.z);
                        if (u.magnitude < 1.12f) spine[j] = centre + rot * Vector3.Scale(u.normalized * 1.12f, scale);
                        spine[j].y = Mathf.Max(spine[j].y, root.y + 0.008f * h);
                    }
                    float w = h * (close ? 0.008f : 0.02f); // real 2-4 mm; drawn wider so the dense hair reads as a green mass
                    AddBlade(b, spine, Halves(spine, Vector3.Cross(d, flow).sqrMagnitude > 1e-4f ? Vector3.Cross(d, flow).normalized : Vector3.right, Range(rng, -1f, 1f),
                                              x => w * (x < 0.95f ? 1f : Mathf.Sqrt(Mathf.Max(0f, (1f - x) / 0.05f)))),
                             x => Color.Lerp(green * 0.85f, green * 1.15f, x), BladeUnder, 2);
                }
            }
        }

        // Paddle weed (Halophila ovalis): a thin, pale, creeping rhizome branching over the sand, and
        // at each node a pair of leaves on slender stalks (1-4 cm): small oval blades (1-4 cm) with a
        // midrib, held up at an angle like little paddles. Fresh green, in loose patches.
        static void UWHalophila(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float u = 0.22f * s; // about one internode
            var green = Color.Lerp(c, new Color(0.48f, 0.72f, 0.32f), 0.3f);
            var pale = new Color(0.85f, 0.8f, 0.68f);
            float a0 = Range(rng, 0f, 6.3f);
            int runners = close ? 3 : 2;
            for (int r = 0; r < runners; r++)
            {
                float a = a0 + r * 2.1f + Range(rng, -0.3f, 0.3f);
                var run = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var side = new Vector3(-run.z, 0f, run.x);
                int nodes = close ? 6 : 4;
                var node = UWRhizome(b, rng, root + run * 0.2f * u, run, u * nodes, nodes, 0.05f * u, pale, close, close);
                for (int k = 1; k <= nodes; k++)
                    for (int sgn = -1; sgn <= 1; sgn += 2)
                    {
                        var pd = (Vector3.up * 1.3f + side * sgn + run * 0.3f + Random3(rng) * 0.2f).normalized;
                        var pet = Spine(rng, node[k], pd, u * Range(rng, 0.7f, 1.1f), close ? 4 : 2, -Vector3.up * 0.3f, 0.1f);
                        AddBlade(b, pet, Halves(pet, Vector3.Cross(pd, run).normalized, 0f, x => 0.035f * u * (close ? 1f : 2f)), pale, green * 0.8f, BladeUnder, 2);
                        var bd = (side * sgn + Vector3.up * 0.6f + run * Range(rng, -0.2f, 0.4f)).normalized;
                        float L = u * Range(rng, 0.9f, 1.25f);
                        var blade = Spine(rng, pet[pet.Length - 1], bd, L, close ? 6 : 3, -Vector3.up * 0.4f, 0.05f);
                        var acr = Vector3.Cross(bd, Vector3.up);
                        AddBlade(b, blade, Halves(blade, acr.sqrMagnitude > 1e-4f ? acr.normalized : run, Range(rng, -0.3f, 0.3f),
                                                  x => L * 0.3f * Mathf.Pow(Mathf.Sin(Mathf.PI * Mathf.Clamp(x, 0.03f, 0.97f)), 0.6f)),
                                 Shade(rng, green, 0.07f) * 0.92f, green * 1.08f, BladeUnder, close ? 5 : 3, 0f, 1f, 0.06f);
                    }
            }
        }

        // Tape grass (Vallisneria, drawn after V. spiralis and V. americana): rosettes of soft,
        // ribbon-like leaves (to 1 m+, 0.5-2 cm wide, blunt, finely toothed near the tip) rising
        // straight from the mud and lying over with the current near the surface; the rosettes
        // joined by runners that root into new plantlets. A female plant sends its tiny white flower
        // to the surface on a long, thread-like stalk that coils into a spring once pollinated.
        // Light, translucent green.
        static void UWTapeGrass(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.6f * s;
            var green = Color.Lerp(c, new Color(0.5f, 0.75f, 0.35f), 0.5f); // fresh light green, translucent in photos
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var run = Quaternion.AngleAxis(Range(rng, -50f, 50f), Vector3.up) * new Vector3(-flow.z, 0f, flow.x);
            int rosettes = close ? 3 : rng.Next(2, 4);
            var node = UWRhizome(b, rng, root - run * 0.3f * h, run, 0.6f * h, rosettes - 1, 0.006f * h, Color.Lerp(green, Color.white, 0.4f), close, close);
            for (int i = 0; i < rosettes; i++)
            {
                int n = i == rosettes - 1 && rosettes > 1 ? 4 : close ? rng.Next(14, 20) : 7; // the last a young plantlet
                float size = i == rosettes - 1 && rosettes > 1 ? 0.5f : 1f, ph = Range(rng, 0f, 6.3f);
                for (int q = 0; q < n; q++)
                {
                    float a = ph + q * 2.4f;
                    var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    // photos: long, limp ribbons that arch over and stream with the current (not stiff upright blades)
                    var bend = flow * Range(rng, 1.6f, 2.6f) + o * 0.4f - Vector3.up * 0.8f;
                    UWStrap(b, rng, node[i] + o * 0.006f * h, (Vector3.up + o * 0.15f).normalized, bend, Vector3.Cross(Vector3.up, o).normalized,
                            h * Range(rng, 0.95f, 1.55f) * size, h * 0.011f * (close ? 1f : 1.7f), Shade(rng, green, 0.07f), 0.12f, close, 0.96f, 1.2f, 0f, close ? 10 : 5);
                }
            }
            if (close || rng.NextDouble() < 0.35) // a female flower on its coiled stalk
            {
                var top = UWSpiralStalk(b, node[0] + Vector3.up * 0.01f * h, h * Range(rng, 0.45f, 0.6f), close ? 5f : 3f, 0.015f * h, 0.0025f * h * (close ? 1f : 2f), green * 0.9f);
                Bead(b, top, new Vector3(0.014f, 0.009f, 0.014f) * h, new Color(0.95f, 0.93f, 0.88f), Vector3.up, close ? 1 : 0);
            }
        }

        // Southern bull kelp (Durvillaea antarctica, a fucoid, not a true kelp): a massive dome-
        // shaped disc holdfast on surf-beaten rock, a short, stout, round stipe, and a huge, thick,
        // leathery blade split into many long, whip-like straps (to 10 m+), buoyant from their
        // honeycomb tissue, so they rise and lie streaming on the swell. Olive to golden brown,
        // paler toward the tips.
        static void UWDurvillaea(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 5f * s;
            var brown = Color.Lerp(c, new Color(0.72f, 0.58f, 0.22f), 0.6f); // golden olive-tan in photos
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var side = new Vector3(-flow.z, 0f, flow.x);
            Bead(b, root + Vector3.up * 0.015f * h, new Vector3(0.07f, 0.035f, 0.07f) * h, brown * 0.5f, Vector3.up, close ? 2 : 1); // the holdfast
            var stipe = Spine(rng, root + Vector3.up * 0.03f * h, (Vector3.up + flow * 0.15f).normalized, 0.1f * h, close ? 4 : 2, flow * 0.4f, 0.05f);
            AddStem(b, stipe, 0.03f * h, 0.026f * h, brown * 0.55f, brown * 0.7f);
            var top = stipe[stipe.Length - 1];
            int n = close ? rng.Next(8, 12) : rng.Next(5, 7);
            for (int k = 0; k < n; k++)
            {
                float f = (k + 0.5f) / n - 0.5f; // across the palm where the blade splits
                var d = (Vector3.up * 0.8f + flow * 0.7f + side * f * 2f + Random3(rng) * 0.1f).normalized;
                float w = h * Range(rng, 0.08f, 0.12f) * (close ? 1f : 1.15f); // broad leathery straps (photos: width ~1/8-1/5 of a segment's length)
                var sp = Spine(rng, top + side * f * 0.08f * h, d, h * Range(rng, 0.9f, 1.3f), close ? 12 : 5,
                               flow * Range(rng, 1.4f, 2f) + side * f * 1.5f - Vector3.up * 1.3f, 0.3f);
                for (int j = 1; j < sp.Length; j++) sp[j].y = Mathf.Max(sp[j].y, root.y + 0.01f * h);
                var acr = Vector3.Cross(d, Vector3.up);
                AddBlade(b, sp, Halves(sp, acr.sqrMagnitude > 1e-4f ? acr.normalized : side, Range(rng, -0.4f, 0.4f), t => w * Mathf.Lerp(1.3f, 0.35f, t)),
                         t => Color.Lerp(brown * 0.8f, brown * 1.2f, t), BladeUnder, close ? 3 : 2, close ? 0.6f : 0.4f, 4f, close ? 0.25f : 0f, Range(rng, 0f, 6.3f)); // wavy, twisting straps
            }
        }

        // Ecklonia radiata: a claw-like holdfast; a stiff, smooth, round stipe (usually < 1 m) that
        // flattens at the top into a narrow primary blade fringed along both edges with many long,
        // lance-shaped secondary blades; leathery, often warty and spiny-edged. Golden to chestnut
        // brown; the heavy crown sags to one side with the swell.
        static void UWEcklonia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 4f * s;
            var brown = Color.Lerp(c, new Color(0.6f, 0.45f, 0.18f), 0.3f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = root + Jitter(rng, 0.12f * h);
                UWHaptera(b, rng, foot, 0.045f * h, brown * 0.55f, close);
                var stipe = Spine(rng, foot + Vector3.up * 0.04f * h, (Vector3.up + Random3(rng) * 0.12f).normalized, h * Range(rng, 0.2f, 0.28f), close ? 7 : 3, flow * 0.35f, 0.05f);
                AddStem(b, stipe, 0.016f * h, 0.012f * h, brown * 0.6f, brown * 0.75f);
                var top = stipe[stipe.Length - 1];
                var tan = (top - stipe[stipe.Length - 2]).normalized;
                var down = (tan * 0.6f + flow).normalized;
                var across = Vector3.Cross(down, Vector3.up);
                across = across.sqrMagnitude > 1e-4f ? across.normalized : new Vector3(-flow.z, 0f, flow.x);
                var prim = Spine(rng, top, down, h * Range(rng, 0.45f, 0.6f), close ? 8 : 4, flow * 0.3f - Vector3.up * 0.6f, 0.1f);
                AddBlade(b, prim, Halves(prim, across, 0.2f, t => h * 0.035f * Mathf.Lerp(0.5f, 1f, Mathf.Min(1f, t * 4f)) * (1f - 0.6f * t * t)),
                         brown * 0.85f, brown * 1.05f, BladeUnder, close ? 3 : 2, close ? 0.2f : 0f, 3f, 0.1f);
                int m = close ? 9 : 4;
                for (int sgn = -1; sgn <= 1; sgn += 2)
                    for (int k = 0; k < m; k++)
                    {
                        float t = (k + 0.5f) / m * 0.9f, fi = t * (prim.Length - 1);
                        int i0 = Mathf.Min((int)fi, prim.Length - 2);
                        var p = Vector3.Lerp(prim[i0], prim[i0 + 1], fi - i0) + across * sgn * h * 0.025f;
                        var d = (across * sgn + down * 0.9f + Vector3.up * 0.1f).normalized;
                        UWKelpBlade(b, rng, p, d, flow, h * Range(rng, 0.5f, 0.62f) * Mathf.Lerp(1f, 0.6f, t), h * Range(rng, 0.042f, 0.052f) * (close ? 1f : 1.3f),
                                    Shade(rng, brown, 0.08f), close, 0.35f, 0.6f, 0.35f);
                    }
            }
        }

        // Wakame (Undaria pinnatifida): a branched holdfast and a flattened stipe, its lower part
        // edged on both sides by a thick, strongly frilled, folded wing (the spore-bearing
        // sporophyll, 'mekabu'); above it a broad, thin, translucent blade with a pale midrib, cut
        // deeply on each side into wide, round-tipped lobes, like a feather or an oak leaf. Olive to
        // yellowish brown, the sporophylls darker.
        static void UWUndaria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 4.5f * s;
            var brown = Color.Lerp(c, new Color(0.5f, 0.46f, 0.2f), 0.3f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var side = new Vector3(-flow.z, 0f, flow.x);
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = root + Jitter(rng, 0.12f * h);
                UWHaptera(b, rng, foot, 0.035f * h, brown * 0.5f, close);
                var stipe = Spine(rng, foot + Vector3.up * 0.03f * h, (Vector3.up + Random3(rng) * 0.1f).normalized, h * 0.22f, close ? 6 : 3, flow * 0.3f, 0.05f);
                AddStem(b, stipe, 0.012f * h, 0.01f * h, brown * 0.55f, brown * 0.7f);
                for (int sgn = -1; sgn <= 1; sgn += 2) // the frilled sporophyll wings along the lower stipe
                {
                    int n = close ? 8 : 4;
                    var wing = new Vector3[n + 1];
                    for (int k = 0; k <= n; k++)
                    {
                        float t = Mathf.Lerp(0.1f, 0.8f, k / (float)n), fi = t * (stipe.Length - 1);
                        int i0 = Mathf.Min((int)fi, stipe.Length - 2);
                        wing[k] = Vector3.Lerp(stipe[i0], stipe[i0 + 1], fi - i0) + side * sgn * 0.03f * h;
                    }
                    AddBlade(b, wing, Halves(wing, side, 0f, t => h * 0.024f * Mathf.Sin(Mathf.PI * Mathf.Clamp(t, 0.05f, 0.95f))), brown * 0.55f, brown * 0.65f, BladeUnder,
                             close ? 4 : 2, close ? 1.1f : 0.4f, close ? 8f : 3f, 0f, Range(rng, 0f, 6.3f));
                }
                var top = stipe[stipe.Length - 1];
                var down = ((top - stipe[stipe.Length - 2]).normalized * 0.8f + flow * 0.7f).normalized;
                var mid = Spine(rng, top, down, h * Range(rng, 0.6f, 0.8f), close ? 10 : 5, flow * 0.5f - Vector3.up * 0.5f, 0.08f);
                var across = Vector3.Cross(down, Vector3.up);
                across = across.sqrMagnitude > 1e-4f ? across.normalized : side;
                AddBlade(b, mid, Halves(mid, across, 0.1f, t => h * 0.032f * (1f - 0.7f * t)), brown * 0.9f, brown * 1.05f, BladeUnder, close ? 3 : 2, close ? 0.15f : 0f, 4f);
                if (close) AddStem(b, mid, 0.005f * h, 0.002f * h, brown * 1.3f, brown * 1.25f); // the pale midrib
                int lobes = close ? 10 : 5;
                for (int sgn = -1; sgn <= 1; sgn += 2)
                    for (int k = 0; k < lobes; k++)
                    {
                        float t = (k + 0.4f) / lobes * 0.85f + 0.05f, fi = t * (mid.Length - 1);
                        int i0 = Mathf.Min((int)fi, mid.Length - 2);
                        var p = Vector3.Lerp(mid[i0], mid[i0 + 1], fi - i0);
                        var tan = (mid[i0 + 1] - mid[i0]).normalized;
                        var d = (across * sgn + tan * 1.1f).normalized;
                        var nrm = Vector3.Cross(tan, across);
                        var la = Vector3.Cross(d, nrm);
                        float ll = h * 0.28f * (1f - 0.5f * t) * Range(rng, 0.85f, 1.1f), lw = h * 0.024f * (close ? 1f : 1.4f);
                        var ls = Spine(rng, p, d, ll, close ? 5 : 3, flow * 0.2f - Vector3.up * 0.3f + Random3(rng) * 0.1f, 0.1f);
                        AddBlade(b, ls, Halves(ls, la.sqrMagnitude > 1e-4f ? la.normalized : tan, Range(rng, -0.3f, 0.3f),
                                               x => lw * (x < 0.6f ? Mathf.Lerp(1.1f, 1f, x) : Mathf.Max(0.05f, (1f - x) / 0.4f))),
                                 Shade(rng, brown, 0.06f), brown * 1.12f, BladeUnder, close ? 3 : 2, close ? 0.3f : 0f, 2f);
                    }
            }
        }

        // Winged kelp (Alaria esculenta): a small branched holdfast, a short round stipe carrying two
        // rows of small, tongue-shaped spore leaflets (sporophylls), and one long, narrow blade (to
        // 2 m+) with a firm, pale midrib its whole length and thin, wavy, frilled margins that tear
        // into tatters. Olive to yellowish brown; it drapes and streams with the swell.
        static void UWAlaria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 5f * s;
            var brown = Color.Lerp(c, new Color(0.55f, 0.5f, 0.22f), 0.3f);
            float a0 = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var side = new Vector3(-flow.z, 0f, flow.x);
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = root + Jitter(rng, 0.1f * h);
                UWHaptera(b, rng, foot, 0.025f * h, brown * 0.5f, close);
                var stipe = Spine(rng, foot + Vector3.up * 0.02f * h, (Vector3.up + Random3(rng) * 0.1f).normalized, h * 0.12f, close ? 4 : 2, flow * 0.2f, 0.05f);
                AddStem(b, stipe, 0.008f * h, 0.007f * h, brown * 0.55f, brown * 0.7f);
                int sp = close ? 8 : 3;
                for (int k = 0; k < sp; k++) // the sporophylls: two rows of small tongues
                {
                    float t = Mathf.Lerp(0.35f, 0.95f, (k + 0.5f) / sp), fi = t * (stipe.Length - 1);
                    int i0 = Mathf.Min((int)fi, stipe.Length - 2);
                    var p = Vector3.Lerp(stipe[i0], stipe[i0 + 1], fi - i0);
                    var d = (side * (k % 2 == 0 ? 1f : -1f) + Vector3.up * 1.2f).normalized;
                    var ls = Spine(rng, p, d, h * Range(rng, 0.06f, 0.09f), close ? 4 : 2, Vector3.up * 0.2f + Random3(rng) * 0.2f, 0.1f);
                    AddBlade(b, ls, Halves(ls, flow, 0f, x => h * 0.02f * Mathf.Sqrt(Mathf.Sin(Mathf.PI * Mathf.Clamp(x, 0.05f, 0.97f)))),
                             brown * 0.65f, brown * 0.75f, BladeUnder, 2); // sporophylls paddle-shaped, ~1/3 the blade's width (photos)
                }
                var top = stipe[stipe.Length - 1];
                var bd = (Vector3.up * 0.45f + flow * 0.9f).normalized; // limp: streams and drapes near the bed (photos)
                var bl = Spine(rng, top, bd, h * Range(rng, 0.75f, 1f), close ? 14 : 6, flow * 1.4f - Vector3.up * 0.9f + side * Range(rng, -0.4f, 0.4f), 0.2f);
                for (int j = 1; j < bl.Length; j++) bl[j].y = Mathf.Max(bl[j].y, root.y + 0.01f * h);
                float teeth = Range(rng, 30f, 45f);
                AddBlade(b, bl, Halves(bl, side, Range(rng, -0.8f, 0.8f),
                                       t => h * 0.055f * Mathf.Lerp(0.35f, 1f, Mathf.Min(1f, t * 6f)) * (t < 0.85f ? 1f : Mathf.Sqrt(Mathf.Max(0.05f, (1f - t) / 0.15f)))
                                            * (close ? 1f - 0.15f * Mathf.Abs(Mathf.Sin(t * teeth)) : 1f) * (close ? 1f : 1.2f)),
                         t => Color.Lerp(brown * 0.85f, brown * 1.1f, t), BladeUnder, close ? 5 : 3, close ? 0.55f : 0.35f, close ? 9f : 4f, 0.05f, Range(rng, 0f, 6.3f));
                if (close) AddStem(b, bl, 0.004f * h, 0.0015f * h, brown * 1.3f, brown * 1.2f); // the midrib
            }
        }

        // Giant water lily (Victoria amazonica): from a stout rhizome in the mud, long, prickly stalks
        // rise to the surface, where the round leaves (to ~3 m) float flat, their rims turned
        // straight up into a low wall with two notches where water drains; the top green and
        // quilted by the ribs below, the rim and underside red-purple, braced by a deep, spiny
        // network of ribs. The big flowers float among them, white the first night, pink the second.
        static void UWVictoria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.4f * s, surf = 0.7f * h;
            var green = Color.Lerp(c, new Color(0.35f, 0.55f, 0.22f), 0.3f);
            var red = new Color(0.55f, 0.16f, 0.2f);
            int pads = close ? 3 : rng.Next(1, 3);
            var centres = new List<Vector3>();
            var radii = new List<float>();
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < pads; i++)
            {
                float R = h * (i == 0 ? Range(rng, 0.36f, 0.42f) : Range(rng, 0.2f, 0.3f));
                var at = root + Vector3.up * surf;
                if (i > 0)
                {
                    float a = a0 + i * 2.3f;
                    at += new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * (radii[0] + R) * 1.04f;
                }
                centres.Add(at);
                radii.Add(R);
                var stalk = Spine(rng, root + Jitter(rng, 0.03f * h), (at - root).normalized, (at - root).magnitude * 1.05f, close ? 6 : 3, Random3(rng) * 0.2f, 0.1f);
                stalk[stalk.Length - 1] = at;
                AddStem(b, stalk, 0.012f * h, 0.01f * h, red * 0.8f, red);
                UWLilyPad(b, rng, at, R, green, red, close);
            }
            if (close || rng.NextDouble() < 0.4) // a flower afloat beside the leaves
            {
                float a = a0 + 1.15f;
                var at = root + Vector3.up * surf + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * radii[0] * 1.15f;
                var stalk = Spine(rng, root, (at - root).normalized, (at - root).magnitude, close ? 5 : 2, Random3(rng) * 0.2f, 0.1f);
                stalk[stalk.Length - 1] = at;
                AddStem(b, stalk, 0.01f * h, 0.009f * h, red * 0.8f, red);
                bool pink = rng.NextDouble() < 0.5;
                var petal = pink ? new Color(0.95f, 0.6f, 0.72f) : new Color(0.98f, 0.96f, 0.92f);
                float r = h * 0.13f, turn = Range(rng, 0f, 6.3f);
                for (int ring = 0; ring < (close ? 4 : 2); ring++)
                {
                    int n = close ? 12 : 7;
                    float open = ring == 0 ? 1.1f : ring == 1 ? 0.75f : ring == 2 ? 0.45f : 0.2f;
                    for (int k = 0; k < n; k++)
                    {
                        float q = turn + (k + ring * 0.5f) * Mathf.PI * 2f / n;
                        var radial = new Vector3(Mathf.Cos(q), 0f, Mathf.Sin(q));
                        var d = (Vector3.up * (1.2f - open) + radial * open).normalized;
                        float L = r * (1f - ring * 0.12f);
                        var col = ring == 0 && !pink ? petal * 0.92f : pink && ring > 1 ? new Color(0.85f, 0.35f, 0.5f) : petal;
                        var ps = Spine(rng, at + radial * 0.06f * r, d, L, close ? 4 : 2, Vector3.up * 0.4f, 0.05f);
                        AddBlade(b, ps, Halves(ps, Vector3.Cross(Vector3.up, radial), 0f, x => L * 0.28f * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.05f, x), 0.75f))),
                                 col * 0.95f, col, UWPetalBack, close ? 3 : 2, 0f, 1f, close ? -0.3f : 0f);
                    }
                }
                Bead(b, at + Vector3.up * 0.1f * r, new Vector3(0.25f, 0.15f, 0.25f) * r, new Color(0.95f, 0.85f, 0.55f), Vector3.up, close ? 1 : 0);
            }
        }

        // A Victoria leaf: a flat, round floating disc whose rim turns straight up into a low wall
        // (two notches let water drain), quilted green on top, red-purple on the rim and beneath,
        // with radiating ribs under it on a close-up
        static void UWLilyPad(Builder b, System.Random rng, Vector3 centre, float R, Color green, Color red, bool close)
        {
            int nu = close ? 48 : 16, flat = close ? 6 : 3, nv = flat + 3;
            float rimH = R * Range(rng, 0.2f, 0.28f), notch /* photos: the upturned rim ~10-14% of the pad's width */ = Range(rng, 0f, 6.3f), wob = Range(rng, 0f, 6.3f);
            var P = new Vector3[nu, nv];
            var C = new Color[nu, nv];
            for (int i = 0; i < nu; i++)
            {
                float a = i * Mathf.PI * 2f / nu;
                float nd = Mathf.Min(Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, notch * Mathf.Rad2Deg)), Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, notch * Mathf.Rad2Deg + 180f)));
                float wall = rimH * Mathf.SmoothStep(0f, 1f, nd / 12f) * (1f + 0.08f * Mathf.Sin(a * 5f + wob));
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                for (int j = 0; j < nv; j++)
                {
                    float r, y;
                    if (j < flat) { float t = j / (float)flat; r = R * t; y = 0.01f * R * t; }
                    else { float t = (j - flat + 1) / 3f; r = R * (1f + 0.02f * t * t); y = 0.01f * R + wall * Mathf.Sin(t * Mathf.PI * 0.5f); }
                    P[i, j] = centre + dir * r + Vector3.up * y;
                    float t2 = r / R;
                    float quilt = close ? 1f - 0.07f * Mathf.Pow(Mathf.Abs(Mathf.Sin(a * 14f)), 6f) - 0.05f * Mathf.Pow(Mathf.Abs(Mathf.Sin(t2 * 18f)), 6f) : 1f;
                    C[i, j] = j < flat ? green * Mathf.Lerp(1.05f, 0.95f, t2) * quilt : Color.Lerp(green, red, (j - flat + 1) / 3f);
                }
            }
            UWGrid(b, P, C, true, 1f);
            var C2 = new Color[nu, nv];
            var P2 = new Vector3[nu, nv]; // the underside, a hair below the top so the two don't fight
            for (int i = 0; i < nu; i++) for (int j = 0; j < nv; j++) { C2[i, j] = red * 0.85f; C2[i, j].a = 1f; P2[i, j] = P[i, j] - Vector3.up * 0.006f * R; }
            UWGrid(b, P2, C2, true, -1f);
            if (close)
                for (int k = 0; k < 10; k++) // the ribs beneath
                {
                    float a = k * Mathf.PI * 2f / 10f;
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    AddStem(b, new[] { centre - Vector3.up * 0.02f * R, centre + dir * 0.5f * R - Vector3.up * 0.025f * R, centre + dir * 0.95f * R - Vector3.up * 0.01f * R },
                            0.03f * R, 0.012f * R, red * 0.7f, red * 0.8f);
                }
        }

        // Peacock's tail (Padina pavonica), after underwater photos: a small tuft of 2-6 thin, pale fans
        // (2-10 cm) on short stalks, each an ear- or funnel-shape nearly a full circle with one slit,
        // the hollow facing up and out, the rim rolled inward and a little wavy; concentric bands of
        // chalky white lime alternating with buff, and fine darker hair lines. Smooth, not faceted.
        static void UWPadina(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var up = Vector3.up;
            // kept close to its own tan tint now: it was blended so far toward a pale reference
            // buff that it read as plain white once the chalky bands averaged out at map scale
            var buff = Color.Lerp(c, new Color(0.82f, 0.77f, 0.62f), 0.25f);
            var lime = new Color(0.86f, 0.82f, 0.7f);
            AddBlob(b, rng, root + up * 0.015f * s, s * 0.06f, 0.6f, 0, buff * 0.5f); // holdfast
            int n = close ? rng.Next(3, 6) : rng.Next(2, 4), nu = close ? 20 : 12, nv = close ? 13 : 6;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float face = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var outward = new Vector3(Mathf.Cos(face), 0f, Mathf.Sin(face));
                var hub = root + outward * s * (i == 0 ? 0f : Range(rng, 0.04f, 0.09f)) + up * s * Range(rng, 0.05f, 0.1f);
                AddLimb(b, root, hub, s * 0.016f, s * 0.012f, buff * 0.6f);
                // the blade stands up like an ear: its funnel opens outward (axis `ax` near horizontal,
                // tilted up), the blade sweeping round from the stalk with the slit at the bottom
                float tilt = Range(rng, 0.25f, 0.7f);
                var ax = (outward * Mathf.Cos(tilt) + up * Mathf.Sin(tilt)).normalized;
                var e2 = (up - ax * Vector3.Dot(up, ax)).normalized; // "up" in the blade's plane
                var e1 = Vector3.Cross(ax, e2).normalized;
                float R = s * Range(rng, 0.24f, 0.36f) * (i == 0 ? 1.1f : 1f), cup = Range(rng, 0.3f, 0.5f);
                float gap = Range(rng, 0.5f, 1.4f), wob = Range(rng, 0f, 6.3f), ear = Range(rng, 0.1f, 0.22f);
                var shade = Shade(rng, Color.white, 0.06f);
                var P = new Vector3[nu, nv];
                var C = new Color[nu, nv];
                for (int a = 0; a < nu; a++)
                {
                    float ang = Mathf.Lerp(gap, Mathf.PI * 2f - gap, a / (nu - 1f)) - Mathf.PI * 0.5f; // the slit at -pi/2 (along -e2... i.e. toward e2 below)
                    float ra = R * (1f + ear * Mathf.Sin(ang * 0.5f + wob) + 0.04f * Mathf.Sin(ang * 5f + wob));
                    for (int j = 0; j < nv; j++)
                    {
                        float t = j / (nv - 1f), roll = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.8f, 1f, t));
                        float r = ra * (t - 0.05f * roll), hgt = ra * (cup * Mathf.Pow(t, 1.6f) + 0.05f * roll + 0.035f * Mathf.Sin(ang * 3f + wob) * t * t);
                        P[a, j] = hub + (e1 * Mathf.Cos(ang) + e2 * Mathf.Sin(ang)) * r + ax * hgt;
                        // concentric zones: chalky lime and buff rows, a darker hair line between some
                        // (same bands whether close or not now there are enough rows, nv, to show them:
                        // the old far-LOD average washed the whole blade out toward white)
                        Color z = j == nv - 1 ? Color.Lerp(buff, Color.white, 0.4f) : j % 2 == 1 ? lime : j % 4 == 2 ? buff * 0.72f : buff;
                        C[a, j] = z * shade;
                    }
                }
                UWGrid(b, P, C, false, 1f);
                UWGrid(b, P, C, false, -1f); // both faces
            }
        }

        // Dead man's fingers (Codium fragile): a spongy disc holdfast and a bushy tuft of round, felty,
        // dark green branches 3-10 mm thick, forking again and again in twos (dichotomous), with
        // blunt, slightly swollen tips; the branches arch outward, then turn upward.
        static void UWCodium(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.7f * s;
            var green = Color.Lerp(c, new Color(0.34f, 0.46f, 0.2f), 0.45f); // olive / sage green in photos
            Bead(b, root + Vector3.up * 0.01f * H, new Vector3(0.06f, 0.025f, 0.06f) * H, green * 0.7f, Vector3.up, close ? 1 : 0);
            int n = close ? rng.Next(6, 9) : rng.Next(2, 4); // photos: a dense bush of 60-150 tips, tubes ~1/40 of the plant's height
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                UWCodiumBranch(b, rng, root + o * 0.02f * H + Vector3.up * 0.01f * H, (o * Range(rng, 0.5f, 0.9f) + Vector3.up).normalized,
                               (close ? 0.21f : 0.26f) * H, (close ? 0.02f : 0.03f) * H, close ? 4 : 2, Shade(rng, green, 0.05f), close);
            }
        }

        // One Codium branch: a smooth, gently curving tube that forks in two `forks` more times
        static void UWCodiumBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int forks, Color col, bool close)
        {
            int segs = close ? 5 : 3;
            var pts = new List<Vector3> { from };
            var radii = new List<float> { r };
            var p = from;
            var side = Vector3.Cross(dir, Vector3.up);
            side = side.sqrMagnitude > 1e-6f ? side.normalized : Vector3.right;
            float bend = Range(rng, -0.25f, 0.25f);
            for (int k = 1; k <= segs; k++)
            {
                dir = (dir + (Vector3.up * 0.3f + side * bend) / segs).normalized;
                p += dir * len / segs;
                pts.Add(p);
                radii.Add(r * (forks == 0 ? 1f + 0.15f * k / segs : 0.95f));
            }
            SmoothTube(b, pts, radii, Gradient(col * 0.92f, col * (forks == 0 ? 1.12f : 1f), pts.Count), forks == 0, close ? 6 : 4);
            if (forks == 0) return;
            var across = Quaternion.AngleAxis(Range(rng, 0f, 180f), dir) * side;
            float spread = Range(rng, 20f, 32f);
            for (int sgn = -1; sgn <= 1; sgn += 2)
            {
                var d = Quaternion.AngleAxis(sgn * spread, across) * dir;
                bool stop = forks == 1 || rng.NextDouble() < 0.12;
                UWCodiumBranch(b, rng, p, d, len * Range(rng, 0.75f, 0.9f), r * 0.88f, stop ? 0 : forks - 1, col, close);
            }
        }

        // Coral weed (Corallina officinalis): dense tufts of stiff, pink, feather-like fronds up to
        // ~12 cm from a pink crust, each a chain of tiny calcified segments (wider at their tops)
        // linked by flexible joints, branched pinnately in one plane with opposite side branches of
        // the same beaded segments; tips and dead fronds bleached chalk-white.
        static void UWCorallina(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.5f * s;
            var pink = Color.Lerp(c, new Color(0.7f, 0.4f, 0.48f), 0.4f);
            var white = new Color(0.92f, 0.86f, 0.86f);
            Bead(b, root + Vector3.up * 0.008f * H, new Vector3(0.08f, 0.015f, 0.08f) * H, Color.Lerp(pink, white, 0.3f) * 0.85f, Vector3.up, 0); // the crust base
            int fronds = close ? rng.Next(5, 7) : 3;
            for (int i = 0; i < fronds; i++)
            {
                float a = Range(rng, 0f, 6.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = (Vector3.up + o * Range(rng, 0.1f, 0.5f)).normalized;
                float L = H * Range(rng, 0.6f, 1f);
                var col = rng.NextDouble() < 0.15 ? white : Shade(rng, pink, 0.06f);
                var axis = UWJointed(b, rng, root + o * Range(rng, 0f, 0.05f) * H, dir, L, 0.016f * H, close ? 12 : 5, o * 0.4f, col, white, close);
                var plane = Vector3.Cross(dir, Vector3.Cross(o, Vector3.up));
                plane = plane.sqrMagnitude > 1e-4f ? plane.normalized : o;
                int pairs = close ? 8 : 1; // close-set, like a feather
                for (int q = 0; q < pairs; q++) // opposite side branches in the frond's plane, shorter toward the tip
                {
                    int k = 1 + q * (axis.Length - 3) / pairs;
                    float t = k / (axis.Length - 1f);
                    var tan = (axis[k + 1] - axis[k]).normalized;
                    for (int sgn = -1; sgn <= 1; sgn += 2)
                        UWJointed(b, rng, axis[k], (plane * sgn + tan * 0.8f).normalized, L * 0.3f * (1f - 0.6f * t), 0.011f * H, close ? 3 : 2, tan * 0.5f, col, white, close);
                }
            }
        }

        // A jointed, calcified axis: `segs` short segments, each swelling from a narrow, pale joint
        // to a wide top, the last ones bleaching white; returns the joint points
        static Vector3[] UWJointed(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int segs, Vector3 bend, Color col, Color white, bool close)
        {
            var j = Spine(rng, from, dir, len, segs, bend, 0.15f);
            var pts = new List<Vector3>();
            var rr = new List<float>();
            var cc = new List<Color>();
            for (int k = 0; k < segs; k++)
            {
                var segC = Color.Lerp(col, white, Mathf.Clamp01((k - segs + 2.5f) / 2.5f) * 0.7f); // the tips bleach
                pts.Add(j[k]); rr.Add(r * 0.45f); cc.Add(Color.Lerp(segC, white, 0.5f));
                pts.Add(Vector3.Lerp(j[k], j[k + 1], 0.35f)); rr.Add(r * 0.85f); cc.Add(segC);
                pts.Add(Vector3.Lerp(j[k], j[k + 1], 0.85f)); rr.Add(r * 1.15f); cc.Add(segC * 1.05f);
            }
            pts.Add(j[segs]); rr.Add(r * 0.6f); cc.Add(white);
            SmoothTube(b, pts, rr, cc.ToArray(), true, close ? 4 : 3);
            return j;
        }

        // Coralline algae (drawn after Lithothamnion and its kin): rock-hard, chalky pink to mauve
        // crusts spread over the stone, thick and knobbly with short, blunt, warty branches, their
        // growing margins paler; free-living knobbly balls (rhodoliths, maerl) lie loose beside them.
        static void UWCorallineCrust(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float R = 0.9f * s, seed = Range(rng, 0f, 100f);
            var pink = Color.Lerp(c, new Color(0.7f, 0.48f, 0.6f), 0.55f); // lilac-mauve pink in photos
            var pale = new Color(0.93f, 0.86f, 0.87f);
            var knobs = new Vector2[close ? rng.Next(30, 42) : rng.Next(9, 14)]; // photos: crowded small warts // the warty knobs, as points on the crust's plan (unit disc)
            for (int k = 0; k < knobs.Length; k++) { float q = Range(rng, 0f, 6.3f), d = Mathf.Sqrt(Range(rng, 0.02f, 0.8f)); knobs[k] = new Vector2(Mathf.Cos(q) * d, Mathf.Sin(q) * d); }
            float Knobs(float a, float t)
            {
                float rho = Mathf.Cos(t * Mathf.PI * 0.5f), sum = 0f;
                var p = new Vector2(Mathf.Cos(a) * rho, Mathf.Sin(a) * rho);
                foreach (var k in knobs) sum += Mathf.Exp(-(p - k).sqrMagnitude / (close ? 0.006f : 0.012f));
                return Mathf.Min(sum, 1.2f);
            }
            UWLathe(b, root - Vector3.up * 0.01f * R, close ? 64 : 16, close ? 18 : 5,
                    t => new Vector2(R * Mathf.Cos(t * Mathf.PI * 0.5f), 0.25f * R * Mathf.Sin(t * Mathf.PI * 0.5f)),
                    (a, t) => R * (Mathf.Min(1f, (1f - t) * 4f) * 0.05f * UWNoise3(Mathf.Cos(a) * 2f * (1.2f - t), Mathf.Sin(a) * 2f * (1.2f - t), t * 2f, seed)
                                   + 0.16f * Knobs(a, t)
                                   + 0.22f * Mathf.Pow(1f - t, 1.5f) * (0.6f * Mathf.Sin(3f * a + seed) + 0.4f * Mathf.Sin(5f * a + seed * 2f))), // a lobed, irregular outline, not a disc
                    (a, t, y) => Color.Lerp(pale, pink, Mathf.SmoothStep(0f, 1f, t * 5f)) * (0.92f + 0.16f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * 3f, t * 4f)));
            for (int i = close ? 3 : rng.Next(1, 3); i > 0; i--) // rhodoliths
            {
                float q = Range(rng, 0f, 6.3f), rr = R * Range(rng, 0.18f, 0.28f), sd = Range(rng, 0f, 100f);
                var at = root + new Vector3(Mathf.Cos(q), 0f, Mathf.Sin(q)) * R * Range(rng, 1.05f, 1.35f);
                UWLathe(b, at, close ? 16 : 8, close ? 9 : 4,
                        t => { float th = Mathf.Lerp(-1.05f, 1.5708f, t); return new Vector2(rr * Mathf.Cos(th), rr * (Mathf.Sin(th) + 0.87f)); },
                        (a, t) => rr * 0.45f * Mathf.Pow(Mathf.Abs(Mathf.Sin(a * 4f + sd) * Mathf.Sin(t * 7f + sd)), 1.5f), // knobbly, short-branched nodules
                        (a, t, y) => Shade(rng, pink, 0.04f) * (0.95f + 0.1f * t));
            }
        }

        // Submerged leafy-stemmed waterweeds, one builder, `kind` picks the leaf and branching:
        // 0 Elodea canadensis: brittle stems, leaves in whorls of 3, oblong with blunt tips, ~1 cm,
        //   dark green, recurved, crowding into dense leafy heads at the shoot tips;
        // 1 Hydrilla verticillata: whorls of 4-5 narrow, saw-toothed leaves on evenly spaced nodes,
        //   long stems that branch freely near the top into a canopy under the surface;
        // 2 Najas (N. marina): low, bushy, forked again and again; narrow leaves in pairs or threes
        //   with coarse spiny teeth;
        // 3 Myriophyllum spicatum: whorls of 4 feather-like leaves, each a midrib with 12-21 pairs of
        //   thread-fine segments; reddish stem tips and a small reddish flower spike above the water.
        static void UWWaterweed(Builder b, System.Random rng, Vector3 root, float s, Color c, int kind)
        {
            bool close = UWCloseUp;
            float h = (kind == 2 ? 1.8f : 2.6f) * s;
            var green = kind == 0 ? Color.Lerp(c, new Color(0.2f, 0.42f, 0.14f), 0.4f)
                      : kind == 1 ? Color.Lerp(c, new Color(0.3f, 0.55f, 0.2f), 0.3f)
                      : kind == 2 ? Color.Lerp(c, new Color(0.38f, 0.5f, 0.22f), 0.3f)
                      : Color.Lerp(c, new Color(0.34f, 0.48f, 0.2f), 0.3f);
            int stems = kind == 3 && close ? rng.Next(2, 4) : kind == 2 && close ? 2 : close ? rng.Next(3, 5) : rng.Next(2, 4);
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Jitter(rng, 0.2f * h) + Vector3.up * 0.01f * h;
                float H = h * Range(rng, 0.75f, 1.05f);
                var spine = Spine(rng, foot, (Vector3.up + Random3(rng) * 0.25f).normalized, H, close ? 10 : 5, Random3(rng) * 0.5f, 0.3f);
                UWWeedShoot(b, rng, spine, kind, h, green, close, 0, foot.y + H);
            }
        }

        // One shoot of UWWaterweed: the stem, its leaf whorls and (depth permitting) side shoots
        static void UWWeedShoot(Builder b, System.Random rng, Vector3[] spine, int kind, float h, Color green, bool close, int depth, float surface)
        {
            var red = new Color(0.62f, 0.3f, 0.2f);
            var stemC = kind == 3 ? Color.Lerp(green, red, 0.35f) : green * 0.8f;
            AddStem(b, spine, (depth == 0 ? 0.006f : 0.0045f) * h, 0.004f * h, stemC * 0.85f, kind == 3 ? Color.Lerp(stemC, red, 0.5f) : stemC);
            int n = spine.Length;
            int whorls = close ? (kind == 3 ? 13 : kind == 2 ? 10 : kind == 1 ? 13 : 22) : (kind == 3 ? 4 : kind == 0 ? 8 : 6);
            int per = kind == 0 ? 3 : kind == 1 ? (rng.NextDouble() < 0.5 ? 4 : 5) : kind == 2 ? 3 : 4;
            float L = h * (kind == 0 ? 0.065f : kind == 1 ? 0.075f : kind == 2 ? 0.09f : close ? 0.16f : 0.11f); // drawn a little larger than life so the leafy cords read
            float W = h * (kind == 0 ? 0.014f : kind == 1 ? 0.007f : kind == 2 ? 0.006f : 0.004f) * (close ? 1f : kind == 3 ? 3f : 2.2f);
            if (!close) L *= 1.5f; // on the map: fewer, bolder leaves, or the thin ones vanish to nothing
            for (int k = 0; k < whorls; k++)
            {
                float t = kind == 0 ? Mathf.Pow((k + 1f) / whorls, 0.55f) : (k + 1f) / whorls; // Elodea's leaves crowd toward the tip
                float fi = t * (n - 1);
                int i0 = Mathf.Min((int)fi, n - 2);
                var p = Vector3.Lerp(spine[i0], spine[i0 + 1], Mathf.Min(1f, fi - i0));
                var tan = (spine[i0 + 1] - spine[i0]).normalized;
                var u = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
                float spin = k * (180f / per) + Range(rng, -15f, 15f);
                float Lk = L * Mathf.Lerp(1f, kind == 0 ? 0.75f : 0.85f, t * t);
                var col = Shade(rng, green, 0.05f) * Mathf.Lerp(0.85f, 1.08f, t);
                if (kind == 3 && t > 0.8f) col = Color.Lerp(col, red, 0.4f);
                for (int w = 0; w < per; w++)
                {
                    var radial = Quaternion.AngleAxis(spin + w * 360f / per, tan) * u;
                    var across = Vector3.Cross(tan, radial).normalized;
                    if (kind == 0) // oblong, blunt, curving back down toward the stem below
                    {
                        var d = (radial + tan * 0.9f).normalized;
                        var ls = Spine(rng, p, d, Lk, close ? 3 : 1, radial * 0.5f - tan * 0.7f, 0.05f);
                        AddBlade(b, ls, Halves(ls, across, 0f, x => W * (x > 0.7f ? Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow((x - 0.7f) / 0.3f, 2f))) + 0.15f : Mathf.Lerp(0.55f, 1f, Mathf.Min(1f, x * 5f)))),
                                 col * 0.9f, col * 1.05f, BladeUnder, close ? 3 : 2, 0f, 1f, close ? -0.2f : 0f);
                    }
                    else if (kind == 1 || kind == 2) // narrow and toothed (Najas coarsely), spreading or arching
                    {
                        var d = (radial + tan * (kind == 1 ? 0.5f : 0.7f)).normalized;
                        int segs = close ? (kind == 2 ? 6 : 5) : 1;
                        float teeth = kind == 2 ? 0.9f : 0.5f;
                        var ls = Spine(rng, p, d, Lk, segs, (kind == 2 ? radial * 0.4f : -tan * 0.2f) , 0.08f);
                        AddBlade(b, ls, Halves(ls, across, 0f, x => W * (1f - 0.6f * x) * (close && x > 0.05f ? 1f + teeth * Mathf.Max(0f, Mathf.Sin(x * segs * Mathf.PI)) : 1f)),
                                 col * 0.9f, col * 1.05f, BladeUnder, 2);
                    }
                    else // a feather: midrib with paired thread segments
                    {
                        var d = (radial + tan * (close ? 0.6f : 0.25f)).normalized; // angled up, longer than the internode (photos), tips drooping a little
                        var ls = Spine(rng, p, d, Lk, 2, -tan * 0.15f, 0.05f);
                        AddBlade(b, ls, Halves(ls, across, 0f, x => W * 0.6f), col * 0.9f, col, BladeUnder, 2);
                        int pairs = close ? 11 : 1;
                        for (int q = 0; q < pairs; q++)
                        {
                            float x = (q + 1f) / (pairs + 1f);
                            var m = Vector3.Lerp(ls[0], ls[2], x);
                            float pl = Lk * (close ? 0.42f : 0.32f) * (1f - 0.6f * x);
                            var sideA = (across + d * 0.6f).normalized * pl;
                            var sideB = (-across + d * 0.6f).normalized * pl;
                            if (close) // each thread a thin two-sided sliver (2 tris a side: the plant has thousands)
                            {
                                var fn = Vector3.Cross(d, across).normalized; // the sliver stands across the leaf plane, as the old ribbons did
                                UWTooth(b, m - fn * W * 1.0f, m + fn * W * 1.0f, m + sideA, Vector3.Cross(sideA, fn), col * 1.03f);
                                UWTooth(b, m - fn * W * 1.0f, m + fn * W * 1.0f, m + sideB, Vector3.Cross(sideB, fn), col * 1.03f);
                                continue;
                            }
                            var strip = new[] { m + sideB, m, m + sideA };
                            AddBlade(b, strip, Halves(strip, Vector3.Cross(d, across), 0f, y => W * 0.5f), col, col * 1.06f, BladeUnder, 2);
                        }
                    }
                }
            }
            // side shoots: Hydrilla and Najas branch freely (Najas forks again), the others now and then
            int kids = depth >= (kind == 2 && close ? 2 : 1) ? 0 : kind == 2 ? rng.Next(1, 3) : kind == 1 ? (close ? 2 : rng.Next(0, 2)) : (rng.NextDouble() < (close ? 0.8 : 0.3) ? 1 : 0);
            for (int q = 0; q < kids; q++)
            {
                float t = kind == 1 ? Range(rng, 0.55f, 0.8f) : Range(rng, 0.3f, 0.6f);
                int i0 = Mathf.Min((int)(t * (n - 1)), n - 2);
                var from = spine[i0];
                var tan = (spine[i0 + 1] - spine[i0]).normalized;
                var side = Vector3.Cross(tan, Random3(rng)).normalized;
                float len = (spine[n - 1] - spine[0]).magnitude * (1f - t) * Range(rng, 0.7f, 1f);
                var d = (tan + side * (kind == 1 ? 0.9f : 0.6f)).normalized;
                var sp = Spine(rng, from, d, len, Mathf.Max(3, n / 2), (kind == 1 ? -Vector3.up * 0.2f : Vector3.up * 0.3f) + side * 0.2f, 0.2f);
                UWWeedShoot(b, rng, sp, kind, h, green, close, depth + 1, surface);
            }
            // Myriophyllum: the flower spike, just clear of the water, at the main stem's top
            if (kind == 3 && depth == 0)
            {
                var top = spine[n - 1];
                var s0 = new Vector3(top.x, Mathf.Max(top.y, surface - 0.02f * h), top.z);
                var s1 = s0 + Vector3.up * 0.13f * h;
                AddLimb(b, top, s1, 0.004f * h, 0.003f * h, Color.Lerp(stemC, red, 0.6f));
                if (close)
                    for (int q = 0; q < 6; q++) // whorls of tiny reddish flowers
                    {
                        var at = Vector3.Lerp(s0 + Vector3.up * 0.03f * h, s1, q / 5.5f);
                        for (int e = 0; e < 4; e++)
                        {
                            var dq = Quaternion.AngleAxis(e * 90f + q * 45f, Vector3.up) * Vector3.right;
                            Bead(b, at + dq * 0.006f * h, Vector3.one * 0.005f * h, Color.Lerp(red, new Color(0.85f, 0.55f, 0.5f), 0.3f), dq, 0);
                        }
                    }
            }
        }

        // Greater bladderwort (Utricularia vulgaris): rootless, floating just under the surface;
        // long, more or less horizontal stems set with alternate leaves cut again and again into
        // hair-fine forked segments, which carry many small (2-5 mm) translucent bladder traps; in
        // summer bare stalks stand out of the water with a few yellow, two-lipped, spurred flowers.
        static void UWBladderwort(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.4f * s, y0 = 0.6f * h;
            var green = Color.Lerp(c, new Color(0.42f, 0.55f, 0.22f), 0.3f);
            var bladder = new Color(0.55f, 0.6f, 0.35f);
            var yellow = new Color(0.98f, 0.82f, 0.15f);
            int stems = close ? rng.Next(2, 4) : 2;
            for (int i = 0; i < stems; i++)
            {
                float a = Range(rng, 0f, 6.3f);
                var dir = new Vector3(Mathf.Cos(a), Range(rng, -0.05f, 0.05f), Mathf.Sin(a));
                var start = root + Jitter(rng, 0.1f * h) + Vector3.up * y0 * Range(rng, 0.9f, 1.05f);
                float len = h * Range(rng, 0.7f, 0.95f);
                var stem = Spine(rng, start, dir, len, close ? 10 : 5, new Vector3(-dir.z, 0f, dir.x) * Range(rng, -0.8f, 0.8f), 0.15f);
                for (int k = 0; k < stem.Length; k++) stem[k].y = start.y + (stem[k].y - start.y) * 0.3f; // it lies flat in the water
                AddStem(b, stem, 0.006f * h, 0.004f * h, green * 0.8f, green * 0.9f);
                int leaves = close ? 20 : 5; // crowded: the shoot reads as a bushy feathery cord (photos)
                for (int k = 0; k < leaves; k++)
                {
                    float t = (k + 0.5f) / leaves, fi = t * (stem.Length - 1);
                    int i0 = Mathf.Min((int)fi, stem.Length - 2);
                    var p = Vector3.Lerp(stem[i0], stem[i0 + 1], fi - i0);
                    var tan = (stem[i0 + 1] - stem[i0]).normalized;
                    var side = Vector3.Cross(Vector3.up, tan).normalized * (k % 2 == 0 ? 1f : -1f);
                    var d = (side + tan * 0.4f + Vector3.down * Range(rng, 0.1f, 0.5f)).normalized;
                    float L = h * Range(rng, 0.16f, 0.22f) * (1f - 0.35f * t);
                    UWBladderLeaf(b, rng, p, d, L, close ? 3 : 1, h, Shade(rng, green, 0.06f), bladder, close);
                }
                // a flower stalk from the middle of the stem, up out of the water
                if (rng.NextDouble() < (close ? 0.9 : 0.6))
                {
                    var p = stem[stem.Length / 2];
                    var top = p + Vector3.up * h * Range(rng, 0.3f, 0.4f) + Jitter(rng, 0.03f * h);
                    AddStem(b, new[] { p, Vector3.Lerp(p, top, 0.5f) + Jitter(rng, 0.01f * h), top }, 0.0045f * h, 0.0035f * h, green * 0.75f, green * 0.8f);
                    int fl = close ? rng.Next(4, 7) : 3;
                    for (int q = 0; q < fl; q++)
                    {
                        var at = Vector3.Lerp(p, top, 0.7f + 0.3f * q / Mathf.Max(1, fl - 1));
                        var fd = Quaternion.AngleAxis(q * 140f, Vector3.up) * Vector3.right;
                        var fc = at + fd * 0.025f * h;
                        AddLimb(b, at, fc, 0.002f * h, 0.002f * h, green * 0.8f);
                        // the lower lip, broad and bulging (the 'palate'), the upper lip small, the spur below
                        Bead(b, fc + fd * 0.01f * h, new Vector3(0.022f, 0.013f, 0.022f) * h, yellow, Vector3.up, close ? 1 : 0);
                        if (close)
                        {
                            Bead(b, fc + Vector3.up * 0.012f * h, new Vector3(0.011f, 0.006f, 0.009f) * h, yellow * 0.95f, fd, 0);
                            Bead(b, fc + fd * 0.015f * h + Vector3.up * 0.004f * h, new Vector3(0.006f, 0.004f, 0.006f) * h, new Color(0.95f, 0.55f, 0.1f), Vector3.up, 0); // orange-streaked palate
                            AddLimb(b, fc, fc - fd * 0.012f * h - Vector3.up * 0.014f * h, 0.004f * h, 0.0015f * h, yellow * 0.85f);
                        }
                    }
                }
            }
        }

        // One bladderwort leaf: a hair-fine segment that forks `forks` times, with bladders on it
        static void UWBladderLeaf(Builder b, System.Random rng, Vector3 p, Vector3 d, float L, int forks, float h, Color col, Color bladder, bool close)
        {
            var across = Vector3.Cross(d, Vector3.up).normalized;
            if (across.sqrMagnitude < 0.01f) across = Vector3.right;
            var seg = Spine(rng, p, d, L * 0.45f, 1, Vector3.zero, 0.2f);
            AddBlade(b, seg, Halves(seg, across, 0f, x => (close ? 0.004f : 0.01f) * h), col * 0.9f, col, BladeUnder, 2);
            var end = seg[seg.Length - 1];
            if (rng.NextDouble() < (close ? 0.55 : 0.4)) // a bladder trap on a short stalk
                Bead(b, Vector3.Lerp(seg[0], end, 0.6f) + Vector3.down * 0.008f * h, Vector3.one * (close ? 0.009f : 0.012f) * h, Shade(rng, bladder, 0.08f), d, 0);
            if (forks <= 0) return;
            for (int f = -1; f <= 1; f += 2)
            {
                var d2 = (Quaternion.AngleAxis(f * Range(rng, 20f, 35f), Vector3.up) * d).normalized;
                UWBladderLeaf(b, rng, end, d2, L * 0.6f, forks - 1, h, col, bladder, close);
            }
        }

        // Water soldier (Stratiotes aloides): a floating 'aloe' - a dense rosette of 20-30 stiff,
        // sword-shaped leaves 15-40 cm long, triangular in section, their edges set with sharp
        // forward teeth; inner leaves upright, outer ones spreading; it hangs in the water with long
        // white-green roots trailing to the mud (rising to the surface to flower in summer: a white,
        // three-petalled flower on a short stalk at the centre).
        static void UWWaterSoldier(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 1.6f * s;
            var green = Color.Lerp(c, new Color(0.38f, 0.55f, 0.24f), 0.35f);
            int rosettes = close ? 1 : rng.Next(1, 3);
            for (int r = 0; r < rosettes; r++)
            {
                var foot = root + Jitter(rng, 0.3f * h) * r + Vector3.up * h * Range(rng, 0.12f, 0.25f);
                float scale = r == 0 ? 1f : Range(rng, 0.55f, 0.75f); // an offset plantlet beside the parent
                if (close) // the trailing roots
                    for (int k = 0; k < 7; k++)
                    {
                        var to = new Vector3(foot.x, root.y, foot.z) + Jitter(rng, 0.15f * h);
                        AddStem(b, new[] { foot, Vector3.Lerp(foot, to, 0.5f) + Jitter(rng, 0.04f * h), to }, 0.004f * h, 0.002f * h, new Color(0.75f, 0.78f, 0.62f), new Color(0.6f, 0.62f, 0.48f));
                    }
                else AddLimb(b, foot, new Vector3(foot.x, root.y, foot.z), 0.006f * h, 0.003f * h, new Color(0.7f, 0.72f, 0.58f));
                int n = close ? 26 : 11;
                for (int k = 0; k < n; k++)
                {
                    float t = k / (n - 1f); // 0: outermost .. 1: innermost
                    float a = k * 137.5f * Mathf.Deg2Rad;
                    var radial = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float tilt = Mathf.Lerp(65f, 12f, t) * Mathf.Deg2Rad;
                    var d = (Vector3.up * Mathf.Cos(tilt) + radial * Mathf.Sin(tilt)).normalized;
                    float L = h * scale * Range(rng, 0.42f, 0.55f) * Mathf.Lerp(1f, 0.7f, t);
                    var ls = Spine(rng, foot + radial * 0.02f * h, d, L, close ? 8 : 3, radial * 0.25f, 0.05f);
                    float W = h * scale * 0.045f;
                    int segs = ls.Length - 1;
                    var col = Shade(rng, green, 0.05f) * Mathf.Lerp(0.9f, 1.08f, t);
                    AddBlade(b, ls, Halves(ls, Vector3.Cross(Vector3.up, radial), 0f,
                                 x => W * (1f - x) * (close && x > 0.08f && x < 0.92f ? 1f + 0.25f * Mathf.Max(0f, Mathf.Sin(x * segs * Mathf.PI)) : 1f)),
                             col * 0.85f, col * 1.05f, BladeUnder, 3, 0f, 1f, -0.35f); // channelled above, keeled below
                }
                if (close && r == 0) // a white flower at the heart
                {
                    var fc = foot + Vector3.up * 0.2f * h;
                    AddLimb(b, foot, fc, 0.006f * h, 0.005f * h, green * 0.8f);
                    for (int q = 0; q < 3; q++)
                    {
                        float a = q * 120f * Mathf.Deg2Rad;
                        var rd = new Vector3(Mathf.Cos(a), 0.25f, Mathf.Sin(a)).normalized;
                        var ps = Spine(rng, fc, rd, 0.08f * h, 3, Vector3.up * 0.3f, 0f);
                        AddBlade(b, ps, Halves(ps, Vector3.Cross(Vector3.up, rd), 0f, x => 0.045f * h * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.05f, x), 0.7f))),
                                 new Color(0.97f, 0.97f, 0.94f), new Color(1f, 1f, 1f), UWPetalBack, 3, 0.15f, 2f, -0.1f);
                    }
                    Bead(b, fc + Vector3.up * 0.008f * h, Vector3.one * 0.012f * h, new Color(0.95f, 0.8f, 0.3f), Vector3.up, 0);
                }
            }
        }

        // Amazon sword (Echinodorus grisebachii 'bleheri' type): a dense rosette of 20-40 leaves,
        // each a long, slender, arching stalk and a lance-shaped blade with 3-5 curved veins along
        // it, bright mid green, the outer leaves arching out and down, the young ones upright.
        static void UWAmazonSword(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.4f * s;
            var green = Color.Lerp(c, new Color(0.3f, 0.6f, 0.22f), 0.3f);
            int n = close ? 20 : 9;
            for (int k = 0; k < n; k++)
            {
                float t = k / (n - 1f);
                float a = k * 137.5f * Mathf.Deg2Rad;
                var radial = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float tilt = Mathf.Lerp(55f, 10f, t) * Mathf.Deg2Rad;
                var d = (Vector3.up * Mathf.Cos(tilt) + radial * Mathf.Sin(tilt)).normalized;
                float L = h * Range(rng, 0.4f, 0.5f) * Mathf.Lerp(1f, 0.75f, t);
                var col = Shade(rng, green, 0.06f) * Mathf.Lerp(0.88f, 1.1f, t);
                // stalk, then the blade carrying on along its arch and drooping at the outer edge
                var all = Spine(rng, root + radial * 0.01f * h, d, L, close ? 16 : 4, radial * Mathf.Lerp(1.3f, 0.4f, t) - Vector3.up * 0.4f, 0.05f);
                int cut = all.Length * 2 / 5;
                var stalk = new Vector3[cut + 1];
                System.Array.Copy(all, stalk, cut + 1);
                var blade = new Vector3[all.Length - cut];
                System.Array.Copy(all, cut, blade, 0, blade.Length);
                AddStem(b, stalk, 0.006f * h, 0.005f * h, col * 0.8f, col * 0.9f);
                float W = h * Range(rng, 0.045f, 0.055f) * (1f - 0.2f * t);
                AddBlade(b, blade, Halves(blade, Vector3.Cross(Vector3.up, radial), Range(rng, -0.3f, 0.3f), x => W * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.03f, x), 0.75f))),
                         x => col * (close ? 1f - 0.08f * Mathf.Abs(Mathf.Sin(x * 9f)) : 1f), BladeUnder, close ? 5 : 3, close ? 0.08f : 0f, 2f, close ? -0.12f : 0f);
            }
            // close-up: one flowering scape (wild plants, iNaturalist photos): a bare stalk taller
            // than the leaves with 3 whorls of small white three-petalled flowers
            if (close)
            {
                var sc = Spine(rng, root, (Vector3.up + Random3(rng) * 0.15f).normalized, h * 0.62f, 8, Random3(rng) * 0.3f, 0.05f);
                AddStem(b, sc, 0.005f * h, 0.003f * h, green * 0.75f, green * 0.9f);
                for (int q = 0; q < 3; q++)
                {
                    var at = sc[3 + q * 2];
                    for (int e = 0; e < 4; e++)
                    {
                        var dq = Quaternion.AngleAxis(e * 90f + q * 40f, Vector3.up) * Vector3.right;
                        var fc = at + dq * 0.03f * h + Vector3.up * 0.01f * h;
                        AddLimb(b, at, fc, 0.002f * h, 0.0015f * h, green * 0.85f);
                        for (int pe = 0; pe < 3; pe++)
                        {
                            var pd = Quaternion.AngleAxis(pe * 120f + e * 30f, Vector3.up) * Vector3.right;
                            Bead(b, fc + pd * 0.007f * h, new Vector3(0.009f, 0.003f, 0.007f) * h, new Color(0.96f, 0.96f, 0.92f), pd, 0);
                        }
                        Bead(b, fc + Vector3.up * 0.002f * h, Vector3.one * 0.004f * h, new Color(0.9f, 0.8f, 0.3f), Vector3.up, 0);
                    }
                }
            }
        }

        // Water trumpet (Cryptocoryne, drawn as C. wendtii): a low rosette of lance-shaped leaves on
        // short stalks, the edges wavy, olive-bronze above and reddish-brown beneath; now and then
        // a spathe: a long, slender tube rising from the base and opening at the top into a short,
        // twisted, maroon blade (the 'trumpet') with a yellowish throat.
        static void UWWaterTrumpet(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 1.6f * s;
            var bronze = Color.Lerp(c, new Color(0.34f, 0.4f, 0.2f), 0.45f); // olive green with a bronze cast
            var maroon = new Color(0.45f, 0.14f, 0.14f);
            int plants = close ? 1 : rng.Next(1, 3);
            for (int p = 0; p < plants; p++)
            {
                var foot = root + Jitter(rng, 0.3f * h) * p;
                int n = close ? 12 : 6;
                for (int k = 0; k < n; k++)
                {
                    float t = k / (n - 1f);
                    float a = k * 137.5f * Mathf.Deg2Rad;
                    var radial = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float tilt = Mathf.Lerp(60f, 25f, t) * Mathf.Deg2Rad;
                    var d = (Vector3.up * Mathf.Cos(tilt) + radial * Mathf.Sin(tilt)).normalized;
                    var stalk = Spine(rng, foot, d, h * Range(rng, 0.12f, 0.18f), 2, radial * 0.3f, 0.05f);
                    var col = Shade(rng, bronze, 0.08f) * Mathf.Lerp(0.9f, 1.1f, t);
                    AddStem(b, stalk, 0.005f * h, 0.004f * h, Color.Lerp(col, maroon, 0.4f), col);
                    var top = stalk[stalk.Length - 1];
                    var bd = (top - stalk[stalk.Length - 2]).normalized;
                    var blade = Spine(rng, top, bd, h * Range(rng, 0.26f, 0.34f), close ? 8 : 3, radial * 0.6f - Vector3.up * 0.4f, 0.05f);
                    float W = h * 0.06f;
                    AddBlade(b, blade, Halves(blade, Vector3.Cross(radial, Vector3.up), Range(rng, -0.4f, 0.4f), x => W * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.04f, x), 0.65f))),
                             col * 0.9f, col * 1.05f, new Color(0.9f, 0.7f, 0.62f), close ? 5 : 3, close ? 0.35f : 0.15f, 4f, 0f, Range(rng, 0f, 6f)); // reddish beneath
                }
                if (p == 0 && rng.NextDouble() < (close ? 1.0 : 0.35)) // the spathe
                {
                    var top = foot + Vector3.up * 0.45f * h + Jitter(rng, 0.06f * h);
                    AddStem(b, new[] { foot, Vector3.Lerp(foot, top, 0.5f) + Jitter(rng, 0.03f * h), top }, 0.008f * h, 0.012f * h, maroon * 1.2f, Color.Lerp(maroon, bronze, 0.3f));
                    if (close) Bead(b, top + Vector3.up * 0.01f * h, new Vector3(0.02f, 0.008f, 0.02f) * h, new Color(0.85f, 0.7f, 0.3f), Vector3.up, 0); // yellow throat
                    var limb = Spine(rng, top, (Vector3.up + Random3(rng) * 0.3f).normalized, 0.14f * h, close ? 6 : 2, Random3(rng) * 0.6f, 0.1f);
                    AddBlade(b, limb, Halves(limb, Vector3.right, 2.6f, x => 0.03f * h * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.04f, x), 0.6f))),
                             maroon, maroon * 1.25f, BladeUnder, 3, 0.4f, 3f, -0.2f);
                }
            }
        }

        // Greater water moss (Fontinalis antipyretica): long, dark olive-green, sparsely branched
        // stems, anchored to a stone and trailing downstream along the current; the leaves in three
        // ranks, overlapping, ovate-lanceolate (4-8 mm) and sharply folded along a keel, so each
        // stem reads as a three-sided, scaly cord.
        static void UWWaterMoss(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 4.5f * s;
            var green = Color.Lerp(c, new Color(0.2f, 0.32f, 0.14f), 0.35f);
            var rock = new Color(0.55f, 0.52f, 0.46f);
            float fa = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(fa), 0f, Mathf.Sin(fa));
            float R = 0.12f * h, seed = Range(rng, 0f, 100f);
            UWBoulder(b, root - Vector3.up * 0.05f * h, new Vector3(R, R * 0.7f, R * 0.85f), Range(rng, 0f, 360f), seed,
                      (p, n) => Color.Lerp(rock * (0.75f + 0.25f * Mathf.PerlinNoise(seed + p.x * 4f, p.z * 4f + p.y * 3f)), green * 0.8f, Mathf.Clamp01(n.y + 0.2f) * 0.6f), close ? 9 : 4); // moss-stained on top
            int stems = close ? 9 : rng.Next(3, 5);
            for (int i = 0; i < stems; i++)
            {
                var side = new Vector3(-flow.z, 0f, flow.x);
                var from = root + Vector3.up * R * Range(rng, 0.35f, 0.5f) + flow * R * 0.3f + side * Range(rng, -0.45f, 0.45f) * R; // held fast on the stone
                var d = (flow + Vector3.up * 0.15f + side * Range(rng, -0.35f, 0.35f)).normalized;
                float len = h * Range(rng, 0.6f, 0.95f);
                var st = Spine(rng, from, d, len, close ? 12 : 5, -Vector3.up * 0.5f + side * Range(rng, -0.4f, 0.4f), 0.2f);
                for (int k = 0; k < st.Length; k++) // borne up in the current in a long, low arch, sagging toward the bed at the tips
                {
                    float t = k / (st.Length - 1f);
                    st[k].y = Mathf.Max(from.y + h * (0.22f * Mathf.Sin(Mathf.PI * 0.8f * t) - 0.1f * t) + h * 0.02f * Mathf.Sin(t * 9f + i), root.y + 0.02f * h);
                }
                UWMossStem(b, rng, st, h, green, close, true);
            }
        }

        static void UWMossStem(Builder b, System.Random rng, Vector3[] st, float h, Color green, bool close, bool branch)
        {
            AddStem(b, st, 0.009f * h, 0.006f * h, green * 0.6f, green * 0.75f);
            int n = st.Length, rows = close ? 30 : 5;
            for (int k = 0; k < rows; k++)
            {
                float t = (k + 0.5f) / rows, fi = t * (n - 1);
                int i0 = Mathf.Min((int)fi, n - 2);
                var p = Vector3.Lerp(st[i0], st[i0 + 1], fi - i0);
                var tan = (st[i0 + 1] - st[i0]).normalized;
                var u = Vector3.Cross(tan, Vector3.up).normalized;
                if (u.sqrMagnitude < 0.01f) u = Vector3.right;
                var radial = Quaternion.AngleAxis(k * 120f + 40f * k / 3, tan) * u; // three ranks, slowly twisting
                var d = (tan * 1.4f + radial).normalized; // pressed forward, overlapping the next
                float L = h * (close ? 0.045f : 0.07f) * (1f - 0.25f * t);
                var ls = Spine(rng, p, d, L, close ? 2 : 1, tan * 0.3f, 0.02f);
                var col = Shade(rng, green, 0.08f) * Mathf.Lerp(0.9f, 1.15f, t);
                AddBlade(b, ls, Halves(ls, Vector3.Cross(d, radial).normalized, 0f, x => L * 0.38f * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.05f, x), 0.6f))),
                         col * 0.85f, col, BladeUnder, 3, 0f, 1f, close ? 0.45f : 0.3f); // folded on the keel
            }
            if (branch && n > 4 && rng.NextDouble() < (close ? 0.8 : 0.4)) // a side branch
            {
                int i0 = n / 3;
                var tan = (st[i0 + 1] - st[i0]).normalized;
                var d = (tan + Vector3.Cross(tan, Vector3.up).normalized * Range(rng, -0.7f, 0.7f)).normalized;
                d.y = Mathf.Min(d.y, 0.1f); // trailing with the current, not climbing
                var sb = Spine(rng, st[i0], d.normalized, (st[n - 1] - st[i0]).magnitude * 0.6f, Mathf.Max(3, n / 2), -Vector3.up * 0.15f, 0.2f);
                for (int k = 0; k < sb.Length; k++) sb[k].y = Mathf.Max(sb[k].y, st[n - 1].y);
                UWMossStem(b, rng, sb, h, green, close, false);
            }
        }

        // Marimo (Aegagropila linnaei): dense, velvety balls of radiating, branched green
        // filaments, a few cm to 20+ cm across, lying in groups on the lake floor, the tops lit
        // brighter green, the undersides darker, flattened a little where they rest.
        static void UWMarimo(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var green = Color.Lerp(c, new Color(0.22f, 0.42f, 0.16f), 0.4f);
            int balls = close ? rng.Next(4, 7) : rng.Next(3, 6);
            for (int i = 0; i < balls; i++)
            {
                float r = s * (i == 0 ? Range(rng, 0.28f, 0.36f) : Range(rng, 0.1f, 0.26f));
                var foot = root + Jitter(rng, 0.7f * s) - Vector3.up * 0.06f * r;
                float seed = Range(rng, 0f, 100f), sq = Range(rng, 0.85f, 0.95f);
                var col = Shade(rng, green, 0.08f);
                UWLathe(b, foot, close ? 40 : 10, close ? 20 : 6,
                        t => { float th = Mathf.Lerp(-1.5708f, 1.5708f, t); return new Vector2(r * Mathf.Cos(th), r * sq * (Mathf.Sin(th) + 1f)); },
                        (a, t) => close ? r * 0.06f * (UWNoise(a * 6f, t * 12f, seed) - 0.5f) + r * 0.025f * Mathf.PerlinNoise(a * 25f + seed, t * 40f) : 0f, // the velvet pile
                        (a, t, y) => col * Mathf.Lerp(0.55f, 1.12f, Mathf.SmoothStep(0f, 1f, t)) * (close ? 0.92f + 0.16f * Mathf.PerlinNoise(a * 25f + seed, t * 40f) : 1f));
            }
        }

        // ---- Dasyclads (Dasycladales, green algae: one giant cell, a central stem ringed by whorls
        // of branches, mostly sheathed in lime) ----
        // One parametric builder for the living genera and the fossil ones; UWDasyKinds holds each
        // genus's settings. For the fossils only the calcified sleeve is known (thin sections and
        // etched specimens: shape, size, pore pattern); the green living top, the hairs and the
        // colours are inferred from living Neomeris, Dasycladus and Cymopolia.
        enum UWDasyShape { Cylinder, Club, Annulated, Beads, BallOnStalk, Ball, Cups, Stars, Umbrella, Branched }
        enum UWDasyPores { Whorls, Scattered, Clusters, Facets, Vesicles }

        sealed class UWDasy
        {
            public UWDasyShape shape;
            public UWDasyPores pores = UWDasyPores.Whorls;
            public float h = 1f, r = 0.06f, r2 = 0f;    // thallus height and radius (× s); r2: a cup's, ray's or cap's radius
            public int n = 5;                            // thalli in a close-up clump (a tile draws about half)
            public int whorls = 16, perWhorl = 12;       // pore rows up a thallus (per bead for Beads) and pores round a row
            public float pore = 0.35f;                   // a pore's radius as a share of the row spacing
            public float lime = 0.8f;                    // how white the lime sleeve is (0 green .. 1 chalk white)
            public float tip = 0.22f;                    // the green, living top's share of the height
            public bool tuft;                            // a tuft of green hairs at each tip (Neomeris, Cymopolia)
            public int forks;                            // forkings (Cymopolia, Anthracoporella)
            public int beads = 8;                        // beads in a chain (Beads)
            public float lean = 0.25f;                   // how far the thalli lean and curve
            public int rings;                            // annular constrictions (Diplopora)
            public float spread = 0.45f;                 // clump radius (× s)
            public bool fragments;                       // broken sleeve pieces lying on the bed
        }

        static readonly Dictionary<string, UWDasy> UWDasyKinds = new()
        {
            // living
            ["acetabularia"] = new UWDasy { shape = UWDasyShape.Umbrella, h = 1.1f, r = 0.012f, r2 = 0.14f, n = 11, perWhorl = 34, lime = 0.75f, spread = 0.5f, lean = 0.3f },
            ["neomeris"] = new UWDasy { shape = UWDasyShape.Club, h = 0.75f, r = 0.062f, n = 6, whorls = 30, perWhorl = 16, pore = 0.07f, lime = 0.3f, tip = 0.45f, tuft = true, lean = 0.4f, spread = 0.4f }, // iNat photos: slender, finely ringed, bright green fingers, chalky only low down
            ["cymopolia"] = new UWDasy { shape = UWDasyShape.Beads, h = 1.5f, r = 0.06f, n = 3, whorls = 4, perWhorl = 10, pore = 0.32f, lime = 0.97f, tip = 0f, tuft = true, forks = 3, beads = 14, lean = 0.35f },
            // Permian
            ["mizzia"] = new UWDasy { shape = UWDasyShape.Beads, h = 1.1f, r = 0.075f, n = 4, whorls = 4, perWhorl = 10, pore = 0.36f, lime = 0.85f, beads = 9, lean = 0.3f, fragments = true },
            // Triassic
            ["diplopora"] = new UWDasy { shape = UWDasyShape.Annulated, h = 1.45f, r = 0.06f, n = 5, rings = 8, whorls = 16, perWhorl = 8, pore = 0.3f, lime = 0.85f, spread = 0.5f },
            ["teutloporella"] = new UWDasy { shape = UWDasyShape.Cylinder, h = 1.7f, r = 0.11f, n = 3, whorls = 16, perWhorl = 13, pore = 0.33f, lime = 0.85f, spread = 0.5f },
            ["physoporella"] = new UWDasy { shape = UWDasyShape.Cylinder, pores = UWDasyPores.Vesicles, h = 1.15f, r = 0.065f, n = 7, whorls = 11, perWhorl = 8, pore = 0.4f, lime = 0.85f },
            ["gyroporella"] = new UWDasy { shape = UWDasyShape.Cylinder, h = 1.05f, r = 0.075f, n = 4, whorls = 16, perWhorl = 10, pore = 0.27f, lime = 0.85f },
            ["macroporella"] = new UWDasy { shape = UWDasyShape.Cylinder, h = 0.95f, r = 0.085f, n = 6, whorls = 11, perWhorl = 9, pore = 0.42f, lime = 0.85f, lean = 0.35f },
            // Jurassic and Cretaceous
            ["aloisalthella_sulcata"] = new UWDasy { shape = UWDasyShape.Cups, h = 0.9f, r = 0.014f, r2 = 0.1f, n = 4, whorls = 8, perWhorl = 18, lime = 0.85f, spread = 0.4f },
            ["actinoporella"] = new UWDasy { shape = UWDasyShape.Stars, h = 0.8f, r = 0.014f, r2 = 0.12f, n = 3, whorls = 5, perWhorl = 18, lime = 0.85f, spread = 0.4f },
            ["salpingoporella"] = new UWDasy { shape = UWDasyShape.Cylinder, h = 1.3f, r = 0.032f, n = 7, whorls = 15, perWhorl = 6, pore = 0.36f, lime = 0.85f, lean = 0.35f, spread = 0.4f },
            ["palaeodasycladus"] = new UWDasy { shape = UWDasyShape.Club, pores = UWDasyPores.Clusters, h = 1.1f, r = 0.095f, n = 4, whorls = 12, perWhorl = 9, pore = 0.42f, lime = 0.85f },
            // Ordovician to Carboniferous
            ["anthracoporella"] = new UWDasy { shape = UWDasyShape.Branched, pores = UWDasyPores.Scattered, h = 1.3f, r = 0.045f, n = 3, whorls = 30, perWhorl = 14, pore = 0.33f, lime = 0.6f, forks = 3, lean = 0.4f, spread = 0.35f },
            ["epimastopora"] = new UWDasy { shape = UWDasyShape.Cylinder, h = 1.2f, r = 0.11f, n = 3, whorls = 15, perWhorl = 11, pore = 0.42f, lime = 0.85f, fragments = true },
            ["koninckopora"] = new UWDasy { shape = UWDasyShape.Cylinder, h = 1.0f, r = 0.045f, n = 5, whorls = 14, perWhorl = 9, pore = 0.26f, lime = 0.85f, lean = 0.3f },
            ["rhabdoporella"] = new UWDasy { shape = UWDasyShape.Cylinder, pores = UWDasyPores.Scattered, h = 0.7f, r = 0.05f, n = 6, whorls = 11, perWhorl = 10, pore = 0.32f, lime = 0.8f },
            ["cyclocrinites"] = new UWDasy { shape = UWDasyShape.BallOnStalk, pores = UWDasyPores.Facets, h = 0.8f, r = 0.24f, n = 3, whorls = 10, perWhorl = 22, lime = 0.75f, tip = 0f, spread = 0.6f },
            ["coelosphaeridium"] = new UWDasy { shape = UWDasyShape.Ball, pores = UWDasyPores.Scattered, h = 1f, r = 0.22f, n = 3, whorls = 11, perWhorl = 20, pore = 0.3f, lime = 0.75f, tip = 0f, spread = 0.6f },
        };

        static float UWHash(int x, int y) { float v = Mathf.Sin(x * 12.9898f + y * 78.233f) * 43758.547f; return v - Mathf.Floor(v); }

        // A close-up body's grid (nu round, nv along), shrunk evenly so `pieces` of them stay within
        // about 12k triangles (the encyclopedia builds three clumps; ≤ 40k in all)
        static (int nu, int nv) UWDasyRes(int nu, int nv, int pieces)
        {
            float f = Mathf.Sqrt(12000f / Mathf.Max(1f, 2f * nu * nv * pieces));
            if (f >= 1f) return (nu, nv);
            return (Mathf.Max(10, Mathf.RoundToInt(nu * f)), Mathf.Max(8, Mathf.RoundToInt(nv * f)));
        }

        // The pore pattern at (angle a, t) on a thallus whose pores run in `rows` rows between t0 and t1:
        // 0..1, the pore's depth (or, for Facets, the plate's dome: 1 mid-plate, 0 on the seams).
        // `aspect` = pore spacing round a row / row spacing; `ball` thins the rows toward the poles.
        static float UWDasyPore(UWDasy k, float a, float t, float t0, float t1, int rows, float aspect, bool ball)
        {
            if (t < t0 || t > t1) return k.pores == UWDasyPores.Facets ? 0.5f : 0f;
            float w = (t - t0) / (t1 - t0) * rows - 0.5f;
            int wi = Mathf.RoundToInt(w);
            float best = 9f, best2 = 9f;
            for (int dw = -1; dw <= 1; dw++) // the nearest pore in this row and the rows either side
            {
                int row = wi + dw;
                if (row < 0 || row >= rows) continue;
                int m = k.perWhorl;
                if (ball) m = Mathf.Max(3, Mathf.RoundToInt(k.perWhorl * Mathf.Sin(Mathf.PI * (row + 0.5f) / rows)));
                float off = (row & 1) == 1 ? 0.5f : 0f;
                if (k.pores == UWDasyPores.Scattered) off = UWHash(row, 7);
                float pa = a / (Mathf.PI * 2f) * m - off;
                int pi = Mathf.RoundToInt(pa);
                float asp = ball ? aspect * k.perWhorl / m : aspect;
                for (int dp = -1; dp <= 1; dp++)
                {
                    int p = pi + dp;
                    float cy = row, cx = p;
                    if (k.pores == UWDasyPores.Scattered) { cy += (UWHash(row, p) - 0.5f) * 0.6f; cx += (UWHash(p, row + 31) - 0.5f) * 0.5f; }
                    float ddy = w - cy, ddx = (pa - cx) * asp;
                    if (k.pores == UWDasyPores.Clusters) // a primary branch splitting into a bundle of four secondaries
                    {
                        for (int q = 0; q < 4; q++)
                        {
                            float qx = ddx - ((q & 1) == 0 ? -0.2f : 0.2f), qy = ddy - (q < 2 ? -0.2f : 0.2f);
                            float d2 = Mathf.Sqrt(qx * qx + qy * qy) * 2f;
                            if (d2 < best) { best2 = best; best = d2; } else if (d2 < best2) best2 = d2;
                        }
                        continue;
                    }
                    float d = Mathf.Sqrt(ddx * ddx + ddy * ddy);
                    if (d < best) { best2 = best; best = d; } else if (d < best2) best2 = d;
                }
            }
            if (k.pores == UWDasyPores.Facets) // a domed plate, its seam where two plates meet
                return Mathf.Clamp01((best2 - best) * 2.2f);
            float pr = Mathf.Min(k.pore, 0.42f * aspect); // pores closer round a row than up the thallus: smaller, so they don't merge into bands
            return 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(pr * 0.55f, pr, best));
        }

        // A dasyclad body: a smooth surface of revolution round the polyline `sp` (t 0 foot .. 1
        // top), radius rad(t), pushed out by relief(a, t) × the radius, coloured col(a, t).
        static void UWDasyBody(Builder b, Vector3[] sp, int nu, int nv, System.Func<float, float> rad,
                               System.Func<float, float, float> relief, System.Func<float, float, Color> col)
        {
            var P = new Vector3[nu, nv];
            var C = new Color[nu, nv];
            Vector3 u = Vector3.zero;
            int last = sp.Length - 1;
            for (int j = 0; j < nv; j++)
            {
                float t = j / (nv - 1f), f = t * last;
                int s0 = Mathf.Min((int)f, last - 1);
                var c0 = Vector3.Lerp(sp[s0], sp[s0 + 1], f - s0);
                var tan = (sp[Mathf.Min(s0 + 1, last)] - sp[s0]).normalized;
                u = j == 0 ? Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.99f ? Vector3.up : Vector3.right).normalized
                           : (u - tan * Vector3.Dot(u, tan)).normalized;
                var v = Vector3.Cross(tan, u);
                float r = rad(t);
                for (int i = 0; i < nu; i++)
                {
                    float a = i * Mathf.PI * 2f / nu;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    P[i, j] = c0 + d * r * (1f + relief(a, t));
                    C[i, j] = col(a, t);
                }
            }
            UWGrid(b, P, C, true, 1f);
        }

        // A tuft of fine green hairs (the living branches' tips) from `at` along `dir`
        static void UWDasyTuft(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, Color green, bool close)
        {
            Bead(b, at + dir * len * 0.2f, new Vector3(len * 0.3f, len * 0.35f, len * 0.3f), green * 0.85f, dir, close ? 1 : 0);
            if (!close) return;
            var side = Vector3.Cross(dir, Vector3.right).sqrMagnitude > 1e-4f ? Vector3.Cross(dir, Vector3.right).normalized : Vector3.forward;
            for (int q = 0, nh = 26; q < nh; q++)
            {
                var o = Quaternion.AngleAxis(q * 137.5f, dir) * side;
                float spreadA = Range(rng, 0.2f, 1.1f), L = len * Range(rng, 0.7f, 1.1f);
                var d0 = (dir + o * spreadA * 0.6f).normalized;
                var p1 = at + d0 * L * 0.5f;
                var p2 = p1 + (d0 + o * spreadA * 0.5f + Random3(rng) * 0.2f).normalized * L * 0.5f;
                SmoothTube(b, new List<Vector3> { at, p1, p2 }, new List<float> { len * 0.035f, len * 0.025f, len * 0.012f },
                           Gradient(green * 0.8f, Color.Lerp(green, Color.white, 0.15f), 3), false, 3);
            }
        }

        // A dasyclad clump, drawn after the genus's settings in UWDasyKinds
        static void UWDasyclad(Builder b, System.Random rng, Vector3 root, float s, Color c, UWDasy k)
        {
            bool close = UWCloseUp;
            var green = Color.Lerp(c, new Color(0.34f, 0.62f, 0.24f), 0.4f);
            var sleeve = Color.Lerp(green, Lime, k.lime);
            var poreC = green * 0.36f;
            int n = close ? k.n : Mathf.Max(3, (k.n + 1) / 2);
            if (!close && k.shape is UWDasyShape.Cups or UWDasyShape.Stars or UWDasyShape.Beads) n = k.shape == UWDasyShape.Cups ? 3 : 2;
            float spin = Range(rng, 0f, 360f);
            Color Body(float t, float q, float seed)
            {
                float lt = k.tip <= 0f ? 1f : 1f - Mathf.SmoothStep(0f, 1f, (t - (1f - k.tip - 0.08f)) / 0.16f);
                var col = Color.Lerp(green, sleeve, lt) * (0.92f + 0.12f * seed);
                return k.pores == UWDasyPores.Facets ? col * (0.62f + 0.42f * q) : Color.Lerp(col, poreC, q * (close ? 0.85f : 0f));
            }
            for (int i = 0; i < n; i++)
            {
                float ang = (spin + i * 137.5f) * Mathf.Deg2Rad, dist = i == 0 ? 0f : Mathf.Sqrt(i / (float)n) * k.spread * s;
                var outward = new Vector3(Mathf.Cos(ang), 0f, Mathf.Sin(ang));
                var foot = root + outward * dist;
                float sc = i == 0 ? 1f : Range(rng, 0.7f, 1f), seed = (float)rng.NextDouble();
                float H = k.h * s * sc, R = k.r * s * Mathf.Lerp(sc, 1f, 0.5f);
                var dir = (Vector3.up + outward * k.lean * Range(rng, 0.3f, 1.2f) + Random3(rng) * 0.1f).normalized;
                switch (k.shape)
                {
                    case UWDasyShape.Cylinder:
                    case UWDasyShape.Club:
                    case UWDasyShape.Annulated:
                    {
                        var sp = Spine(rng, foot - Vector3.up * 0.03f * H, dir, H, 6, outward * k.lean * 0.5f, 0.12f);
                        float e = Mathf.Min(0.4f, R * 1.1f / H);
                        float t1 = 1f - e * 0.5f;
                        float aspect = 2f * Mathf.PI * R / k.perWhorl / (H * (t1 - 0.03f) / k.whorls);
                        float Rad(float t)
                        {
                            float r = R;
                            if (k.shape == UWDasyShape.Club) r *= Mathf.Lerp(0.62f, 1f, Mathf.SmoothStep(0f, 1f, t / 0.7f));
                            if (k.shape == UWDasyShape.Annulated) r *= 1f - 0.16f * Mathf.Pow(Mathf.Cos(Mathf.PI * t * k.rings), 8f);
                            if (k.pores == UWDasyPores.Vesicles) // swollen round each whorl of bladder-tipped branches
                                r *= 1f + 0.05f * Mathf.Cos(2f * Mathf.PI * ((t - 0.03f) / (t1 - 0.03f) * k.whorls - 0.5f));
                            if (t > 1f - e) { float x = (t - (1f - e)) / e; r *= Mathf.Sqrt(Mathf.Max(0f, 1f - x * x)); }
                            return r;
                        }
                        var (nu, nv) = close ? UWDasyRes(Mathf.Clamp(k.perWhorl * 3, 16, 66), Mathf.Clamp(k.whorls * 3 + 8, 18, 110), n) : (7, 9);
                        UWDasyBody(b, sp, nu, nv, Rad,
                            (a, t) => close ? -0.09f * UWDasyPore(k, a, t, 0.03f, t1, k.whorls, aspect, false) : 0f,
                            (a, t) => Body(t, close ? UWDasyPore(k, a, t, 0.03f, t1, k.whorls, aspect, false) : 0f, seed));
                        if (k.tuft) UWDasyTuft(b, rng, sp[sp.Length - 1] - (sp[sp.Length - 1] - sp[sp.Length - 2]).normalized * R * 0.3f,
                                               (sp[sp.Length - 1] - sp[sp.Length - 2]).normalized, R * 1.6f, green, close);
                        break;
                    }
                    case UWDasyShape.Branched: // forking tubes, pores scattered (not in whorls)
                    {
                        void Branch(Vector3 p, Vector3 d, float L, float r, int depth)
                        {
                            var sp = Spine(rng, p, d, L, 4, Random3(rng) * 0.3f, 0.1f);
                            float e = Mathf.Min(0.4f, r * 1.1f / L);
                            float aspect = 2f * Mathf.PI * r / k.perWhorl / (L / (k.whorls * 0.5f));
                            int rows = Mathf.Max(4, k.whorls / 2);
                            bool tip = depth >= (close ? k.forks : k.forks - 1);
                            var (bu, bv) = close ? UWDasyRes(Mathf.Clamp(k.perWhorl * 3, 12, 48), rows * 3 + 6, n * ((2 << k.forks) - 1)) : (6, 5);
                            UWDasyBody(b, sp, bu, bv,
                                t => r * (tip && t > 1f - e ? Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow((t - (1f - e)) / e, 2f))) : 1f) * (t < 0.05f ? 0.92f : 1f),
                                (a, t) => close ? -0.1f * UWDasyPore(k, a, t, 0.02f, 0.98f, rows, aspect, false) : 0f,
                                (a, t) => Body(Mathf.Lerp(depth / (k.forks + 1f), (depth + 1f) / (k.forks + 1f), t), close ? UWDasyPore(k, a, t, 0.02f, 0.98f, rows, aspect, false) : 0f, seed));
                            if (tip) return;
                            var end = sp[sp.Length - 1];
                            var dd = (end - sp[sp.Length - 2]).normalized;
                            var side = Vector3.Cross(dd, Random3(rng)).normalized;
                            for (int f = -1; f <= 1; f += 2)
                                Branch(end - dd * r * 0.5f, (dd + side * f * Range(rng, 0.35f, 0.6f) + Vector3.up * 0.15f).normalized, L * Range(rng, 0.75f, 0.9f), r * 0.9f, depth + 1);
                        }
                        Branch(foot - Vector3.up * 0.03f * H, dir, H * 0.32f, R, 0);
                        break;
                    }
                    case UWDasyShape.Beads: // a chain of calcified beads, each a whorl-bearing segment, on short soft joints
                    {
                        int maxBeads = close ? k.beads : Mathf.Max(3, k.beads * 2 / 3);
                        float Lb = H / k.beads;
                        bool barrel = k.forks > 0; // Cymopolia's barrel-shaped segments; Mizzia's round beads
                        void Chain(Vector3 p, Vector3 d, int left, int depth, float r)
                        {
                            int forkAt = k.forks > depth ? Mathf.Max(2, left / 2 + rng.Next(-1, 2)) : -1;
                            for (int q = 0; q < left; q++)
                            {
                                float len = barrel ? Lb * 1.15f : Lb * 0.95f;
                                var mid = p + d * len * 0.5f;
                                var sp = new[] { p, mid, p + d * len };
                                float aspect = 2f * Mathf.PI * r / k.perWhorl / (len * 0.8f / k.whorls);
                                float tt = (maxBeads - left + q) / (float)maxBeads;
                                var (bu, bv) = close ? UWDasyRes(22, k.whorls * 3 + 6, (int)(n * k.beads * (1f + 0.6f * k.forks))) : (6, 5);
                                UWDasyBody(b, sp, bu, bv,
                                    t => r * (barrel ? Mathf.Pow(Mathf.Sin(Mathf.PI * Mathf.Lerp(0.04f, 0.96f, t)), 0.45f) : 2f * Mathf.Sqrt(Mathf.Max(0f, t * (1f - t)))), // Mizzia: round beads
                                    (a, t) => close ? -0.04f * UWDasyPore(k, a, t, 0.1f, 0.9f, k.whorls, aspect, false) : 0f,
                                    (a, t) => Body(barrel ? 0f : tt * 0.9f, close ? UWDasyPore(k, a, t, 0.1f, 0.9f, k.whorls, aspect, false) : 0f, seed));
                                p += d * len * (barrel ? 1.02f : 0.92f);
                                d = (d + Random3(rng) * 0.08f + Vector3.up * 0.04f).normalized;
                                if (q == forkAt && q < left - 2)
                                {
                                    var side = Vector3.Cross(d, Random3(rng)).normalized;
                                    for (int f = -1; f <= 1; f += 2)
                                        Chain(p, (d + side * f * Range(rng, 0.45f, 0.7f)).normalized, left - q - 1 - rng.Next(0, 2), depth + 1, r * 0.95f);
                                    return;
                                }
                            }
                            if (k.tuft) UWDasyTuft(b, rng, p - d * r * 0.2f, d, r * 2.4f, green, close);
                        }
                        Chain(foot - Vector3.up * 0.02f * H, dir, maxBeads, 0, R);
                        break;
                    }
                    case UWDasyShape.BallOnStalk:
                    case UWDasyShape.Ball:
                    {
                        float Rh = k.r * s * Mathf.Lerp(sc, 1f, 0.3f);
                        float L = 2f * Rh * (k.shape == UWDasyShape.Ball ? k.h : 1f); // Ball: h is the egg's length : width
                        Vector3 bottom;
                        var up = (Vector3.up + outward * k.lean * 0.4f * Range(rng, 0f, 1f)).normalized;
                        if (k.shape == UWDasyShape.BallOnStalk)
                        {
                            float Hs = k.h * s * sc * 0.55f;
                            var st = Spine(rng, foot - Vector3.up * 0.02f * Hs, dir, Hs, 3, outward * 0.2f, 0.1f);
                            float rs = Rh * 0.14f;
                            SmoothTube(b, new List<Vector3>(st), new List<float> { rs * 1.4f, rs, rs * 0.95f, rs * 1.1f },
                                       Gradient(sleeve * 0.8f, sleeve * 0.95f, st.Length), false, close ? 10 : 4);
                            up = (st[st.Length - 1] - st[st.Length - 2]).normalized;
                            bottom = st[st.Length - 1] - up * Rh * 0.08f;
                        }
                        else bottom = foot - Vector3.up * L * 0.12f; // half sunk in the mud
                        var sp = new[] { bottom, bottom + up * L * 0.5f, bottom + up * L };
                        float aspect = 2f * Mathf.PI * Rh / k.perWhorl / (Mathf.PI * Rh * (L / (2f * Rh)) / k.whorls);
                        bool egg = k.shape == UWDasyShape.Ball && k.h > 1.05f;
                        var (bu, bv) = close ? UWDasyRes(Mathf.Clamp(k.perWhorl * 3, 20, 96), k.whorls * 3 + 6, n) : (10, 7);
                        UWDasyBody(b, sp, bu, bv,
                            t => Rh * 2f * Mathf.Sqrt(Mathf.Max(0f, t * (1f - t))) * (egg ? Mathf.Lerp(0.9f, 1.05f, t) : 1f), // a round ball (or egg)
                            (a, t) => close ? (k.pores == UWDasyPores.Facets ? 0.035f * UWDasyPore(k, a, t, 0f, 1f, k.whorls, aspect, true) : -0.05f * UWDasyPore(k, a, t, 0f, 1f, k.whorls, aspect, true)) : 0f,
                            (a, t) => Body(Mathf.Lerp(0.2f, 1f, t), close ? UWDasyPore(k, a, t, 0f, 1f, k.whorls, aspect, true) : 0.6f, seed) * Mathf.Lerp(0.8f, 1.05f, t));
                        break;
                    }
                    case UWDasyShape.Cups:  // Clypeina: a thin stem through a stack of shallow, fused-branch cups
                    case UWDasyShape.Stars: // Actinoporella: a thin stem with whorls of radiating, club-shaped rays
                    case UWDasyShape.Umbrella: // Acetabularia: a slender stalk and one ribbed cap
                    {
                        var sp = Spine(rng, foot - Vector3.up * 0.02f * H, dir, H, 5, outward * k.lean * 0.5f, 0.15f);
                        int nr = sp.Length;
                        var radii = new List<float>();
                        for (int q = 0; q < nr; q++) radii.Add(R * Mathf.Lerp(1.3f, 0.9f, q / (nr - 1f)));
                        SmoothTube(b, new List<Vector3>(sp), radii, Gradient(Color.Lerp(sleeve, green, 0.2f) * 0.9f, Color.Lerp(sleeve, green, 0.55f), nr), true, close ? 8 : 3);
                        Vector3 At(float t) { float f = t * (nr - 1); int s0 = Mathf.Min((int)f, nr - 2); return Vector3.Lerp(sp[s0], sp[s0 + 1], f - s0); }
                        Vector3 Tan(float t) { int s0 = Mathf.Min((int)(t * (nr - 1)), nr - 2); return (sp[s0 + 1] - sp[s0]).normalized; }
                        float Rc = k.r2 * s * Mathf.Lerp(sc, 1f, 0.4f);
                        int M = close ? k.perWhorl : Mathf.Max(6, k.perWhorl / 2);
                        if (k.shape == UWDasyShape.Umbrella)
                        {
                            var top = sp[nr - 1];
                            var rot = Quaternion.FromToRotation(Vector3.up, (Tan(1f) * 0.6f + Vector3.up * 0.4f).normalized);
                            float cup = Range(rng, 0.18f, 0.32f);
                            UWLens(b, top, rot, Rc, close ? M * 2 : 12, close ? 4 : 2,
                                a => 1f - 0.07f * Mathf.Pow(Mathf.Abs(Mathf.Cos(a * M * 0.5f)), 0.5f) * (close ? 1f : 0f), // scalloped: one lobe per ray
                                (a, t) => Rc * (cup * t * t + 0.025f * (1f - t) + 0.012f + (close ? 0.012f * Mathf.Abs(Mathf.Sin(a * M * 0.5f)) * t : 0f)),
                                (a, t) => Rc * (-cup * t * t + 0.025f * (1f - t) + 0.012f),
                                (a, t, isTop) => Color.Lerp(Color.Lerp(green, Lime, 0.3f), Color.Lerp(green, Lime, 0.6f), t) * (isTop ? 1f : 0.82f) * (close ? 0.9f + 0.14f * Mathf.Abs(Mathf.Sin(a * M * 0.5f)) : 1f));
                            if (close) Bead(b, top + rot * Vector3.up * Rc * 0.04f, new Vector3(Rc * 0.12f, Rc * 0.05f, Rc * 0.12f), Color.Lerp(green, Lime, 0.5f), rot * Vector3.up, 1); // the corona
                            break;
                        }
                        int wn = close ? k.whorls : Mathf.Max(3, k.whorls / 2); // a tile: fewer, the same size
                        for (int w = 0; w < wn; w++)
                        {
                            float t = Mathf.Lerp(0.22f, 0.94f, w / (wn - 1f));
                            float grow = Mathf.Lerp(0.65f, 1f, Mathf.SmoothStep(0f, 1f, w / (close ? 3f : 1.5f))) * (w == wn - 1 ? 0.75f : 1f);
                            var at = At(t);
                            var ax = Tan(t);
                            var col = Color.Lerp(sleeve, green, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.6f, 1f, t)) * 0.7f) * Range(rng, 0.94f, 1.04f);
                            float r = Rc * grow;
                            if (k.shape == UWDasyShape.Cups)
                            {
                                var rot = Quaternion.FromToRotation(Vector3.up, ax) * Quaternion.AngleAxis(Range(rng, 0f, 360f), Vector3.up);
                                UWLens(b, at, rot, r, close ? M * 2 : 8, close ? 3 : 2,
                                    a => 1f + (close ? 0.05f * Mathf.Cos(a * M) : 0f), // the fused branches' tips at the rim
                                    (a, tt) => r * (0.7f * tt * tt + 0.06f + (close ? 0.02f * Mathf.Cos(a * M) * tt : 0f)),
                                    (a, tt) => r * (-0.7f * tt * tt + 0.08f),
                                    (a, tt, isTop) => (isTop && close ? Color.Lerp(col, poreC, 0.35f * Mathf.Clamp01(-Mathf.Cos(a * M)) * tt) : col) * (isTop ? 1f : 0.8f));
                            }
                            else if (!close) // a tile: the star whorl as one flat, star-rimmed disc
                            {
                                var rot = Quaternion.FromToRotation(Vector3.up, ax);
                                UWLens(b, at, rot, r, 16, 2, a => 0.45f + 0.55f * Mathf.Pow(Mathf.Abs(Mathf.Cos(a * 4f)), 2f),
                                    (a, tt) => r * (0.12f * tt + 0.05f), (a, tt) => r * (0.05f - 0.1f * tt), (a, tt, isTop) => col * (isTop ? 1f : 0.8f));
                            }
                            else
                            {
                                var u0 = Vector3.Cross(ax, Mathf.Abs(ax.y) < 0.99f ? Vector3.up : Vector3.right).normalized;
                                float off = Range(rng, 0f, 360f);
                                for (int q = 0; q < M; q++)
                                {
                                    var o = Quaternion.AngleAxis(off + q * 360f / M, ax) * u0;
                                    var rd = (o + ax * 0.25f).normalized;
                                    var p0 = at + o * R * 0.8f;
                                    var rc = Color.Lerp(col, green, 0.25f * (float)rng.NextDouble());
                                    SmoothTube(b, new List<Vector3> { p0, p0 + rd * r * 0.45f, p0 + rd * r * 0.92f }, new List<float> { r * 0.04f, r * 0.085f, r * 0.11f },
                                               new[] { rc * 0.85f, rc, rc * 1.05f }, true, 4);
                                }
                            }
                        }
                        break;
                    }
                }
            }
            if (k.fragments) // broken pieces of sleeve (curved, pierced plates) or loose beads on the bed
            {
                for (int f = close ? rng.Next(3, 5) : rng.Next(1, 3); f > 0; f--)
                {
                    var at = root + Jitter(rng, k.spread * s * 1.3f) + Vector3.up * k.r * s * 0.25f;
                    var rot = Quaternion.Euler(Range(rng, 70f, 110f), Range(rng, 0f, 360f), 0f);
                    float R = k.r * s * Range(rng, 0.8f, 1f);
                    if (k.shape == UWDasyShape.Beads) { Bead(b, at, Vector3.one * R * 0.9f, Lime * Range(rng, 0.85f, 0.95f), Random3(rng), close ? 1 : 0); continue; }
                    float L = R * Range(rng, 1.5f, 3f), seed = (float)rng.NextDouble();
                    var axis = rot * Vector3.up;
                    var sp = new[] { at - axis * L * 0.5f, at, at + axis * L * 0.5f };
                    float aspect = 2f * Mathf.PI * R / k.perWhorl / (L / 6f);
                    UWDasyBody(b, sp, close ? 30 : 6, close ? 14 : 3, t => R,
                        (a, t) => 0f,
                        (a, t) => Color.Lerp(Lime, poreC, close ? 0.7f * UWDasyPore(k, a, t, 0f, 1f, 6, aspect, false) : 0f) * (0.85f + 0.1f * seed));
                }
            }
        }

        // ---- Living red, green and brown seaweeds (batch 7) ----

        // Lift any point of a drooping spine that sinks below `floor` back onto it (sheets slump onto the rock)
        static void UWFloor(Vector3[] spine, float floor)
        {
            for (int k = 0; k < spine.Length; k++) if (spine[k].y < floor) spine[k].y = floor;
        }

        // Nori / laver (Porphyra umbilicalis and kin, now partly Pyropia): a few thin (one cell
        // thick), glossy, very ruffled sheets, broad lance-shaped to round, 10-30 cm, from a tiny
        // disc. Out of water they slump over the rock in limp, satiny folds, dark purple-brown to
        // olive-black; in water they lift and wave, translucent rosy-purple at the thin edges.
        static void UWNori(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 2.3f * s;
            var up = Vector3.up;
            var purple = Color.Lerp(c, new Color(0.26f, 0.15f, 0.2f), 0.55f);
            var olive = new Color(0.25f, 0.22f, 0.18f);
            var rose = new Color(0.55f, 0.30f, 0.40f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.03f, 0.012f, 0.03f) * H, purple * 0.6f, up, 0);
            int n = close ? rng.Next(4, 7) : rng.Next(2, 4);
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.35f, 0.35f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float L = H * Range(rng, 0.65f, 1.05f), W = L * Range(rng, 0.3f, 0.42f);
                var dir = (o + up * Range(rng, 0.15f, 0.35f)).normalized;
                var spine = Spine(rng, root + o * 0.01f * H + up * 0.01f * H, dir, L, close ? 18 : 5, o * 0.4f - up * Range(rng, 0.4f, 0.7f), 0.3f);
                UWFloor(spine, root.y + 0.03f * H);
                var across = Vector3.Cross(dir, up).normalized;
                var col = Shade(rng, Color.Lerp(purple, olive, Range(rng, 0f, 0.45f)), 0.07f);
                AddBlade(b, spine, Halves(spine, across, Range(rng, -0.8f, 0.8f),
                         t => W * Mathf.Sqrt(Mathf.Sin(Mathf.Clamp01(t * 0.9f + 0.06f) * Mathf.PI)) * Mathf.Lerp(0.25f, 1f, Mathf.Clamp01(t * 4f))),
                         t => Color.Lerp(col * 0.85f, Color.Lerp(col, rose, 0.35f), t), new Color(0.8f, 0.8f, 0.8f),
                         close ? 9 : 3, close ? 0.35f : 0.2f, close ? 2.5f : 1.5f, close ? -0.1f : 0f, Range(rng, 0f, 6.3f));
            }
        }

        // Halymenia (drawn after H. floresii and H. durvillei): thin, slippery, gelatinous blades,
        // rosy red to crimson and translucent, from a small disc: broad, irregularly lobed and
        // forked, with smaller lobes and leaflets budding from the margins, wavy at the edges.
        static void UWHalymenia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.7f * s;
            var up = Vector3.up;
            var rose = Color.Lerp(c, new Color(0.85f, 0.32f, 0.42f), 0.3f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.025f, 0.012f, 0.025f) * H, rose * 0.6f, up, 0);
            int n = close ? rng.Next(3, 5) : 2;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = (up + o * Range(rng, 0.3f, 0.7f)).normalized;
                float L = H * Range(rng, 0.9f, 1.2f), W = L * Range(rng, 0.24f, 0.32f);
                UWLobedBlade(b, rng, root + up * 0.01f * H, dir, o * 0.6f, Vector3.Cross(dir, up).normalized, L, W, Shade(rng, rose, 0.06f), close, close ? 2 : 1);
            }
        }

        // A soft, wavy-edged blade whose width swells and narrows in lobes; `forks` > 0 buds smaller
        // blades of the same kind from its margins
        static void UWLobedBlade(Builder b, System.Random rng, Vector3 from, Vector3 dir, Vector3 bend, Vector3 across, float L, float W, Color col, bool close, int forks)
        {
            var spine = Spine(rng, from, dir, L, close ? 9 : 4, bend, 0.3f);
            float lobes = Range(rng, 1.5f, 3f), ph = Range(rng, 0f, 6.3f);
            System.Func<float, float> wid = t => W * Mathf.Sin(Mathf.Clamp01(t * 0.92f + 0.04f) * Mathf.PI) * Mathf.Lerp(0.3f, 1f, Mathf.Clamp01(t * 3f))
                                               * (1f + 0.3f * Mathf.Sin(t * lobes * Mathf.PI * 2f + ph));
            var half = Halves(spine, across, Range(rng, -0.6f, 0.6f), wid);
            AddBlade(b, spine, half, t => Color.Lerp(col * 0.8f, col * 1.12f, t), new Color(0.8f, 0.8f, 0.8f), close ? 7 : 3, close ? 0.45f : 0.15f, close ? 3.5f : 1.5f, 0f, ph);
            if (forks <= 0) return;
            int nb = rng.Next(2, 4);
            for (int q = 0; q < nb; q++)
            {
                int si = Mathf.Clamp((int)(Range(rng, 0.3f, 0.8f) * (spine.Length - 1)), 1, spine.Length - 2);
                float sg = q % 2 == 0 ? 1f : -1f;
                var tan = (spine[si + 1] - spine[si]).normalized;
                var hd = half[si].sqrMagnitude > 1e-12f ? half[si].normalized : across;
                var d = (tan + hd * sg * Range(rng, 0.6f, 1.1f)).normalized;
                UWLobedBlade(b, rng, spine[si] + half[si] * sg * 0.85f, d, bend * 0.5f + hd * sg * 0.3f, hd, L * Range(rng, 0.4f, 0.6f), W * Range(rng, 0.55f, 0.75f),
                             col * Range(rng, 0.95f, 1.08f), close, forks - 1);
            }
        }

        // Sea beech (Delesseria sanguinea): from a small disc and a short, branched stipe, a tuft of
        // crimson, thin, beech-leaf blades 5-20 cm long, lance-shaped with a wavy, shallowly lobed
        // margin; a strong midrib runs to the tip with opposite pairs of fine side veins slanting
        // up to the margin. New blades sprout from the midribs of the old ones.
        static void UWDelesseria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.7f * s;
            var up = Vector3.up;
            var red = Color.Lerp(c, new Color(0.9f, 0.32f, 0.36f), 0.35f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.025f, 0.012f, 0.025f) * H, red * 0.5f, up, 0);
            int n = close ? rng.Next(6, 9) : 3;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var stipeTop = root + o * 0.04f * H + up * 0.08f * H;
                AddLimb(b, root, stipeTop, 0.012f * H, 0.009f * H, red * 0.55f);
                var dir = (up + o * Range(rng, 0.35f, 0.8f)).normalized;
                float L = H * Range(rng, 0.65f, 0.95f);
                var mid = UWBeechBlade(b, rng, stipeTop, dir, o * 0.5f, Vector3.Cross(dir, up).normalized, L, L * Range(rng, 0.16f, 0.2f), Shade(rng, red, 0.06f), close);
                if (!close) continue;
                for (int q = rng.Next(0, 3); q > 0; q--) // young blades sprouting from the old midrib
                {
                    int si = Mathf.Clamp((int)(Range(rng, 0.3f, 0.7f) * (mid.Length - 1)), 1, mid.Length - 2);
                    var d = ((mid[si + 1] - mid[si]).normalized + Random3(rng) * 0.6f + o * 0.4f).normalized;
                    UWBeechBlade(b, rng, mid[si], d, o * 0.4f, Vector3.Cross(d, up).normalized, L * Range(rng, 0.35f, 0.55f), L * 0.11f, Shade(rng, red, 0.06f) * 1.08f, close);
                }
            }
        }

        // One sea-beech blade: wavy lance-shaped lamina, and on a close-up its midrib and paired
        // side veins; returns the midrib
        static Vector3[] UWBeechBlade(Builder b, System.Random rng, Vector3 from, Vector3 dir, Vector3 bend, Vector3 across, float L, float W, Color col, bool close)
        {
            var spine = Spine(rng, from, dir, L, close ? 14 : 4, bend, 0.15f);
            int veins = rng.Next(7, 11);
            float ph = Range(rng, 0f, 6.3f);
            System.Func<float, float> wid = t => W * Mathf.Pow(Mathf.Max(0f, Mathf.Sin(Mathf.Clamp01(t) * Mathf.PI)), 0.75f) * Mathf.Lerp(0.15f, 1f, Mathf.Clamp01(t * 3f))
                                               * (close ? 1f - 0.14f * Mathf.Abs(Mathf.Sin(t * veins * Mathf.PI)) : 1f);
            var half = Halves(spine, across, Range(rng, -0.5f, 0.5f), wid);
            AddBlade(b, spine, half, t => Color.Lerp(col * 0.9f, col * 1.1f, t), new Color(0.82f, 0.82f, 0.82f), close ? 7 : 3, close ? 0.07f : 0f, veins * 0.5f, close ? 0f : 0.15f, ph);
            if (!close) return spine;
            var rib = col * 0.62f;
            AddStem(b, spine, 0.06f * W, 0.015f * W, rib, rib * 1.1f); // the midrib
            for (int v = 1; v < veins; v++) // opposite pairs of side veins, slanting toward the tip
            {
                float t = v / (float)veins * 0.92f, fk = t * (spine.Length - 1);
                int si = Mathf.Min((int)fk, spine.Length - 2);
                var p = Vector3.Lerp(spine[si], spine[si + 1], fk - si);
                var tan = (spine[si + 1] - spine[si]).normalized;
                var hv = Vector3.Lerp(half[si], half[si + 1], fk - si);
                var nrm = Vector3.Cross(tan, hv).normalized;
                for (int sg = -1; sg <= 1; sg += 2)
                {
                    var d = (hv.normalized * sg + tan * 0.55f).normalized;
                    float len = hv.magnitude * 0.85f;
                    for (int f = -1; f <= 1; f += 2) // drawn on both faces
                    {
                        var q0 = p + nrm * f * 0.012f * W;
                        var vs = new[] { q0, q0 + d * len * 0.5f + nrm * f * 0.004f * W, q0 + d * len };
                        AddBlade(b, vs, Halves(vs, Vector3.Cross(d, nrm), 0f, x => 0.018f * W * (1f - 0.7f * x)), rib, rib, BladeUnder, 2);
                    }
                }
            }
            return spine;
        }

        // Dulse (Palmaria palmata): from a small disc and a very short stipe, flat, leathery,
        // dull purplish-red fronds 20-50 cm long that broaden upward and split into a few broad,
        // round-tipped, hand-like lobes; older fronds bud small leaflets from their margins. Out of
        // water they lie limp over the rock.
        static void UWDulse(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 3f * s;
            var up = Vector3.up;
            var red = Color.Lerp(c, new Color(0.4f, 0.15f, 0.3f), 0.5f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.03f, 0.012f, 0.03f) * H, red * 0.55f, up, 0);
            int n = close ? rng.Next(5, 8) : 3;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var col = Shade(rng, red, 0.07f);
                float L = H * Range(rng, 0.75f, 1.05f), W = L * Range(rng, 0.16f, 0.22f), palm = Range(rng, 0.55f, 0.68f);
                var dir = (o + up * Range(rng, 0.5f, 0.9f)).normalized;
                var spine = Spine(rng, root + up * 0.01f * H, dir, L * palm, close ? 6 : 3, o * 0.5f - up * 0.4f, 0.1f);
                var across = Vector3.Cross(dir, up).normalized;
                var half = Halves(spine, across, Range(rng, -0.4f, 0.4f), t => W * Mathf.Lerp(0.12f, 1f, Mathf.Pow(t, 0.8f)));
                AddBlade(b, spine, half, t => Color.Lerp(col * 0.8f, col * 0.95f, t), new Color(0.8f, 0.8f, 0.8f), close ? 5 : 3, 0f, 1f, -0.1f, 0f);
                int last = spine.Length - 1;
                var tan = (spine[last] - spine[last - 1]).normalized;
                var side = half[last].normalized;
                int lobes = rng.Next(2, 5);
                for (int q = 0; q < lobes; q++) // the "fingers"
                {
                    float u = -1f + 2f * q / (lobes - 1f);
                    var d = (tan + side * u * Range(rng, 0.12f, 0.3f)).normalized;
                    float Ll = L * (1f - palm) * Range(rng, 0.75f, 1.05f), Wl = W * Range(rng, 1f, 1.2f) / Mathf.Sqrt(lobes);
                    var ls = Spine(rng, spine[last] + half[last] * u * 0.7f, d, Ll, close ? 8 : 3, -up * Range(rng, 0.5f, 1.2f) + side * u * 0.3f, 0.15f);
                    UWFloor(ls, root.y + 0.02f * H);
                    var lh = Halves(ls, side, Range(rng, -0.5f, 0.5f),
                                    t => Wl * (t < 0.8f ? Mathf.Lerp(0.85f, 1f, t / 0.8f) : 0.05f + 0.95f * Mathf.Sqrt(Mathf.Max(0f, 1f - (t - 0.8f) / 0.2f))));
                    AddBlade(b, ls, lh, t => Color.Lerp(col * 0.95f, col * 1.1f, t), new Color(0.8f, 0.8f, 0.8f), close ? 5 : 3, close ? 0.15f : 0f, 1.5f, -0.1f, Range(rng, 0f, 6.3f));
                    if (close && rng.NextDouble() < 0.5) // a small marginal leaflet
                    {
                        int si = Mathf.Clamp((int)(Range(rng, 0.3f, 0.7f) * (ls.Length - 1)), 1, ls.Length - 2);
                        float sg = rng.NextDouble() < 0.5 ? -1f : 1f;
                        var ld = ((ls[si + 1] - ls[si]).normalized + lh[si].normalized * sg).normalized;
                        UWStrap(b, rng, ls[si] + lh[si] * sg * 0.9f, ld, -up * 0.3f, lh[si].normalized, Ll * 0.25f, Wl * 0.3f, col * 1.05f, 0f, close, 0.7f, 0.2f);
                    }
                }
            }
        }

        // Irish moss (Chondrus crispus): a dense, low bush 8-15 cm from a disc: many short,
        // flattened stalks that widen upward and fork again and again in twos into fans of flat,
        // wedge-shaped segments with broad, blunt, often slightly curled tips; purple-red to dark
        // red-brown (bleached yellow-green in sun), with a blue sheen under water.
        static void UWIrishMoss(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.3f * s;
            var up = Vector3.up;
            var red = Color.Lerp(c, new Color(0.45f, 0.16f, 0.24f), 0.3f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.05f, 0.015f, 0.05f) * H, red * 0.5f, up, 0);
            int n = close ? rng.Next(10, 14) : 4;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = (up + o * Range(rng, 0.3f, 1f)).normalized;
                var plane = Quaternion.AngleAxis(Range(rng, -50f, 50f), dir) * Vector3.Cross(dir, up).normalized;
                UWForkFan(b, rng, root + o * 0.02f * H, dir, plane, H * 0.24f, 0.032f * H, close ? 4 : 2, Shade(rng, red, 0.08f), close);
            }
        }

        // A flat segment of Irish moss: widening from w to 1.6 w along `len`, then forking in two in
        // its own plane; the last ones end in blunt, rounded, slightly cupped tips
        static void UWForkFan(Builder b, System.Random rng, Vector3 from, Vector3 dir, Vector3 across, float len, float w, int forks, Color col, bool close)
        {
            var spine = Spine(rng, from, dir, len, close ? 3 : 2, Vector3.up * 0.15f, 0.1f);
            bool tip = forks == 0;
            var half = Halves(spine, across, Range(rng, -0.3f, 0.3f),
                              t => tip ? w * (t < 0.6f ? Mathf.Lerp(1f, 1.7f, t / 0.6f) : 1.7f * Mathf.Sqrt(Mathf.Max(0.02f, 1f - (t - 0.6f) / 0.4f))) : w * Mathf.Lerp(1f, 1.6f, t));
            AddBlade(b, spine, half, t => Color.Lerp(col * 0.85f, tip ? col * 1.2f : col, t), new Color(0.8f, 0.8f, 0.8f), 3, 0f, 1f, close ? -0.25f : 0f, 0f);
            if (tip) return;
            int last = spine.Length - 1;
            var tan = (spine[last] - spine[last - 1]).normalized;
            var side = half[last].normalized;
            float spread = Range(rng, 0.45f, 0.7f);
            for (int sg = -1; sg <= 1; sg += 2)
                UWForkFan(b, rng, spine[last] + side * sg * w * 0.7f, (tan + side * sg * spread).normalized, side, len * Range(rng, 0.75f, 0.9f), w * 0.95f,
                          rng.NextDouble() < 0.12 ? 0 : forks - 1, col, close);
        }

        // Gracilaria (drawn after G. vermiculophylla and G. gracilis): a bushy, tangled clump of
        // wiry, round branches 1-3 mm thick and 20-50 cm long, branching irregularly two or three
        // times, the side branches tapering; dark red to purplish brown, the tips paler.
        static void UWGracilaria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.7f * s;
            var up = Vector3.up;
            var red = Color.Lerp(c, new Color(0.42f, 0.22f, 0.16f), 0.5f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.03f, 0.012f, 0.03f) * H, red * 0.5f, up, 0);
            int n = close ? rng.Next(10, 13) : 4;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = (up + o * Range(rng, 0.4f, 1.2f)).normalized;
                UWWire(b, rng, root + up * 0.01f * H, dir, o * Range(rng, 0.4f, 1.2f) - up * 0.3f, H * Range(rng, 0.7f, 1f), (close ? 0.026f : 0.035f) * H, close ? 2 : 1, Shade(rng, red, 0.08f), close);
            }
        }

        // A wiry, round, tapering branch (Gracilaria) with irregular side branches of the same kind
        static void UWWire(Builder b, System.Random rng, Vector3 from, Vector3 dir, Vector3 bend, float len, float r, int depth, Color col, bool close)
        {
            int segs = close ? 5 : 4;
            var sp = Spine(rng, from, dir, len, segs, bend, 0.7f);
            var pts = new List<Vector3>(sp);
            var rr = new List<float>();
            for (int k = 0; k <= segs; k++) rr.Add(r * Mathf.Lerp(1f, 0.35f, k / (float)segs));
            SmoothTube(b, pts, rr, Gradient(col * 0.85f, Color.Lerp(col, new Color(0.8f, 0.6f, 0.55f), 0.25f), pts.Count), true, close && depth > 0 ? 4 : 3);
            if (depth <= 0) return;
            int nb = close ? rng.Next(3, 6) : 2;
            for (int q = 0; q < nb; q++)
            {
                int k = rng.Next(1, segs - 1);
                var tan = (sp[k + 1] - sp[k]).normalized;
                UWWire(b, rng, sp[k], (tan + Random3(rng) * 1.1f).normalized, Random3(rng) * 1.2f - Vector3.up * 0.3f, len * Range(rng, 0.35f, 0.6f), rr[k] * 0.85f, depth - 1,
                       col * Range(rng, 0.95f, 1.08f), close);
            }
        }

        // Red sea plume (Asparagopsis taxiformis, the erect gametophyte): from a creeping, pale
        // stolon, upright axes 5-20 cm, bare below and, above, densely clothed all round with short,
        // finely re-branched branchlets, longest at the plume's foot, so each is a soft, fluffy,
        // cone-shaped plume; pale pink to rose or brownish pink, paler toward the tips.
        static void UWAsparagopsis(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.6f * s;
            var up = Vector3.up;
            var pink = Color.Lerp(c, new Color(0.98f, 0.78f, 0.8f), 0.7f);
            var pale = Color.Lerp(pink, Color.white, 0.45f);
            int n = close ? rng.Next(4, 6) : 2;
            float spin = Range(rng, 0f, 6.3f);
            var feet = new List<Vector3>();
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var foot = root + o * H * Range(rng, 0.02f, 0.14f) + up * 0.01f * H;
                feet.Add(foot);
                float L = H * Range(rng, 0.7f, 1f);
                var axis = Spine(rng, foot, (up + o * Range(rng, 0.1f, 0.4f)).normalized, L, close ? 10 : 5, o * Range(rng, 0.2f, 0.6f), 0.15f);
                var col = Shade(rng, pink, 0.07f);
                AddStem(b, axis, 0.012f * H, 0.005f * H, col * 0.75f, col);
                if (!close) // the far version: three crossed, fringed blades, a fluffy cone
                {
                    for (int q = 0; q < 3; q++)
                    {
                        var across = Quaternion.AngleAxis(q * 60f, up) * o;
                        AddBlade(b, axis, Halves(axis, across, 0f, t => t < 0.3f ? 0.004f * H : L * 0.24f * Mathf.Pow(1f - (t - 0.3f) / 0.7f, 0.8f) * (0.7f + 0.3f * Mathf.Abs(Mathf.Sin(t * 30f)))),
                                 Color.Lerp(col, pale, 0.4f), pale, BladeUnder, 3);
                    }
                    continue;
                }
                int twigs = 60;
                for (int q = 0; q < twigs; q++)
                {
                    float u = Mathf.Lerp(0.3f, 0.98f, q / (twigs - 1f)), v = (u - 0.3f) / 0.7f, fk = u * (axis.Length - 1);
                    int si = Mathf.Min((int)fk, axis.Length - 2);
                    var p = Vector3.Lerp(axis[si], axis[si + 1], fk - si);
                    var tan = (axis[si + 1] - axis[si]).normalized;
                    var radial = Quaternion.AngleAxis(q * 137.5f, tan) * Vector3.Cross(tan, Vector3.right).normalized;
                    float bl = L * (0.24f * Mathf.Pow(1f - v, 0.7f) + 0.04f);
                    var d = (radial + tan * Range(rng, 0.5f, 0.9f)).normalized;
                    var tc = Color.Lerp(col, pale, 0.3f + 0.5f * v);
                    var sp = Spine(rng, p, d, bl, 3, tan * 0.5f, 0.3f);
                    var cross = Vector3.Cross(d, radial).sqrMagnitude > 1e-6f ? Vector3.Cross(d, tan).normalized : Random3(rng).normalized;
                    for (int k = 0; k < 2; k++) // each branchlet a fine, much-divided tuft: two crossed, deeply fringed blades
                    {
                        var acr = k == 0 ? cross : Vector3.Cross(d, cross).normalized;
                        float ph = Range(rng, 0f, 6.3f);
                        AddBlade(b, sp, Halves(sp, acr, 0.6f, t => bl * 0.3f * Mathf.Sin(Mathf.Clamp01(t * 0.9f + 0.1f) * Mathf.PI) * (0.45f + 0.55f * Mathf.Abs(Mathf.Sin(t * 9f + ph)))),
                                 Color.Lerp(col, tc, 0.4f), tc, BladeUnder, 3);
                    }
                }
            }
            if (close && feet.Count > 1) // the pale creeping stolon linking the plumes
                for (int i = 1; i < feet.Count; i++)
                    AddLimb(b, feet[i - 1] - up * 0.005f * H, feet[i] - up * 0.005f * H, 0.007f * H, 0.007f * H, Color.Lerp(pink, Color.white, 0.5f));
        }

        // Cock's comb (Plocamium cartilagineum): flat, bright crimson fronds 10-30 cm, the narrow
        // (about 1 mm), compressed axes branching again and again in one plane; side branches come
        // in short series of 2-5 on one side of the axis, then on the other, each series a little
        // comb of short, pointed, incurved branchlets, its lowest member growing on into the next
        // branch.
        static void UWPlocamium(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.6f * s;
            var up = Vector3.up;
            var red = Color.Lerp(c, new Color(0.95f, 0.34f, 0.38f), 0.6f); // bright crimson to rose-red
            Bead(b, root + up * 0.006f * H, new Vector3(0.025f, 0.01f, 0.025f) * H, red * 0.5f, up, 0);
            int n = close ? 11 : 3;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = (up + o * Range(rng, 0.3f, 0.8f)).normalized;
                var plane = Quaternion.AngleAxis(Range(rng, -40f, 40f), dir) * Vector3.Cross(dir, up).normalized;
                UWComb(b, rng, root, dir, plane, o * 0.4f, H * Range(rng, 0.8f, 1f), (close ? 0.01f : 0.02f) * H, close ? 2 : 1, Shade(rng, red, 0.06f), close);
            }
        }

        // One Plocamium axis in its plane: alternating one-sided series of comb teeth, the lowest of
        // each series growing on into a branch while `depth` lasts
        static void UWComb(Builder b, System.Random rng, Vector3 from, Vector3 dir, Vector3 plane, Vector3 bend, float len, float w, int depth, Color col, bool close)
        {
            int segs = close ? (depth == 0 ? 2 : depth == 1 ? 3 : 4) : 3; // the last little combs are short and straight
            var sp = Spine(rng, from, dir, len, segs, bend, 0.2f);
            var half = Halves(sp, plane, 0f, t => w * Mathf.Lerp(1f, 0.4f, t));
            AddBlade(b, sp, half, col * 0.9f, col * 1.05f, BladeUnder, 2);
            int groups = close ? (depth >= 3 ? 5 : depth == 2 ? 6 : depth == 1 ? 5 : 3) : 3;
            float sg = rng.NextDouble() < 0.5 ? -1f : 1f;
            for (int g = 0; g < groups; g++, sg = -sg)
            {
                float u0 = Mathf.Lerp(0.15f, 0.85f, (g + 0.2f) / groups);
                int teeth = close ? 3 + (g % 2) : 2;
                for (int q = 0; q < teeth; q++)
                {
                    float u = u0 + q * 0.6f / groups / teeth, fk = u * segs;
                    int si = Mathf.Min((int)fk, segs - 1);
                    var p = Vector3.Lerp(sp[si], sp[si + 1], fk - si);
                    var tan = (sp[si + 1] - sp[si]).normalized;
                    var side = half[si].normalized * sg;
                    if (q == 0 && depth > 0)
                        UWComb(b, rng, p, (tan * (close ? 0.9f : 0.6f) + side).normalized, half[si].normalized, tan * 0.8f, len * Range(rng, 0.38f, 0.5f) * (1f - 0.4f * u), w * 0.8f, depth - 1, col, close);
                    else if (close) // one flat triangular tooth, its broad base on the axis (2 tris: the comb has hundreds)
                    {
                        float tl = w * 7f * (1f - 0.3f * u) * (q == 0 ? 1.2f : 1f);
                        UWTooth(b, p - tan * tl * 0.1f, p + tan * tl * 0.35f, p + (side + tan * 0.7f).normalized * tl,
                                Vector3.Cross(tan, side), col * 1.1f);
                    }
                    else // a short, pointed tooth curving toward the tip
                    {
                        float tl = len * 0.12f * (1f - 0.5f * u) * (q == 0 ? 1.2f : 1f);
                        var ts = new[] { p, p + (side + tan * 0.6f).normalized * tl * 0.55f, p + (side * 0.6f + tan * 1.2f).normalized * tl };
                        AddBlade(b, ts, Halves(ts, tan, 0f, t => w * 0.9f * (1f - t)), col, col * 1.12f, BladeUnder, 2);
                    }
                }
            }
        }

        // A flat, two-sided triangle a0-a1-tip facing `nrm` (front col, back darker): a comb tooth or scale
        static void UWTooth(Builder b, Vector3 a0, Vector3 a1, Vector3 tip, Vector3 nrm, Color col)
        {
            nrm = nrm.sqrMagnitude > 1e-16f ? nrm.normalized : Vector3.up;
            bool ccw = Vector3.Dot(Vector3.Cross(a1 - a0, tip - a0), nrm) >= 0f;
            var back = col * BladeUnder; back.a = 1f; col.a = 1f;
            int f0 = b.AddVertex(a0, nrm, col), f1 = b.AddVertex(a1, nrm, col), f2 = b.AddVertex(tip, nrm, col);
            int r0 = b.AddVertex(a0, -nrm, back), r1 = b.AddVertex(a1, -nrm, back), r2 = b.AddVertex(tip, -nrm, back);
            if (ccw) { b.AddRawTri(f0, f1, f2); b.AddRawTri(r0, r2, r1); }
            else { b.AddRawTri(f0, f2, f1); b.AddRawTri(r0, r1, r2); }
        }

        // Jania (drawn after J. rubens): small, dense, rounded tufts 1-3 cm high of very slender
        // chalky pink branches that fork in twos again and again at narrow angles, each fork a
        // chain of tiny cylindrical segments joined by pale, flexible joints; the tips bleach
        // whitish. Often perched on larger seaweeds.
        static void UWJania(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.1f * s;
            var up = Vector3.up;
            var pink = Color.Lerp(c, new Color(0.82f, 0.5f, 0.6f), 0.35f);
            var white = new Color(0.95f, 0.9f, 0.9f);
            int n = close ? rng.Next(9, 12) : 3;
            for (int i = 0; i < n; i++)
            {
                float a = Range(rng, 0f, 6.3f), tilt = Range(rng, 0f, 1f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                UWJaniaFork(b, rng, root + o * Range(rng, 0f, 0.04f) * H, (up * Mathf.Cos(tilt) + o * Mathf.Sin(tilt)).normalized, H * 0.2f, (close ? 0.011f : 0.02f) * H,
                            close ? 4 : 1, Shade(rng, pink, 0.06f), white, close);
            }
        }

        // One Jania internode, forking in two at its tip `forks` more times
        static void UWJaniaFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int forks, Color col, Color white, bool close)
        {
            var to = from + dir * len;
            var segC = forks == 0 ? Color.Lerp(col, white, 0.55f) : col;
            var pts = new List<Vector3> { from, Vector3.Lerp(from, to, 0.15f), Vector3.Lerp(from, to, 0.85f), to };
            var rr = new List<float> { r * 0.6f, r, r, r * (forks == 0 ? 0.7f : 0.6f) };
            var cc = new[] { Color.Lerp(col, white, 0.4f), segC, segC * 1.05f, Color.Lerp(segC, white, 0.4f) };
            SmoothTube(b, pts, rr, cc, forks == 0, close ? 4 : 3);
            if (forks == 0) return;
            var across = Vector3.Cross(dir, Random3(rng)).normalized;
            float spread = Range(rng, 14f, 24f);
            for (int sg = -1; sg <= 1; sg += 2)
                UWJaniaFork(b, rng, to, ((Quaternion.AngleAxis(sg * spread, across) * dir) + Vector3.up * 0.15f).normalized, len * Range(rng, 0.82f, 0.95f), r * 0.92f, forks - 1, col, white, close);
        }

        // Amphiroa (drawn after A. rigida and A. beauvoisii): stiff, bushy, chalky tufts a few cm
        // high; branches about 1 mm thick fork in twos at wide angles, each a chain of long
        // cylindrical calcified segments separated by short, dark, uncalcified joints; whitish pink
        // to mauve, bleaching white.
        static void UWAmphiroa(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.3f * s;
            var up = Vector3.up;
            var pink = Color.Lerp(c, new Color(0.78f, 0.6f, 0.66f), 0.3f);
            var white = new Color(0.94f, 0.9f, 0.9f);
            Bead(b, root + up * 0.006f * H, new Vector3(0.05f, 0.012f, 0.05f) * H, Color.Lerp(pink, white, 0.3f) * 0.85f, up, 0); // the crust it rises from
            int n = close ? rng.Next(6, 9) : 3;
            for (int i = 0; i < n; i++)
            {
                float a = Range(rng, 0f, 6.3f), tilt = Range(rng, 0.1f, 0.8f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var col = rng.NextDouble() < 0.15 ? Color.Lerp(pink, white, 0.6f) : Shade(rng, pink, 0.06f);
                UWAmphiroaFork(b, rng, root + o * Range(rng, 0f, 0.04f) * H, (up * Mathf.Cos(tilt) + o * Mathf.Sin(tilt)).normalized, H * 0.24f, 0.014f * H, close ? 3 : 1, col, white, close);
            }
        }

        // One Amphiroa branch: 2-3 long segments with dark joints, then a fork in two
        static void UWAmphiroaFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int forks, Color col, Color white, bool close)
        {
            int segs = rng.Next(2, 4);
            var sp = Spine(rng, from, dir, len, segs, Random3(rng) * 0.3f, 0.2f);
            var joint = col * 0.5f;
            for (int k = 0; k < segs; k++)
            {
                var segC = Shade(rng, forks == 0 && k == segs - 1 ? Color.Lerp(col, white, 0.5f) : col, 0.05f);
                var pts = new List<Vector3> { sp[k], Vector3.Lerp(sp[k], sp[k + 1], 0.08f), Vector3.Lerp(sp[k], sp[k + 1], 0.9f), sp[k + 1] };
                var rr = new List<float> { r * 0.6f, r, r, r * 0.6f };
                SmoothTube(b, pts, rr, new[] { joint, segC, segC * 1.05f, joint }, forks == 0 && k == segs - 1, close ? 5 : 3);
            }
            if (forks == 0) return;
            var across = Vector3.Cross(dir, Random3(rng)).normalized;
            float spread = Range(rng, 30f, 45f);
            for (int sg = -1; sg <= 1; sg += 2)
                UWAmphiroaFork(b, rng, sp[segs], ((Quaternion.AngleAxis(sg * spread, across) * dir) + Vector3.up * 0.2f).normalized, len * Range(rng, 0.75f, 0.9f), r * 0.92f, forks - 1, col, white, close);
        }

        // Bubble alga, sailor's eyeballs (Valonia ventricosa): single giant cells, glossy egg-shaped
        // to round bubbles 1-4 cm, alone or a few together wedged among rocks and coral rubble,
        // held by tiny rhizoids; dark bottle-green to olive, with a mirror-like bluish-silver sheen.
        static void UWValonia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.0f * s;
            var green = Color.Lerp(c, new Color(0.22f, 0.42f, 0.4f), 0.45f);
            var sheen = new Color(0.72f, 0.84f, 0.9f);
            int n = close ? rng.Next(3, 6) : rng.Next(1, 3);
            float R0 = 0f;
            for (int i = 0; i < n; i++)
            {
                float R = H * Range(rng, 0.14f, 0.24f) * (i == 0 ? 1.25f : 1f), tall = Range(rng, 0.85f, 1.05f);
                if (i == 0) R0 = R;
                float a = Range(rng, 0f, 6.3f);
                var at = root + (i == 0 ? Vector3.zero : new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * (R0 + R) * 0.85f) - Vector3.up * 0.08f * R;
                var col = Shade(rng, green, 0.08f);
                float glow = close ? 0.85f : 0.45f;
                UWLathe(b, at, close ? 22 : 8, close ? 14 : 5,
                        t => new Vector2(R * Mathf.Sin(t * Mathf.PI) * (1f - 0.1f * t), R * tall * (1f - Mathf.Cos(t * Mathf.PI))),
                        (ang, t) => 0f,
                        (ang, t, y) =>
                        {
                            float d = Mathf.DeltaAngle(ang * Mathf.Rad2Deg, 220f) / 38f, e = (t - 0.62f) / 0.13f;
                            float hl = Mathf.Exp(-d * d - e * e), band = (t - 0.72f) / 0.08f, rim = 0.3f * Mathf.Exp(-band * band) + 0.15f * Mathf.Pow(Mathf.Abs(Mathf.Sin(ang * 0.5f + 1.2f)), 6f) * Mathf.Sin(t * Mathf.PI);
                            return Color.Lerp(Color.Lerp(col * 0.7f, col * 1.15f, t), sheen, glow * hl + rim);
                        });
            }
        }

        // Feather alga (Bryopsis plumosa): soft tufts 3-10 cm of dark to bright green plumes from a
        // tangle of rhizoids; each erect axis is bare below and, above, carries two opposite rows of
        // fine, simple branchlets in one plane, longest at the plume's foot and shortening to the
        // tip, so each plume is a narrow, feathery triangle, like a tiny fir.
        static void UWBryopsis(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.4f * s;
            var up = Vector3.up;
            var green = Color.Lerp(c, new Color(0.32f, 0.56f, 0.24f), 0.3f);
            int n = close ? rng.Next(9, 13) : 3;
            for (int i = 0; i < n; i++)
            {
                float a = Range(rng, 0f, 6.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float L = H * Range(rng, 0.6f, 1f);
                var dir = (up + o * Range(rng, 0.15f, 0.6f)).normalized;
                var sp = Spine(rng, root + o * Range(rng, 0f, 0.06f) * H, dir, L, close ? 8 : 4, o * Range(rng, 0.2f, 0.5f), 0.15f);
                var col = Shade(rng, green, 0.08f);
                AddStem(b, sp, 0.01f * H, 0.004f * H, col * 0.8f, col);
                var face = Quaternion.AngleAxis(Range(rng, -60f, 60f), dir) * Vector3.Cross(dir, up).normalized;
                if (!close)
                {
                    AddBlade(b, sp, Halves(sp, face, 0f, t => t < 0.3f ? 0.004f * H : L * 0.25f * (1f - (t - 0.3f) / 0.7f) * (0.75f + 0.25f * Mathf.Abs(Mathf.Sin(t * 25f)))),
                             col, col * 1.1f, BladeUnder, 3);
                    continue;
                }
                int rows = 22;
                for (int q = 0; q < rows; q++)
                {
                    float u = Mathf.Lerp(0.25f, 0.97f, q / (rows - 1f)), fk = u * (sp.Length - 1);
                    int si = Mathf.Min((int)fk, sp.Length - 2);
                    var p = Vector3.Lerp(sp[si], sp[si + 1], fk - si);
                    var tan = (sp[si + 1] - sp[si]).normalized;
                    float bl = L * (0.3f * Mathf.Pow(1f - (u - 0.3f) / 0.7f, 0.9f) + 0.03f);
                    for (int sg = -1; sg <= 1; sg += 2)
                        UWThread(b, rng, p, (face * sg + tan * 0.8f).normalized, bl, 0.008f * H, col, col * 1.15f, 3, 0.25f);
                }
            }
        }

        // Merman's shaving brush (Penicillus capitatus and kin): standing singly on sand among
        // seagrass, a firm, chalky, pale grey-green stalk 2-5 cm tall from a bulb of rhizoids in the
        // sand, topped by a dense, rounded brush 2-4 cm across of fine, free filaments, bright to
        // olive green, a ball to a slightly flat-topped dome.
        static void UWPenicillus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.5f * s;
            var up = Vector3.up;
            var green = Color.Lerp(c, new Color(0.48f, 0.74f, 0.3f), 0.55f);
            var stalkC = Color.Lerp(green, new Color(0.75f, 0.78f, 0.68f), 0.45f);
            int n = close ? rng.Next(2, 4) : rng.Next(1, 3);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Vector3.zero : Jitter(rng, 0.3f * H));
                float L = H * Range(rng, 0.3f, 0.45f), R = H * Range(rng, 0.16f, 0.21f), r0 = 0.024f * H, flat = Range(rng, 0.62f, 0.8f), seed = Range(rng, 0f, 50f);
                Bead(b, foot + up * 0.01f * H, new Vector3(0.05f, 0.03f, 0.05f) * H, stalkC * 0.8f, up, close ? 1 : 0);
                var st = Spine(rng, foot, (up + Random3(rng) * 0.12f).normalized, L, close ? 5 : 3, Random3(rng) * 0.15f, 0.05f);
                AddStem(b, st, 0.03f * H, r0, stalkC * 0.85f, stalkC);
                var top = st[st.Length - 1] - up * R * 0.2f;
                var col = Shade(rng, green, 0.06f);
                float th0 = Mathf.Asin(Mathf.Clamp01(r0 / R));
                System.Func<float, Vector2> prof = t => { float th = Mathf.Lerp(th0, Mathf.PI, t); return new Vector2(R * Mathf.Sin(th), R * flat * (Mathf.Cos(th0) - Mathf.Cos(th))); };
                UWLathe(b, top, close ? 24 : 8, close ? 12 : 5, prof,
                        (a, t) => close ? R * 0.09f * UWNoise3(Mathf.Cos(a) * 3f, t * 4f, Mathf.Sin(a) * 3f, seed) : 0f,
                        (a, t, y) => Color.Lerp(col * 0.75f, col * 1.12f, t));
                if (!close) continue;
                for (int q = 0; q < 110; q++) // the free filament tips that make it a brush
                {
                    float t = Range(rng, 0.2f, 1f), a = Range(rng, 0f, 6.3f);
                    var rh = prof(t);
                    var p = top + new Vector3(Mathf.Cos(a) * rh.x, rh.y, Mathf.Sin(a) * rh.x);
                    var d = (p - (top + up * R * 0.8f * flat)).normalized + up * 0.3f;
                    UWThread(b, rng, p - d.normalized * R * 0.05f, d.normalized, R * Range(rng, 0.15f, 0.28f), 0.012f * R, col, col * 1.2f, 2, 0.6f);
                }
            }
        }

        // Mermaid's fan (Udotea flabellum and kin): on sand among seagrass, a short, chalky stalk
        // from a bulb of rhizoids, bearing a stiff, flat, fan-shaped blade 5-15 cm across, often
        // split or lobed at its rim and a little wavy or cupped, marked by fine concentric growth
        // zones; grey-green to olive green, paler at the edge.
        static void UWUdotea(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.5f * s;
            var up = Vector3.up;
            var green = Color.Lerp(c, new Color(0.45f, 0.58f, 0.38f), 0.4f);
            int n = close ? rng.Next(1, 3) : 1;
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Vector3.zero : Jitter(rng, 0.35f * H));
                Bead(b, foot + up * 0.01f * H, new Vector3(0.05f, 0.025f, 0.05f) * H, green * 0.7f, up, close ? 1 : 0);
                var top = foot + (up + Random3(rng) * 0.1f).normalized * H * Range(rng, 0.12f, 0.2f);
                AddLimb(b, foot, top, 0.025f * H, 0.02f * H, green * 0.8f);
                float face = Range(rng, 0f, 6.3f), R = H * Range(rng, 0.35f, 0.5f) * (i == 0 ? 1f : 0.75f), spread = Range(rng, 1.25f, 1.55f);
                var e1 = new Vector3(Mathf.Cos(face), 0f, Mathf.Sin(face));
                var nrm = Vector3.Cross(e1, up);
                var tiltUp = (up + nrm * Range(rng, -0.25f, 0.25f)).normalized;
                int nu = close ? 26 : 11, nv = close ? 12 : 5;
                var P = new Vector3[nu, nv];
                var C = new Color[nu, nv];
                float wob = Range(rng, 0f, 6.3f), cup = Range(rng, 0.05f, 0.15f), split = Range(rng, -0.5f, 0.5f), cut = rng.NextDouble() < 0.6 ? Range(rng, 0.2f, 0.45f) : 0f;
                var col = Shade(rng, green, 0.06f);
                for (int a = 0; a < nu; a++)
                {
                    float u = -1f + 2f * a / (nu - 1f), ang = u * spread, ds = (u - split) / 0.07f;
                    float ra = R * (0.85f + 0.12f * Mathf.Cos(u * 1.6f) + 0.05f * Mathf.Sin(u * 7f + wob)) * (1f - cut * Mathf.Exp(-ds * ds));
                    var radial = tiltUp * Mathf.Cos(ang) + e1 * Mathf.Sin(ang);
                    for (int j = 0; j < nv; j++)
                    {
                        float t = j / (nv - 1f), r = Mathf.Lerp(0.02f * H, ra, t);
                        float bow = R * t * t * (cup * (1f - 0.5f * u * u) + 0.05f * Mathf.Sin(u * 5f + wob));
                        P[a, j] = top + radial * r + nrm * bow;
                        float zone = close ? 0.92f + 0.08f * Mathf.Sin(r / R * 45f) : 1f; // concentric growth zones
                        C[a, j] = Color.Lerp(col * 0.8f, Color.Lerp(col, Color.white, 0.25f), t * t) * zone;
                    }
                }
                UWGrid(b, P, C, false, 1f);
                UWGrid(b, P, C, false, -1f);
            }
        }

        // Cladophora rupestris: dense, stiff, dark bottle-green tufts up to ~20 cm of coarse threads
        // branching again and again, the branchlets crowded and pressed upward toward the tips, so
        // each tuft is a dense brush on the rock.
        static void UWCladoRupestris(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.5f * s;
            var up = Vector3.up;
            var green = Color.Lerp(c, new Color(0.2f, 0.36f, 0.2f), 0.4f);
            int n = close ? rng.Next(38, 48) : 10;
            for (int i = 0; i < n; i++)
            {
                float a = Range(rng, 0f, 6.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float L = H * Range(rng, 0.55f, 1f);
                var dir = (up + o * Range(rng, 0.2f, 1f)).normalized;
                var sp = Spine(rng, root + o * Range(rng, 0f, 0.05f) * H, dir, L, close ? 6 : 4, o * 0.3f, 0.3f);
                var col = Shade(rng, green, 0.1f);
                float w = close ? 0.01f * H : 0.025f * H;
                AddBlade(b, sp, Halves(sp, Random3(rng), 2f, t => w * (1f - 0.5f * t)), col * 0.85f, col * 1.1f, BladeUnder, 2);
                for (int q = (close ? rng.Next(4, 7) : rng.Next(1, 3)); q > 0; q--)
                {
                    int si = rng.Next(2, sp.Length - 1);
                    var tan = (sp[si] - sp[si - 1]).normalized;
                    var bs = Spine(rng, sp[si], (tan + Random3(rng) * 0.5f).normalized, L * Range(rng, 0.2f, 0.35f), 3, tan * 0.5f, 0.3f);
                    AddBlade(b, bs, Halves(bs, Random3(rng), 2f, t => w * 0.8f * (1f - 0.5f * t)), col, col * 1.12f, BladeUnder, 2);
                    if (!close) continue;
                    for (int k = 1; k <= 2; k++)
                    {
                        var ts = Spine(rng, bs[k], ((bs[k + 1] - bs[k]).normalized + Random3(rng) * 0.5f).normalized, L * 0.1f, 2, tan * 0.4f, 0.3f);
                        AddBlade(b, ts, Halves(ts, Random3(rng), 1f, t => w * 0.6f * (1f - 0.5f * t)), col, col * 1.15f, BladeUnder, 2);
                    }
                }
            }
        }

        // Blanket weed (Cladophora glomerata): bright yellow-green tufts of long, fine, branched
        // threads streaming for decimetres to metres from stones in the current, the branchlets
        // bunched toward the tips; slack, they collapse into cottony floating mats.
        static void UWCladoGlomerata(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 2.6f * s;
            var up = Vector3.up;
            var green = Color.Lerp(c, new Color(0.55f, 0.75f, 0.3f), 0.3f);
            float fa = Range(rng, 0f, 6.3f);
            var flow = new Vector3(Mathf.Cos(fa), 0f, Mathf.Sin(fa));
            if (close) { UWBlanketWeed(b, rng, root, H, green, flow); return; }
            int n = 6;
            for (int i = 0; i < n; i++)
            {
                var foot = root + Jitter(rng, 0.04f * H) + up * 0.01f * H;
                float L = H * Range(rng, 0.7f, 1.3f);
                var dir = (up * 1.2f + flow * 0.5f + Random3(rng) * 0.4f).normalized;
                var sp = Spine(rng, foot, dir, L, close ? 8 : 4, flow * 0.9f + Random3(rng) * 0.4f, 0.35f);
                UWFloor(sp, root.y + 0.02f * H);
                var col = Shade(rng, green, 0.1f);
                float w = close ? 0.016f * H : 0.03f * H, ph = Range(rng, 0f, 6.3f);
                // each strand a loose skein of threads: a narrow ribbon with a frayed, uneven edge
                AddBlade(b, sp, Halves(sp, Random3(rng), 2f, t => w * (1f - 0.5f * t) * (0.6f + 0.4f * Mathf.Abs(Mathf.Sin(t * 14f + ph)))), col * 0.85f, col * 1.1f, BladeUnder, 2);
                if (!close) continue;
                for (int q = rng.Next(3, 6); q > 0; q--)
                {
                    int si = rng.Next(sp.Length / 2, sp.Length - 1);
                    var tan = (sp[si] - sp[si - 1]).normalized;
                    var bs = Spine(rng, sp[si], (tan + Random3(rng) * 0.4f).normalized, L * Range(rng, 0.2f, 0.35f), 3, flow * 0.6f, 0.3f);
                    UWFloor(bs, root.y + 0.02f * H);
                    AddBlade(b, bs, Halves(bs, Random3(rng), 2f, t => w * 0.5f * (1f - 0.5f * t)), col, col * 1.15f, BladeUnder, 2);
                }
            }
        }

        // Blanket weed close-up: a stone with a long streaming mass of fine threads combed out
        // downstream for several times its height, the strands lying low over the bed and fanning out,
        // the branchlets bunched toward the paler, bleached tips; where the current slackens they
        // tangle into loose cottony wads (photos: iNaturalist research-grade, streams and lake shores)
        static void UWBlanketWeed(Builder b, System.Random rng, Vector3 root, float H, Color green, Vector3 flow)
        {
            var up = Vector3.up;
            var lat = Vector3.Cross(up, flow).normalized;
            root -= flow * 1.3f * H; // the stone upstream, so the streaming mass is centred on the specimen
            float seed = Range(rng, 0f, 50f);
            var stone = new Color(0.46f, 0.43f, 0.38f);
            UWBoulder(b, root + up * 0.08f * H, new Vector3(0.48f, 0.34f, 0.4f) * H, Range(rng, 0f, 360f), seed, (p, nn) =>
                Color.Lerp(stone * (0.85f + 0.3f * UWNoise3(p.x * 3f, p.y * 3f, p.z * 3f, seed)), green * 0.65f, 0.6f * Mathf.SmoothStep(0.6f, 0.95f, nn.y)), 8);
            var pale = Color.Lerp(green, new Color(0.85f, 0.88f, 0.45f), 0.45f); // bleached tips
            int n = rng.Next(70, 84);
            for (int i = 0; i < n; i++)
            {
                var foot = root + up * 0.36f * H + lat * Range(rng, -0.22f, 0.22f) * H + flow * Range(rng, 0f, 0.25f) * H;
                float L = H * Range(rng, 1.8f, 3.2f), fan = Range(rng, -0.4f, 0.4f) * Range(rng, 0.4f, 1f), yEnd = Range(rng, 0.03f, 0.4f) * H;
                float ph = Range(rng, 0f, 6.3f), amp = Range(rng, 0.02f, 0.06f) * H, freq = Range(rng, 2f, 4f);
                const int segs = 12;
                var sp = new Vector3[segs + 1];
                for (int k = 0; k <= segs; k++)
                {
                    float t = k / (float)segs;
                    sp[k] = foot + flow * L * t + lat * (fan * L * t + amp * Mathf.Sin(t * freq * Mathf.PI + ph) * t)
                          + up * (Mathf.Lerp(0f, yEnd - 0.36f * H, Mathf.SmoothStep(0f, 1f, t / 0.35f)) + 0.02f * H * Mathf.Sin(t * 7f + ph));
                }
                UWFloor(sp, root.y + 0.012f * H);
                var across = (lat + up * Range(rng, -0.35f, 0.35f)).normalized;
                var col = Shade(rng, green, 0.1f);
                float w = 0.04f * H * Range(rng, 0.7f, 1.2f);
                AddBlade(b, sp, Halves(sp, across, 0.6f, t => w * (1f - 0.55f * t) * (0.55f + 0.45f * Mathf.Abs(Mathf.Sin(t * 11f + ph)))),
                         t => Color.Lerp(col * 0.8f, Color.Lerp(col, pale, 0.6f), t), BladeUnder, 2);
                for (int q = 0; q < 5; q++) // side threads, crowded toward the tip
                {
                    float t = Mathf.Lerp(0.35f, 0.95f, Mathf.Sqrt((q + Range(rng, 0f, 1f)) / 5f));
                    int si = Mathf.Min((int)(t * segs), segs - 1);
                    var p = Vector3.Lerp(sp[si], sp[si + 1], t * segs - si);
                    var d = (flow + lat * Range(rng, -0.7f, 0.7f) + up * Range(rng, -0.1f, 0.25f)).normalized;
                    var bs = Spine(rng, p, d, L * Range(rng, 0.1f, 0.2f), 3, flow * 0.5f, 0.3f);
                    UWFloor(bs, root.y + 0.012f * H);
                    AddBlade(b, bs, Halves(bs, across, 0.8f, x => w * 0.45f * (1f - 0.6f * x)), Color.Lerp(col, pale, 0.4f), pale, BladeUnder, 2);
                }
            }
            for (int k = 0; k < 2; k++) // loose cottony wads where the threads pile up downstream
            {
                var at = root + flow * H * Range(rng, 1.6f, 2.6f) + lat * Range(rng, -0.4f, 0.4f) * H;
                float R = H * Range(rng, 0.42f, 0.6f), Hh = R * Range(rng, 0.5f, 0.75f), sd = seed + 9f * k;
                UWLathe(b, at, 28, 9, t => new Vector2(R * Mathf.Sqrt(Mathf.Max(0f, 1f - t * t)), Hh * Mathf.Sin(t * Mathf.PI * 0.5f)),
                        (a, t) => R * (0.3f * UWNoise3(Mathf.Cos(a) * 2.5f, t * 2.5f, Mathf.Sin(a) * 2.5f, sd) + 0.12f * UWNoise3(Mathf.Cos(a) * 9f, t * 9f, Mathf.Sin(a) * 9f, sd + 1f)),
                        (a, t, y) => Color.Lerp(green * 0.7f, pale, 0.2f + 0.6f * (UWNoise3(Mathf.Cos(a) * 9f, t * 9f, Mathf.Sin(a) * 9f, sd + 3f) + 0.5f) * t));
                for (int q = 0; q < 14; q++) // loose threads looping over the wad
                {
                    float a = Range(rng, 0f, 6.3f);
                    var d0 = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var arc = new Vector3[9];
                    for (int j = 0; j < 9; j++)
                    {
                        float u = -1.1f + 2.2f * j / 8f, rr = R * 1.02f * u;
                        arc[j] = at + d0 * rr + Vector3.Cross(up, d0) * Range(rng, -0.08f, 0.08f) * R + up * (Hh * 1.08f * Mathf.Sqrt(Mathf.Max(0f, 1f - u * u)) + 0.01f * H);
                    }
                    var acol = Color.Lerp(green, pale, Range(rng, 0.2f, 0.7f));
                    AddBlade(b, arc, Halves(arc, Vector3.Cross(up, d0), 0.5f, x => 0.016f * H), acol * 0.9f, acol, BladeUnder, 2);
                }
            }
        }

        // ---- batch 8: flowering water plants and phylloid algae ----

        // A diamond leaf of two flat triangles (4 tris): cheap leaves for map tiles
        static void UWDiamond(Builder b, Vector3 at, Vector3 dir, Vector3 across, float L, float W, float widest, Color col)
        {
            var nrm = Vector3.Cross(dir, across);
            var mid = at + dir * L * widest;
            UWTooth(b, at, mid + across * W, at + dir * L, nrm, col);
            UWTooth(b, at, mid - across * W, at + dir * L, nrm, col);
        }

        // Water chestnut (Trapa natans): a floating rosette 20-50 cm across of 30-50 rhombic leaves
        // (2-5 cm), toothed on the outer edges, set in a spiral mosaic on stalks that swell into
        // spongy floats just below the blade; a long, thin stem runs down to the mud, set with pairs
        // of green, feathery (photosynthetic) roots; small white four-petalled flowers sit in the
        // centre, and the hard, black, four-horned nuts hang under the rosette.
        static void UWWaterChestnut(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.6f * s, R = 0.42f * h;
            var up = Vector3.up;
            var green = Color.Lerp(c, new Color(0.5f, 0.68f, 0.32f), 0.45f);
            var red = new Color(0.62f, 0.25f, 0.17f);
            var top = root + up * h + Jitter(rng, 0.15f * h);
            var stem = Spine(rng, root, (top - root).normalized, (top - root).magnitude, close ? 8 : 3, Random3(rng) * 0.25f, 0.15f);
            stem[stem.Length - 1] = top;
            AddStem(b, stem, 0.007f * h, 0.006f * h, Color.Lerp(green, red, 0.4f) * 0.8f, Color.Lerp(green, red, 0.3f));
            if (close) // the paired, feathery green roots along the stem
                for (int k = 1; k < stem.Length - 2; k++)
                    for (int e = -1; e <= 1; e += 2)
                    {
                        float a = Range(rng, 0f, 6.3f);
                        var d = (new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * e - up * 0.4f).normalized;
                        var rs = Spine(rng, stem[k], d, 0.12f * h, 3, -up * 0.05f * h, 0.2f);
                        AddStem(b, rs, 0.002f * h, 0.0015f * h, green * 0.7f, green * 0.8f);
                        var nr = Vector3.Cross(d, up).normalized;
                        for (int q = 1; q <= 6; q++)
                        {
                            var p = Vector3.Lerp(rs[0], rs[3], q / 7f);
                            for (int f = -1; f <= 1; f += 2)
                                UWTooth(b, p - d * 0.003f * h, p + d * 0.003f * h, p + (nr * f + d * 0.5f).normalized * 0.025f * h, up, green * 0.75f);
                        }
                    }
            int n = close ? rng.Next(34, 44) : 14;
            float spin = Range(rng, 0f, 6.3f);
            for (int k = 0; k < n; k++)
            {
                float rf = Mathf.Sqrt((k + 1f) / n), a = spin + k * 2.39996f; // the golden-angle spiral mosaic
                var rad = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var across = Vector3.Cross(up, rad);
                float L = R * Range(rng, 0.36f, 0.42f) * (0.55f + 0.45f * rf), pl = R * rf * 0.62f;
                var lift = up * 0.012f * h * (1f - rf);
                var baseP = top + rad * Mathf.Max(pl, 0.02f * h) + lift;
                var col = Shade(rng, green, 0.13f) * Mathf.Lerp(1.12f, 0.9f, rf) * (k % 3 == 0 ? 0.88f : 1f);
                AddLimb(b, top + lift * 0.5f, baseP, 0.006f * h, 0.005f * h, Color.Lerp(col, red, 0.35f) * 0.85f);
                if (close || k % 2 == 0) // the spongy float on the stalk just below the blade
                    Bead(b, top + rad * Mathf.Max(pl, 0.02f * h) * 0.72f + lift - up * 0.004f * h, new Vector3(0.018f, 0.011f, 0.011f) * h * (0.6f + 0.6f * rf), col * 0.9f, rad, 0);
                if (!close) { UWDiamond(b, baseP, rad, across, L, L * 0.68f, 0.45f, col); continue; }
                var sp = Spine(rng, baseP, rad, L, 4, Vector3.zero, 0f);
                float ph = Range(rng, 0f, 6.3f);
                AddBlade(b, sp, Halves(sp, across, 0f, t => L * 0.68f * (t < 0.45f ? Mathf.Pow(t / 0.45f, 0.7f) : Mathf.Pow((1f - t) / 0.55f, 0.8f))
                                                     * (t > 0.4f ? 1f + 0.12f * Mathf.Abs(Mathf.Sin(t * 28f + ph)) : 1f) + 0.002f * h),
                         col * 0.95f, col * 1.05f, BladeUnder, 3);
            }
            if (!close) return;
            for (int q = rng.Next(1, 4); q > 0; q--) // small white flowers among the inner leaves
            {
                var at = top + Jitter(rng, 0.06f * h) + up * 0.03f * h;
                AddLimb(b, top, at, 0.002f * h, 0.002f * h, green * 0.8f);
                for (int e = 0; e < 4; e++)
                {
                    var d = Quaternion.AngleAxis(e * 90f + q * 20f, up) * Vector3.right;
                    Bead(b, at + d * 0.01f * h, new Vector3(0.011f, 0.002f, 0.008f) * h, new Color(0.97f, 0.96f, 0.92f), d, 0);
                }
                Bead(b, at + up * 0.002f * h, Vector3.one * 0.004f * h, new Color(0.9f, 0.85f, 0.4f), up, 0);
            }
            for (int q = rng.Next(2, 4); q > 0; q--) // the four-horned nuts hanging below
            {
                var at = top + Jitter(rng, 0.08f * h) - up * Range(rng, 0.06f, 0.1f) * h;
                AddLimb(b, top - up * 0.01f * h, at, 0.002f * h, 0.002f * h, green * 0.6f);
                var nut = new Color(0.13f, 0.11f, 0.1f);
                Bead(b, at, new Vector3(0.024f, 0.02f, 0.024f) * h, nut, up, 1);
                float t0 = Range(rng, 0f, 90f);
                for (int e = 0; e < 4; e++)
                {
                    var d = Quaternion.AngleAxis(t0 + e * 90f, up) * Vector3.right;
                    var hd = (d + up * (e % 2 == 0 ? 0.35f : -0.35f)).normalized;
                    AddLimb(b, at + d * 0.015f * h, at + hd * 0.05f * h, 0.006f * h, 0.0008f * h, nut);
                }
            }
        }

        // One finely divided water leaf: a stalk, then threads forking `forks` times. flat: in one
        // plane (Cabomba's fan); else every fork turns about the thread (Ranunculus' brush). Each
        // thread is a thin two-sided sliver.
        static void UWThreadFork(Builder b, System.Random rng, Vector3 p, Vector3 d, Vector3 plane, float L, float w, int forks, float spread, bool flat, Color col)
        {
            var nrm = Vector3.Cross(d, plane).normalized;
            if (nrm.sqrMagnitude < 0.01f) nrm = Vector3.up;
            var end = p + d * L;
            UWTooth(b, p - plane * w, p + plane * w, end, nrm, col);
            if (forks <= 0) return;
            for (int f = -1; f <= 1; f += 2)
            {
                var ax = flat ? nrm : Quaternion.AngleAxis(Range(rng, 0f, 180f), d) * nrm;
                var d2 = (Quaternion.AngleAxis(f * spread * Range(rng, 0.75f, 1.2f), ax) * d).normalized;
                var pl2 = flat ? plane : Vector3.Cross(ax, d2).normalized;
                UWThreadFork(b, rng, end, d2, pl2, L * 0.8f, w * 0.85f, forks - 1, spread * 0.85f, flat, col * 1.03f);
            }
        }

        // Fanwort (Cabomba caroliniana; kind 0) and water crowfoot (Ranunculus aquatilis; kind 1):
        // slender stems rising from the mud to the surface. Cabomba: opposite pairs of round fans
        // (3-5 cm) of thread segments, dichotomously forked in one plane, crowded toward the tip into
        // a dense 'fox tail'; at flowering, a few small linear floating leaves and small white
        // flowers with a yellow eye. Crowfoot: alternate leaves of hair-fine threads forked in all
        // directions (a brush that collapses out of water), lobed floating leaves at the surface and
        // white five-petalled flowers with yellow centres held just above the water.
        static void UWDissected(Builder b, System.Random rng, Vector3 root, float s, Color c, int kind)
        {
            bool close = UWCloseUp, fan = kind == 0;
            float h = 2.4f * s;
            var up = Vector3.up;
            var green = fan ? Color.Lerp(c, new Color(0.42f, 0.62f, 0.25f), 0.3f) : Color.Lerp(c, new Color(0.35f, 0.55f, 0.25f), 0.3f);
            var white = new Color(0.97f, 0.97f, 0.94f);
            var yellow = new Color(0.98f, 0.82f, 0.2f);
            int stems = close ? (fan ? rng.Next(3, 5) : rng.Next(5, 8)) : 2;
            float surface = root.y + h;
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Jitter(rng, 0.12f * h);
                float H = h * Range(rng, 0.85f, 1.05f);
                var sp = Spine(rng, foot, (up + Random3(rng) * 0.35f).normalized, H, close ? 10 : 4, Random3(rng) * 0.4f, 0.25f);
                AddStem(b, sp, 0.006f * h, 0.004f * h, green * 0.7f, green * 0.85f);
                int nodes = close ? (fan ? 15 : 9) : 5;
                for (int k = 0; k < nodes; k++)
                {
                    float t = fan ? Mathf.Pow((k + 1f) / nodes, 0.6f) : (k + 1f) / nodes; // Cabomba's fans crowd to the tip
                    float fi = t * (sp.Length - 1);
                    int i0 = Mathf.Min((int)fi, sp.Length - 2);
                    var p = Vector3.Lerp(sp[i0], sp[i0 + 1], fi - i0);
                    var tan = (sp[i0 + 1] - sp[i0]).normalized;
                    var u = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.9f ? Vector3.right : Vector3.forward).normalized;
                    var col = Shade(rng, green, 0.06f) * Mathf.Lerp(0.85f, 1.1f, t);
                    int per = fan ? 2 : 1;
                    for (int e = 0; e < per; e++)
                    {
                        var radial = Quaternion.AngleAxis(k * (fan ? 90f : 137.5f) + e * 180f, tan) * u;
                        var d = (radial + tan * 0.45f).normalized;
                        float L = h * (fan ? 0.2f : 0.17f) * Mathf.Lerp(1f, fan ? 0.65f : 0.85f, t * t);
                        float w = h * (close ? 0.006f : 0.012f);
                        var stalk = p + d * L * (fan ? 0.3f : 0.15f);
                        AddLimb(b, p, stalk, 0.002f * h, 0.002f * h, col * 0.9f);
                        if (fan) // the fan opens across the shoot, facing up along it
                        {
                            var plane = Vector3.Cross(d, tan).normalized;
                            int arms = close ? 3 : 2;
                            for (int q = 0; q < arms; q++)
                            {
                                float ang = (q - (arms - 1) * 0.5f) * (close ? 40f : 55f);
                                var dq = Quaternion.AngleAxis(ang, Vector3.Cross(d, plane)) * d;
                                if (close) UWThreadFork(b, rng, stalk, dq, plane, L * 0.28f, w, 3, 22f, true, col); else { UWDiamond(b, stalk, d, plane, L * 0.8f, L * 0.5f, 0.6f, col); break; } // a tile: the fan as one flat lozenge
                            }
                        }
                        else
                            for (int q = 0; q < (close ? 3 : 2); q++)
                                UWThreadFork(b, rng, stalk, (d + Random3(rng) * 0.3f).normalized, u, L * 0.25f, w, close ? 3 : 2, 30f, false, col);
                    }
                }
                // at the surface: floating leaves and a flower
                var tip = sp[sp.Length - 1];
                var at = new Vector3(tip.x, surface, tip.z);
                AddLimb(b, tip, at, 0.003f * h, 0.003f * h, green * 0.8f);
                int floats = close ? (fan ? 3 : 4) : (fan ? 1 : 2);
                for (int q = 0; q < floats; q++)
                {
                    float a = Range(rng, 0f, 6.3f);
                    var rad = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var lp = at + rad * h * Range(rng, 0.05f, 0.1f);
                    AddLimb(b, at, lp, 0.002f * h, 0.002f * h, green * 0.8f);
                    if (fan) // small, narrow, peltate floating leaf
                        UWPad(b, rng, lp + up * 0.002f * h, h * 0.025f, green * 1.05f, close ? 12 : 6, close ? 3 : 2, 0f, 0f, 0.3f, a);
                    else // a rounded floating leaf cut into three (to five) broad, toothed lobes
                        for (int e = -1; e <= 1; e++)
                        {
                            var dl = Quaternion.AngleAxis(e * 62f + Range(rng, -8f, 8f), up) * rad;
                            float lr = h * (e == 0 ? 0.05f : 0.044f);
                            UWDiamond(b, lp + up * 0.002f * h, dl, Vector3.Cross(up, dl), lr, lr * 0.5f, 0.68f, Shade(rng, green, 0.05f) * 1.12f);
                            if (close) UWDiamond(b, lp + up * 0.0025f * h + dl * lr * 0.45f, (dl + Vector3.Cross(up, dl) * 0.5f * e).normalized, Vector3.Cross(up, dl), lr * 0.6f, lr * 0.3f, 0.6f, green * 1.05f);
                        }
                }
                if (!close && i > 0) continue;
                for (int q = fan || !close ? 1 : 2; q > 0; q--) // white flowers with a yellow eye, just above the water
                {
                    var fl = at + up * (fan ? 0.02f : 0.035f) * h + Jitter(rng, (fan ? 0.02f : 0.08f) * h);
                    AddLimb(b, at, fl, 0.0025f * h, 0.0025f * h, green * 0.8f);
                    int petals = fan ? 6 : 5;
                    float pr = h * (fan ? 0.018f : 0.04f), turn = Range(rng, 0f, 72f);
                    for (int e = 0; e < petals; e++)
                    {
                        var d = (Quaternion.AngleAxis(turn + e * 360f / petals, up) * Vector3.right + up * 0.15f).normalized;
                        UWDiamond(b, fl + d * pr * 0.15f, d, Vector3.Cross(up, d).normalized, pr, pr * 0.42f, 0.68f, white);
                    }
                    Bead(b, fl + up * 0.003f * h, Vector3.one * pr * (fan ? 0.35f : 0.3f), yellow, up, 0);
                }
            }
        }

        // Red stem plants of aquaria, drawn submersed: upright, little-branched stems with opposite,
        // decussate leaves. kind 0 red ludwigia (L. repens): broad oval leaves, olive-copper above,
        // wine-red below and toward the tip. 1 Rotala rotundifolia: slender stems, many pairs of
        // narrow soft leaves, green below and pink to red at the crowded tips. 2 Alternanthera
        // reineckii: lance-shaped leaves, pinkish olive above, glowing purple-red beneath, small
        // whitish flower heads in the leaf axils.
        static void UWRedStems(Builder b, System.Random rng, Vector3 root, float s, Color c, int kind)
        {
            bool close = UWCloseUp;
            float h = (kind == 1 ? 2.4f : 2.2f) * s;
            var up = Vector3.up;
            Color low = kind == 0 ? new Color(0.4f, 0.55f, 0.24f) : kind == 1 ? new Color(0.45f, 0.65f, 0.3f) : new Color(0.58f, 0.45f, 0.36f);
            Color high = kind == 0 ? new Color(0.82f, 0.4f, 0.18f) : kind == 1 ? new Color(0.95f, 0.55f, 0.55f) : new Color(0.75f, 0.36f, 0.45f);
            low = Color.Lerp(low, c, 0.1f); high = Color.Lerp(high, c, 0.15f);
            var back = kind == 0 ? new Color(0.95f, 0.66f, 0.62f) : kind == 1 ? BladeUnder : new Color(1.2f, 0.5f, 0.85f); // the red/purple undersides
            int stems = close ? rng.Next(6, 9) : 3;
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Jitter(rng, 0.14f * h);
                float H = h * Range(rng, 0.65f, 1f);
                var sp = Spine(rng, foot, (up + Random3(rng) * 0.2f).normalized, H, close ? 8 : 3, Random3(rng) * 0.25f, 0.15f);
                AddStem(b, sp, 0.007f * h, 0.005f * h, Color.Lerp(low, high, 0.3f) * 0.75f, high * 0.8f);
                int pairs = close ? (kind == 1 ? 16 : kind == 0 ? 11 : 9) : (kind == 1 ? 6 : 4);
                float L0 = h * (kind == 0 ? 0.11f : kind == 1 ? 0.11f : 0.15f), wf = kind == 0 ? 0.5f : kind == 1 ? 0.22f : 0.26f;
                for (int k = 0; k < pairs; k++)
                {
                    float t = kind == 1 ? Mathf.Pow((k + 1f) / pairs, 0.75f) : (k + 1f) / pairs;
                    float fi = t * (sp.Length - 1);
                    int i0 = Mathf.Min((int)fi, sp.Length - 2);
                    var p = Vector3.Lerp(sp[i0], sp[i0 + 1], fi - i0);
                    var tan = (sp[i0 + 1] - sp[i0]).normalized;
                    var u = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.9f ? Vector3.right : Vector3.forward).normalized;
                    var col = Shade(rng, Color.Lerp(low, high, Mathf.SmoothStep(0.25f, 1f, t)), 0.06f);
                    float L = L0 * Mathf.Lerp(1f, 0.7f, t * t);
                    for (int e = 0; e < 2; e++)
                    {
                        var radial = Quaternion.AngleAxis(k * 90f + e * 180f + Range(rng, -10f, 10f), tan) * u;
                        float rise = kind == 1 ? 0.9f : 0.5f + 0.6f * t; // upper leaves ascend, closing over the tip
                        var d = (radial + tan * rise).normalized;
                        var across = Vector3.Cross(d, radial).normalized;
                        if (!close) { UWDiamond(b, p, d, across, L, L * wf, 0.45f, col); continue; }
                        var ls = Spine(rng, p, d, L, kind == 1 ? 3 : 4, -tan * 0.1f * L + radial * 0.15f * L, 0.03f);
                        AddBlade(b, ls, Halves(ls, across, 0f, x => L * wf * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.04f, x), kind == 0 ? 0.8f : 0.6f))),
                                 col * 0.95f, col * 1.05f, back, 3, 0f, 1f, -0.15f);
                    }
                    if (kind == 2 && close && k % 3 == 1) // whitish flower heads in the axils
                        Bead(b, p + Random3(rng) * 0.004f * h, Vector3.one * 0.008f * h, new Color(0.92f, 0.9f, 0.82f), up, 0);
                }
            }
        }

        // Montsechia vidalii (Early Cretaceous, Spain): a submerged, rootless-looking herb of slender,
        // much-branched stems crowded with small, narrow, simple leaves (a few mm), arranged
        // helically to opposite (Gomez et al. 2015); tiny single-seeded fruits on short stalks.
        // Drawn after the compressions (Commons photos) with Ceratophyllum's habit and colour (inferred).
        static void UWMontsechia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.2f * s;
            var green = Color.Lerp(c, new Color(0.36f, 0.55f, 0.24f), 0.35f);
            int stems = close ? rng.Next(3, 5) : 2;
            for (int i = 0; i < stems; i++)
            {
                var foot = root + Jitter(rng, 0.1f * h);
                var sp = Spine(rng, foot, (Vector3.up + Random3(rng) * 0.4f).normalized, h * Range(rng, 0.7f, 1f), close ? 8 : 3, Random3(rng) * 0.4f, 0.2f);
                UWMontShoot(b, rng, sp, h, green, close, 0);
            }
        }

        static void UWMontShoot(Builder b, System.Random rng, Vector3[] sp, float h, Color green, bool close, int depth)
        {
            AddStem(b, sp, (depth == 0 ? 0.005f : 0.0035f) * h, 0.003f * h, green * 0.65f, green * 0.8f);
            int n = sp.Length;
            float len = 0f;
            for (int k = 1; k < n; k++) len += (sp[k] - sp[k - 1]).magnitude;
            int leaves = close ? Mathf.RoundToInt(len / h * 150f) : Mathf.RoundToInt(len / h * 30f);
            for (int k = 0; k < leaves; k++)
            {
                float t = (k + 0.5f) / leaves, fi = t * (n - 1);
                int i0 = Mathf.Min((int)fi, n - 2);
                var p = Vector3.Lerp(sp[i0], sp[i0 + 1], fi - i0);
                var tan = (sp[i0 + 1] - sp[i0]).normalized;
                var u = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.9f ? Vector3.right : Vector3.forward).normalized;
                var radial = Quaternion.AngleAxis(k * 137.5f, tan) * u;
                var d = (radial + tan * 0.8f).normalized;
                float L = h * (close ? 0.06f : 0.08f) * Mathf.Lerp(1f, 0.7f, t);
                var col = Shade(rng, green, 0.08f);
                var across = Vector3.Cross(d, radial).normalized;
                UWDiamond(b, p, d, across, L, L * 0.28f, 0.55f, col); // narrow-elliptic, as on the compressions
            }
            if (depth < (close ? 2 : 1))
                for (int q = close ? rng.Next(3, 5) : 2; q > 0; q--)
                {
                    float t = Range(rng, 0.25f, 0.7f);
                    int i0 = Mathf.Min((int)(t * (n - 1)), n - 2);
                    var tan = (sp[i0 + 1] - sp[i0]).normalized;
                    var d = (tan + Random3(rng) * 1.1f).normalized;
                    var bs = Spine(rng, sp[i0], d, len * (1f - t) * Range(rng, 0.6f, 0.9f), Mathf.Max(3, n - 3), Vector3.up * 0.3f + Random3(rng) * 0.2f, 0.2f);
                    UWMontShoot(b, rng, bs, h, green, close, depth + 1);
                }
            if (close && depth > 0 && rng.NextDouble() < 0.6) // a tiny one-seeded fruit near the tip
            {
                var p = sp[n - 2];
                var d = (Random3(rng) + Vector3.up * 0.3f).normalized;
                AddLimb(b, p, p + d * 0.02f * h, 0.0015f * h, 0.0015f * h, green * 0.7f);
                Bead(b, p + d * 0.028f * h, new Vector3(0.007f, 0.011f, 0.007f) * h, new Color(0.4f, 0.36f, 0.2f), d, 0);
            }
        }

        // Nelumbites (Albian, Potomac Group and Asia): small round, centrally peltate leaves with
        // radiating veins and a funnel-form (dished) blade (Upchurch et al. 1994; Gandolfo &
        // Cuneo 2005), on long stalks from a creeping rhizome, most floating, a few held just above
        // the water; Nelumbo-like receptacles are found with them. Size, colour and the raised leaves
        // are inferred from Nelumbo.
        static void UWNelumbites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float h = 2.4f * s;
            var leaf = Color.Lerp(c, new Color(0.44f, 0.6f, 0.42f), 0.4f);
            int n = close ? rng.Next(6, 9) : 4;
            float a0 = Range(rng, 0f, 6.3f);
            var run = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            var rz = Spine(rng, root - run * 0.3f * h + Vector3.up * 0.01f * h, run, 0.6f * h, close ? 6 : 2, Vector3.zero, 0.15f);
            AddStem(b, rz, 0.012f * h, 0.01f * h, new Color(0.55f, 0.47f, 0.36f), new Color(0.6f, 0.52f, 0.4f));
            for (int i = 0; i < n; i++)
            {
                var foot = rz[Mathf.Min(i % rz.Length, rz.Length - 1)];
                bool raised = i % 4 == 3;
                float H = h * (raised ? Range(rng, 1.08f, 1.2f) : 1f);
                var top = foot + Vector3.up * H + Jitter(rng, 0.25f * h);
                top.y = root.y + H;
                var stalk = Spine(rng, foot, (top - foot).normalized, (top - foot).magnitude, close ? 5 : 2, Random3(rng) * 0.2f, 0.1f);
                stalk[stalk.Length - 1] = top;
                AddStem(b, stalk, 0.005f * h, 0.004f * h, leaf * 0.7f, leaf * 0.8f);
                UWPad(b, rng, top, h * Range(rng, 0.09f, 0.13f), Shade(rng, leaf, 0.06f), close ? 26 : 10, close ? 6 : 3, raised ? 0.22f : 0.05f, 0.03f);
            }
            if (!close) return;
            // a small, flat-topped receptacle (associated fossils), petals unknown: not drawn
            var rf = rz[rz.Length / 2];
            var rt = new Vector3(rf.x, root.y + h * 1.18f, rf.z) + Jitter(rng, 0.05f * h);
            AddStem(b, new[] { rf, Vector3.Lerp(rf, rt, 0.5f) + Jitter(rng, 0.01f * h), rt }, 0.004f * h, 0.004f * h, leaf * 0.7f, leaf * 0.8f);
            AddLimb(b, rt, rt + Vector3.up * 0.025f * h, 0.008f * h, 0.018f * h, new Color(0.62f, 0.62f, 0.32f));
            Bead(b, rt + Vector3.up * 0.025f * h, new Vector3(0.018f, 0.004f, 0.018f) * h, new Color(0.68f, 0.68f, 0.36f), Vector3.up, 1);
        }

        // Phylloid algae of Late Palaeozoic shelves: thickets of thin (about 1 mm), curved, leaf-like
        // calcified blades a few cm across, like potato crisps. Known from thin sections and slabs
        // (blade shape in section, medulla/cortex structure, thickness); the whole-thallus form
        // (blades rising in thickets from a small base) is inferred from the living Udotea/Halimeda
        // (green kinds) and from encrusting corallines (Archaeolithophyllum).
        //   kind 0 Anchicodium: upright, broad, gently curved blades, pale calcified green.
        //   1 Ivanovia: cupped, strongly curled thin blades in dense thickets, olive green.
        //   2 Eugonophyllum: wavy, ruffled blades, yellowish olive.
        //   3 Archaeolithophyllum (red, coralline-like): crust on the bed, curling leafy sheets rising
        //     from it, pink-red with growth bands.
        //   4 Calcifolium (affinity uncertain): small flat fan-shaped plates with radiating filaments, tan.
        static void UWPhylloid(Builder b, System.Random rng, Vector3 root, float s, Color c, int kind)
        {
            bool close = UWCloseUp;
            float h = 1.6f * s;
            var up = Vector3.up;
            var col0 = kind switch
            {
                0 => Color.Lerp(c, new Color(0.78f, 0.82f, 0.62f), 0.4f),
                1 => Color.Lerp(c, new Color(0.55f, 0.62f, 0.34f), 0.3f),
                2 => Color.Lerp(c, new Color(0.66f, 0.62f, 0.3f), 0.3f),
                3 => Color.Lerp(c, new Color(0.82f, 0.45f, 0.5f), 0.3f),
                _ => Color.Lerp(c, new Color(0.78f, 0.68f, 0.46f), 0.3f),
            };
            float seed = Range(rng, 0f, 50f);
            if (kind == 3) // the crust the leafy sheets grow from
            {
                float R = 0.45f * h;
                UWLathe(b, root - up * 0.01f * h, close ? 28 : 12, close ? 7 : 3, t => new Vector2(R * (1f - t * t), 0.12f * h * Mathf.Sin(t * Mathf.PI * 0.5f)),
                        (a, t) => h * (0.05f * UWNoise3(Mathf.Cos(a) * 3f, t * 3f, Mathf.Sin(a) * 3f, seed) + 0.015f * UWNoise3(Mathf.Cos(a) * 9f, t * 9f, Mathf.Sin(a) * 9f, seed + 2f)),
                        (a, t, y) => col0 * (0.85f + 0.25f * Mathf.Abs(Mathf.Sin(t * 14f))));
            }
            int n = close ? (kind == 1 ? 13 : kind == 4 ? 7 : 10) : (kind == 1 ? 6 : 4);
            for (int i = 0; i < n; i++)
            {
                float a = Range(rng, 0f, 6.3f);
                var rad = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var foot = root + rad * Mathf.Sqrt(Range(rng, 0.02f, 1f)) * (kind == 3 ? 0.35f : kind == 4 ? 0.3f : 0.45f) * h + up * (kind == 3 ? 0.08f : 0.005f) * h;
                float tilt = kind == 0 ? Range(rng, 0.1f, 0.45f) : kind == 3 ? Range(rng, 0.5f, 1.1f) : kind == 4 ? Range(rng, 0.2f, 0.6f) : Range(rng, 0.2f, 0.8f);
                var dir = (up + rad * tilt).normalized;
                var across = Quaternion.AngleAxis(Range(rng, -60f, 60f), dir) * Vector3.Cross(dir, rad).normalized; // blades face every way in the thicket
                if (across.sqrMagnitude < 0.01f) across = Vector3.right;
                float L = h * Range(rng, 0.8f, 1.15f) * (kind == 0 ? 0.55f : kind == 1 ? 0.4f : kind == 2 ? 0.45f : kind == 3 ? 0.32f : 0.26f);
                float W = L * (kind == 0 ? 0.4f : kind == 1 ? 0.5f : kind == 2 ? 0.5f : kind == 3 ? 0.55f : 0.75f);
                float curl = kind == 0 ? 0.3f : kind == 1 ? 0.6f : kind == 2 ? 0.3f : kind == 3 ? 0.45f : 0.15f;
                float wave = kind == 2 ? 0.25f : kind == 3 ? 0.1f : 0.06f;
                UWChip(b, rng, foot, dir, across, L, W, curl * Range(rng, 0.6f, 1.3f) * (rng.NextDouble() < 0.5 ? 1f : -1f), wave, Shade(rng, col0, 0.07f), kind, close);
            }
            if (close) // broken blades in the lime mud between the living ones
                for (int q = 0; q < 4; q++)
                {
                    float a = Range(rng, 0f, 6.3f);
                    var rad = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var at = root + rad * Range(rng, 0.3f, 0.55f) * h + up * 0.005f * h;
                    var d = (Quaternion.AngleAxis(Range(rng, 0f, 360f), up) * Vector3.right + up * 0.08f).normalized;
                    UWChip(b, rng, at, d, Vector3.Cross(d, up).normalized, h * 0.14f, h * 0.08f, 0.6f, 0.05f, col0 * 0.85f, kind, true);
                }
        }

        // One phylloid blade: a thin, two-sided curved sheet from `foot` along `dir`, its half-width
        // W swelling to a broad rounded top, bent up into a cup / saddle by `curl` and ruffled by
        // `wave`; kind 3 shows pale growth bands, kind 4 radiating filament ribs
        static void UWChip(Builder b, System.Random rng, Vector3 foot, Vector3 dir, Vector3 across, float L, float W, float curl, float wave, Color col, int kind, bool close)
        {
            int nu = close ? 11 : 4, nv = close ? 9 : 3;
            var nrm = Vector3.Cross(dir, across).normalized;
            float ph = Range(rng, 0f, 6.3f), lobes = Range(rng, 2f, 4f), sad = Range(rng, -0.3f, 0.3f);
            var P = new Vector3[nu, nv];
            var C = new Color[nu, nv];
            for (int j = 0; j < nv; j++)
            {
                float v = j / (nv - 1f);
                float half = W * (kind == 4 ? Mathf.Pow(v, 0.6f) : Mathf.Max(0.12f * (1f - v), Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow((v - 0.5f) / 0.5f, 2f)))));
                for (int i = 0; i < nu; i++)
                {
                    float u = i / (nu - 1f) * 2f - 1f;
                    float x = half * u;
                    float rim = v * (1f + 0.06f * v * Mathf.Sin(u * lobes * Mathf.PI + ph)); // a rounded blade, its top edge a little irregular
                    float off = curl * W * u * u * v + sad * W * u * v * v + wave * W * Mathf.Sin(u * 5f + v * 6f + ph) * v;
                    P[i, j] = foot + dir * L * rim + across * x + nrm * off;
                    float shade = kind == 3 ? 0.88f + 0.18f * Mathf.Abs(Mathf.Sin(v * 18f + ph))
                                : kind == 4 ? 0.9f + 0.15f * Mathf.Abs(Mathf.Sin(u * 9f))
                                : 0.92f + 0.12f * v;
                    var cc = col * shade; cc.a = 1f;
                    C[i, j] = cc;
                }
            }
            UWGrid(b, P, C, false, 1f);
            var C2 = new Color[nu, nv];
            for (int i = 0; i < nu; i++) for (int j = 0; j < nv; j++) { C2[i, j] = C[i, j] * 0.82f; C2[i, j].a = 1f; }
            UWGrid(b, P, C2, false, -1f);
        }

        // Pediastrum boryanum, drawn MAGNIFIED (real colonies are 30-200 µm, invisible at map scale):
        // flat, star-like plates of 8-64 cells in concentric rings with no gaps (1+5+10 = 16,
        // 1+5+10+16 = 32), the inner cells polygonal, each cell of the outer ring drawn out into two
        // short horns; pale grass-green, drifting at all tilts in the water above the bed.
        static void UWPediastrum(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.2f * s;
            var up = Vector3.up;
            var green = Color.Lerp(c, new Color(0.62f, 0.8f, 0.42f), 0.3f);
            int[] perRing = { 1, 5, 10, 16 };
            int n = close ? rng.Next(3, 5) : rng.Next(2, 4);
            for (int i = 0; i < n; i++)
            {
                var at = root + Jitter(rng, 0.45f * H) + up * H * Range(rng, 0.15f, 0.55f);
                var nrm = (Random3(rng) + up * 1.2f).normalized; // mostly facing up, so the map sees the star
                var e1 = Vector3.Cross(nrm, Vector3.right).normalized;
                var e2 = Vector3.Cross(nrm, e1);
                int rings = close ? rng.Next(2, 4) : 2;
                float cell = H * Range(rng, 0.035f, 0.05f), spin = Range(rng, 0f, 6.3f);
                if (!close) // the map version: one plate and its ring of paired horns
                {
                    var pc = Shade(rng, green, 0.06f);
                    Bead(b, at, new Vector3(cell * 4.6f, cell * 0.5f, cell * 4.6f), pc, nrm, 0);
                    for (int k = 0; k < 10; k++)
                    {
                        float ang = spin + k * Mathf.PI * 2f / 10f;
                        var rd = e1 * Mathf.Cos(ang) + e2 * Mathf.Sin(ang);
                        var tri = new[] { at + rd * cell * 4.2f, at + rd * cell * 5.4f };
                        AddBlade(b, tri, Halves(tri, Vector3.Cross(nrm, rd), 0f, t => cell * 0.9f * (1f - t) * (1f - 0.8f * Mathf.Abs(Mathf.Sin(t * Mathf.PI)))), pc, pc * 1.1f, BladeUnder, 3, 0f, 1f, 0f, 0f);
                    }
                    continue;
                }
                for (int r = 0; r <= rings; r++)
                    for (int k = 0; k < perRing[r]; k++)
                    {
                        float ang = spin + (k + (r % 2) * 0.5f) * Mathf.PI * 2f / perRing[r];
                        var rd = e1 * Mathf.Cos(ang) + e2 * Mathf.Sin(ang);
                        var td = Vector3.Cross(nrm, rd);
                        var pos = at + rd * r * cell * 1.9f;
                        var col = Shade(rng, green, 0.06f);
                        Bead(b, pos, new Vector3(cell * 0.97f, cell * 0.4f, cell * 0.97f), col, nrm, close ? 1 : 0);
                        if (close) Bead(b, pos + nrm * cell * 0.3f, new Vector3(cell * 0.3f, cell * 0.15f, cell * 0.3f), col * 0.78f, nrm, 0); // the pyrenoid
                        if (r < rings || r == 0) continue;
                        for (int sg = -1; sg <= 1; sg += 2) // the two horns of an outer cell
                        {
                            var hd = (rd + td * sg * 0.45f).normalized;
                            var foot = pos + rd * cell * 0.55f + td * sg * cell * 0.45f;
                            AddLimb(b, foot, foot + hd * cell * 0.9f, cell * 0.28f, cell * 0.06f, col * 1.05f);
                        }
                    }
            }
        }

        // Neptune's necklace (Hormosira banksii): from a small disc, chains of hollow, glossy,
        // olive to golden-brown beads (water-filled, 0.5-2 cm, egg-shaped to round) strung on short
        // narrow stalks, the chains forking in two now and then; 10-30 cm long, they hang and drape
        // over the rock in dense mats.
        static void UWHormosira(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.5f * s;
            var up = Vector3.up;
            var olive = Color.Lerp(c, new Color(0.62f, 0.55f, 0.28f), 0.35f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.03f, 0.012f, 0.03f) * H, olive * 0.6f, up, 0);
            int n = close ? rng.Next(9, 12) : rng.Next(3, 5);
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                UWBeadChain(b, rng, root + up * 0.01f * H, (up * Range(rng, 1.2f, 2.5f) + o).normalized, o * 0.7f - up * Range(rng, 0.6f, 1.2f),
                            close ? rng.Next(6, 10) : rng.Next(4, 6), 0.1f * H, close ? 2 : 1, Shade(rng, olive, 0.07f), close, root.y);
            }
        }

        // A chain of `beads` egg-shaped beads of radius about R on short stalks, forking once
        // halfway while `forks` lasts; no bead sinks below `floor`
        static void UWBeadChain(Builder b, System.Random rng, Vector3 from, Vector3 dir, Vector3 bend, int beads, float R, int forks, Color col, bool close, float floor)
        {
            var p = from;
            dir = dir.normalized;
            for (int k = 0; k < beads; k++)
            {
                float r = R * Mathf.Lerp(0.55f, 1f, Mathf.Min(1f, (k + 1f) / 3f)) * Range(rng, 0.88f, 1.12f), half = r * Range(rng, 1.1f, 1.4f);
                dir = (dir + (bend + Random3(rng) * 0.4f) / beads).normalized;
                var neck = p + dir * r * 0.3f;
                var centre = neck + dir * half;
                if (centre.y < floor + r * 0.9f) { centre.y = floor + r * 0.9f; dir = (centre - neck).normalized; }
                if (close) AddLimb(b, p, neck, r * 0.2f, r * 0.2f, col * 0.7f);
                Bead(b, centre, new Vector3(r, half, r), Shade(rng, col, 0.06f), dir, close ? 1 : 0);
                p = centre + dir * half;
                if (forks > 0 && k == beads / 2)
                {
                    var across = Vector3.Cross(dir, Random3(rng)).normalized;
                    UWBeadChain(b, rng, p, Quaternion.AngleAxis(35f, across) * dir, bend, beads - k - 1, R * 0.95f, forks - 1, col, close, floor);
                    dir = Quaternion.AngleAxis(-30f, across) * dir;
                }
            }
        }

        // ---- Batch 9: calcimicrobes and microbial / problematic encrusters (UW9…) ----
        // Known from thin sections only (parts of a millimetre to a few mm), so they are drawn hugely
        // magnified on a scrap of the reef rock they grew on (after Riding 1991, Wood 1999 and the
        // thin-section plates in the dossiers): UW9Bush for the branching shrubs, fans, tube tufts
        // and chamber clusters, UW9Crust for the crusts and nodules, and three small builders for
        // rod shoals, filament tufts and jelly sheets. The fossils are dark micrite (Epiphyton,
        // Renalcis, Angulocellularia) or paler sparry calcite; their living colours are unknown, so
        // the fossil look is drawn, tinted by the species colour.
        enum UW9Host { Bed, Ledge, Knob, Shell }
        enum UW9Seg { Tube, Beads, Angular, Ringed, Chambers }
        sealed class UW9BushKind
        {
            public UW9Host host; public UW9Seg seg;
            public int clumps = 5, stems = 1, forks = 3;
            public float len = 0.3f, rad = 0.03f, spread = 30f, fan, tilt = 0.4f, pend, dark = 0.6f, shrink = 0.75f, kidney;
            public bool tip; // a rounded club at each tip (else an open tube end)
        }
        static readonly Dictionary<string, UW9BushKind> UW9BushKinds = new()
        {
            // dark micritic shrubs of bead-like segments, hanging from cavity roofs and standing on floors
            ["epiphyton"]        = new UW9BushKind { host = UW9Host.Ledge, seg = UW9Seg.Beads, clumps = 5, stems = 2, forks = 3, len = 0.13f, rad = 0.024f, spread = 26f, fan = 0.6f, tilt = 0.9f, shrink = 0.88f, pend = 0.35f, dark = 0.8f, tip = true },
            // clusters of hollow kidney-shaped chambers hanging from cavity roofs
            ["renalcis"]         = new UW9BushKind { host = UW9Host.Ledge, seg = UW9Seg.Chambers, clumps = 7, rad = 0.085f, pend = 0.55f, dark = 0.7f, kidney = 1f },
            // rounder chambers of the Renalcis group, in grape-like clumps crusting a reef knob
            ["tarthinia"]        = new UW9BushKind { host = UW9Host.Knob, seg = UW9Seg.Chambers, clumps = 10, rad = 0.07f, dark = 0.6f, kidney = 0.15f },
            // clotted, angular-celled dendrites
            ["angulocellularia"] = new UW9BushKind { host = UW9Host.Ledge, seg = UW9Seg.Angular, clumps = 12, forks = 3, len = 0.2f, rad = 0.038f, spread = 42f, pend = 0.45f, dark = 0.75f, tip = true },
            // small flat fans of thin, radiating, forking tubes
            ["botomaella"]       = new UW9BushKind { host = UW9Host.Knob, seg = UW9Seg.Tube, clumps = 8, stems = 3, forks = 3, len = 0.16f, rad = 0.016f, spread = 22f, fan = 1f, tilt = 0.9f, dark = 0.35f },
            // fan-shaped bundles of close, dichotomously forking tubes from a rounded base
            ["cayeuxia"]         = new UW9BushKind { host = UW9Host.Shell, seg = UW9Seg.Tube, clumps = 4, stems = 5, forks = 3, len = 0.15f, rad = 0.024f, spread = 14f, fan = 0.85f, tilt = 0.7f, dark = 0.15f, shrink = 0.85f },
            // small bushes of thick tubes cross-walled at short intervals
            ["proaulopora"]      = new UW9BushKind { host = UW9Host.Knob, seg = UW9Seg.Ringed, clumps = 7, stems = 3, forks = 2, len = 0.22f, rad = 0.036f, spread = 30f, tilt = 0.5f, dark = 0.3f },
            // rounded colonies of tightly packed tubes forking outward from the base (Rivularia-like)
            ["hedstroemia"]      = new UW9BushKind { host = UW9Host.Shell, seg = UW9Seg.Tube, clumps = 3, stems = 6, forks = 3, len = 0.11f, rad = 0.02f, spread = 10f, tilt = 2.2f, dark = 0.2f, shrink = 0.9f },
            // looser, finer tufts of long forking filaments, crusting pebbles
            ["garwoodia"]        = new UW9BushKind { host = UW9Host.Shell, seg = UW9Seg.Tube, clumps = 4, stems = 5, forks = 3, len = 0.2f, rad = 0.013f, spread = 18f, fan = 0.5f, tilt = 1.0f, dark = 0.2f, shrink = 0.85f },
        };

        static readonly Color UW9Lime = new(0.80f, 0.77f, 0.70f);

        // A point on a UWBoulder(centre, scale, turn, seed) along direction d (the same lumps), and
        // roughly its outward normal
        static (Vector3 p, Vector3 n) UW9Surf(Vector3 centre, Vector3 scale, float turn, float seed, Vector3 d)
        {
            d.Normalize();
            float lump = 0.34f * UWNoise3(d.x * 1.5f, d.y * 1.5f, d.z * 1.5f, seed) + 0.1f * UWNoise3(d.x * 4.5f, d.y * 4.5f, d.z * 4.5f, seed + 4f);
            var u = d * (1f + lump);
            if (u.y < -0.2f) u.y = -0.2f;
            var rot = Quaternion.AngleAxis(turn, Vector3.up);
            var n = rot * new Vector3(d.x / scale.x, d.y / scale.y, d.z / scale.z).normalized;
            return (centre + rot * Vector3.Scale(u, scale), n);
        }

        // The pale reef rock a calcimicrobe grew on, and `count` places (point, outward normal) on it:
        // a ledge (a slab on a pillar: the roof of a small reef cavity, `pend` of them hanging under
        // it), a rounded reef knob, a flat shell or pebble, or the bare bed
        static List<(Vector3 p, Vector3 n)> UW9Rock(Builder b, System.Random rng, Vector3 root, float s, UW9Host host, int count, float pend, bool close)
        {
            var at = new List<(Vector3 p, Vector3 n)>();
            var lime = Shade(rng, UW9Lime, 0.05f);
            float seed = Range(rng, 0f, 100f), turn = Range(rng, 0f, 360f);
            var rot = Quaternion.AngleAxis(turn, Vector3.up);
            System.Func<Vector3, Vector3, Color> rockCol = (u, nn) => lime * (0.84f + 0.22f * Mathf.PerlinNoise(seed + u.x * 3f, u.z * 3f + u.y * 2f)) * Mathf.Lerp(0.68f, 1.02f, 0.5f + 0.5f * nn.y);
            int det = close ? 5 : 3;
            Vector3 c0, sc;
            if (!close && host == UW9Host.Ledge) host = UW9Host.Knob; // on map tiles a low knob: a field of ledges reads as mushrooms
            switch (host)
            {
                case UW9Host.Ledge:
                {
                    // a low arch: a slab across two pillars, the cavity open front and back
                    float R = 0.85f * s, H = 0.42f * s;
                    for (int side = -1; side <= 1; side += 2)
                        UWBoulder(b, root + rot * new Vector3(side * 0.72f * R, 0f, 0f) + Vector3.up * 0.1f * H, new Vector3(0.3f * R, 0.85f * H, 0.38f * R), turn, seed + side, rockCol, det);
                    c0 = root + Vector3.up * (H + 0.06f * R); sc = new Vector3(R, 0.26f * R, 0.5f * R);
                    UWBoulder(b, c0, sc, turn, seed, rockCol, det);
                    float under = c0.y - 0.2f * sc.y + 0.01f * R;
                    for (int i = 0; i < count; i++)
                    {
                        double q = rng.NextDouble();
                        if (q < pend) // hanging from the cavity roof
                        {
                            float x = Range(rng, -0.42f, 0.42f), z = Range(rng, -0.6f, 0.6f);
                            var p = root + rot * new Vector3(x * R, 0f, z * sc.z);
                            at.Add((new Vector3(p.x, under, p.z), Vector3.down));
                        }
                        else if (q < pend + (1f - pend) * 0.5f) // on the slab's top
                            at.Add(UW9Surf(c0, sc, turn, seed, new Vector3(Range(rng, -0.6f, 0.6f), 1f, Range(rng, -0.6f, 0.6f))));
                        else // on the cavity floor, under and in front of the ledge
                            at.Add((root + rot * new Vector3(Range(rng, -0.4f, 0.4f) * R, 0f, Range(rng, -0.9f, 0.9f) * R), Vector3.up));
                    }
                    return at;
                }
                case UW9Host.Knob:
                    sc = new Vector3(0.48f * s, (close ? 0.34f : 0.22f) * s, 0.42f * s); c0 = root + Vector3.up * 0.2f * sc.y;
                    break;
                case UW9Host.Shell:
                    sc = new Vector3(0.42f * s, 0.13f * s, 0.36f * s); c0 = root + Vector3.up * 0.15f * sc.y;
                    break;
                default:
                    for (int i = 0; i < count; i++) at.Add((root + Jitter(rng, 0.6f * s), Vector3.up));
                    return at;
            }
            UWBoulder(b, c0, sc, turn, seed, host == UW9Host.Shell
                ? (u, nn) => lime * 1.04f * (0.88f + 0.12f * Mathf.Cos(Mathf.Atan2(u.z, u.x) * 18f)) * Mathf.Lerp(0.7f, 1.02f, 0.5f + 0.5f * nn.y) // a ribbed shell
                : rockCol, det);
            for (int i = 0; i < count; i++)
            {
                float a = Range(rng, 0f, 6.3f), el = Range(rng, 0.25f, 1.4f);
                at.Add(UW9Surf(c0, sc, turn, seed, new Vector3(Mathf.Cos(a) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(a) * Mathf.Cos(el))));
            }
            return at;
        }

        // Calcimicrobe shrubs, fans and tufts (Epiphyton, Angulocellularia, Botomaella, Cayeuxia,
        // Proaulopora, Hedstroemia, Garwoodia) and chamber clusters (Renalcis, Tarthinia), each genus
        // by its UW9BushKinds settings, on its scrap of reef rock
        static void UW9Bush(Builder b, System.Random rng, Vector3 root, float s, Color c, UW9BushKind k)
        {
            bool close = UWCloseUp;
            var col = Color.Lerp(c, new Color(0.2f, 0.18f, 0.16f), k.dark);
            int n = close ? k.clumps : Mathf.Max(2, (k.clumps + 2) / 3), stems = close ? k.stems : (k.stems + 1) / 2;
            foreach (var (p, nrm) in UW9Rock(b, rng, root, s, k.host, n, k.pend, close))
            {
                var tone = Shade(rng, col, 0.08f);
                float L = k.len * s * Range(rng, 0.8f, 1.2f) * (nrm.y < -0.5f ? 0.6f : 1f), r = k.rad * s * Range(rng, 0.85f, 1.15f); // hanging ones end above the floor
                if (k.seg == UW9Seg.Chambers)
                {
                    UW9Chambers(b, rng, p, nrm, r, close ? rng.Next(8, 13) : rng.Next(3, 5), k.kidney, tone, close);
                    continue;
                }
                var side = Vector3.Cross(nrm, Random3(rng)).normalized;
                var planeN = Vector3.Cross(nrm, side).normalized; // the fan's plane holds nrm and side
                for (int q = 0; q < stems; q++)
                {
                    var sideQ = k.fan > 0.5f ? side * Range(rng, -1f, 1f) : Vector3.Cross(nrm, Random3(rng)).normalized * Range(rng, 0.3f, 1f);
                    var dir = (nrm + sideQ * k.tilt).normalized;
                    UW9Branch(b, rng, k, p - nrm * r, dir, L, r, close ? k.forks : Mathf.Max(1, k.forks - 1), tone, planeN, nrm, close);
                }
            }
        }

        // One branch of a shrub and, `depth` times, its forks: two (now and then three) daughters
        // splayed `spread` degrees, kept in the fan's plane by `fan`
        static void UW9Branch(Builder b, System.Random rng, UW9BushKind k, Vector3 from, Vector3 dir, float len, float r, int depth, Color col, Vector3 planeN, Vector3 up, bool close)
        {
            var bend = Random3(rng) * 0.25f + up * 0.12f;
            var mid = from + dir * len * 0.5f + bend * len * 0.25f;
            var end = mid + (dir + bend * 0.4f).normalized * len * 0.5f;
            var d2 = (end - mid).normalized;
            UW9Segment(b, rng, k.seg, from, mid, end, r, col, close, depth == 0, k.tip);
            if (depth <= 0) return;
            int kids = k.fan < 0.5f && k.seg == UW9Seg.Tube && rng.NextDouble() < 0.25 ? 3 : 2;
            for (int i = 0; i < kids; i++)
            {
                var pn = (planeN - d2 * Vector3.Dot(planeN, d2)).normalized;
                var rnd = Vector3.Cross(d2, Random3(rng)).normalized;
                var axis = Vector3.Slerp(rnd, pn, k.fan).normalized;
                float ang = k.spread * (kids == 2 ? (i == 0 ? -1f : 1f) : i - 1f) * Range(rng, 0.7f, 1.2f);
                var nd = Quaternion.AngleAxis(ang, axis) * d2;
                UW9Branch(b, rng, k, end, nd, len * k.shrink * Range(rng, 0.85f, 1.1f), r * 0.86f, depth - 1, col * Range(rng, 0.97f, 1.04f), planeN, up, close);
            }
        }

        // A point and direction a share t along the two-part segment a-m-e
        static (Vector3 p, Vector3 d) UW9Along(Vector3 a, Vector3 m, Vector3 e, float t)
            => t < 0.5f ? (Vector3.Lerp(a, m, t * 2f), (m - a).normalized) : (Vector3.Lerp(m, e, t * 2f - 1f), (e - m).normalized);

        // One segment, by kind: a smooth calcified tube (open at the tip, or a club), a string of
        // swollen micritic beads (Epiphyton), clotted angular cells (Angulocellularia) or a tube
        // with cross-walls showing as collars (Proaulopora). Far away (map tiles) all are tubes.
        static void UW9Segment(Builder b, System.Random rng, UW9Seg seg, Vector3 a, Vector3 m, Vector3 e, float r, Color col, bool close, bool last, bool club)
        {
            float L = (m - a).magnitude + (e - m).magnitude;
            var dEnd = (e - m).normalized;
            if (!close || seg == UW9Seg.Tube || seg == UW9Seg.Ringed)
            {
                SmoothTube(b, new List<Vector3> { a, m, e }, new List<float> { r, r * 0.96f, r * 0.92f }, Gradient(col * 0.9f, col, 3), last && club, close ? 6 : 3);
                if (close && seg == UW9Seg.Ringed) // the cross-walls, as low collars
                    for (float t = Range(rng, 0.1f, 0.25f); t < 1f; t += 3f * r / L)
                    {
                        var (p, d) = UW9Along(a, m, e, t);
                        Bead(b, p, new Vector3(r * 1.18f, r * 0.22f, r * 1.18f), col * 1.08f, Quaternion.FromToRotation(Vector3.up, d), 0);
                    }
                if (close && last && !club) // the open end of the tube
                    Bead(b, e + dEnd * r * 0.05f, new Vector3(r * 0.62f, r * 0.12f, r * 0.62f), col * 0.4f, Quaternion.FromToRotation(Vector3.up, dEnd), 0);
                return;
            }
            bool ang = seg == UW9Seg.Angular;
            float step = (ang ? 2.2f : 3.6f) * r;
            int nb = Mathf.Max(2, Mathf.RoundToInt(L / step));
            for (int j = 0; j < nb; j++)
            {
                var (p, d) = UW9Along(a, m, e, (j + 0.5f) / nb);
                var rot = Quaternion.FromToRotation(Vector3.up, d) * Quaternion.AngleAxis(Range(rng, 0f, 360f), Vector3.up);
                var rad = ang ? new Vector3(r * Range(rng, 0.9f, 1.5f), L / nb * Range(rng, 0.55f, 0.8f), r * Range(rng, 0.7f, 1.2f))
                              : new Vector3(r * 1.12f, L / nb * 0.58f, r * 1.12f); // swollen, cell-like segments
                Bead(b, p, rad, col * Range(rng, 0.88f, 1.08f), rot, 0);
            }
            if (last && club) Bead(b, e, Vector3.one * r * 1.3f, col * 1.05f, Quaternion.identity, ang ? 0 : 1);
        }

        // A clump of hollow chambers budding one from another out from `p` along `nrm`: thick dark
        // walls round a hollow that opens on one side; `kidney` 1 bends each into a kidney (Renalcis),
        // 0 keeps it round (Tarthinia)
        static void UW9Chambers(Builder b, System.Random rng, Vector3 p, Vector3 nrm, float r, int count, float kidney, Color col, bool close)
        {
            var placed = new List<Vector3> { p };
            for (int i = 0; i < count; i++)
            {
                var from = placed[rng.Next(Mathf.Max(0, placed.Count - 4), placed.Count)];
                float rr = r * Range(rng, 0.7f, 1.15f);
                var at = from + (nrm * 0.9f + Random3(rng) * 0.85f).normalized * rr * (i == 0 ? 0.6f : 1.45f);
                placed.Add(at);
                var open = (at - from + Random3(rng) * rr * 0.6f).normalized; // the hollow opens outward
                var rot = Quaternion.LookRotation(open, Vector3.Cross(open, Random3(rng)).normalized);
                var tone = col * Range(rng, 0.88f, 1.1f);
                if (kidney > 0.5f) // two swollen lobes round a notch: a kidney or bean
                {
                    var across = rot * Vector3.right;
                    Bead(b, at + across * rr * 0.42f, new Vector3(rr * 0.62f, rr * 0.7f, rr * 0.72f), tone, rot, close ? 1 : 0);
                    Bead(b, at - across * rr * 0.42f, new Vector3(rr * 0.62f, rr * 0.7f, rr * 0.72f), tone, rot, close ? 1 : 0);
                }
                else
                    Bead(b, at, new Vector3(rr * 0.85f, rr * 0.8f, rr * 0.8f), tone, rot, close ? 1 : 0);
                if (close) // the hollow inside, seen through the opening: a dark pit
                    Bead(b, at + open * rr * (kidney > 0.5f ? 0.55f : 0.62f), new Vector3(rr * (kidney > 0.5f ? 0.3f : 0.42f), rr * 0.4f, rr * 0.16f), col * 0.25f, rot, 0);
            }
        }

        // ---- crusts and nodules ----
        enum UW9Skin { Laminae, Lobes, Lumps, Bubbles, Cells, Pores, Tubes, Worms }
        sealed class UW9CrustKind
        {
            public int body; // 0 rolled nodules (oncoids), 1 stacked crust mounds, 2 crust on a shell
            public UW9Skin skin; public int count = 4;
            public float size = 0.45f, layers = 9f, wave = 0.5f, dark = 0.2f;
        }
        static readonly Dictionary<string, UW9CrustKind> UW9CrustKinds = new()
        {
            // oncoids of wavy, layered crusts of fine tubes
            ["rothpletzella"]       = new UW9CrustKind { body = 0, skin = UW9Skin.Laminae, count = 4, size = 0.62f, layers = 7f, wave = 0.9f },
            // lobed, cauliflower-like nodules
            ["sphaerocodium"]       = new UW9CrustKind { body = 0, skin = UW9Skin.Lobes, count = 3, size = 0.62f, layers = 6f },
            // lumpy crusts and balls
            ["lithocodium"]         = new UW9CrustKind { body = 0, skin = UW9Skin.Lumps, count = 3, size = 0.66f, dark = 0.3f },
            // bubbly, chambered mats and crusts
            ["bacinella"]           = new UW9CrustKind { body = 0, skin = UW9Skin.Bubbles, count = 3, size = 0.64f },
            // thick stacks of thin, wavy sheets binding the reef
            ["archaeolithoporella"] = new UW9CrustKind { body = 1, skin = UW9Skin.Laminae, count = 3, size = 0.6f, layers = 13f, wave = 0.7f, dark = 0.25f },
            // thin crusts of tiny packed cells
            ["aphralysia"]          = new UW9CrustKind { body = 1, skin = UW9Skin.Cells, count = 3, size = 0.7f, layers = 5f, wave = 0.4f },
            // small, flattened crust tubes on a shell
            ["wetheredella"]        = new UW9CrustKind { body = 2, skin = UW9Skin.Tubes, count = 3, size = 0.72f },
            // worm-like encrusting foraminifer tubes on a shell
            ["pseudovermiporella"]  = new UW9CrustKind { body = 2, skin = UW9Skin.Worms, count = 3, size = 0.72f },
            // thin perforate crusts and small hollow tubes on a shell
            ["thaumatoporella"]     = new UW9CrustKind { body = 2, skin = UW9Skin.Pores, count = 3, size = 0.72f },
        };

        // Encrusters by their UW9CrustKinds settings: rolled nodules (oncoids) with the crust's surface
        // (wavy laminae, lobes, lumps, bubbles; close up one broken open to show its layers), stacked
        // sheet-crust mounds, or a pale shell crusted by tubes, worm tubes or a perforate film
        static void UW9Crust(Builder b, System.Random rng, Vector3 root, float s, Color c, UW9CrustKind k)
        {
            bool close = UWCloseUp;
            var col = Color.Lerp(c, new Color(0.3f, 0.27f, 0.24f), k.dark);
            int n = close ? k.count : Mathf.Max(1, (k.count + 1) / 2);
            for (int i = 0; i < n; i++)
            {
                float R = k.size * s * Range(rng, 0.65f, 1.05f), seed = Range(rng, 0f, 100f), turn = Range(rng, 0f, 360f);
                // kept close to root (relative to each crust's own radius): this cluster's final
                // span gets resized again right after by the species' own PlantSpan, which would
                // amplify a wider scatter well past the seabed floor's locally-fitted area
                var at = root + (i == 0 ? Vector3.zero : Jitter(rng, 0.05f * s));
                var tone = Shade(rng, col, 0.08f);
                if (k.body == 1) { UW9Mound(b, rng, at, R, tone, k, seed, close); continue; }
                if (k.body == 2) { UW9Shell(b, rng, at, R, tone, k, seed, turn, close); continue; }
                var sc = new Vector3(R, R * Range(rng, 0.55f, 0.72f), R * Range(rng, 0.7f, 0.9f));
                if (k.skin == UW9Skin.Laminae && i == 0 && close) { UW9Broken(b, rng, at, R, sc.y * 0.9f, tone, k, seed); continue; }
                int parts = k.skin == UW9Skin.Lobes ? rng.Next(4, 6) : k.skin == UW9Skin.Lumps ? rng.Next(2, 4) : 1;
                for (int q = 0; q < parts; q++)
                {
                    var off = q == 0 ? Vector3.zero : new Vector3(Range(rng, -0.55f, 0.55f) * R, Range(rng, 0f, 0.35f) * sc.y, Range(rng, -0.45f, 0.45f) * R);
                    var scq = q == 0 ? sc : sc * Range(rng, 0.5f, 0.7f);
                    var cq = at + off + Vector3.up * scq.y * 0.3f;
                    float sq = seed + q * 7f;
                    UWBoulder(b, cq, scq, turn + q * 40f, sq, (p, nn) => tone * UW9SkinShade(k, p, nn, sq), close ? 6 : 3);
                    if (!close) continue;
                    if (k.skin == UW9Skin.Bubbles || k.skin == UW9Skin.Lumps) // half-sunk vesicles or knobs over the top
                        for (int v = k.skin == UW9Skin.Bubbles ? 34 : 16; v > 0; v--)
                        {
                            float a = Range(rng, 0f, 6.3f), el = Range(rng, 0.05f, 1.45f);
                            var (sp, sn) = UW9Surf(cq, scq, turn + q * 40f, sq, new Vector3(Mathf.Cos(a) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(a) * Mathf.Cos(el)));
                            float br = R * (k.skin == UW9Skin.Bubbles ? Range(rng, 0.06f, 0.11f) : Range(rng, 0.1f, 0.2f));
                            Bead(b, sp, new Vector3(br, br * 0.7f, br), tone * Range(rng, 0.92f, 1.12f), Quaternion.FromToRotation(Vector3.up, sn), 1);
                        }
                }
            }
        }

        // The colour of a crust's surface at p on the unit nodule, normal nn
        static float UW9SkinShade(UW9CrustKind k, Vector3 p, Vector3 nn, float seed)
        {
            float lit = Mathf.Lerp(0.72f, 1.04f, 0.5f + 0.5f * nn.y), v;
            switch (k.skin)
            {
                case UW9Skin.Laminae: // the edges of the wavy layers, as contour lines round the nodule
                    v = 0.86f + 0.16f * Mathf.Sin((p.y * k.layers + k.wave * 2.5f * UWNoise3(p.x * 2f, p.y * 2f, p.z * 2f, seed)) * Mathf.PI * 2f); break;
                case UW9Skin.Lobes: // fine radial grain
                    v = 0.85f + 0.2f * Mathf.Pow(UWRidge(p.x * 7f + p.y * 3f, p.z * 7f - p.y * 3f, seed + 3f), 3f); break;
                case UW9Skin.Bubbles: // a network of pale walls round dark chambers
                    v = 0.66f + 0.4f * Mathf.Pow(UWRidge(p.x * 6f + p.y * 4f, p.z * 6f - p.y * 4f, seed + 3f), 5f); break;
                case UW9Skin.Lumps: // mottled
                    v = 0.82f + 0.3f * Mathf.PerlinNoise(seed + p.x * 4f + p.y * 3f, p.z * 4f); break;
                default:
                    v = 1f; break;
            }
            return v * lit;
        }

        // A nodule broken across: the cut face shows the wavy, crinkled layers round the nucleus
        static void UW9Broken(Builder b, System.Random rng, Vector3 at, float R, float H, Color tone, UW9CrustKind k, float seed)
        {
            const float side = 0.25f;
            UWLathe(b, at - Vector3.up * 0.1f * H, 36, 30,
                t => t < side ? new Vector2(R * Mathf.Sin(Mathf.Lerp(0.6f, 1f, t / side) * Mathf.PI * 0.5f), H * Mathf.Sin(t / side * Mathf.PI * 0.5f))
                              : new Vector2(R * (1f - (t - side) / (1f - side)), H),
                (a, t) => R * 0.04f * UWNoise3(Mathf.Cos(a) * 3f, t * 3f, Mathf.Sin(a) * 3f, seed) * (t < side ? 1f : 0f),
                (a, t, y) =>
                {
                    if (t < side) return tone * Mathf.Lerp(0.7f, 0.95f, t / side);
                    float rr = 1f - (t - side) / (1f - side);
                    if (rr < 0.16f) return UW9Lime * 0.75f; // the nucleus: a shell scrap
                    float wob = k.wave * (0.12f * Mathf.Sin(a * 9f + rr * 6f) + 0.5f * UWNoise(Mathf.Cos(a) * 2f, Mathf.Sin(a) * 2f + rr, seed)); // crinkled laminae
                    float band = 0.5f + 0.5f * Mathf.Sin((rr + wob * 0.2f) * k.layers * Mathf.PI * 2f);
                    return Color.Lerp(tone * 0.55f, tone * 1.15f, band);
                });
        }

        // A mound of stacked thin crust sheets (Archaeolithoporella, Aphralysia): each sheet's edge a
        // small wavy ledge, dark crust and pale cement alternating up the sides
        static void UW9Mound(Builder b, System.Random rng, Vector3 at, float R, Color tone, UW9CrustKind k, float seed, bool close)
        {
            float H = R * (k.skin == UW9Skin.Cells ? Range(rng, 0.4f, 0.55f) : Range(rng, 1.1f, 1.5f));
            int lobes = rng.Next(3, 6); float lph = Range(rng, 0f, 6.3f);
            Vector2 Prof(float t) => t < 0.65f // steep, slightly swelling sides under a rounded top
                ? new(R * (0.85f + 0.15f * Mathf.Sin(t / 0.65f * Mathf.PI * 0.6f)), H * 0.75f * t / 0.65f)
                : new(R * 0.97f * Mathf.Cos((t - 0.65f) / 0.35f * Mathf.PI * 0.5f), H * (0.75f + 0.25f * Mathf.Sin((t - 0.65f) / 0.35f * Mathf.PI * 0.5f)));
            float Layer(float a, float y) // 0..1 position within a sheet; the sheets wave round the mound
                => Mathf.Repeat(y / H * k.layers + k.wave * 2f * UWNoise(Mathf.Cos(a) * 1.5f, Mathf.Sin(a) * 1.5f, seed), 1f);
            UWLathe(b, at - Vector3.up * 0.04f * H, close ? 48 : 16, close ? 40 : 8, Prof,
                (a, t) =>
                {
                    float y = Prof(t).y, lump = R * ((k.skin == UW9Skin.Cells ? 0.025f : 0.08f) * Mathf.Sin(lobes * a + lph) * (1f - t) * (1f - t) + 0.12f * UWNoise3(Mathf.Cos(a) * 2f, t * 2f, Mathf.Sin(a) * 2f, seed + 2f));
                    return lump * Mathf.Min(1f, (1f - t) * 5f) + (close ? R * 0.035f * Mathf.SmoothStep(0f, 1f, Layer(a, y) * 1.4f) * (1f - t) : 0f); // the sheet edges as small ledges
                },
                (a, t, y) =>
                {
                    float l = Layer(a, y), sheet = l < 0.55f ? 1f : 0f;
                    var cc = Color.Lerp(UW9Lime * 1.02f, tone, close ? sheet * 0.55f + 0.3f : 0.6f);
                    if (k.skin == UW9Skin.Cells && close) cc *= 0.85f + 0.2f * Mathf.Pow(UWRidge(Mathf.Cos(a) * 14f, Mathf.Sin(a) * 14f + y / R * 14f, seed), 4f);
                    return cc * Mathf.Lerp(0.75f, 1.03f, t);
                });
        }

        // A pale, ribbed shell (a brachiopod valve) lying convex side up, crusted: Wetheredella's
        // small flattened tubes in patches, Pseudovermiporella's winding worm-like tubes with open
        // ends, or Thaumatoporella's thin perforate film with a few small hollow tubes lying by
        static void UW9Shell(Builder b, System.Random rng, Vector3 at, float R, Color tone, UW9CrustKind k, float seed, float turn, bool close)
        {
            var sc = new Vector3(R, R * 0.32f, R * 0.85f);
            var c0 = at + Vector3.up * 0.15f * sc.y;
            bool film = k.skin == UW9Skin.Pores;
            UWBoulder(b, c0, sc, turn, seed, (u, nn) =>
            {
                float lit = Mathf.Lerp(0.7f, 1.03f, 0.5f + 0.5f * nn.y);
                var shell = UW9Lime * 1.06f * (0.88f + 0.12f * Mathf.Cos(Mathf.Atan2(u.z, u.x) * 20f));
                if (!film) return shell * lit;
                float cover = Mathf.SmoothStep(0f, 1f, (u.y - 0.1f) * 3f + 1.5f * UWNoise3(u.x * 2f, u.y, u.z * 2f, seed + 5f));
                float pore = Mathf.PerlinNoise(seed + u.x * 18f, u.z * 18f + u.y * 9f) > 0.66f ? 0.55f : 1f;
                return Color.Lerp(shell, tone * (close ? pore : 1f), cover) * lit;
            }, close ? 6 : 3);
            int tubes = k.skin == UW9Skin.Tubes ? (close ? 26 : 5) : k.skin == UW9Skin.Worms ? (close ? 12 : 4) : (close ? 4 : 2);
            for (int i = 0; i < tubes; i++)
            {
                if (film) // a small hollow tube of the crust, lying beside the shell
                {
                    var p0 = at + Jitter(rng, 1.3f * R); p0.y = at.y;
                    var d = Quaternion.AngleAxis(Range(rng, 0f, 360f), Vector3.up) * Vector3.right;
                    float rr = R * 0.07f, L = R * Range(rng, 0.45f, 0.7f);
                    var p1 = p0 + d * L + Vector3.up * rr;
                    SmoothTube(b, new List<Vector3> { p0 + Vector3.up * rr, Vector3.Lerp(p0, p1, 0.5f) + Vector3.up * rr * 0.3f, p1 }, new List<float> { rr, rr, rr }, Gradient(tone * 0.95f, tone, 3), false, close ? 8 : 4);
                    if (close) Bead(b, p1 + d * rr * 0.05f, new Vector3(rr * 0.7f, rr * 0.1f, rr * 0.7f), tone * 0.35f, Quaternion.FromToRotation(Vector3.up, d), 1);
                    continue;
                }
                bool worm = k.skin == UW9Skin.Worms;
                float r = R * (worm ? Range(rng, 0.07f, 0.09f) : Range(rng, 0.045f, 0.06f));
                int segs = worm ? rng.Next(8, 12) : 5;
                // walk over the shell's top: a direction on the unit ball, turning as it goes
                float a = Range(rng, 0f, 6.3f), el = Range(rng, 0.5f, 1.3f), da = Range(rng, -0.25f, 0.25f), step = (worm ? 0.16f : 0.1f);
                var pts = new List<Vector3>(); var radii = new List<float>();
                for (int j = 0; j < segs; j++)
                {
                    var (sp, sn) = UW9Surf(c0, sc, turn, seed, new Vector3(Mathf.Cos(a) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(a) * Mathf.Cos(el)));
                    float lift = worm && j >= segs - 2 ? (j - segs + 3) * r * 1.2f : 0f; // a free end rising off the shell
                    pts.Add(sp + sn * (r * 0.45f + lift)); radii.Add(r);
                    a += da + (worm ? 0.35f * Mathf.Sin(j * 1.3f + seed) : 0.1f) * 0.5f; el -= step * Range(rng, 0.4f, 1.2f);
                    da += Range(rng, -0.1f, 0.1f);
                }
                SmoothTube(b, pts, radii, Gradient(tone * 0.9f, tone * 1.05f, pts.Count), false, close ? 7 : 3);
                if (close) // the tube's open end
                {
                    var d = (pts[pts.Count - 1] - pts[pts.Count - 2]).normalized;
                    Bead(b, pts[pts.Count - 1] + d * r * 0.05f, new Vector3(r * 0.65f, r * 0.1f, r * 0.65f), tone * 0.35f, Quaternion.FromToRotation(Vector3.up, d), 1);
                }
            }
        }

        // Rod shoals. Nuia: countless tiny cylinders of radial calcite round a central canal (each
        // ~0.2-0.5 mm across, drawn magnified), lying in drifts on a pale sand of their own broken
        // rods, a pin-hole canal showing at each end. Issinella: longer, thin-walled, slightly curved
        // hollow tubes, now and then branched, heaped in meadow debris.
        static void UW9Rods(Builder b, System.Random rng, Vector3 root, float s, Color c, bool nuia)
        {
            bool close = UWCloseUp;
            var sand = Color.Lerp(c, UW9Lime, 0.5f) * 0.95f;
            float R = 0.85f * s, seed = Range(rng, 0f, 100f);
            UWSheet(b, root, R, close ? 24 : 10, close ? 5 : 3, UWLobes(rng, 0.5f),
                (x, z, t) => 0.04f * s * (1f - t * t) + 0.015f * s * UWNoise(x * 3f / s, z * 3f / s, seed),
                (x, z, t, h) => sand * (0.85f + 0.15f * Mathf.PerlinNoise(seed + x * 9f / s, z * 9f / s)));
            int n = nuia ? (close ? 60 : 26) : (close ? 38 : 20);
            for (int i = 0; i < n; i++)
            {
                var p = root + Jitter(rng, R * 0.8f);
                if ((p - root).magnitude > R * 0.85f) continue;
                p.y = root.y + 0.04f * s;
                var tone = Shade(rng, c, 0.1f);
                float r = s * (close ? 1f : 1.6f) * (nuia ? Range(rng, 0.018f, 0.028f) : Range(rng, 0.014f, 0.02f)), L = s * (nuia ? Range(rng, 0.07f, 0.16f) : Range(rng, 0.25f, 0.45f));
                var d = Quaternion.AngleAxis(Range(rng, 0f, 360f), Vector3.up) * new Vector3(1f, Range(rng, -0.05f, 0.25f), 0f).normalized;
                var bow = Vector3.Cross(d, Vector3.up).normalized * L * (nuia ? 0f : Range(rng, -0.12f, 0.12f));
                var p0 = p - d * L * 0.5f + Vector3.up * r; var p1 = p + d * L * 0.5f + Vector3.up * r;
                SmoothTube(b, new List<Vector3> { p0, (p0 + p1) * 0.5f + bow, p1 }, new List<float> { r, r, r }, Gradient(tone * 0.92f, tone, 3), false, close ? 7 : 3);
                if (!close) continue;
                foreach (var (e, dd) in new[] { (p0, -d), (p1, d) }) // the ends: a pale disc, a dark canal or hollow
                {
                    Bead(b, e, new Vector3(r, r * 0.06f, r), tone * 1.05f, Quaternion.FromToRotation(Vector3.up, dd), 0);
                    Bead(b, e + dd * r * 0.05f, new Vector3(r * (nuia ? 0.25f : 0.72f), r * 0.05f, r * (nuia ? 0.25f : 0.72f)), tone * 0.3f, Quaternion.FromToRotation(Vector3.up, dd), 0);
                }
                if (!nuia && rng.NextDouble() < 0.2) // a short side branch
                {
                    var mp = (p0 + p1) * 0.5f + bow;
                    var bd = (Vector3.Cross(d, Vector3.up).normalized * Mathf.Sign(Range(rng, -1f, 1f)) + d).normalized;
                    SmoothTube(b, new List<Vector3> { mp, mp + bd * L * 0.2f, mp + bd * L * 0.38f }, new List<float> { r * 0.85f, r * 0.85f, r * 0.85f }, Gradient(tone * 0.92f, tone, 3), false, 7);
                }
            }
        }

        // Marpolia spissa (Burgess Shale): dense tufts, a few cm long, of fine branching filaments
        // spreading from a common base like a brush, some tangled near the base; preserved as dark
        // carbon films. Drawn dark olive (the living blue-green is inferred).
        static void UW9Marpolia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            for (int t = close ? rng.Next(3, 5) : 2; t > 0; t--)
            {
                // kept closer to root than before: each tuft's own filaments already reach outward
                // on their own (up to s*0.95), and the whole cluster is resized again right after by
                // the species' own PlantSpan, which would amplify an already-jittered base too
                var foot = root + Jitter(rng, 0.05f * s);
                var lean = Random3(rng); lean.y = 0f; lean = lean.normalized * Range(rng, 0.2f, 0.5f);
                Bead(b, foot, new Vector3(0.05f * s, 0.035f * s, 0.05f * s), c * 0.6f, Quaternion.identity, close ? 1 : 0);
                for (int i = close ? rng.Next(34, 46) : 9; i > 0; i--)
                {
                    var d = (Vector3.up * Range(rng, 0.7f, 1.3f) + lean + Random3(rng) * 0.6f).normalized;
                    float L = s * Range(rng, 0.45f, 0.95f), w = s * (close ? 0.009f : 0.016f);
                    var tone = Shade(rng, c, 0.15f);
                    UWThread(b, rng, foot, d, L, w, tone * 0.75f, tone * 1.1f, close ? 7 : 4, 0.9f);
                    if (close && rng.NextDouble() < 0.4) // a side filament forking off part way
                        UWThread(b, rng, foot + d * L * Range(rng, 0.3f, 0.6f), (d + Random3(rng) * 0.7f).normalized, L * Range(rng, 0.3f, 0.5f), w * 0.8f, tone * 0.9f, tone * 1.1f, 4, 0.9f);
                }
            }
        }

        // Morania (Burgess Shale): dark, slimy, lobed sheets and blistered films of tiny cells in a
        // gel, a few cm across, lying over the mud like the living Nostoc, with a few small jelly
        // balls; glossy olive-black (fossils are black carbon films; colour inferred)
        static void UW9Morania(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            for (int n = close ? rng.Next(3, 5) : 2; n > 0; n--)
            {
                var at = root + Jitter(rng, 0.7f * s);
                float R = s * Range(rng, 0.35f, 0.55f), seed = Range(rng, 0f, 100f), H = R * Range(rng, 0.12f, 0.2f);
                var tone = Shade(rng, c, 0.1f);
                UWSheet(b, at + Vector3.up * 0.005f * s * n, R, close ? 44 : 12, close ? 12 : 3, UWLobes(rng, 0.9f),
                    (x, z, t) => H * (1f - t * t) * (0.45f + 1.1f * Mathf.Clamp01(UWNoise(x * 4f / R, z * 4f / R, seed))) + 0.01f * R,
                    (x, z, t, h) => tone * (0.75f + 0.55f * Mathf.Clamp01(h / (H * 1.3f))) * (1f - 0.15f * t), // blisters catch the light
                    close ? 2 : 0, d => tone * 0.6f);
                if (close)
                    for (int g = rng.Next(2, 5); g > 0; g--)
                    {
                        float gr = R * Range(rng, 0.1f, 0.2f);
                        Bead(b, at + Jitter(rng, R * 1.2f) + Vector3.up * gr * 0.6f, new Vector3(gr, gr * 0.75f, gr), tone * 1.15f, Quaternion.identity, 2);
                    }
            }
        }

        // ---- Batch 10: Ediacaran to Devonian carbon-film macroalgae, calcified algae and three animal tubes (UW10…) ----
        // The carbon-film seaweeds (Ediacaran Lantian and Miaohe, Cambrian Burgess Shale and
        // Chengjiang, Ordovician to Devonian) are known only as black films pressed flat in shale:
        // their branching, widths and holdfasts follow the published figures and reconstructions
        // (see each dossier); the upright living habit and the colours are inferred from the likely
        // group (green, red or brown). The calcified ones follow thin sections. Three are animal
        // tubes kept in the flora table: Margaretia (the perforated tube of the acorn worm Oesia) and
        // the pterobranch tube colonies Yuknessia and Dalyia.
        enum UW10Mode { Simple, Fork, Pinnate, Whorl }
        sealed class UW10Kind
        {
            public UW10Mode mode = UW10Mode.Fork;
            public int clumps = 1, stems = 5, depth = 3;          // clumps per close-up call, stems per clump, branching depth
            public float len = 0.5f, r = 0.012f;                  // a stem's length and radius (× s)
            public float spread = 25f, fan, shrink = 0.8f, rshrink = 0.85f; // branch angle; 1 = all in one plane; child length / radius
            public float lean = 0.35f, wander = 0.35f, droop;     // stems' splay, wiggle, tips sagging
            public int laterals = 6, per = 4, latForks;           // Pinnate: side branches per axis; Whorl: whorls, branches per whorl, their forks
            public float latLen = 0.35f, latR = 0.45f;            // side branch length (share of the axis) and radius (share)
            public float rings, pores, ribs, lime, crawl;         // growth bands / holes every so many radii; lengthwise striae; lime; share lying on the bed
            public float holdfast = 0.05f;                        // holdfast radius (× s)
            public bool club, open, rhizoids, tuft, irregular, worm, bulb;
            public float clubSize = 1.3f;
            public Color col0 = new(0.3f, 0.45f, 0.2f), col1 = new(0.45f, 0.6f, 0.3f);
            public float tint = 0.3f;                             // how much of the species tint is mixed in
            public float far = 0.5f;                              // share of the stems drawn on a map tile
            public int holesRound;                                // > 2: holes round each row, in a staggered lattice
            public float footSpread;                              // stems standing apart, this far out (× s)
            public int minSegs;                                   // at least this many segments per stem in a close-up (curly strands)
            public float curl;                                    // > 0: sinuous, looping strands turning this many degrees a segment
            public float crown;                                   // Whorl irregular: > 0 crowds the laterals toward the top (power on the height)
        }

        static readonly Dictionary<string, UW10Kind> UW10Kinds = new()
        {
            // Ediacaran: Lantian (c. 600 Ma) and Miaohe (c. 551 Ma) carbon films
            // a fan of fine, unbranched threads splaying in one plane from a small holdfast
            ["flabellophyton"] = new UW10Kind { mode = UW10Mode.Simple, stems = 56, len = 0.95f, r = 0.011f, lean = 0.42f, wander = 0.06f, holdfast = 0.04f,
                                                col0 = new(0.28f, 0.38f, 0.18f), col1 = new(0.48f, 0.6f, 0.3f) },
            // tufts of very thin threads forking again and again at narrow angles
            ["doushantuophyton"] = new UW10Kind { mode = UW10Mode.Fork, far = 0.17f, stems = 6, depth = 4, len = 0.3f, r = 0.0075f, spread = 15f, shrink = 0.88f, rshrink = 0.9f, lean = 0.75f, wander = 0.25f,
                                                  col0 = new(0.2f, 0.34f, 0.16f), col1 = new(0.34f, 0.5f, 0.24f) },
            // erect, a few stout stems from a holdfast with rhizoids, forking into slender fronds
            ["konglingiphyton"] = new UW10Kind { mode = UW10Mode.Fork, stems = 2, depth = 2, len = 0.5f, r = 0.02f, spread = 32f, shrink = 0.78f, rshrink = 0.8f, lean = 0.2f, wander = 0.2f, rhizoids = true, holdfast = 0.05f,
                                                 col0 = new(0.24f, 0.36f, 0.16f), col1 = new(0.4f, 0.54f, 0.26f) },
            // phosphatised, a few mm: a stubby, lobed, branching thallus with swollen growing tips
            ["thallophyca"] = new UW10Kind { mode = UW10Mode.Fork, stems = 6, depth = 3, len = 0.16f, r = 0.042f, spread = 36f, shrink = 0.82f, rshrink = 0.86f, lean = 0.75f, wander = 0.4f, club = true, clubSize = 1.2f, holdfast = 0.1f,
                                             col0 = new(0.5f, 0.2f, 0.22f), col1 = new(0.72f, 0.36f, 0.36f) },
            // Cambrian: Burgess Shale (c. 508 Ma) and Chengjiang (c. 518 Ma)
            // animal: the acorn worm Oesia's long, perforated dwelling tubes, a few branching, rising like chimneys
            ["margaretia"] = new UW10Kind { mode = UW10Mode.Fork, far = 1f, stems = 5, depth = 1, len = 1.55f, r = 0.07f, spread = 20f, shrink = 0.5f, rshrink = 0.9f, lean = 0.14f, wander = 0.1f, pores = 1.55f, holesRound = 5, footSpread = 0.45f,
                                            open = true, worm = true, holdfast = 0.02f,
                                            col0 = new(0.72f, 0.68f, 0.58f), col1 = new(0.84f, 0.8f, 0.7f), tint = 0.15f },
            // animal: a pterobranch colony, a tuft of long, unbranched, banded tubes from a basal bulb
            ["yuknessia"] = new UW10Kind { mode = UW10Mode.Simple, far = 1f, stems = 22, len = 0.62f, r = 0.012f, rings = 2.2f, open = true, bulb = true, lean = 1.7f, wander = 0.35f, droop = 0.12f, holdfast = 0.12f,
                                           col0 = new(0.55f, 0.48f, 0.36f), col1 = new(0.7f, 0.64f, 0.5f), tint = 0.2f },
            // animal: a pterobranch colony of banded tubes branching again and again into fine twigs
            ["dalyia"] = new UW10Kind { mode = UW10Mode.Fork, stems = 2, depth = 5, len = 0.5f, r = 0.022f, spread = 25f, shrink = 0.7f, rshrink = 0.78f, rings = 2.4f, open = true, lean = 0.12f, wander = 0.1f, footSpread = 0.15f,
                                        col0 = new(0.52f, 0.45f, 0.33f), col1 = new(0.68f, 0.6f, 0.46f), tint = 0.2f },
            // a small, freely branching red thallus: axes with alternate side branches, branching again
            ["waputikia"] = new UW10Kind { mode = UW10Mode.Pinnate, stems = 2, depth = 2, len = 0.8f, r = 0.026f, laterals = 5, latLen = 0.5f, spread = 45f, fan = 0.7f, rshrink = 0.6f, lean = 0.4f, wander = 0.55f, droop = 0.08f,
                                           col0 = new(0.42f, 0.16f, 0.16f), col1 = new(0.66f, 0.3f, 0.28f) },
            // a stout central stem clothed in short side branches: a bushy club
            ["bosworthia"] = new UW10Kind { mode = UW10Mode.Whorl, irregular = true, stems = 3, len = 0.8f, r = 0.034f, laterals = 66, per = 1, latLen = 0.13f, latR = 0.55f, spread = 45f, lean = 0.35f, wander = 0.3f, club = true, clubSize = 1f,
                                            col0 = new(0.34f, 0.38f, 0.18f), col1 = new(0.5f, 0.54f, 0.28f) },
            // clusters of long, slender, unbranched cylindrical strands
            ["sinocylindra"] = new UW10Kind { mode = UW10Mode.Simple, stems = 14, len = 1.1f, r = 0.016f, lean = 0.6f, wander = 0.3f, curl = 38f, crawl = 0.2f, club = true, clubSize = 1f, minSegs = 16,
                                              col0 = new(0.26f, 0.42f, 0.2f), col1 = new(0.42f, 0.6f, 0.3f) },
            // a slender, flattened frond branching alternately, three times over
            ["wahpia"] = new UW10Kind { mode = UW10Mode.Pinnate, far = 1f, stems = 2, depth = 2, len = 0.8f, r = 0.014f, laterals = 7, latLen = 0.42f, spread = 50f, fan = 0.9f, rshrink = 0.7f, lean = 0.35f, wander = 0.4f, droop = 0.05f,
                                        col0 = new(0.4f, 0.22f, 0.16f), col1 = new(0.6f, 0.36f, 0.28f) },
            // Ordovician to Devonian
            // large, much-branched fronds of slender, round branches with alternate branchlets
            ["buthotrephis"] = new UW10Kind { mode = UW10Mode.Fork, stems = 3, depth = 3, len = 0.5f, r = 0.07f, spread = 24f, shrink = 0.9f, rshrink = 0.8f, lean = 0.85f, wander = 0.3f, droop = 0.1f, club = true, clubSize = 1f,
                                              col0 = new(0.32f, 0.32f, 0.18f), col1 = new(0.48f, 0.48f, 0.28f), tint = 0.15f },
            // non-calcified dasyclad: an unbranched axis bristling irregularly with long, unbranched, snaky laterals
            ["medusaegraptus"] = new UW10Kind { mode = UW10Mode.Whorl, irregular = true, crown = 2f, stems = 2, footSpread = 0.12f, len = 1.4f, r = 0.042f, laterals = 120, per = 1, latLen = 0.42f, latR = 0.27f, spread = 50f, droop = 0.2f, tuft = true, lean = 0.2f, wander = 0.2f,
                                                col0 = new(0.24f, 0.36f, 0.18f), col1 = new(0.38f, 0.5f, 0.26f) },
            // non-calcified dasyclad: a tall axis ringed by close whorls of fine hair-like laterals, a bottlebrush
            ["chaetocladus"] = new UW10Kind { mode = UW10Mode.Whorl, far = 0.34f, stems = 3, len = 1f, r = 0.022f, laterals = 24, per = 8, latLen = 0.12f, latR = 0.3f, spread = 38f, tuft = true, lean = 0.25f, wander = 0.2f,
                                              col0 = new(0.26f, 0.44f, 0.2f), col1 = new(0.42f, 0.62f, 0.3f) },
            // non-calcified dasyclad (Elliott 1971): a thread-thin axis with whorls of four short laterals, each forking in two
            ["inopinatella"] = new UW10Kind { mode = UW10Mode.Whorl, stems = 4, len = 0.85f, r = 0.007f, laterals = 18, per = 4, latLen = 0.12f, latR = 0.6f, latForks = 1, spread = 60f, tuft = true, lean = 0.45f, wander = 0.55f,
                                              col0 = new(0.3f, 0.46f, 0.2f), col1 = new(0.46f, 0.62f, 0.3f) },
            // calcified (Halimeda-type build): a small bush of thick, lime-coated, forking branches
            ["dimorphosiphon"] = new UW10Kind { mode = UW10Mode.Fork, stems = 5, depth = 3, len = 0.22f, r = 0.034f, spread = 30f, shrink = 0.82f, rshrink = 0.88f, lean = 0.55f, wander = 0.3f, lime = 0.5f, club = true, clubSize = 1.05f,
                                                col0 = new(0.4f, 0.5f, 0.3f), col1 = new(0.56f, 0.66f, 0.4f) },
            ["palaeoporella"] = new UW10Kind { mode = UW10Mode.Fork, stems = 6, depth = 3, len = 0.26f, r = 0.04f, spread = 26f, shrink = 0.82f, rshrink = 0.88f, lean = 0.5f, wander = 0.3f, lime = 0.6f, club = true, clubSize = 1.05f,
                                               col0 = new(0.4f, 0.5f, 0.3f), col1 = new(0.56f, 0.66f, 0.4f) },
            // Codium-like: a cluster of fat, sac-like, finely striated axes, a few forking once
            ["thalassocystis"] = new UW10Kind { mode = UW10Mode.Fork, stems = 6, depth = 1, len = 0.55f, r = 0.065f, spread = 22f, shrink = 0.7f, rshrink = 0.9f, ribs = 14f, club = true, clubSize = 0.93f, lean = 0.5f, wander = 0.2f, holdfast = 0.08f,
                                                col0 = new(0.2f, 0.32f, 0.14f), col1 = new(0.32f, 0.46f, 0.22f) },
            // (Mastik & Tinn 2017) up to 7 cm, a 1-2 mm axis with 10-20 alternate primary branches, re-branched
            ["leveillites"] = new UW10Kind { mode = UW10Mode.Pinnate, far = 1f, stems = 2, depth = 2, len = 0.95f, r = 0.022f, laterals = 11, latLen = 0.32f, spread = 55f, rshrink = 0.75f, lean = 0.2f, wander = 0.35f, droop = 0.1f,
                                             col0 = new(0.42f, 0.16f, 0.18f), col1 = new(0.62f, 0.3f, 0.3f) },
            // thick-cuticled, ribbon-like or cylindrical stems, sparsely forking, dotted with pore-like structures
            ["orestovia"] = new UW10Kind { mode = UW10Mode.Fork, far = 1f, stems = 5, depth = 1, len = 0.8f, r = 0.034f, spread = 18f, shrink = 0.7f, rshrink = 0.85f, pores = 3.2f, lean = 0.35f, wander = 0.25f, club = true, clubSize = 1f,
                                           col0 = new(0.3f, 0.26f, 0.15f), col1 = new(0.44f, 0.4f, 0.22f) },
            // Carboniferous calcified tubes
            // thin, tangled, irregularly branching lime tubes, half creeping
            ["vermiporella"] = new UW10Kind { mode = UW10Mode.Fork, far = 0.34f, stems = 6, depth = 4, len = 0.2f, r = 0.019f, spread = 45f, shrink = 0.9f, rshrink = 0.95f, lean = 1f, wander = 0.9f, crawl = 0.4f, lime = 0.7f, open = true,
                                              col0 = new(0.5f, 0.56f, 0.4f), col1 = new(0.62f, 0.68f, 0.5f) },
            // upright meadows of slender, thin-walled lime tubes, now and then forking
            ["beresella"] = new UW10Kind { mode = UW10Mode.Fork, stems = 9, depth = 2, len = 0.42f, r = 0.018f, spread = 16f, shrink = 0.85f, rshrink = 0.92f, lean = 0.35f, wander = 0.2f, lime = 0.65f, open = true, far = 0.8f,
                                           col0 = new(0.46f, 0.56f, 0.36f), col1 = new(0.6f, 0.7f, 0.46f) },
            // tiny bushy tufts of forking lime tubes, cross-walled (septate) at short intervals
            ["donezella"] = new UW10Kind { mode = UW10Mode.Fork, stems = 5, depth = 4, len = 0.17f, r = 0.012f, spread = 30f, shrink = 0.9f, rshrink = 0.92f, rings = 1.8f, lean = 0.6f, wander = 0.4f, lime = 0.55f, open = true,
                                           col0 = new(0.46f, 0.52f, 0.36f), col1 = new(0.6f, 0.66f, 0.46f) },
        };

        // Apidium: a small, club-shaped, lime-sheathed dasyclad swelling toward the top
        static readonly UWDasy UW10Apidium = new UWDasy { shape = UWDasyShape.Club, h = 0.7f, r = 0.075f, n = 7, whorls = 14, perWhorl = 10, pore = 0.32f, lime = 0.8f, tip = 0.22f, lean = 0.35f, spread = 0.45f };

        // A clump drawn after its UW10Kinds settings: holdfast (and rhizoids or a basal bulb), then
        // the stems, each branching by the kind's mode
        static void UW10Tuft(Builder b, System.Random rng, Vector3 root, float s, Color c, UW10Kind k)
        {
            bool close = UWCloseUp;
            var up = Vector3.up;
            var c0 = Color.Lerp(k.col0, c, k.tint);
            var c1 = Color.Lerp(k.col1, c * 1.15f, k.tint);
            if (k.lime > 0f) { c0 = Color.Lerp(c0, Lime, k.lime * 0.75f); c1 = Color.Lerp(c1, Lime, k.lime); }
            for (int cl = close ? k.clumps : 1; cl > 0; cl--)
            {
                var foot = root + (cl > 1 ? Jitter(rng, 0.5f * s) : Vector3.zero);
                float hr = k.holdfast * s;
                Bead(b, foot + up * hr * 0.15f, new Vector3(hr, hr * 0.35f, hr), c0 * 0.7f, Quaternion.identity, close ? 1 : 0);
                if (k.bulb) // a pterobranch colony's basal bulb, studded with small cones
                {
                    Bead(b, foot + up * hr * 0.4f, new Vector3(hr * 1.1f, hr * 0.8f, hr * 1.1f), c0 * 0.85f, Quaternion.identity, close ? 2 : 0);
                    if (close)
                        for (int q = 0; q < 26; q++)
                        {
                            float a = q * 2.39996f, el = Mathf.Lerp(0.15f, 1.3f, (q + 0.5f) / 26f);
                            var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(a) * Mathf.Cos(el));
                            var p = foot + up * hr * 0.4f + new Vector3(d.x * hr * 1.1f, d.y * hr * 0.8f, d.z * hr * 1.1f);
                            Bead(b, p + d * hr * 0.1f, new Vector3(hr * 0.13f, hr * 0.22f, hr * 0.13f), c0 * 0.95f, Quaternion.FromToRotation(Vector3.up, d), 0);
                        }
                }
                if (k.rhizoids)
                    for (int q = close ? 7 : 3; q > 0; q--)
                    {
                        var o = Random3(rng); o.y = 0f; o.Normalize();
                        UWThread(b, rng, foot + up * 0.004f * s, (o - up * 0.05f).normalized, s * Range(rng, 0.12f, 0.22f), k.r * s * 0.5f, c0 * 0.7f, c0 * 0.8f, 3, 0.4f);
                    }
                int stems = close ? k.stems : Mathf.Max(1, Mathf.RoundToInt(k.stems * k.far));
                var fanDir = Random3(rng); fanDir.y = 0f; fanDir.Normalize();
                var planeN = Vector3.Cross(up, fanDir).normalized; // the fan's plane holds up and fanDir
                float spin = Range(rng, 0f, 6.3f);
                for (int q = 0; q < stems; q++)
                {
                    float a = spin + q * Mathf.PI * 2f / stems + Range(rng, -0.3f, 0.3f);
                    var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    if (k.fan > 0.5f) o = fanDir * Mathf.Lerp(-1f, 1f, (q + 0.5f) / stems) + planeN * Range(rng, -0.15f, 0.15f);
                    bool lying = rng.NextDouble() < k.crawl;
                    var dir = lying ? (o.normalized + up * 0.12f).normalized : (up + o * k.lean * Range(rng, 0.5f, 1.2f)).normalized;
                    float L = k.len * s * Range(rng, 0.78f, 1.15f) * (lying ? 1.1f : 1f);
                    var pn = k.fan > 0.5f ? planeN : Vector3.Cross(dir, Random3(rng)).normalized;
                    UW10Stem(b, rng, k, foot + o * (hr * 0.4f + k.footSpread * s * Range(rng, 0.4f, 1f)) + up * hr * 0.3f, dir, L, k.r * s * Range(rng, 0.9f, 1.1f), close ? k.depth : Mathf.Max(1, k.depth - 1), c0, c1, 0f, pn, root.y, close, lying);
                }
            }
        }

        // One stem (axis, branch or tube) and what grows from it: two forks at its end (Fork), side
        // branches along it (Pinnate) or whorls of fine laterals (Whorl). `lv` is how far up the
        // plant it starts (0 foot .. 1 tips), for the colour.
        static void UW10Stem(Builder b, System.Random rng, UW10Kind k, Vector3 from, Vector3 dir, float len, float r, int depth,
                             Color c0, Color c1, float lv, Vector3 planeN, float floor, bool close, bool lying)
        {
            float pitch = close && k.rings > 0f ? k.rings * r : 0f;
            int segs = close ? Mathf.Clamp(pitch > 0f ? Mathf.RoundToInt(len / pitch) : 2 + Mathf.RoundToInt(len / (r * 20f)), 3, pitch > 0f ? 26 : depth <= 0 ? 5 : lv > 0f ? 7 : 26) : 3;
            if (close) segs = Mathf.Max(segs, k.minSegs);
            var bend = lying ? Vector3.down * 0.15f : Vector3.up * 0.12f - Vector3.up * k.droop;
            var sp = Spine(rng, from, dir, len, segs, bend, k.wander);
            if (k.curl > 0f) // a sinuous, looping strand: the heading turns about a slowly drifting axis
            {
                var hd = dir.normalized;
                var ax = Vector3.Cross(hd, Random3(rng)).normalized;
                for (int i = 1; i < sp.Length; i++)
                {
                    ax = (ax + Random3(rng) * 0.35f).normalized;
                    hd = (Quaternion.AngleAxis(k.curl * Range(rng, 0.5f, 1.3f), ax) * hd + Vector3.up * 0.08f).normalized;
                    sp[i] = sp[i - 1] + hd * len / segs;
                }
            }
            for (int i = 1; i < sp.Length; i++) if (sp[i].y < floor + r) sp[i].y = floor + r;
            int n = sp.Length;
            bool forkHere = k.mode == UW10Mode.Fork && depth > 0;
            bool tip = !forkHere;
            float lvEnd = forkHere ? lv + (1f - lv) * 0.45f : 1f;
            float endR = forkHere ? k.rshrink : k.club || k.open ? 0.95f : 0.5f;
            var pts = new List<Vector3>(sp);
            var rad = new List<float>();
            var cols = new Color[n];
            for (int i = 0; i < n; i++)
            {
                float t = i / (n - 1f);
                rad.Add(r * Mathf.Lerp(1f, endR, t));
                var cc = Color.Lerp(c0, c1, Mathf.Lerp(lv, lvEnd, t));
                if (pitch > 0f && (i & 1) == 1) cc *= 0.8f; // growth bands
                cols[i] = cc;
            }
            int sides = close ? (k.ribs > 0f ? 18 : k.r >= 0.1f ? 14 : k.r >= 0.03f ? 8 : k.r >= 0.012f ? 6 : 5) : k.r >= 0.1f ? 6 : 4;
            SmoothTube(b, pts, rad, cols, tip && !k.open && !k.club, sides, k.ribs > 0f ? 0.05f : 0f, (int)k.ribs);
            var end = sp[n - 1];
            var dEnd = (sp[n - 1] - sp[n - 2]).normalized;
            if (tip && k.club)
                Bead(b, end, new Vector3(r * k.clubSize, r * k.clubSize * 1.25f, r * k.clubSize), cols[n - 1] * 1.04f, Quaternion.FromToRotation(Vector3.up, dEnd), close ? 1 : 0);
            if (tip && k.open && close) // the open mouth of the tube
            {
                Bead(b, end + dEnd * r * 0.03f, new Vector3(r * 0.8f, r * 0.12f, r * 0.8f), c0 * 0.3f, Quaternion.FromToRotation(Vector3.up, dEnd), 0);
                if (k.worm && rng.NextDouble() < 0.25) // Oesia's proboscis and collar peeping out (colour inferred)
                {
                    var pink = new Color(0.78f, 0.52f, 0.46f);
                    Bead(b, end + dEnd * r * 0.5f, new Vector3(r * 0.62f, r * 0.45f, r * 0.62f), pink * 0.85f, Quaternion.FromToRotation(Vector3.up, dEnd), 1);
                    Bead(b, end + dEnd * r * 1.4f, new Vector3(r * 0.5f, r * 0.8f, r * 0.5f), pink, Quaternion.FromToRotation(Vector3.up, dEnd), 1);
                }
            }
            if (close && k.pores > 0f) // rows of holes through the wall
            {
                float step = k.pores * r, total = 0f;
                for (int i = 0; i < n - 1; i++) total += (sp[i + 1] - sp[i]).magnitude;
                int holes = Mathf.Min(60, Mathf.FloorToInt(total / step));
                for (int h = 1; h < holes; h++)
                {
                    float f = h / (float)holes * (n - 1);
                    int i0 = Mathf.Min((int)f, n - 2);
                    var p = Vector3.Lerp(sp[i0], sp[i0 + 1], f - i0);
                    var tan = (sp[i0 + 1] - sp[i0]).normalized;
                    var u = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
                    int round = Mathf.Max(2, k.holesRound);
                    for (int side = 0; side < round; side++)
                    {
                        // k.holesRound > 2: a staggered lattice of large oval holes (Margaretia); else two spiralling rows
                        float ang = k.holesRound > 2 ? (h & 1) * 180f / round + side * 360f / round : h * 67f + side * 180f;
                        var d = Quaternion.AngleAxis(ang, tan) * u;
                        float rr = r * Mathf.Lerp(1f, endR, f / (n - 1));
                        var hr = k.holesRound > 2 ? new Vector3(rr * Mathf.PI / round * 0.72f, rr * 0.05f, step * 0.6f) : new Vector3(rr * 0.3f, rr * 0.06f, rr * 0.22f);
                        Bead(b, p + d * rr * 0.98f, hr, c0 * 0.3f, Quaternion.LookRotation(tan, d), 0);
                    }
                }
            }
            if (forkHere)
            {
                for (int i = 0; i < 2; i++)
                {
                    var pn = (planeN - dEnd * Vector3.Dot(planeN, dEnd)).normalized;
                    var rnd = Vector3.Cross(dEnd, Random3(rng)).normalized;
                    var axis = Vector3.Slerp(rnd, pn, k.fan).normalized;
                    var nd = Quaternion.AngleAxis(k.spread * (i == 0 ? -1f : 1f) * Range(rng, 0.7f, 1.2f), axis) * dEnd;
                    bool stop = depth > 1 && rng.NextDouble() < 0.1;
                    UW10Stem(b, rng, k, end, nd, len * k.shrink * Range(rng, 0.85f, 1.1f), r * k.rshrink, stop ? 0 : depth - 1, c0, c1, lvEnd, planeN, floor, close, lying);
                }
                return;
            }
            float Along(float t, out Vector3 tan)
            {
                float f = t * (n - 1);
                int i0 = Mathf.Min((int)f, n - 2);
                tan = (sp[i0 + 1] - sp[i0]).normalized;
                return f - i0;
            }
            Vector3 At(float t) { float f = t * (n - 1); int i0 = Mathf.Min((int)f, n - 2); return Vector3.Lerp(sp[i0], sp[i0 + 1], f - i0); }
            if (k.mode == UW10Mode.Pinnate && depth > 0)
            {
                int count = Mathf.Max(2, Mathf.RoundToInt(k.laterals * (depth / (float)k.depth)));
                if (!close) count = Mathf.Max(2, count / 2);
                float phase = Range(rng, 0f, 360f);
                for (int j = 0; j < count; j++)
                {
                    float t = Mathf.Lerp(0.12f, 0.9f, (j + 0.5f) / count) + Range(rng, -0.03f, 0.03f);
                    Along(t, out var tan);
                    var pn = (planeN - tan * Vector3.Dot(planeN, tan)).normalized;
                    var side = k.fan > 0.5f ? Vector3.Cross(pn, tan).normalized * ((j & 1) == 0 ? 1f : -1f)
                                            : Quaternion.AngleAxis(phase + j * 137.5f, tan) * Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
                    float ang = k.spread * Range(rng, 0.8f, 1.15f) * Mathf.Deg2Rad;
                    var nd = (tan * Mathf.Cos(ang) + side * Mathf.Sin(ang)).normalized;
                    float L = len * k.latLen * Mathf.Lerp(1.15f, 0.55f, t) * Range(rng, 0.85f, 1.15f);
                    UW10Stem(b, rng, k, At(t), nd, L, r * k.rshrink * Mathf.Lerp(1f, 0.8f, t), depth - 1, c0, c1, Mathf.Lerp(lv, 1f, 0.5f + 0.4f * t), planeN, floor, close, lying);
                }
            }
            if (k.mode == UW10Mode.Whorl)
            {
                int whorls = close ? k.laterals : Mathf.Max(3, k.laterals / 3);
                int per = close || k.irregular ? k.per : Mathf.Max(2, k.per / 2);
                float phase = Range(rng, 0f, 360f);
                for (int w = 0; w < whorls; w++)
                {
                    float t = k.irregular ? (k.crown > 0f ? Mathf.Lerp(0.08f, 0.97f, 1f - Mathf.Pow(Range(rng, 0f, 1f), 1f + k.crown)) : Range(rng, 0.08f, 0.97f)) : Mathf.Lerp(0.1f, 0.97f, (w + 0.5f) / whorls);
                    Along(t, out var tan);
                    var u = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
                    var p = At(t);
                    for (int q = 0; q < per; q++)
                    {
                        float a = k.irregular ? Range(rng, 0f, 360f) : phase + w * 360f / per * 0.5f + q * 360f / per;
                        var o = Quaternion.AngleAxis(a, tan) * u;
                        float ang = k.spread * Range(rng, 0.85f, 1.15f) * Mathf.Deg2Rad;
                        var nd = (tan * Mathf.Cos(ang) + o * Mathf.Sin(ang) + Vector3.down * k.droop * Range(rng, 0.5f, 1.2f)).normalized;
                        float L = len * k.latLen * (k.irregular ? Range(rng, 0.55f, 1.2f) : Mathf.Lerp(1.1f, 0.55f, t * t)) * Range(rng, 0.9f, 1.1f);
                        UW10Hair(b, rng, p + o * r * 0.8f, nd, L, r * k.latR, close ? k.latForks : 0, Color.Lerp(c0, c1, 0.4f + 0.6f * t), close, floor);
                    }
                }
            }
            if (k.tuft) // a terminal bunch of shorter, finer laterals
                for (int q = close ? 9 : 3; q > 0; q--)
                    UW10Hair(b, rng, end, (dEnd + Random3(rng) * 0.6f).normalized, len * k.latLen * Range(rng, 0.35f, 0.6f), r * k.latR * 0.8f, 0, c1, close, floor);
        }

        // A fine lateral (a hair, a dasyclad branch), forking in two `forks` times
        static void UW10Hair(Builder b, System.Random rng, Vector3 p, Vector3 d, float L, float r, int forks, Color col, bool close, float floor)
        {
            var m = p + d * L * 0.5f + Random3(rng) * L * 0.06f;
            var e = p + d * L + Random3(rng) * L * 0.1f;
            if (m.y < floor + r) m.y = floor + r;
            if (e.y < floor + r) e.y = floor + r;
            SmoothTube(b, new List<Vector3> { p, m, e }, new List<float> { r, r * 0.8f, r * 0.45f }, Gradient(col * 0.9f, col * 1.08f, 3), false, 3);
            if (forks <= 0) return;
            var ax = Vector3.Cross(d, Random3(rng)).normalized;
            var d2 = (e - m).normalized;
            for (int sg = -1; sg <= 1; sg += 2)
                UW10Hair(b, rng, e, Quaternion.AngleAxis(sg * Range(rng, 20f, 35f), ax) * d2, L * 0.85f, r * 0.75f, forks - 1, col * 1.03f, close, floor);
        }

        // Vendotaenia (long, flat ribbons lying tangled on the mud; olive-brown, inferred) and
        // Fuxianospira (ribbons in loose, low, flat-lying coils)
        static void UW10Ribbons(Builder b, System.Random rng, Vector3 root, float s, Color c, bool coil)
        {
            bool close = UWCloseUp;
            var up = Vector3.up;
            int n = close ? (coil ? 4 : 9) : (coil ? 4 : 8);
            for (int i = 0; i < n; i++)
            {
                var at = root + Jitter(rng, (coil ? 0.42f : 0.3f) * s);
                float y0 = 0.004f * s * (i + 1);
                int segs = close ? (coil ? 96 : 20) : (coil ? 40 : 7);
                var sp = new Vector3[segs + 1];
                var tone = Shade(rng, c, 0.12f);
                float w;
                Vector3[] strap = null; // a helix's strip lies along its axis, like a coiled spring of tape
                if (coil && (i & 1) == 0)
                {
                    // a loosely coiled ribbon arching up from the mud and back down (after the fossil loops
                    // and a published life restoration of an aff. Fuxianospira)
                    var o = Random3(rng); o.y = 0f; o.Normalize();
                    var side = Vector3.Cross(up, o);
                    float Lax = Range(rng, 0.7f, 1.0f) * s, hgt = Range(rng, 0.35f, 0.6f) * s, rh = Range(rng, 0.07f, 0.09f) * s, turns = Range(rng, 7f, 9f), ph = Range(rng, 0f, 6.3f);
                    strap = new Vector3[segs + 1];
                    Vector3 Ax(float t) => at + o * Lax * t + up * (hgt * Mathf.Sin(Mathf.PI * Mathf.Min(1f, t * 1.15f)) + rh + y0);
                    for (int k = 0; k <= segs; k++)
                    {
                        float t = k / (float)segs, a = ph + t * turns * Mathf.PI * 2f;
                        var tan = (Ax(Mathf.Min(1f, t + 0.01f)) - Ax(Mathf.Max(0f, t - 0.01f))).normalized;
                        var u = Vector3.Cross(tan, side).normalized;
                        sp[k] = Ax(t) + (u * Mathf.Cos(a) + side * Mathf.Sin(a)) * rh;
                        if (sp[k].y < root.y + 0.004f * s) sp[k].y = root.y + 0.004f * s;
                        strap[k] = tan;
                    }
                    w = Range(rng, 0.055f, 0.065f) * s;
                }
                else if (coil)
                {
                    float turns = Range(rng, 1.6f, 2.6f), r0 = Range(rng, 0.03f, 0.06f) * s, r1 = Range(rng, 0.26f, 0.4f) * s, ph = Range(rng, 0f, 6.3f), rise = Range(rng, 0.03f, 0.12f) * s;
                    float sg = rng.NextDouble() < 0.5 ? 1f : -1f;
                    for (int k = 0; k <= segs; k++)
                    {
                        float t = k / (float)segs, a = ph + sg * t * turns * Mathf.PI * 2f, rr = Mathf.Lerp(r0, r1, t);
                        sp[k] = at + new Vector3(Mathf.Cos(a) * rr, y0 + rise * (1f - t) * (1f - t), Mathf.Sin(a) * rr);
                    }
                    w = Range(rng, 0.03f, 0.04f) * s;
                }
                else
                {
                    float L = Range(rng, 0.6f, 1.05f) * s, wig = Range(rng, 0.5f, 1.4f), ph = Range(rng, 0f, 6.3f), amp = Range(rng, 0.04f, 0.1f) * s;
                    var d = Random3(rng); d.y = 0f; d.Normalize();
                    var side = Vector3.Cross(up, d);
                    bool lift = rng.NextDouble() < 0.4; // one end curling up off the mud
                    for (int k = 0; k <= segs; k++)
                    {
                        float t = k / (float)segs;
                        sp[k] = at + d * L * (t - 0.5f) + side * Mathf.Sin(ph + t * wig * Mathf.PI * 2f) * amp
                              + up * (y0 + (lift && t > 0.8f ? (t - 0.8f) * (t - 0.8f) * 4f * L * 0.35f : 0f));
                    }
                    w = Range(rng, 0.018f, 0.03f) * s;
                }
                var half = new Vector3[segs + 1];
                for (int k = 0; k <= segs; k++)
                {
                    var tan = sp[Mathf.Min(k + 1, segs)] - sp[Mathf.Max(k - 1, 0)];
                    float t = k / (float)segs, taper = Mathf.Min(1f, Mathf.Min(t, 1f - t) * 12f + 0.25f);
                    half[k] = (strap != null ? strap[k] : Vector3.Cross(up, tan).normalized) * w * taper;
                }
                AddBlade(b, sp, half, t => tone * Mathf.Lerp(0.85f, 1.05f, t), BladeUnder, close ? 3 : 2, close ? 0.15f : 0f, 5f, close ? 0.08f : 0f, Range(rng, 0f, 6f));
            }
        }

        // A flat blade as a smooth grid: from `foot` along `dir` (curving by `bend`), across
        // `across`; half-width W × width(t) (t 0 base .. 1 tip), lifted off its plane by
        // lift(u, t) × W (u -1 .. 1 across), coloured col(u, t); both faces, the back darker
        static void UW10Blade(Builder b, Vector3 foot, Vector3 dir, Vector3 across, Vector3 bend, float L, float W, int nu, int nv,
                              System.Func<float, float> width, System.Func<float, float, float> lift, System.Func<float, float, Color> col)
        {
            dir.Normalize();
            across = (across - dir * Vector3.Dot(across, dir)).normalized;
            var nrm = Vector3.Cross(dir, across);
            var P = new Vector3[nu, nv];
            var C = new Color[nu, nv];
            var C2 = new Color[nu, nv];
            for (int j = 0; j < nv; j++)
            {
                float t = j / (nv - 1f), w = W * width(t);
                var spine = foot + dir * L * t + bend * L * t * t;
                for (int i = 0; i < nu; i++)
                {
                    float u = -1f + 2f * i / (nu - 1f);
                    P[i, j] = spine + across * u * w + nrm * lift(u, t) * W;
                    var cc = col(u, t);
                    cc.a = 1f;
                    C[i, j] = cc;
                    var cb = cc * 0.72f;
                    cb.a = 1f;
                    C2[i, j] = cb;
                }
            }
            UWGrid(b, P, C, false, 1f);
            UWGrid(b, P, C2, false, -1f);
        }

        // a leaf-like outline: a short narrow stalk, widening to a broad, rounded blade
        static float UW10Leaf(float t, float stalk) => t < stalk ? 0.07f : 0.07f + 0.93f * Mathf.Pow(Mathf.Max(0f, Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Clamp01((t - stalk) / (1f - stalk)), 0.75f))), 0.6f);

        // Drydenia (Late Devonian, New York): a few broad, flat, undivided leaf-like blades several
        // cm long, each narrowing to a short stalk from a small holdfast; margins gently ruffled;
        // olive-brown (inferred)
        static void UW10Drydenia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.3f * s;
            var up = Vector3.up;
            var olive = Color.Lerp(c, new Color(0.42f, 0.4f, 0.2f), 0.3f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.05f, 0.02f, 0.05f) * H, olive * 0.6f, Quaternion.identity, close ? 1 : 0);
            int n = close ? rng.Next(4, 7) : 3;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float L = H * Range(rng, 0.65f, 1f), W = L * Range(rng, 0.2f, 0.27f), ph = Range(rng, 0f, 6.3f), st = Range(rng, 0.1f, 0.16f);
                var tone = Shade(rng, olive, 0.08f);
                UW10Blade(b, root + up * 0.01f * H, up + o * Range(rng, 0.35f, 0.7f), Vector3.Cross(up, o), o * Range(rng, 0.2f, 0.5f) - up * 0.15f, L, W,
                          close ? 11 : 5, close ? 22 : 8, t => UW10Leaf(t, st),
                          (u, t) => 0.1f * (1f - u * u) - 0.12f * u * u * Mathf.Sin(ph + t * 13f + u * 1.5f) * Mathf.Clamp01((t - st) * 3f),
                          (u, t) => tone * Mathf.Lerp(0.72f, 1.08f, t) * (1f - 0.1f * Mathf.Abs(u)));
            }
        }

        // Dictyophycus (Burgess Shale; a putative red alga): rounded, leaf-like lobes about 25 mm
        // across on short stalks, the thin membrane stiffened by a fine net of strands (the net is
        // what the fossils keep); reddish brown (inferred)
        static void UW10Dictyophycus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.15f * s;
            var up = Vector3.up;
            var tone0 = Color.Lerp(c, new Color(0.74f, 0.42f, 0.4f), 0.72f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.045f, 0.02f, 0.045f) * H, tone0 * 0.6f, Quaternion.identity, close ? 1 : 0);
            int n = close ? rng.Next(3, 6) : 3;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float L = H * Range(rng, 0.6f, 0.95f), W = L * Range(rng, 0.4f, 0.5f), seed = Range(rng, 0f, 100f), lobes = rng.Next(3, 6);
                var tone = Shade(rng, tone0, 0.08f);
                float Net(float u, float t) => Mathf.Pow(UWRidge(u * 2.6f, t * 5.5f, seed), 6f);
                UW10Blade(b, root + up * 0.01f * H, up + o * Range(rng, 0.5f, 0.9f), Vector3.Cross(up, o), o * 0.2f, L, W * 0.72f,
                          close ? 19 : 7, close ? 26 : 9,
                          t => UW10Leaf(t, 0.14f) * (1f + 0.05f * Mathf.Sin(t * lobes * Mathf.PI * 2f) * Mathf.Clamp01((t - 0.3f) * 3f)),
                          (u, t) => 0.08f * (1f - u * u) + (close ? 0.03f * Net(u, t) : 0f),
                          (u, t) => Color.Lerp(tone * Mathf.Lerp(0.95f, 1.2f, t), tone * 0.4f, close ? 0.8f * Net(u, t) : 0f));
            }
        }

        // Protosalvinia (Late Devonian black shales): small, thick-walled, flat thalli up to a few cm,
        // forking twice into rounded lobes, sunken pits (spore cavities) near the lobe tips; lying
        // on the mud; dark brown (fossils black; inferred)
        static void UW10Protosalvinia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var up = Vector3.up;
            var brown = Color.Lerp(c, new Color(0.36f, 0.27f, 0.16f), 0.3f);
            for (int n = close ? rng.Next(3, 6) : 2; n > 0; n--)
            {
                var at = root + Jitter(rng, 0.5f * s) + up * 0.003f * s * n;
                var d = Random3(rng); d.y = 0f; d.Normalize();
                float L = s * Range(rng, 0.44f, 0.6f), seed = Range(rng, 0f, 100f);
                var tone = Shade(rng, brown, 0.1f);
                void Lobe(Vector3 p, Vector3 dir, float len, int depth)
                {
                    var across = Vector3.Cross(up, dir);
                    bool tipLobe = depth == 0;
                    UW10Blade(b, p - dir * len * 0.08f, dir, across, up * 0.03f, len, len * (tipLobe ? 0.5f : 0.42f), close ? 9 : 4, close ? 10 : 4,
                              t => tipLobe ? Mathf.Sqrt(Mathf.Clamp01(Mathf.Sin(Mathf.PI * Mathf.Lerp(0.12f, 1f, t)))) : Mathf.Lerp(0.8f, 1.05f, t),
                              (u, t) => 0.18f * (1f - u * u) * (tipLobe ? Mathf.Sin(Mathf.PI * Mathf.Lerp(0.12f, 1f, t)) : 1f),
                              (u, t) =>
                              {
                                  float pit = 0f;
                                  if (tipLobe && close) // spore pits: dark dimples scattered over the lobe's outer half
                                  {
                                      float gx = u * 2.4f + seed, gy = t * 4f;
                                      float fx = gx - Mathf.Floor(gx) - 0.5f, fy = gy - Mathf.Floor(gy) - 0.5f;
                                      pit = t > 0.35f && UWHash(Mathf.FloorToInt(gx), Mathf.FloorToInt(gy)) < 0.55f ? Mathf.Clamp01(1f - Mathf.Sqrt(fx * fx + fy * fy) * 4.5f) : 0f;
                                  }
                                  return Color.Lerp(tone * Mathf.Lerp(0.85f, 1.05f, t), tone * 0.35f, pit);
                              });
                    if (depth <= 0) return;
                    var end = p + dir * len * 0.92f;
                    for (int sg = -1; sg <= 1; sg += 2)
                        Lobe(end, Quaternion.AngleAxis(sg * Range(rng, 22f, 34f), up) * dir, len * Range(rng, 0.8f, 1f), depth - 1);
                }
                Lobe(at, d, L * 0.7f, rng.NextDouble() < 0.3 ? 1 : 2);
            }
        }

        // Hungerfordia (Late Devonian, New York; a possible red alga): flat, fan-shaped fronds
        // spreading from a narrow base, forking again and again into rounded lobes; dull red (inferred)
        static void UW10Hungerfordia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            float H = 1.2f * s;
            var up = Vector3.up;
            var red = Color.Lerp(c, new Color(0.55f, 0.22f, 0.26f), 0.3f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.045f, 0.02f, 0.045f) * H, red * 0.6f, Quaternion.identity, close ? 1 : 0);
            int n = close ? rng.Next(4, 6) : 3;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                UWForkFan(b, rng, root + up * 0.01f * H, (up + o * Range(rng, 0.3f, 0.6f)).normalized, Vector3.Cross(up, o), 0.3f * H * Range(rng, 0.85f, 1.1f), 0.032f * H,
                          close ? 3 : 2, Shade(rng, red, 0.08f), close);
            }
        }

        // Worley cells: (distance to the second-nearest - nearest jittered point) round p, 0 on the
        // walls between cells, rising toward each cell's middle
        static float UW10Cells(Vector3 p)
        {
            int xi = Mathf.FloorToInt(p.x), yi = Mathf.FloorToInt(p.y), zi = Mathf.FloorToInt(p.z);
            float d1 = 9f, d2 = 9f;
            for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                    for (int dz = -1; dz <= 1; dz++)
                    {
                        int cx = xi + dx, cy = yi + dy, cz = zi + dz;
                        var q = new Vector3(cx + 0.15f + 0.7f * UWHash(cx * 7 + cz * 13, cy * 29 + 3), cy + 0.15f + 0.7f * UWHash(cy * 11 + cx * 5, cz * 17 + 7), cz + 0.15f + 0.7f * UWHash(cz * 19 + cy * 3, cx * 23 + 11));
                        float d = (p - q).sqrMagnitude;
                        if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
                    }
            return Mathf.Sqrt(d2) - Mathf.Sqrt(d1);
        }

        // A closed, lumpy ball: radius scale × rmul(direction), coloured col(direction, rmul)
        static void UW10Lump(Builder b, Vector3 centre, Vector3 scale, Quaternion rot, int nu, int nv, System.Func<Vector3, float> rmul, System.Func<Vector3, float, Color> col)
        {
            var P = new Vector3[nu, nv];
            var C = new Color[nu, nv];
            for (int j = 0; j < nv; j++)
            {
                float phi = Mathf.PI * j / (nv - 1f);
                for (int i = 0; i < nu; i++)
                {
                    float th = Mathf.PI * 2f * i / nu;
                    var d = new Vector3(Mathf.Sin(phi) * Mathf.Cos(th), Mathf.Cos(phi), Mathf.Sin(phi) * Mathf.Sin(th));
                    float m = rmul(d);
                    P[i, j] = centre + rot * Vector3.Scale(d, scale) * m;
                    var cc = col(d, m);
                    cc.a = 1f;
                    C[i, j] = cc;
                }
            }
            UWGrid(b, P, C, true, 1f);
        }

        // Wengania (Weng'an phosphorites, c. 600 Ma): tiny globular or lobed clumps (well under a
        // millimetre) of closely packed small cells, drawn hugely magnified; dull red (inferred)
        static void UW10Wengania(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var up = Vector3.up;
            var red = Color.Lerp(c, new Color(0.6f, 0.26f, 0.3f), 0.3f);
            for (int n = close ? rng.Next(3, 5) : 2; n > 0; n--)
            {
                var at = root + Jitter(rng, 0.5f * s);
                float R = s * Range(rng, 0.13f, 0.2f);
                var tone = Shade(rng, red, 0.08f);
                for (int l = rng.Next(2, 5); l > 0; l--)
                {
                    var o = Random3(rng); o.y = 0f;
                    float Rl = R * Range(rng, 0.6f, 1f);
                    var centre = at + o * R * 0.7f + up * Rl * Range(rng, 0.75f, 1.3f);
                    var off = Random3(rng) * 20f;
                    float k = 2.6f;
                    UW10Lump(b, centre, Vector3.one * Rl, Quaternion.identity, close ? 34 : 8, close ? 20 : 6,
                        d => close ? 1f + 0.06f * Mathf.Sqrt(Mathf.Clamp01(UW10Cells(d * k + off) * 2.2f)) : 1f,
                        (d, m) => tone * (close ? 0.62f + 0.45f * Mathf.Clamp01((m - 1f) / 0.06f) : 0.9f) * Mathf.Lerp(0.8f, 1.05f, 0.5f + 0.5f * d.y));
                }
            }
        }

        // Gloeocapsomorpha prisca (Ordovician; kukersite): colonies a fraction of a millimetre
        // across of thick-walled, cup-like cells, drifting and settling into an amber-brown film on
        // the bed; colour inferred from Botryococcus and kukersite
        static void UW10Gloeocapsomorpha(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var up = Vector3.up;
            var amber = Color.Lerp(c, new Color(0.7f, 0.55f, 0.25f), 0.35f);
            float seed = Range(rng, 0f, 100f);
            UWSheet(b, root + up * 0.002f * s, 0.55f * s, close ? 32 : 10, close ? 4 : 2, UWLobes(rng, 0.6f),
                    (x, z, t) => 0.006f * s * (1f - t * t),
                    (x, z, t, h) => amber * 0.5f * (0.8f + 0.4f * UWNoise(x * 6f / s, z * 6f / s, seed)));
            int n = close ? 8 : 6;
            for (int i = 0; i < n; i++)
            {
                float R = s * Range(rng, 0.07f, 0.12f);
                var at = root + Jitter(rng, 0.5f * s) + up * (i < 2 ? R * 0.8f : Range(rng, 0.3f, 1.1f) * s);
                var off = Random3(rng) * 20f;
                var tone = Shade(rng, amber, 0.1f);
                var rot = Quaternion.Euler(Range(rng, 0f, 360f), Range(rng, 0f, 360f), 0f);
                UW10Lump(b, at, new Vector3(R, R * Range(rng, 0.75f, 1f), R * Range(rng, 0.85f, 1.15f)), rot, close ? 30 : 8, close ? 18 : 6,
                    d => 1f + 0.25f * UWNoise3(d.x * 1.4f, d.y * 1.4f, d.z * 1.4f, off.x) - (close ? 0.09f * Mathf.Clamp01(UW10Cells(d * 2.2f + off) * 2.4f) : 0f),
                    (d, m) => tone * (close ? Mathf.Lerp(1.12f, 0.55f, Mathf.Clamp01(UW10Cells(d * 2.2f + off) * 2.4f)) : 0.9f));
            }
        }

        // Ischadites (Ordovician-Devonian receptaculitid): an upright egg or pear a few cm tall,
        // paved with small diamond plates (the merome heads) in crossing sunflower spirals that
        // start from the nucleus at the foot, a small opening at the top; buff (fossil colour)
        static void UW10Ischadites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var buff = Color.Lerp(c, new Color(0.74f, 0.7f, 0.6f), 0.3f);
            for (int n = close ? rng.Next(2, 4) : 1; n > 0; n--)
            {
                float R = s * Range(rng, 0.2f, 0.27f), H = R * Range(rng, 1.3f, 1.55f);
                var axis = Random3(rng); axis.y = 0f;
                var rot = Quaternion.AngleAxis(Range(rng, -14f, 14f), axis.sqrMagnitude > 1e-4f ? axis.normalized : Vector3.right);
                var centre = root + Jitter(rng, 0.45f * s) + Vector3.up * H * 0.82f;
                var sc = new Vector3(R, H, R);
                float Rm(Vector3 d) => 1f + 0.2f * d.y; // a pear: fuller above, narrowing to the pointed basal nucleus (Nitecki 1972)
                UW10Lump(b, centre, sc, rot, close ? 36 : 14, close ? 22 : 9, Rm, (d, m) => buff * 0.6f * Mathf.Lerp(0.75f, 1f, 0.5f + 0.5f * d.y));
                int N = close ? 340 : 60;
                float spacing = Mathf.Sqrt(4f * Mathf.PI / N) * (R + H) * 0.5f;
                for (int i = 0; i < N; i++)
                {
                    float y = -1f + 2f * (i + 0.5f) / N;
                    if (y > 0.94f) break; // the apical opening
                    float th = i * 2.39996f, rr = Mathf.Sqrt(1f - y * y);
                    var d = new Vector3(rr * Mathf.Cos(th), y, rr * Mathf.Sin(th));
                    var p = centre + rot * Vector3.Scale(d, sc) * Rm(d);
                    var nrm = (rot * new Vector3(d.x / sc.x, d.y / sc.y, d.z / sc.z)).normalized;
                    var along = (rot * Vector3.up - nrm * Vector3.Dot(rot * Vector3.up, nrm)).normalized;
                    var round = Vector3.Cross(nrm, along);
                    float dr = spacing * 0.6f, dt = spacing * 0.6f, h = spacing * 0.12f;
                    var col = buff * Range(rng, 0.9f, 1.1f);
                    int top = b.AddVertex(p + nrm * h, nrm, col * 1.05f);
                    var corners = new[] { p + along * dr, p + round * dt, p - along * dr, p - round * dt };
                    var cn = new[] { (nrm + along * 0.6f).normalized, (nrm + round * 0.6f).normalized, (nrm - along * 0.6f).normalized, (nrm - round * 0.6f).normalized };
                    var ci = new int[4];
                    for (int q = 0; q < 4; q++) ci[q] = b.AddVertex(corners[q], cn[q], col * 0.88f);
                    for (int q = 0; q < 4; q++) b.AddSharedTri(top, ci[q], ci[(q + 1) % 4], p - nrm * spacing);
                }
                var apex = centre + rot * new Vector3(0f, H * 1.1f, 0f);
                Bead(b, apex, new Vector3(R * 0.22f, R * 0.05f, R * 0.22f), buff * 0.3f, rot, 0);
            }
        }

        // Gymnocodium (Permian-Triassic, Galaxaura-like) and Ovulites (Paleogene, bryopsidalean):
        // upright, forking chains of small calcified segments; Gymnocodium's club- to barrel-shaped
        // and pinkish, Ovulites' egg-shaped, hollow and chalk-white
        static void UW10Chains(Builder b, System.Random rng, Vector3 root, float s, Color c, bool ovulites)
        {
            bool close = UWCloseUp;
            float H = 1.3f * s;
            var up = Vector3.up;
            var col = ovulites ? Color.Lerp(c, Lime, 0.45f) : Color.Lerp(c, new Color(0.84f, 0.64f, 0.62f), 0.35f);
            Bead(b, root + up * 0.008f * H, new Vector3(0.04f, 0.015f, 0.04f) * H, col * 0.7f, Quaternion.identity, close ? 1 : 0);
            int n = close ? rng.Next(6, 9) : 3;
            float spin = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float a = spin + i * Mathf.PI * 2f / n + Range(rng, -0.4f, 0.4f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                UWBeadChain(b, rng, root + up * 0.01f * H, (up * Range(rng, 1.4f, 2.6f) + o).normalized, o * 0.4f,
                            close ? rng.Next(7, 11) : 5, (ovulites ? 0.042f : 0.058f) * H, close ? (ovulites ? 2 : 3) : 1, Shade(rng, col, 0.06f), close, root.y);
            }
        }

        // ---- Fungi, lichens, slime moulds and nematophytes ----
        static bool UnderFungusSpecies(Builder b, System.Random rng, Vector3 root, float size, float s, PlantDefinition plant, Color c)
        {
            switch (plant.id)
            {
                case "reduviasporonites": UFReduviasporonites(b, rng, root, s, c); return true;
                case "physarum":          UFPhysarum(b, rng, root, s, c); return true;
                case "palaeosclerotium":  UFPalaeosclerotium(b, rng, root, s, c); return true;
                case "tortotubus":        UFTortotubus(b, rng, root, s, c); return true;
                case "phellinites":       UFPhellinites(b, rng, root, s, c); return true;
                case "xanthoria":         UFXanthoria(b, rng, root, s, c); return true;
                case "ophiocordyceps":    UFOphiocordyceps(b, rng, root, s, c); return true;
                case "chaenothecopsis":   UFChaenothecopsis(b, rng, root, s, c); return true;
                case "arcyria":           UFArcyria(b, rng, root, s, c); return true;
                case "winfrenatia":       UFWinfrenatia(b, rng, root, s, c); return true;
                case "daohugouthallus":   UFDaohugouthallus(b, rng, root, s, c); return true;
                case "cosmochlaina":      UFCosmochlaina(b, rng, root, s, c); return true;
                case "palaeoglomus_grayi": UFPalaeoglomus(b, rng, root, s, c); return true;
                case "paleoophiocordyceps": UFPaleoophiocordyceps(b, rng, root, s, c); return true;
                case "honeggeriella":     UFHoneggeriella(b, rng, root, s, c); return true;
                case "gondwanagaricites": UFGondwanagaricites(b, rng, root, s, c); return true;
                case "prototaxites":      UFPrototaxites(b, rng, root, s * 4f, c); return true; // h = size * 0.2 * m, as the shared form
                case "nematasketum":      UFNematasketum(b, rng, root, s, c); return true;
                case "palaeofibulus":     UFPalaeofibulus(b, rng, root, s, c); return true;
                case "palaeancistrus":    UFPalaeancistrus(b, rng, root, s, c); return true;
                case "mycocarpon":        UFSporocarps(b, rng, root, s, c, spiny: false); return true;
                case "endochaetophora":   UFSporocarps(b, rng, root, s, c, spiny: true); return true;
                case "palaeoblastocladia": UFPalaeoblastocladia(b, rng, root, s, c); return true;
                case "stemonitis":        UFStemonitis(b, rng, root, s, c); return true;
                case "amanita_muscaria":  UFAmanita(b, rng, root, s, c); return true;
                case "suillus":           UFSuillus(b, rng, root, s, c); return true;
                case "armillaria":        UFArmillaria(b, rng, root, s, c); return true;
                case "omphalotus":        UFOmphalotus(b, rng, root, s, c); return true;
                case "cantharellus":      UFCantharellus(b, rng, root, s, c); return true;
                case "mycena_luxcoeli":   UFMycenaLux(b, rng, root, s, c); return true;
                case "pleurotus":         UFPleurotus(b, rng, root, s, c); return true;
                case "ganoderma":         UFGanoderma(b, rng, root, s, c); return true;
                case "sarcoscypha":       UFSarcoscypha(b, rng, root, s, c); return true;
                case "morchella":         UFMorchella(b, rng, root, s, c); return true;
                case "fuligo":            UFFuligo(b, rng, root, s, c); return true;
                case "cladonia":          UFCladonia(b, rng, root, s, c); return true;
                case "parmelia":          UFParmelia(b, rng, root, s, c); return true;
                case "rhizocarpon":       UFRhizocarpon(b, rng, root, s, c); return true;
                case "spongiophyton":     UFSpongiophyton(b, rng, root, s, c); return true;
                case "chlorociboria":     UFChlorociboria(b, rng, root, s, c); return true;
                case "aleuria":           UFAleuria(b, rng, root, s, c); return true;
                case "panellus":          UFPanellus(b, rng, root, s, c); return true;
                case "neonothopanus":     UFNeonothopanus(b, rng, root, s, c); return true;
                case "mycena_chlorophos": UFMycenaChlorophos(b, rng, root, s, c); return true;
                case "pseudogymnoascus":  UFPseudogymnoascus(b, rng, root, s, c); return true;
                case "penicillium":       UFPenicillium(b, rng, root, s, c); return true;
                case "histoplasma_capsulatum": UFHistoplasma(b, rng, root, s, c); return true;
                case "quatsinoporites":   UFQuatsinoporites(b, rng, root, s, c); return true;
                case "paleoclavaria":     UFPaleoclavaria(b, rng, root, s, c); return true;
                case "palaeoanellus":     UFPalaeoanellus(b, rng, root, s, c); return true;
                case "palaeoagaricites":  UFPalaeoagaricites(b, rng, root, s, c); return true;
                case "archaeomarasmius":  UFArchaeomarasmius(b, rng, root, s, c); return true;
                case "paleopyrenomycites": UFPaleopyrenomycites(b, rng, root, s, c); return true;
                case "palaeomyces":       UFPalaeomyces(b, rng, root, s, c); return true;
                case "nematoplexus":      UFNematoplexus(b, rng, root, s, c); return true;
                case "macrolepiota":      UFMacrolepiota(b, rng, root, s, c); return true;
                case "laetiporus":        UFLaetiporus(b, rng, root, s, c); return true;
                case "trametes":          UFTrametes(b, rng, root, s, c); return true;
                case "tuber_magnatum":    UFWhiteTruffle(b, rng, root, s, c); return true;
                case "russula":           UFRussula(b, rng, root, s, c); return true;
                case "lactarius_indigo":  UFLactariusIndigo(b, rng, root, s, c); return true;
                case "laccaria_amethystina": UFLaccaria(b, rng, root, s, c); return true;
                case "hygrocybe":         UFHygrocybe(b, rng, root, s, c); return true;
                case "leucocoprinus":     UFLeucocoprinus(b, rng, root, s, c); return true;
                case "ramaria":           UFRamaria(b, rng, root, s, c); return true;
                case "lycoperdon":        UFLycoperdon(b, rng, root, s, c); return true;
                case "usnea":             UFUsnea(b, rng, root, s, c); return true;
                case "rhizophagus_irregularis": UFMycorrhiza(b, rng, root, s, c, devonian: false); return true;
                case "glomites_rhyniensis": UFMycorrhiza(b, rng, root, s, c, devonian: true); return true;
                case "cyanolichenomycites": UFCyanolichen(b, rng, root, s, c); return true;
                case "ochroconis_lascauxensis": UFOchroconis(b, rng, root, s, c); return true;
                case "fusarium_solani":   UFFusarium(b, rng, root, s, c); return true;
                case "boletus_edulis":    UFBoletus(b, rng, root, s, c); return true;
                case "clathrus_ruber":    UFClathrus(b, rng, root, s, c); return true;
                case "aseroe":            UFAseroe(b, rng, root, s, c); return true;
                case "calvatia":          UFCalvatia(b, rng, root, s, c); return true;
                case "geastrum":          UFGeastrum(b, rng, root, s, c); return true;
                case "hericium":          UFHericium(b, rng, root, s, c); return true;
                case "fomes":             UFFomes(b, rng, root, s, c); return true;
                case "coprinus_comatus":  UFCoprinus(b, rng, root, s, c); return true;
                case "craterellus":       UFCraterellus(b, rng, root, s, c); return true;
                case "clavaria_zollingeri": UFClavaria(b, rng, root, s, c); return true;
                case "entoloma_hochstetteri": UFEntoloma(b, rng, root, s, c); return true;
                case "coprinites":        UFCoprinites(b, rng, root, s, c); return true;
                default:
                    return false;
            }
        }

        // ---- Fungus helpers (UF…) ----

        static Vector3 UFFlat(float a) => new(Mathf.Cos(a), 0f, Mathf.Sin(a));
        static Vector3 UFTurn(Vector3 d, float a) => Quaternion.AngleAxis(a * Mathf.Rad2Deg, Vector3.up) * d;

        // A smooth ellipsoid: radius ru, rv across (along u, v) and rw along w; shaded a little darker
        // underneath (w = up for things lying on the ground)
        static void UFEllipsoid(Builder b, Vector3 center, Vector3 u, Vector3 v, Vector3 w, float ru, float rv, float rw, Color col, int seg = 8, int rings = 5, float shade = 0.25f)
        {
            u.Normalize(); v.Normalize(); w.Normalize();
            var idx = new int[rings + 1, seg];
            for (int j = 0; j <= rings; j++)
            {
                float phi = Mathf.PI * j / rings; // 0 = +w pole
                float cz = Mathf.Cos(phi), sz = Mathf.Sin(phi);
                int count = (j == 0 || j == rings) ? 1 : seg;
                for (int i = 0; i < seg; i++)
                {
                    if (i >= count) { idx[j, i] = idx[j, 0]; continue; }
                    float a = Mathf.PI * 2f * i / seg;
                    float dx = sz * Mathf.Cos(a), dy = sz * Mathf.Sin(a);
                    var p = center + u * dx * ru + v * dy * rv + w * cz * rw;
                    var n = (u * dx / ru + v * dy / rv + w * cz / rw).normalized;
                    idx[j, i] = b.AddVertex(p, n, col * Mathf.Lerp(1f - shade, 1f, 0.5f + 0.5f * Vector3.Dot(n, Vector3.up)));
                }
            }
            for (int j = 0; j < rings; j++)
                for (int i = 0; i < seg; i++)
                {
                    int k = (i + 1) % seg;
                    if (j > 0) b.AddSharedTri(idx[j, i], idx[j, k], idx[j + 1, k], center);
                    if (j < rings - 1) b.AddSharedTri(idx[j, i], idx[j + 1, k], idx[j + 1, i], center);
                }
        }

        // An ellipsoid stretched along `axis` (ra along it, rr across)
        static void UFBead(Builder b, Vector3 center, Vector3 axis, float ra, float rr, Color col, int seg = 7, int rings = 4)
        {
            axis.Normalize();
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            UFEllipsoid(b, center, u, Vector3.Cross(axis, u), axis, rr, rr, ra, col, seg, rings, 0.2f);
        }

        // A surface of revolution about `up` at `at`: profile points (radius share of R, height share
        // of H) from the bottom centre round to the top, one colour per profile row, over the angles
        // a0..a1 measured from `fwd` (a whole turn closes up); `widen` stretches it sideways
        // `wave` (optional) gives, for an angle, extra (radius share, height share) that grows with the
        // square of the profile radius: wavy, lobed rims of funnels and caps; faces turn away from the
        // axis point at insideH * H (above a cap's underside, below a funnel's or cup's inside)
        static void UFLathe(Builder b, Vector3 at, Vector3 up, Vector3 fwd, Vector2[] prof, float R, float H, Color[] cols, int segs, float a0, float a1, float widen = 1f,
                            System.Func<float, Vector2> wave = null, float insideH = 0.4f)
        {
            up.Normalize();
            fwd = (fwd - up * Vector3.Dot(fwd, up)).normalized;
            var side = Vector3.Cross(up, fwd);
            bool full = a1 - a0 >= Mathf.PI * 2f - 1e-3f;
            int na = full ? segs : segs + 1;
            var idx = new int[prof.Length, na];
            var inside = at + up * H * insideH; // faces turn away from this point
            for (int j = 0; j < prof.Length; j++)
            {
                var d = prof[Mathf.Min(j + 1, prof.Length - 1)] - prof[Mathf.Max(j - 1, 0)];
                var n2 = new Vector2(d.y * H, -d.x * R); // outward normal in (radial, up)
                for (int i = 0; i < na; i++)
                {
                    float a = a0 + (a1 - a0) * i / segs;
                    var radial = fwd * Mathf.Cos(a) + side * Mathf.Sin(a) * widen;
                    var p = at + radial * prof[j].x * R + up * prof[j].y * H;
                    if (wave != null)
                    {
                        var wv = wave(a) * prof[j].x * prof[j].x;
                        p += radial * wv.x * R + up * wv.y * R;
                    }
                    var n = (radial.normalized * n2.x + up * n2.y).normalized;
                    idx[j, i] = b.AddVertex(p, n, cols[j]);
                }
            }
            for (int j = 0; j < prof.Length - 1; j++)
                for (int i = 0; i < segs; i++)
                {
                    int k = full ? (i + 1) % segs : i + 1;
                    if (prof[j].x > 1e-4f) b.AddSharedTri(idx[j, i], idx[j, k], idx[j + 1, k], inside);
                    if (prof[j + 1].x > 1e-4f) b.AddSharedTri(idx[j, i], idx[j + 1, k], idx[j + 1, i], inside);
                }
        }

        // A thin flat lobe lying on a surface (height gy), from `start` along `dir`: a lichen lobe
        // (rounded, crenate tip, margins turned up by `curl`) or, with `leaf`, a pointed leaf blade;
        // forking `forks` times at its end. Lobe tips are added to `tips`.
        static void UFLobe(Builder b, System.Random rng, Vector3 start, Vector3 dir, float len, float w0, float w1, float curl,
                           Color top, Color under, int forks, float forkAngle, System.Func<Vector3, float> gy, float lift,
                           List<(Vector3 p, Vector3 d, float w)> tips = null, bool leaf = false, int rows = 5)
        {
            dir.y = 0f; dir.Normalize();
            var side = Vector3.Cross(Vector3.up, dir);
            const int cols = 5;
            var topI = new int[rows, cols];
            var botI = new int[rows, cols];
            float phase = Range(rng, 0f, 6f), th = Mathf.Max(w0, w1) * 0.12f;
            float wob = Range(rng, -0.25f, 0.25f);
            for (int r = 0; r < rows; r++)
            {
                float t = r / (rows - 1f);
                var centre = start + dir * t * len + side * wob * len * t * t * 0.3f;
                float w = leaf ? Mathf.Lerp(w0, w1, 0.5f) * (0.15f + Mathf.Sin(Mathf.PI * Mathf.Lerp(0.08f, 1f, t))) : Mathf.Lerp(w0, w1, t);
                if (!leaf && forks == 0 && t > 0.7f) w *= Mathf.Max(0.35f, Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow((t - 0.7f) / 0.3f, 2f))));
                if (!leaf) w *= 1f + 0.12f * Mathf.Sin(t * Mathf.PI * 3f + phase);
                for (int k = 0; k < cols; k++)
                {
                    float x = -1f + 2f * k / (cols - 1f);
                    var p = centre + side * x * w;
                    p.y = gy(p) + lift + curl * w * x * x + (leaf ? 0f : Mathf.Sin(Mathf.PI * t) * w * 0.15f);
                    var n = (Vector3.up - side * x * curl * 1.2f).normalized;
                    var ct = Color.Lerp(top * 0.82f, top, t) * (1f - 0.08f * x * x);
                    topI[r, k] = b.AddVertex(p, n, ct);
                    botI[r, k] = b.AddVertex(p - Vector3.up * th, -n, under);
                }
            }
            var mid = start + dir * len * 0.5f;
            for (int r = 0; r < rows - 1; r++)
                for (int k = 0; k < cols - 1; k++)
                {
                    var below = b.Vertex(topI[r, k]) - Vector3.up * len;
                    var above = b.Vertex(topI[r, k]) + Vector3.up * len;
                    b.AddSharedTri(topI[r, k], topI[r, k + 1], topI[r + 1, k + 1], below);
                    b.AddSharedTri(topI[r, k], topI[r + 1, k + 1], topI[r + 1, k], below);
                    b.AddSharedTri(botI[r, k], botI[r, k + 1], botI[r + 1, k + 1], above);
                    b.AddSharedTri(botI[r, k], botI[r + 1, k + 1], botI[r + 1, k], above);
                }
            var end = start + dir * len * 0.92f;
            if (forks > 0)
            {
                for (int k = -1; k <= 1; k += 2)
                    UFLobe(b, rng, end, UFTurn(dir, k * forkAngle * Range(rng, 0.8f, 1.2f)), len * Range(rng, 0.55f, 0.75f), w1 * 0.62f, w1 * 0.72f,
                           curl, top, under, forks - 1, forkAngle, gy, lift + th * 0.5f, tips, leaf, rows);
            }
            else tips?.Add((end, dir, w1));
        }

        // A smooth stone (lichens' rock) and the height of its top surface, for laying lobes on it
        static System.Func<Vector3, float> UFStone(Builder b, Vector3 c, float rx, float ry, float rz, Color col, float ground)
        {
            UFEllipsoid(b, c, Vector3.right, Vector3.forward, Vector3.up, rx, rz, ry, col, 12, 6, 0.35f);
            return p =>
            {
                float dx = (p.x - c.x) / rx, dz = (p.z - c.z) / rz, q = 1f - dx * dx - dz * dz;
                return Mathf.Max(ground, q > 0f ? c.y + ry * Mathf.Sqrt(q) : ground);
            };
        }

        static readonly Color UFStoneGrey = new(0.52f, 0.50f, 0.46f);
        static readonly Color UFRotWood   = new(0.42f, 0.31f, 0.20f);

        // A short smooth tube through points (few sides: for hairs, hyphae and stalks)
        static void UFTube(Builder b, IList<Vector3> pts, float r0, float r1, Color c0, Color c1, int sides, bool cap = true)
        {
            var p = new List<Vector3>(pts);
            var r = new List<float>();
            for (int i = 0; i < p.Count; i++) r.Add(Mathf.Lerp(r0, r1, i / (p.Count - 1f)));
            SmoothTube(b, p, r, Gradient(c0, c1, p.Count), cap, sides);
        }

        // A wandering path lying on the ground
        static List<Vector3> UFCrawl(System.Random rng, Vector3 from, float a, float len, int segs, float turn, float y)
        {
            var pts = new List<Vector3> { new(from.x, y, from.z) };
            var p = pts[0];
            for (int k = 1; k <= segs; k++)
            {
                a += Range(rng, -turn, turn);
                p += UFFlat(a) * len / segs;
                pts.Add(new Vector3(p.x, y, p.z));
            }
            return pts;
        }

        // Reduviasporonites (latest Permian "fungal spike"): microscopic chains of rounded cells,
        // drawn hugely enlarged so they read at map scale: tangles of dark brown beaded chains, some
        // branching, spilling over a crumbling scrap of dead wood they were rotting
        static void UFReduviasporonites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float wa = Range(rng, 0f, Mathf.PI);
            var wd = UFFlat(wa);
            float wr = s * 0.13f;
            var w0 = root - wd * s * 0.7f + Vector3.up * wr * 0.6f;
            var w1 = root + wd * s * 0.7f + Vector3.up * wr * 0.6f;
            UFTube(b, new[] { w0, Vector3.Lerp(w0, w1, 0.5f) + Vector3.up * wr * 0.1f, w1 }, wr, wr * 0.8f, UFRotWood * 0.8f, UFRotWood, 7);
            int chains = rng.Next(8, 12);
            for (int i = 0; i < chains; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var p = root + Jitter(rng, s * 0.35f);
                UFCellChain(b, rng, p, a, rng.Next(7, 13), s * Range(rng, 0.038f, 0.05f), c, root, wd, wr, 1);
            }
        }

        static void UFCellChain(Builder b, System.Random rng, Vector3 p, float a, int cells, float r, Color c, Vector3 woodAt, Vector3 woodDir, float woodR, int branch)
        {
            for (int k = 0; k < cells; k++)
            {
                a += Range(rng, -0.4f, 0.4f);
                var d = UFFlat(a);
                float rk = r * Range(rng, 0.85f, 1.1f);
                p += d * rk * 1.75f;
                // lying on the ground, or draped over the wood
                var rel = p - woodAt;
                float across = (rel - woodDir * Vector3.Dot(rel, woodDir)).magnitude;
                float on = across < woodR * 1.1f && Mathf.Abs(Vector3.Dot(rel, woodDir)) < woodR * 5.5f ? woodR * 0.6f + Mathf.Sqrt(Mathf.Max(0f, woodR * woodR * 1.21f - across * across)) : 0f;
                var centre = new Vector3(p.x, rk * 0.85f + on, p.z);
                UFBead(b, centre, d, rk * 1.12f, rk, Shade(rng, c, 0.12f) * (k % 2 == 0 ? 1f : 0.88f));
                if (branch > 0 && k > 1 && rng.NextDouble() < 0.12)
                    UFCellChain(b, rng, p, a + Range(rng, 0.7f, 1.2f) * (rng.NextDouble() < 0.5 ? -1f : 1f), rng.Next(3, 6), r * 0.9f, c, woodAt, woodDir, woodR, branch - 1);
            }
        }

        // Physarum polycephalum's plasmodium: a bright yellow fan creeping over the ground, a network
        // of branching, rejoining veins behind thickening into a solid, ruffled feeding front
        static void UFPhysarum(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float R = s * Range(rng, 1.4f, 1.8f), head = Range(rng, 0f, Mathf.PI * 2f), span = Range(rng, 1.7f, 2.3f);
            var o = root - UFFlat(head) * R * 0.5f;
            // the sheet just behind the front
            int na = 16, nr = 4;
            var idx = new int[nr + 1, na + 1];
            var front = new float[na + 1];
            for (int i = 0; i <= na; i++) front[i] = R * (0.92f + 0.08f * Mathf.Sin(i * 1.7f + head * 3f)) * (1f - 0.25f * Mathf.Pow(Mathf.Abs(i / (float)na * 2f - 1f), 3f));
            for (int j = 0; j <= nr; j++)
                for (int i = 0; i <= na; i++)
                {
                    float t = j / (float)nr, a = head - span * 0.5f + span * i / na;
                    var p = o + UFFlat(a) * front[i] * Mathf.Lerp(0.62f, 1f, t);
                    p.y = s * Mathf.Lerp(0.006f, 0.04f, t * t);
                    idx[j, i] = b.AddVertex(p, Vector3.up, Color.Lerp(c * 0.85f, c, t));
                }
            for (int j = 0; j < nr; j++)
                for (int i = 0; i < na; i++)
                {
                    b.AddSharedTri(idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], o - Vector3.up * R);
                    b.AddSharedTri(idx[j, i], idx[j + 1, i + 1], idx[j + 1, i], o - Vector3.up * R);
                }
            // the plump, lobed front
            for (int i = 0; i <= na * 2; i++)
            {
                float a = head - span * 0.5f + span * i / (na * 2f);
                float fr = Mathf.Lerp(front[i / 2], front[Mathf.Min(na, (i + 1) / 2)], 0.5f);
                var p = o + UFFlat(a) * fr * Range(rng, 0.96f, 1.02f);
                float r = s * Range(rng, 0.07f, 0.11f);
                UFEllipsoid(b, p + Vector3.up * r * 0.3f, UFFlat(a), UFFlat(a + Mathf.PI * 0.5f), Vector3.up, r, r * 1.3f, r * 0.55f, Shade(rng, c, 0.06f), 7, 4);
            }
            // veins: from the old trail at the back, branching out to the front
            int veins = rng.Next(5, 8);
            var mids = new List<Vector3>();
            for (int v = 0; v < veins; v++)
            {
                float a = head + span * (v / (veins - 1f) - 0.5f) * 0.85f;
                mids.Add(UFVein(b, rng, o + UFFlat(a + Mathf.PI) * R * 0.1f, a, R * 0.92f, s * 0.035f, c * 0.92f, 2, o, R));
            }
            // cross-links joining neighbouring veins into a net
            for (int v = 1; v < mids.Count; v++)
            {
                var m0 = mids[v - 1]; var m1 = mids[v];
                var mid = (m0 + m1) * 0.5f + Jitter(rng, R * 0.05f); mid.y = s * 0.015f;
                UFTube(b, new[] { m0, mid, m1 }, s * 0.016f, s * 0.016f, c * 0.92f, c * 0.92f, 4, false);
            }
        }

        static Vector3 UFVein(Builder b, System.Random rng, Vector3 from, float a, float len, float r, Color c, int depth, Vector3 o, float R)
        {
            var pts = UFCrawl(rng, from, a, len, 6, 0.4f, r * 0.6f);
            UFTube(b, pts, r, r * 0.6f, c * 0.95f, c, 5, false);
            if (depth <= 0) return pts[3];
            for (int k = rng.Next(1, 3); k > 0; k--)
            {
                var at = pts[rng.Next(2, pts.Count - 1)];
                float left = R * 0.95f - (at - o).magnitude;
                if (left < R * 0.15f) continue;
                UFVein(b, rng, at, a + Range(rng, 0.4f, 0.7f) * (rng.NextDouble() < 0.5 ? -1f : 1f), left, r * 0.6f, c, depth - 1, o, R);
            }
            return pts[3];
        }

        // Palaeosclerotium: tiny round, closed fruiting bodies (cleistothecia, under 1 mm) with a thick
        // wall of woven threads, drawn enlarged: clusters of dark tan, rough-skinned balls half sunk in
        // a crumb of peaty plant debris, with fine threads running between them
        static void UFPalaeosclerotium(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            // a scrap of the coal-swamp litter they sat in: a flattened fern stalk
            var peat = new Color(0.42f, 0.31f, 0.19f);
            var fd = UFFlat(Range(rng, 0f, 6.3f));
            UFEllipsoid(b, root + Vector3.up * s * 0.03f, fd, Vector3.Cross(Vector3.up, fd), Vector3.up, s * 0.7f, s * 0.1f, s * 0.05f, peat, 8, 4);
            c *= 0.75f;
            int n = rng.Next(4, 8);
            var balls = new List<Vector3>();
            for (int i = 0; i < n; i++)
            {
                float r = s * (i == 0 ? Range(rng, 0.17f, 0.21f) : Range(rng, 0.09f, 0.16f));
                var at = root + Jitter(rng, s * 0.42f) + Vector3.up * (r * 0.6f);
                balls.Add(at);
                AddBlob(b, rng, at, r, 0.95f, 1, Shade(rng, c, 0.08f));
                // the woven wall: short threads standing off its surface
                for (int k = 0; k < 6; k++)
                {
                    var d = (Random3(rng) + Vector3.up * 0.6f).normalized;
                    TubeG(b, at + d * r * 0.9f, at + d * r * 1.25f + Random3(rng) * r * 0.1f, r * 0.04f, r * 0.02f, c * 1.15f, 3);
                }
            }
            for (int i = 1; i < balls.Count; i++) // threads between them
            {
                var a = balls[i - 1]; var z = balls[i];
                var mid = (a + z) * 0.5f; mid.y = s * 0.02f;
                UFTube(b, new[] { new Vector3(a.x, s * 0.02f, a.z), mid, new Vector3(z.x, s * 0.02f, z.z) }, s * 0.01f, s * 0.01f, c * 1.3f, c * 1.3f, 3, false);
            }
        }

        // Tortotubus: the oldest land-fungus threads, drawn enlarged: pale cords of several hyphae
        // twisted together, fraying at the ends into branching single threads studded with little
        // knobs (protuberans), creeping over the bare early soil
        static void UFTortotubus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            int cords = rng.Next(3, 6);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < cords; i++)
            {
                float a = a0 + Mathf.PI * 2f * i / cords + Range(rng, -0.4f, 0.4f);
                var spine = UFCrawl(rng, root + Jitter(rng, s * 0.1f), a, s * Range(rng, 0.9f, 1.4f), 8, 0.3f, s * 0.05f);
                // three strands wound round the spine
                for (int k = 0; k < 3; k++)
                {
                    var strand = new List<Vector3>();
                    for (int j = 0; j < spine.Count; j++)
                    {
                        var d = (spine[Mathf.Min(j + 1, spine.Count - 1)] - spine[Mathf.Max(j - 1, 0)]).normalized;
                        var sd = Vector3.Cross(Vector3.up, d);
                        float ph = k * 2.094f + j * 1.3f, rr = s * 0.034f * Mathf.Lerp(1f, 0.55f, j / (spine.Count - 1f));
                        strand.Add(spine[j] + sd * Mathf.Cos(ph) * rr + Vector3.up * Mathf.Sin(ph) * rr);
                    }
                    UFTube(b, strand, s * 0.026f, s * 0.017f, Shade(rng, c * 0.92f, 0.05f), c, 5, false);
                }
                // fraying into single, branching hyphae
                var end = spine[spine.Count - 1];
                float ea = Mathf.Atan2(spine[spine.Count - 1].z - spine[spine.Count - 2].z, spine[spine.Count - 1].x - spine[spine.Count - 2].x);
                for (int k = 0; k < 3; k++)
                    UFHypha(b, rng, end, ea + (k - 1) * 0.6f, s * Range(rng, 0.35f, 0.55f), s * 0.014f, c, 2);
                // and a side thread or two along the cord
                for (int k = rng.Next(1, 3); k > 0; k--)
                {
                    int j = rng.Next(2, spine.Count - 2);
                    UFHypha(b, rng, spine[j], a + Range(rng, 0.8f, 1.4f) * (rng.NextDouble() < 0.5 ? -1f : 1f), s * Range(rng, 0.3f, 0.5f), s * 0.013f, c, 1);
                }
            }
        }

        static void UFHypha(Builder b, System.Random rng, Vector3 from, float a, float len, float r, Color c, int depth)
        {
            var pts = UFCrawl(rng, from, a, len, 4, 0.35f, Mathf.Max(from.y * 0.6f, r * 1.2f));
            UFTube(b, pts, r, r * 0.8f, c, c * 1.04f, 3, false);
            UFBead(b, pts[2] + Vector3.up * r, Vector3.up, r * 1.8f, r * 1.8f, c * 1.05f, 5, 3); // a knob
            if (depth <= 0) return;
            UFHypha(b, rng, pts[pts.Count - 1], a + Range(rng, 0.4f, 0.8f), len * 0.6f, r * 0.85f, c, depth - 1);
            UFHypha(b, rng, pts[pts.Count - 1], a - Range(rng, 0.4f, 0.8f), len * 0.6f, r * 0.85f, c, depth - 1);
        }

        // Phellinites (a Phellinus-like polypore in araucarian wood): a fallen conifer log carrying
        // thick, woody, hoof-shaped brackets, their tops dark and cracked in concentric ridges, a
        // rusty-brown growing margin and a flat brown pore surface beneath
        static void UFPhellinites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float a = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(a);
            float len = s * Range(rng, 2f, 2.6f), r = s * 0.3f;
            var p0 = root - along * len * 0.5f + Vector3.up * r * 0.85f;
            var p1 = root + along * len * 0.5f + Vector3.up * r * 0.75f;
            var bark = new Color(0.36f, 0.27f, 0.20f);
            UFTube(b, new[] { p0, Vector3.Lerp(p0, p1, 0.5f), p1 }, r, r * 0.9f, bark, bark * 0.9f, 12);
            UFLathe(b, p0, -along, Vector3.up, new[] { new Vector2(0f, 0f), new Vector2(0.7f, 0f), new Vector2(1f, 0f) }, r * 1.01f, 1f,
                    new[] { new Color(0.62f, 0.5f, 0.36f), new Color(0.55f, 0.43f, 0.3f), bark }, 12, 0f, Mathf.PI * 2f); // the cut end
            var side = Vector3.Cross(Vector3.up, along);
            int n = rng.Next(3, 6);
            for (int i = 0; i < n; i++)
            {
                float t = (i + Range(rng, 0.3f, 0.7f)) / n * 0.8f + 0.1f, sgn = rng.NextDouble() < 0.65 ? 1f : -1f;
                var axisP = Vector3.Lerp(p0, p1, t);
                float R = s * Range(rng, 0.42f, 0.58f);
                var at = axisP + side * sgn * r * 0.7f + Vector3.up * Range(rng, 0.05f, 0.45f) * r;
                UFHoof(b, rng, at, side * sgn, R, R * Range(rng, 0.6f, 0.8f), c);
                if (rng.NextDouble() < 0.4 && at.y - R * 0.6f > root.y + R * 0.25f) // a younger one stacked under it
                    UFHoof(b, rng, at - Vector3.up * R * 0.65f - side * sgn * R * 0.15f + along * R * Range(rng, -0.4f, 0.4f), side * sgn, R * 0.6f, R * 0.5f, c);
            }
        }

        static void UFHoof(Builder b, System.Random rng, Vector3 at, Vector3 outDir, float R, float H, Color c)
        {
            var prof = new[]
            {
                new Vector2(0f, 0f), new Vector2(0.55f, 0.01f), new Vector2(0.88f, 0.06f), new Vector2(1f, 0.17f), new Vector2(0.97f, 0.27f),
                new Vector2(0.86f, 0.33f), new Vector2(0.84f, 0.42f), new Vector2(0.72f, 0.48f), new Vector2(0.69f, 0.58f), new Vector2(0.55f, 0.66f),
                new Vector2(0.5f, 0.76f), new Vector2(0.32f, 0.86f), new Vector2(0f, 0.92f),
            };
            var pore   = new Color(0.45f, 0.30f, 0.17f);
            var margin = new Color(0.62f, 0.40f, 0.18f);
            var crust  = Shade(rng, c * 0.55f + new Color(0.06f, 0.06f, 0.06f), 0.06f);
            var cols = new Color[prof.Length];
            for (int j = 0; j < prof.Length; j++)
                cols[j] = j <= 2 ? pore : j == 3 ? margin : j == 4 ? Color.Lerp(margin, c, 0.5f) : (j % 2 == 0 ? crust : crust * 0.78f) * Mathf.Lerp(1f, 0.85f, j / (float)prof.Length);
            UFLathe(b, at - Vector3.up * H * 0.35f, Vector3.up, outDir, prof, R, H, cols, 12, -Mathf.PI * 0.55f, Mathf.PI * 0.55f, 1.15f);
        }

        // A lichen rosette: lobes radiating from a centre (lying on gy), forking `forks` times
        static List<(Vector3 p, Vector3 d, float w)> UFRosette(Builder b, System.Random rng, Vector3 at, float R, int lobes, float width, float curl,
                                                              Color top, Color under, int forks, float forkAngle, System.Func<Vector3, float> gy, float lift)
        {
            var tips = new List<(Vector3, Vector3, float)>();
            float a0 = Range(rng, 0f, 6.3f);
            float segLen = forks == 0 ? 1f : forks == 1 ? 0.62f : 0.45f;
            for (int i = 0; i < lobes; i++)
            {
                float a = a0 + Mathf.PI * 2f * i / lobes + Range(rng, -0.15f, 0.15f);
                float len = R * Range(rng, 0.75f, 1f) * segLen;
                UFLobe(b, rng, at + UFFlat(a) * R * 0.08f, UFFlat(a), len, R * width * 0.7f, R * width, curl, Shade(rng, top, 0.06f), under,
                       forks, forkAngle, gy, lift + (i % 2) * R * 0.01f, tips);
            }
            return tips;
        }

        // Xanthoria parietina: on a stone, bright orange-yellow leafy rosettes of short, broad,
        // crowded lobes with crinkled, upturned edges, the centre crowded with deeper orange
        // fruiting cups (apothecia) with paler rims
        static void UFXanthoria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float rx = s * Range(rng, 0.9f, 1.2f), rz = rx * Range(rng, 0.7f, 0.9f), ry = s * 0.45f;
            var gy = UFStone(b, root - Vector3.up * ry * 0.1f, rx, ry, rz, Shade(rng, UFStoneGrey, 0.06f), root.y);
            int n = rng.Next(1, 3);
            for (int i = 0; i < n; i++)
            {
                var at = root + (i == 0 ? Jitter(rng, s * 0.15f) : Jitter(rng, s * 0.55f));
                float R = s * (i == 0 ? Range(rng, 0.5f, 0.65f) : Range(rng, 0.28f, 0.38f));
                var yellow = Color.Lerp(c, new Color(0.95f, 0.8f, 0.2f), 0.3f);
                UFRosette(b, rng, at, R, rng.Next(13, 18), 0.22f, 0.5f, yellow, new Color(0.85f, 0.78f, 0.55f), 1, 0.45f, gy, s * 0.012f);
                int cups = rng.Next(9, 15);
                for (int k = 0; k < cups; k++)
                {
                    var p = at + UFFlat(Range(rng, 0f, 6.3f)) * R * Mathf.Sqrt((float)rng.NextDouble()) * 0.5f;
                    float cr = R * Range(rng, 0.09f, 0.15f);
                    p.y = gy(p) + s * 0.02f;
                    UFApothecium(b, p, cr, new Color(0.92f, 0.5f, 0.1f), Color.Lerp(c, new Color(1f, 0.85f, 0.3f), 0.4f));
                }
            }
        }

        // A little fruiting cup: a low dome-walled disc with a raised rim
        static void UFApothecium(Builder b, Vector3 at, float r, Color disc, Color rim)
        {
            var prof = new[] { new Vector2(0f, 0f), new Vector2(0.75f, 0.05f), new Vector2(1f, 0.35f), new Vector2(0.92f, 0.62f), new Vector2(0.78f, 0.5f), new Vector2(0f, 0.42f) };
            UFLathe(b, at, Vector3.up, Vector3.forward, prof, r, r * 0.9f, new[] { rim * 0.8f, rim * 0.85f, rim, rim, disc, disc * 0.95f }, 9, 0f, Mathf.PI * 2f);
        }

        // Ophiocordyceps unilateralis: a dead carpenter ant still clamped by its jaws to the vein of a
        // fallen leaf, legs splayed, white mycelium tufting from its joints, and one long, slender,
        // dark stalk rising from the back of its head, with a tan cushion of spore flasks (the
        // ascoma) out to one side part-way up
        static void UFOphiocordyceps(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            int n = rng.Next(1, 3);
            for (int i = 0; i < n; i++)
            {
                var at = root + (i == 0 ? Vector3.zero : Jitter(rng, s * 0.7f));
                float a = Range(rng, 0f, 6.3f);
                var dir = UFFlat(a);
                float L = s * Range(rng, 0.42f, 0.5f);
                // the leaf
                var leafCol = Shade(rng, new Color(0.50f, 0.36f, 0.20f), 0.1f);
                var gy = (System.Func<Vector3, float>)(p => root.y);
                UFLobe(b, rng, at - dir * L * 1.1f, dir, L * 2.6f, L * 0.55f, L * 0.55f, 0.12f, leafCol, leafCol * 0.8f, 0, 0f, gy, s * 0.004f, null, leaf: true, rows: 7);
                TubeG(b, at - dir * L * 1.1f + Vector3.up * s * 0.006f, at + dir * L * 1.5f + Vector3.up * s * 0.006f, L * 0.025f, L * 0.01f, leafCol * 0.8f, 3); // the midrib
                // the ant, jaws on the midrib, turned across it
                var antDir = UFTurn(dir, Range(rng, 1.2f, 1.9f) * (rng.NextDouble() < 0.5 ? -1f : 1f));
                var antAt = at - antDir * L * 0.32f + Vector3.up * s * 0.006f;
                UFAnt(b, rng, antAt, antDir, L);
                // the stalk from behind its head
                var foot = antAt + antDir * L * 0.2f + Vector3.up * L * 0.2f;
                var lean = (-antDir * 0.35f + Random3(rng) * 0.2f);
                var stalk = Spine(rng, foot, Vector3.up + lean, L * Range(rng, 1.8f, 2.3f), 7, Random3(rng) * 0.3f, 0.1f);
                UFTube(b, stalk, L * 0.035f, L * 0.02f, new Color(0.22f, 0.16f, 0.12f), Color.Lerp(c, Color.white, 0.25f), 6);
                var sd = Vector3.Cross(stalk[4] - stalk[3], Vector3.up).normalized * (rng.NextDouble() < 0.5 ? 1f : -1f);
                UFEllipsoid(b, stalk[3] + sd * L * 0.06f, (stalk[4] - stalk[3]).normalized, Vector3.Cross(sd, (stalk[4] - stalk[3]).normalized), sd,
                            L * 0.1f, L * 0.08f, L * 0.06f, Shade(rng, c, 0.05f), 8, 5); // the ascoma
            }
        }

        // A carpenter ant: head, thorax, waist node and big gaster, elbowed antennae, six legs
        static void UFAnt(Builder b, System.Random rng, Vector3 at, Vector3 fwd, float L)
        {
            var up = Vector3.up;
            var side = Vector3.Cross(up, fwd);
            var body = new Color(0.12f, 0.08f, 0.06f);
            var mould = new Color(0.86f, 0.82f, 0.72f);
            UFEllipsoid(b, at - fwd * 0.27f * L + up * 0.12f * L, fwd, side, up, 0.2f * L, 0.14f * L, 0.12f * L, body * 1.1f, 9, 5);   // gaster
            UFEllipsoid(b, at - fwd * 0.05f * L + up * 0.12f * L, fwd, side, up, 0.04f * L, 0.035f * L, 0.05f * L, body, 6, 3);      // petiole node
            UFEllipsoid(b, at + fwd * 0.08f * L + up * 0.13f * L, fwd, side, up, 0.13f * L, 0.06f * L, 0.065f * L, body, 8, 4);       // thorax
            var head = at + fwd * 0.3f * L + up * 0.12f * L;
            UFEllipsoid(b, head, fwd, side, up, 0.1f * L, 0.095f * L, 0.08f * L, body * 1.05f, 8, 5);
            for (int k = -1; k <= 1; k += 2)
            {
                var sk = side * k;
                TubeG(b, head + fwd * 0.08f * L + sk * 0.03f * L, head + fwd * 0.16f * L - sk * 0.01f * L - up * 0.04f * L, 0.018f * L, 0.008f * L, body, 4); // jaw
                var elbow = head + fwd * 0.12f * L + sk * 0.12f * L + up * 0.05f * L;
                TubeG(b, head + fwd * 0.06f * L + sk * 0.04f * L + up * 0.04f * L, elbow, 0.01f * L, 0.01f * L, body, 4);
                TubeG(b, elbow, elbow + fwd * 0.16f * L + sk * 0.08f * L - up * 0.08f * L, 0.01f * L, 0.012f * L, body, 4);
                for (int l = 0; l < 3; l++)
                {
                    float f = 0.13f - 0.07f * l;
                    var hip = at + fwd * f * L + sk * 0.04f * L + up * 0.1f * L;
                    var knee = hip + sk * 0.2f * L + fwd * (0.1f - 0.1f * l) * L + up * 0.1f * L;
                    var foot = knee + sk * 0.16f * L + fwd * (0.16f - 0.18f * l) * L - up * 0.2f * L;
                    TubeG(b, hip, knee, 0.016f * L, 0.013f * L, body, 4);
                    TubeG(b, knee, foot, 0.013f * L, 0.007f * L, body, 4);
                    if (rng.NextDouble() < 0.6) UFBead(b, knee, up, 0.03f * L, 0.03f * L, mould, 5, 3); // mycelium tuft at the joint
                }
            }
            UFBead(b, at + fwd * 0.18f * L + up * 0.15f * L, fwd, 0.05f * L, 0.035f * L, mould, 5, 3);
            UFBead(b, at - fwd * 0.08f * L + up * 0.14f * L, fwd, 0.04f * L, 0.03f * L, mould, 5, 3);
        }

        // Chaenothecopsis: a fallen conifer branch bleeding golden resin, and on the resin a crowd
        // of tiny black pin-like fruiting bodies: hair-thin stalks topped with round heads
        static void UFChaenothecopsis(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float a = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(a);
            float len = s * Range(rng, 1.6f, 2f), r = s * 0.2f;
            var p0 = root - along * len * 0.5f + Vector3.up * r * 0.85f;
            var p1 = root + along * len * 0.5f + Vector3.up * r * 0.8f;
            var bark = new Color(0.33f, 0.24f, 0.18f);
            UFTube(b, new[] { p0, Vector3.Lerp(p0, p1, 0.5f) + Vector3.up * r * 0.05f, p1 }, r, r * 0.85f, bark, bark * 0.9f, 10);
            var side = Vector3.Cross(Vector3.up, along);
            var resin = new Color(0.86f, 0.55f, 0.12f);
            var tops = new List<(Vector3 p, float r)>();
            // the resin: a run of glossy beads and drips down the side
            int blobs = rng.Next(4, 7);
            float t0 = Range(rng, 0.25f, 0.5f);
            for (int i = 0; i < blobs; i++)
            {
                float t = t0 + i * Range(rng, 0.05f, 0.08f);
                float ang = Range(rng, -0.6f, 0.9f); // 0 = top, + down the side
                var axisP = Vector3.Lerp(p0, p1, t);
                var outD = (Vector3.up * Mathf.Cos(ang) + side * Mathf.Sin(ang)).normalized;
                float br = s * Range(rng, 0.1f, 0.15f);
                var at = axisP + outD * (r * 0.95f);
                UFEllipsoid(b, at, along, Vector3.Cross(outD, along), outD, br * 1.2f, br, br * 0.55f, Shade(rng, resin, 0.08f), 9, 5, 0.15f);
                tops.Add((at + outD * br * 0.45f, br));
            }
            // a drip hanging down the flank
            var dripTop = Vector3.Lerp(p0, p1, t0 + 0.1f) + side * r;
            UFTube(b, new[] { dripTop, dripTop + side * r * 0.1f - Vector3.up * r * 0.5f, dripTop + side * r * 0.05f - Vector3.up * r * 0.85f }, s * 0.05f, s * 0.04f, resin, resin * 0.9f, 7);
            // the pins
            int pins = rng.Next(14, 22);
            for (int i = 0; i < pins; i++)
            {
                var (tp, tr) = tops[rng.Next(tops.Count)];
                var foot = tp + Jitter(rng, tr * 0.6f) - Vector3.up * tr * 0.1f;
                float h = s * Range(rng, 0.22f, 0.36f);
                var stalk = Spine(rng, foot, Vector3.up + Random3(rng) * 0.25f, h, 3, Random3(rng) * 0.3f, 0.1f);
                UFTube(b, stalk, s * 0.009f, s * 0.007f, c * 0.8f, c * 0.6f, 4, false);
                var top = stalk[stalk.Length - 1];
                UFBead(b, top + (top - stalk[2]).normalized * s * 0.015f, top - stalk[2], s * 0.026f, s * 0.035f, c * 0.45f, 7, 4);
            }
        }

        // Arcyria denudata: on a scrap of rotten wood, a dense crowd of short-stalked sporangia, each a
        // pink-red, cottony cylinder (the swollen capillitium net) above a small cup, some leaning
        static void UFArcyria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float a = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(a);
            float len = s * Range(rng, 1.3f, 1.7f), r = s * 0.17f;
            var p0 = root - along * len * 0.5f + Vector3.up * r * 0.7f;
            var p1 = root + along * len * 0.5f + Vector3.up * r * 0.7f;
            UFTube(b, new[] { p0, Vector3.Lerp(p0, p1, 0.5f), p1 }, r, r * 0.9f, UFRotWood, UFRotWood * 0.9f, 9);
            var side = Vector3.Cross(Vector3.up, along);
            var stem = new Color(0.45f, 0.18f, 0.16f);
            int groups = rng.Next(1, 3);
            for (int g = 0; g < groups; g++)
            {
                float tc = Range(rng, 0.25f, 0.75f);
                int n = rng.Next(14, 22);
                for (int i = 0; i < n; i++)
                {
                    float t = tc + Range(rng, -0.14f, 0.14f), ang = Range(rng, -0.7f, 0.7f);
                    var outD = (Vector3.up * Mathf.Cos(ang) + side * Mathf.Sin(ang)).normalized;
                    var foot = Vector3.Lerp(p0, p1, t) + outD * r * 0.95f;
                    var dir = (outD + Random3(rng) * 0.25f).normalized;
                    float st = s * Range(rng, 0.06f, 0.1f), hl = s * Range(rng, 0.17f, 0.27f), hr = s * Range(rng, 0.045f, 0.06f);
                    var cup = foot + dir * st;
                    TubeG(b, foot, cup, s * 0.01f, s * 0.008f, stem, 4);
                    UFLathe(b, cup - dir * hr * 0.2f, dir, Vector3.Cross(dir, side), new[] { new Vector2(0f, 0f), new Vector2(0.6f, 0.1f), new Vector2(1f, 0.55f) }, hr * 0.85f, hr * 0.5f,
                            new[] { stem, stem * 1.2f, c * 0.75f }, 6, 0f, Mathf.PI * 2f); // the cup (calyculus)
                    // the fluffy head, drooping a little if long
                    var bend = (dir + (Vector3.down + Random3(rng) * 0.5f) * (hl / s) * 1.2f).normalized;
                    var mid = cup + dir * hl * 0.45f;
                    var tip = mid + bend * hl * 0.5f;
                    var col = Shade(rng, c, 0.08f);
                    UFBead(b, mid, dir, hl * 0.42f, hr, col, 7, 4);
                    UFBead(b, (mid + tip) * 0.5f + Random3(rng) * hr * 0.15f, bend, hl * 0.32f, hr * 1.05f, col * 1.04f, 7, 4);
                }
            }
        }

        // Winfrenatia reticulata (Rhynie chert): a thin, flat crust of woven fungal threads whose top
        // is a net of low ridges round shallow pits, each pit holding a nest of round blue-green
        // cyanobacteria
        static void UFWinfrenatia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            int patches = rng.Next(1, 3);
            var cyan = new Color(0.16f, 0.36f, 0.30f);
            for (int pi = 0; pi < patches; pi++)
            {
                var at = root + (pi == 0 ? Vector3.zero : Jitter(rng, s * 0.8f));
                float R = s * (pi == 0 ? Range(rng, 0.7f, 0.85f) : Range(rng, 0.4f, 0.5f)), h = s * 0.06f;
                UFEllipsoid(b, at, Vector3.right, Vector3.forward, Vector3.up, R, R * Range(rng, 0.75f, 0.95f), h, Shade(rng, c * 0.85f, 0.05f), 14, 5, 0.3f);
                float cell = R * 0.24f;
                var ridge = Color.Lerp(c, Color.white, 0.15f);
                for (int i = -5; i <= 5; i++)
                    for (int j = -5; j <= 5; j++)
                    {
                        var cc = at + new Vector3((i + (j & 1) * 0.5f) * cell, 0f, j * cell * 0.866f);
                        float dx = (cc.x - at.x) / R, dz = (cc.z - at.z) / R, q = 1f - dx * dx - dz * dz / 0.8f;
                        if (q < 0.22f) continue;
                        float y = at.y + h * Mathf.Sqrt(q);
                        cc.y = y;
                        // three of the hexagon's sides (the other three belong to the neighbours)
                        for (int e = 0; e < 3; e++)
                        {
                            float a0 = e * Mathf.PI / 3f - Mathf.PI / 6f, a1 = a0 + Mathf.PI / 3f;
                            float rr = cell * 0.577f;
                            TubeG(b, cc + UFFlat(a0) * rr, cc + UFFlat(a1) * rr, cell * 0.08f, cell * 0.08f, Shade(rng, ridge, 0.05f), 4);
                        }
                        for (int k = rng.Next(2, 4); k > 0; k--)
                            UFBead(b, cc + Jitter(rng, cell * 0.18f) + Vector3.up * cell * 0.04f, Vector3.up, cell * 0.11f, cell * 0.13f, Shade(rng, cyan, 0.1f), 5, 3);
                    }
            }
        }

        // Daohugouthallus ciliiferus: a grey-green leafy lichen of narrow, repeatedly forking lobes,
        // their margins fringed with fine dark hairs (cilia), spread on a stone
        static void UFDaohugouthallus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float rx = s * Range(rng, 0.85f, 1.1f), rz = rx * Range(rng, 0.7f, 0.9f), ry = s * 0.28f;
            var gy = UFStone(b, root - Vector3.up * ry * 0.1f, rx, ry, rz, Shade(rng, UFStoneGrey * 0.95f, 0.06f), root.y);
            float R = s * Range(rng, 0.6f, 0.75f);
            var at = root + Jitter(rng, s * 0.12f);
            var tips = UFRosette(b, rng, at, R, rng.Next(8, 11), 0.1f, 0.35f, c, new Color(0.25f, 0.24f, 0.2f), 2, 0.4f, gy, s * 0.012f);
            var hair = new Color(0.18f, 0.17f, 0.14f);
            foreach (var (p, d, w) in tips)
            {
                var sd = Vector3.Cross(Vector3.up, d);
                for (int k = -1; k <= 1; k += 2)
                    for (int h = 0; h < 2; h++)
                    {
                        var foot = p - d * w * (0.5f + 1.4f * h) + sd * k * w * 0.8f;
                        foot.y = gy(foot) + s * 0.015f;
                        var tip = foot + (sd * k + d * 0.4f).normalized * w * 2.2f;
                        tip.y = gy(tip) + s * 0.005f;
                        TubeG(b, foot, tip, w * 0.11f, w * 0.05f, hair, 3);
                    }
            }
        }

        // Cosmochlaina (a nematophyte, Silurian-Devonian): leathery, brown, cuticle-like sheets lying
        // in irregular overlapping plates on bare soil, their torn and curled edges showing the mass
        // of fine tubes packed beneath the outer skin
        static void UFCosmochlaina(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var gy = (System.Func<Vector3, float>)(p => root.y);
            var tube = Color.Lerp(c, Color.white, 0.3f);
            // the main crust: a low, irregular plate of broad, overlapping lobes, darker brown
            var skin = c * 0.62f;
            UFRosette(b, rng, root, s * Range(rng, 0.65f, 0.8f), rng.Next(6, 9), 0.5f, 0.15f, skin, skin * 0.7f, 0, 0f, gy, s * 0.006f);
            int sheets = rng.Next(3, 5);
            for (int i = 0; i < sheets; i++)
            {
                float a = Range(rng, 0f, 6.3f);
                a = Mathf.PI * 2f * i / sheets + Range(rng, -0.4f, 0.4f); // fanned out, their torn ends past the plate's edge
                var start = root + UFFlat(a) * s * Range(rng, 0.05f, 0.25f);
                float len = s * Range(rng, 0.55f, 0.8f), w = s * Range(rng, 0.25f, 0.35f);
                var dir = UFFlat(a);
                var top = Shade(rng, c, 0.08f);
                UFLobe(b, rng, start, dir, len, w * 0.8f, w, Range(rng, 0.1f, 0.45f), top, top * 0.7f, 0, 0f, gy, s * (0.02f + 0.012f * i), null, rows: 5);
                // the torn end: a fringe of tubes poking out from under the skin
                var end = start + dir * len * 0.95f;
                var sd = Vector3.Cross(Vector3.up, dir);
                for (int k = 0; k < 9; k++)
                {
                    float x = -1f + 2f * k / 8f;
                    var foot = end + sd * x * w * 0.55f + Vector3.up * s * (0.016f + 0.012f * i);
                    var tip = foot + (dir + sd * x * 0.3f + Random3(rng) * 0.15f).normalized * s * Range(rng, 0.08f, 0.16f);
                    tip.y = Mathf.Max(tip.y, root.y + s * 0.01f);
                    TubeG(b, foot, tip, s * 0.018f, s * 0.016f, Shade(rng, tube, 0.06f), 4);
                }
            }
            for (int k = rng.Next(4, 8); k > 0; k--) // loose tubes lying about
            {
                var p = root + Jitter(rng, s * 0.9f) + Vector3.up * s * 0.01f;
                var d = UFFlat(Range(rng, 0f, 6.3f));
                TubeG(b, p, p + d * s * Range(rng, 0.12f, 0.25f), s * 0.016f, s * 0.016f, tube, 4);
            }
        }

        // Palaeoglomus grayi (Ordovician, a glomeromycete like living Glomus): microscopic, drawn
        // enlarged: loose clusters of big round, glossy amber spores, each borne on the end of a
        // thread, and a few lumpy vesicles, on a net of pale, unwalled, branching hyphae that runs
        // out to a little liverwort-like thallus of the first land plants
        static void UFPalaeoglomus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var gy = (System.Func<Vector3, float>)(p => root.y);
            // the early land plant it fed: a small, forking green thallus
            float pa = Range(rng, 0f, 6.3f);
            var plantAt = root + UFFlat(pa) * s * Range(rng, 0.6f, 0.75f);
            var thallus = new Color(0.30f, 0.42f, 0.20f);
            UFRosette(b, rng, plantAt, s * Range(rng, 0.26f, 0.32f), rng.Next(4, 6), 0.28f, 0.25f, thallus, thallus * 0.7f, 1, 0.38f, gy, s * 0.006f);
            var spore = Color.Lerp(c, new Color(0.78f, 0.52f, 0.22f), 0.75f);
            int clusters = rng.Next(2, 4);
            for (int k = 0; k < clusters; k++)
            {
                float a = pa + Mathf.PI + Range(rng, -1.3f, 1.3f);
                var at = root + UFFlat(a) * s * Range(rng, 0.3f, 0.8f);
                // the hypha from the plant to the cluster, branching on the way
                var path = UFCrawl(rng, plantAt, Mathf.Atan2(at.z - plantAt.z, at.x - plantAt.x), (at - plantAt).magnitude, 6, 0.25f, s * 0.018f);
                UFTube(b, path, s * 0.014f, s * 0.012f, c * 0.95f, c, 4, false);
                for (int j = 1; j < path.Count - 1; j += 2)
                    UFTube(b, UFCrawl(rng, path[j], a + Range(rng, 0.6f, 1.2f) * (rng.NextDouble() < 0.5 ? -1f : 1f), s * Range(rng, 0.15f, 0.3f), 3, 0.4f, s * 0.016f),
                           s * 0.011f, s * 0.008f, c, c, 3, false);
                int n = rng.Next(4, 9);
                for (int i = 0; i < n; i++)
                {
                    float r = s * Range(rng, 0.06f, 0.11f);
                    var sp = path[path.Count - 1] + Jitter(rng, s * 0.26f);
                    sp.y = root.y + r * 0.95f;
                    // its own short stalk thread (the subtending hypha) back to the main one
                    var from = path[path.Count - 1 - rng.Next(0, 3)];
                    var mid = Vector3.Lerp(from, sp, 0.5f) + Jitter(rng, s * 0.04f); mid.y = s * 0.016f;
                    var foot = sp + (new Vector3(from.x - sp.x, 0f, from.z - sp.z)).normalized * r * 0.9f; foot.y = r * 0.5f;
                    UFTube(b, new[] { from, mid, foot }, s * 0.01f, s * 0.016f, c, c, 4, false);
                    var col = Shade(rng, spore, 0.1f);
                    UFEllipsoid(b, sp, Vector3.right, Vector3.forward, Vector3.up, r, r * Range(rng, 0.88f, 1f), r * 0.95f, col, 11, 7, 0.35f);
                }
                // an irregular vesicle or two along the thread
                for (int v = rng.Next(0, 3); v > 0; v--)
                {
                    var vp = path[rng.Next(1, path.Count - 1)];
                    float vr = s * Range(rng, 0.035f, 0.05f);
                    AddBlob(b, rng, vp + Vector3.up * vr * 0.6f, vr, 0.8f, 1, Color.Lerp(c, spore, 0.4f));
                }
            }
        }

        // Paleoophiocordyceps coccophagus (Burmese amber): a dead male scale insect, a tiny gnat-like
        // insect with one pair of milky wings, long antennae and two long waxy tail threads, lying on
        // a scrap of leaf litter, with two long, slender, whip-like tan fruiting stalks rising and
        // arching from its head, their upper parts roughened where the spores formed
        static void UFPaleoophiocordyceps(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            int n = rng.Next(1, 3);
            var gy = (System.Func<Vector3, float>)(p => root.y);
            for (int i = 0; i < n; i++)
            {
                var at = root + (i == 0 ? Vector3.zero : Jitter(rng, s * 0.75f));
                var fwd = UFFlat(Range(rng, 0f, 6.3f));
                float L = s * (i == 0 ? Range(rng, 1.4f, 1.6f) : Range(rng, 0.85f, 1f));
                // the leaf scrap it lies on
                var leafCol = Shade(rng, new Color(0.47f, 0.35f, 0.21f), 0.1f);
                var ld = UFTurn(fwd, Range(rng, -0.8f, 0.8f));
                UFLobe(b, rng, at - ld * L * 1.2f, ld, L * 2.6f, L * 0.7f, L * 0.7f, 0.1f, leafCol, leafCol * 0.8f, 0, 0f, gy, s * 0.004f, null, leaf: true, rows: 6);
                var head = UFScaleInsect(b, rng, at + Vector3.up * s * 0.008f, fwd, L);
                // the two whip-like stalks from the head
                for (int k = 0; k < 2; k++)
                {
                    var sd = Vector3.Cross(Vector3.up, fwd) * (k == 0 ? 1f : -1f);
                    var dir = (Vector3.up * 0.8f + fwd * 0.45f + sd * Range(rng, 0.15f, 0.4f)).normalized;
                    float h = L * Range(rng, 2.2f, 3f);
                    var stalk = Spine(rng, head + sd * L * 0.03f + Vector3.up * L * 0.04f, dir, h, 9, (fwd * 0.6f + sd * 0.4f) * Range(rng, 0.3f, 0.6f), 0.08f);
                    UFTube(b, stalk, L * 0.05f, L * 0.018f, Color.Lerp(c, new Color(0.35f, 0.25f, 0.15f), 0.4f), Color.Lerp(c, Color.white, 0.15f), 5);
                    for (int j = 4; j < stalk.Length - 1; j++) // the fertile upper part: little spore tufts
                        UFBead(b, stalk[j] + Random3(rng) * L * 0.012f, stalk[j + 1] - stalk[j], L * 0.06f, L * 0.036f * Mathf.Lerp(1.1f, 0.6f, (j - 4f) / (stalk.Length - 5f)), Shade(rng, Color.Lerp(c, Color.white, 0.3f), 0.06f), 5, 3);
                }
            }
        }

        // A male scale insect lying on its belly: slim body, round head with long antennae, one pair
        // of milky wings, two long white tail threads; returns the head centre
        static Vector3 UFScaleInsect(Builder b, System.Random rng, Vector3 at, Vector3 fwd, float L)
        {
            var up = Vector3.up;
            var side = Vector3.Cross(up, fwd);
            var body = new Color(0.45f, 0.20f, 0.14f);
            var wing = new Color(0.86f, 0.86f, 0.84f);
            var gy = (System.Func<Vector3, float>)(p => at.y);
            UFEllipsoid(b, at - fwd * 0.18f * L + up * 0.07f * L, fwd, side, up, 0.24f * L, 0.08f * L, 0.065f * L, body, 9, 5);          // abdomen
            UFEllipsoid(b, at + fwd * 0.1f * L + up * 0.08f * L, fwd, side, up, 0.11f * L, 0.085f * L, 0.08f * L, body * 0.85f, 8, 5);    // thorax
            var head = at + fwd * 0.24f * L + up * 0.07f * L;
            UFEllipsoid(b, head, fwd, side, up, 0.06f * L, 0.065f * L, 0.055f * L, body * 0.9f, 8, 4);
            for (int k = -1; k <= 1; k += 2)
            {
                var sk = side * k;
                // the wing, lying flat and splayed back
                UFLobe(b, rng, at + fwd * 0.12f * L + sk * 0.03f * L, (sk * 0.3f - fwd * 0.9f).normalized, 0.72f * L, 0.18f * L, 0.24f * L, 0.05f,
                       wing, wing * 0.9f, 0, 0f, gy, 0.11f * L, null, leaf: true, rows: 5);
                // antenna (long, beaded) and tail thread
                TubeG(b, head + fwd * 0.04f * L + sk * 0.02f * L, head + fwd * 0.3f * L + sk * 0.18f * L - up * 0.04f * L, 0.01f * L, 0.007f * L, body, 3);
                TubeG(b, head + fwd * 0.3f * L + sk * 0.18f * L - up * 0.04f * L, head + fwd * 0.5f * L + sk * 0.32f * L - up * 0.06f * L, 0.007f * L, 0.005f * L, body, 3);
                TubeG(b, at - fwd * 0.4f * L + sk * 0.01f * L + up * 0.05f * L, at - fwd * 1.05f * L + sk * 0.14f * L + up * 0.01f * L, 0.012f * L, 0.006f * L, new Color(0.92f, 0.92f, 0.9f), 3);
                for (int l = 0; l < 3; l++) // legs
                {
                    var hip = at + fwd * (0.14f - 0.07f * l) * L + sk * 0.04f * L + up * 0.06f * L;
                    var foot = hip + sk * 0.2f * L + fwd * (0.1f - 0.1f * l) * L - up * 0.06f * L;
                    TubeG(b, hip, foot, 0.012f * L, 0.007f * L, body, 3);
                }
            }
            return head;
        }

        // Honeggeriella complexa (Early Cretaceous): a layered (heteromerous) leafy lichen, drawn as
        // the closest living look-alike, a Parmelia-like foliose thallus: on a stone, grey-green
        // rosettes of broad, rounded, overlapping lobes, their upturned edges showing the pale core
        // and the white underside beneath the green skin. No fruiting bodies are known.
        static void UFHoneggeriella(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float rx = s * Range(rng, 0.95f, 1.2f), rz = rx * Range(rng, 0.7f, 0.9f), ry = s * 0.32f;
            var gy = UFStone(b, root - Vector3.up * ry * 0.1f, rx, ry, rz, Shade(rng, UFStoneGrey * 0.92f, 0.06f), root.y);
            var under = new Color(0.86f, 0.85f, 0.80f);
            c = Color.Lerp(c, new Color(0.62f, 0.70f, 0.64f), 0.4f); // greyer, as living Parmelia-type thalli
            int n = rng.Next(1, 3);
            for (int i = 0; i < n; i++)
            {
                var at = root + (i == 0 ? Jitter(rng, s * 0.12f) : Jitter(rng, s * 0.6f));
                float R = s * (i == 0 ? Range(rng, 0.75f, 0.9f) : Range(rng, 0.32f, 0.42f));
                // the outer ring of broad lobes, then a second, younger layer lying over the centre
                UFRosette(b, rng, at, R, rng.Next(9, 12), 0.26f, 0.45f, Shade(rng, c, 0.05f), under, 1, 0.42f, gy, s * 0.01f);
                UFRosette(b, rng, at, R * 0.55f, rng.Next(6, 8), 0.3f, 0.5f, Shade(rng, c * 1.05f, 0.05f), under, 0, 0f, gy, s * 0.03f);
            }
        }

        // Gondwanagaricites magnificus (Crato Formation): a small, slender, long-stemmed gilled
        // mushroom (holotype cap 10 mm across on a 34 mm stem): a few in a loose troop, each a thin,
        // slightly wavy stem with a little swollen foot and a low convex cap with a soft umbo,
        // radiating gills beneath
        static void UFGondwanagaricites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            int n = rng.Next(2, 5);
            var stemCol = Color.Lerp(c, new Color(0.92f, 0.86f, 0.74f), 0.55f);
            var gill = Color.Lerp(c, new Color(0.9f, 0.82f, 0.68f), 0.4f);
            var capProf = new[]
            {
                new Vector2(0.06f, 0.30f), new Vector2(0.55f, 0.24f), new Vector2(0.9f, 0.12f), new Vector2(1f, 0.04f), new Vector2(0.98f, 0.18f),
                new Vector2(0.85f, 0.42f), new Vector2(0.6f, 0.62f), new Vector2(0.3f, 0.78f), new Vector2(0.12f, 0.88f), new Vector2(0f, 0.9f),
            };
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Vector3.zero : Jitter(rng, s * 0.55f));
                float H = s * (i == 0 ? Range(rng, 1.1f, 1.3f) : Range(rng, 0.6f, 1.15f));
                float R = H * Range(rng, 0.27f, 0.32f), sr = H * Range(rng, 0.065f, 0.08f); // holotype: stipe ~6 x 34 mm, cap ~20 mm wide (Heads et al. 2017 fig.)
                var stem = Spine(rng, foot, Vector3.up + Random3(rng) * 0.12f, H, 7, Random3(rng) * 0.15f, 0.04f);
                var rad = new List<float>();
                for (int k = 0; k < stem.Length; k++) rad.Add(sr * (k == 0 ? 1.3f : k == 1 ? 1.08f : 1f - 0.12f * k / stem.Length));
                SmoothTube(b, new List<Vector3>(stem), rad, Gradient(stemCol * 0.8f, stemCol, stem.Length), false, 6);
                var top = stem[stem.Length - 1];
                var axis = (top - stem[stem.Length - 3]).normalized;
                var cap = Shade(rng, c, 0.08f);
                var cols = new Color[capProf.Length];
                for (int j = 0; j < cols.Length; j++) cols[j] = j < 3 ? gill * 0.8f : j == 3 ? cap * 0.85f : Color.Lerp(cap, cap * 0.75f, (j - 4f) / 5f);
                var capAt = top - axis * R * 0.25f;
                UFLathe(b, capAt, axis, Vector3.Cross(axis, Vector3.right), capProf, R, R * 0.75f, cols, 14, 0f, Mathf.PI * 2f);
                // the gills: thin radiating blades under the cap
                var u = Vector3.Cross(axis, Vector3.right).normalized; var v = Vector3.Cross(axis, u);
                for (int g = 0; g < 14; g++)
                {
                    float a = g * Mathf.PI * 2f / 14f + 0.11f;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    TubeG(b, capAt + axis * R * 0.2f + d * R * 0.12f, capAt + axis * R * 0.06f + d * R * 0.9f, R * 0.05f, R * 0.03f, gill * 0.7f, 3);
                }
            }
        }

        // Prototaxites (Silurian-Devonian nematophyte): a giant unbranched trunk of packed tubes, up
        // to 8 m tall and ~1 m wide (height 5.5-8 x its width), standing on a flared, rooted foot
        // whose root-like strands spread into the soil, tapering slightly to a blunt, rounded top.
        // Its outside is fibrous, streaked lengthwise (the tubes run along it) and split by long
        // fissures; the growth rings show only inside. A forked trunk is rare.
        static void UFPrototaxites(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            h *= Range(rng, 0.8f, 1.1f);
            float r = h * Range(rng, 0.07f, 0.09f), a = Range(rng, 0f, Mathf.PI * 2f);
            var lean = UFFlat(a) * Range(rng, 0.02f, 0.08f);
            UFNemaTrunk(b, rng, root - Vector3.up * 0.01f * h, h, r, lean, c, true);
            if (rng.NextDouble() < 0.1)
            {
                float a2 = a + Range(rng, 2f, 4.3f);
                var out2 = UFFlat(a2);
                UFNemaTrunk(b, rng, root + out2 * r * 0.6f + Vector3.up * h * Range(rng, 0.15f, 0.3f),
                            h * Range(rng, 0.35f, 0.5f), r * Range(rng, 0.5f, 0.65f), out2 * Range(rng, 0.25f, 0.35f), c, false);
            }
            // the rooted base: root-like strands flaring from the foot and diving into the soil
            var dark = c * 0.55f;
            int roots = rng.Next(5, 8);
            for (int k = 0; k < roots; k++)
            {
                var d = UFFlat(a + Mathf.PI * 2f * k / roots + Range(rng, -0.3f, 0.3f));
                float len = r * Range(rng, 0.9f, 1.5f);
                var sd = UFTurn(d, 1.57f) * Range(rng, -0.25f, 0.25f);
                var p0 = root + d * r * 0.7f + Vector3.up * r * Range(rng, 0.7f, 1f);
                var p1 = root + (d + sd * 0.5f) * (r + len * 0.35f) + Vector3.up * r * 0.3f;
                var p2 = root + (d + sd) * (r + len * 0.75f) + Vector3.up * r * 0.05f;
                var p3 = root + (d + sd * 1.3f) * (r + len) - Vector3.up * r * 0.15f;
                var rp = new List<Vector3> { p0, p1, p2, p3 };
                SmoothTube(b, rp, new List<float> { r * 0.42f, r * 0.3f, r * 0.17f, r * 0.06f }, Gradient(Color.Lerp(c, dark, 0.3f), dark, 4), true, 6);
            }
        }

        // One nematophyte trunk (cf. FungalTrunk in UnderFlora.cs, but streaked lengthwise rather
        // than banded): rings of shared vertices closed by a dome
        static void UFNemaTrunk(Builder b, System.Random rng, Vector3 foot, float h, float r, Vector3 lean, Color c, bool bulb)
        {
            const int sides = 14, body = 14, dome = 3;
            int rings = body + dome;
            float ph = Range(rng, 0f, 6.3f), taper = Range(rng, 0.65f, 0.85f), twist = Range(rng, -0.15f, 0.15f);
            int nf = rng.Next(3, 6);
            var fa = new float[nf]; var f0 = new float[nf]; var f1 = new float[nf]; var fd = new float[nf];
            for (int k = 0; k < nf; k++)
            {
                fa[k] = Range(rng, 0f, Mathf.PI * 2f); f0[k] = Range(rng, 0f, 0.5f);
                f1[k] = Mathf.Min(0.97f, f0[k] + Range(rng, 0.3f, 0.6f)); fd[k] = Range(rng, 0.12f, 0.22f);
            }
            // lengthwise streaks: a tone per column, and a slow weathering change up the trunk
            var streak = new float[sides];
            for (int j = 0; j < sides; j++) streak[j] = Range(rng, -0.5f, 0.5f) + 0.25f * Mathf.Sin(j * 2.1f + ph);
            var pale = Color.Lerp(c, Color.white, 0.22f);
            var dark = c * 0.62f;
            float topR = r * taper;
            Vector3 Axis(float t) => foot + Vector3.up * h * t + lean * h * t * t
                                   + new Vector3(Mathf.Sin(ph + t * 4f), 0f, Mathf.Cos(ph * 1.3f + t * 3f)) * r * 0.12f * t;
            var P = new Vector3[rings, sides];
            var C = new Color[rings, sides];
            var centre = new Vector3[rings];
            for (int k = 0; k < rings; k++)
            {
                float t, rad;
                Vector3 ax;
                if (k < body)
                {
                    t = k / (body - 1f);
                    t = t * t * 0.35f + t * 0.65f; // closer rings low down, where the foot flares
                    rad = r * Mathf.Lerp(1f, taper, t) * (bulb ? 1f + 0.4f * Mathf.Exp(-t * 14f) : 1f + 0.1f * Mathf.Exp(-t * 11f));
                    ax = Axis(t);
                }
                else
                {
                    float q = (k - body + 1f) / (dome + 0.6f) * Mathf.PI * 0.5f;
                    t = 1f;
                    rad = topR * Mathf.Cos(q);
                    ax = Axis(1f) + Vector3.up * topR * 0.7f * Mathf.Sin(q);
                }
                centre[k] = ax;
                float weather = 0.5f + 0.25f * Mathf.Sin(t * 3.1f + ph);
                for (int j = 0; j < sides; j++)
                {
                    float an = j * Mathf.PI * 2f / sides + twist * t;
                    float dip = 0f;
                    for (int f = 0; f < nf; f++)
                    {
                        if (k >= body || t < f0[f] || t > f1[f]) continue;
                        float d = Mathf.Abs(Mathf.DeltaAngle(an * Mathf.Rad2Deg, fa[f] * Mathf.Rad2Deg)) * Mathf.Deg2Rad;
                        float along = Mathf.Sin((t - f0[f]) / (f1[f] - f0[f]) * Mathf.PI);
                        dip = Mathf.Max(dip, fd[f] * along * Mathf.Clamp01(1f - d / 0.36f));
                    }
                    float rr = rad * (1f - dip) * (1f + 0.06f * streak[j]) * (k < rings - 1 ? Range(rng, 0.985f, 1.015f) : 1f);
                    P[k, j] = ax + UFFlat(an) * rr;
                    var col = Color.Lerp(dark, pale, Mathf.Clamp01(weather + streak[j]));
                    if (t < 0.08f) col = Color.Lerp(col, dark * 0.7f, 0.5f); // soil-stained foot
                    C[k, j] = Color.Lerp(col, dark * 0.4f, dip * 5f);
                }
            }
            var idx = new int[rings, sides];
            for (int k = 0; k < rings; k++)
                for (int j = 0; j < sides; j++)
                {
                    var around = P[k, (j + 1) % sides] - P[k, (j + sides - 1) % sides];
                    var upward = P[Mathf.Min(k + 1, rings - 1), j] - P[Mathf.Max(k - 1, 0), j];
                    var n = Vector3.Cross(upward, around).normalized;
                    if (Vector3.Dot(n, P[k, j] - centre[k]) < 0f) n = -n;
                    idx[k, j] = b.AddVertex(P[k, j], n, C[k, j]);
                }
            for (int k = 0; k < rings - 1; k++)
                for (int j = 0; j < sides; j++)
                {
                    int j1 = (j + 1) % sides;
                    var inside = (centre[k] + centre[k + 1]) * 0.5f;
                    b.AddSharedTri(idx[k, j], idx[k, j1], idx[k + 1, j1], inside);
                    b.AddSharedTri(idx[k, j], idx[k + 1, j1], idx[k + 1, j], inside);
                }
            var apex = b.AddVertex(centre[rings - 1] + Vector3.up * topR * 0.04f, Vector3.up, Color.Lerp(pale, c, 0.4f));
            for (int j = 0; j < sides; j++)
                b.AddSharedTri(idx[rings - 1, j], idx[rings - 1, (j + 1) % sides], apex, centre[rings - 1] - Vector3.up * topR);
        }

        // Nematasketum (a nematophyte, Prototaxites' small ally): known only from fragments of
        // rind-covered axes of packed tubes that look like the cords (rhizomorphs) of living fungi.
        // Drawn as stout, forking, buff cords arching over the soil, one or two stubby axes standing
        // up, and broken ends showing the pale bundle of tubes inside the darker rind
        static void UFNematasketum(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var rind = Color.Lerp(c, new Color(0.35f, 0.28f, 0.2f), 0.25f);
            var tube = Color.Lerp(c, Color.white, 0.3f);
            int cords = rng.Next(3, 5);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < cords; i++)
            {
                float a = a0 + Mathf.PI * 2f * i / cords + Range(rng, -0.4f, 0.4f);
                float r = s * Range(rng, 0.06f, 0.085f);
                var pts = UFCrawl(rng, root + UFFlat(a) * s * 0.1f, a, s * Range(rng, 0.8f, 1.2f), 7, 0.3f, r * 0.8f);
                for (int j = 2; j < pts.Count - 1; j += 3) pts[j] += Vector3.up * r * Range(rng, 0.5f, 1.4f); // arching over the soil
                UFTube(b, pts, r, r * 0.75f, Shade(rng, rind, 0.06f), rind * 1.1f, 7, false);
                UFTubeEnd(b, rng, pts[pts.Count - 1], (pts[pts.Count - 1] - pts[pts.Count - 2]).normalized, r * 0.75f, rind, tube);
                // a fork
                if (rng.NextDouble() < 0.7)
                {
                    var at = pts[rng.Next(2, 4)];
                    float a2 = a + Range(rng, 0.5f, 0.9f) * (rng.NextDouble() < 0.5 ? -1f : 1f);
                    var br = UFCrawl(rng, at, a2, s * Range(rng, 0.4f, 0.6f), 4, 0.3f, r * 0.6f);
                    br[0] = at;
                    UFTube(b, br, r * 0.7f, r * 0.5f, rind, rind * 1.1f, 6, false);
                    UFTubeEnd(b, rng, br[br.Count - 1], (br[br.Count - 1] - br[br.Count - 2]).normalized, r * 0.5f, rind, tube);
                }
            }
            // stubby upright axes
            for (int k = rng.Next(1, 3); k > 0; k--)
            {
                var foot = root + Jitter(rng, s * 0.25f);
                float h = s * Range(rng, 0.5f, 0.8f), r = s * Range(rng, 0.09f, 0.12f);
                var ax = Spine(rng, foot - Vector3.up * r * 0.3f, Vector3.up + Random3(rng) * 0.25f, h, 4, Random3(rng) * 0.2f, 0.05f);
                UFTube(b, ax, r * 1.25f, r, rind * 0.9f, rind * 1.08f, 8, false);
                UFTubeEnd(b, rng, ax[ax.Length - 1], (ax[ax.Length - 1] - ax[ax.Length - 2]).normalized, r, rind, tube);
            }
        }

        // A broken end of a tubular axis: the rind's rim round a pale face with tube ends standing out
        static void UFTubeEnd(Builder b, System.Random rng, Vector3 at, Vector3 dir, float r, Color rind, Color tube)
        {
            UFLathe(b, at, dir, Vector3.Cross(dir, Mathf.Abs(dir.y) < 0.9f ? Vector3.up : Vector3.right),
                    new[] { new Vector2(1f, 0f), new Vector2(0.98f, 0.12f), new Vector2(0.8f, 0.14f), new Vector2(0f, 0.1f) }, r, r,
                    new[] { rind, rind * 1.1f, tube * 0.9f, tube }, 8, 0f, Mathf.PI * 2f);
            var u = Vector3.Cross(dir, Mathf.Abs(dir.y) < 0.9f ? Vector3.up : Vector3.right).normalized; var v = Vector3.Cross(dir, u);
            for (int k = 0; k < 6; k++)
            {
                float an = Range(rng, 0f, 6.3f), rr = r * Mathf.Sqrt((float)rng.NextDouble()) * 0.7f;
                var p = at + dir * r * 0.1f + (u * Mathf.Cos(an) + v * Mathf.Sin(an)) * rr;
                TubeG(b, p, p + (dir + Random3(rng) * 0.3f).normalized * r * Range(rng, 0.3f, 0.7f), r * 0.1f, r * 0.08f, Shade(rng, tube, 0.06f), 3);
            }
        }

        // A septate hypha with clamp connections (the basidiomycete mark), hugely enlarged: a thread
        // through `pts`, a cross-wall ridge every `every` points, and beside each one a little
        // hooked loop bridging it on the outside
        static void UFClampHypha(Builder b, System.Random rng, IList<Vector3> pts, float r, Color c, int every = 2)
        {
            UFTube(b, pts, r, r * 0.9f, c * 0.95f, c, 6, false);
            var wall = c * 0.78f;
            for (int j = 1; j < pts.Count - 1; j++)
            {
                if (j % every != 0) continue;
                var d = (pts[j + 1] - pts[j - 1]).normalized;
                UFBead(b, pts[j], d, r * 0.35f, r * 1.18f, wall, 7, 3); // the septum ridge
                var side = Vector3.Cross(d, Vector3.up).normalized;
                if (side.sqrMagnitude < 0.5f) side = Vector3.right;
                side = Quaternion.AngleAxis(Range(rng, -50f, 50f), d) * side;
                float L = (pts[j + 1] - pts[j - 1]).magnitude * 0.3f;
                var a = pts[j] - d * L + side * r * 0.7f;
                var m = pts[j] + side * r * 2.6f;
                var z = pts[j] + d * L + side * r * 0.7f;
                UFTube(b, new[] { a, Vector3.Lerp(a, m, 0.6f) + side * r * 0.2f, m, z }, r * 0.45f, r * 0.35f, c * 1.03f, c, 5);
            }
        }

        // Palaeofibulus antarctica (Middle Triassic Fremouw peat): clamped hyphae, drawn enlarged,
        // spreading over and through a rotting, brown seed-fern leaf (a forked Dicroidium frond) in
        // a crumb of peat
        static void UFPalaeofibulus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var gy = (System.Func<Vector3, float>)(p => root.y);
            var peat = new Color(0.36f, 0.26f, 0.17f);
            UFEllipsoid(b, root + Vector3.up * s * 0.02f, Vector3.right, Vector3.forward, Vector3.up, s * 0.9f, s * 0.75f, s * 0.05f, peat, 12, 4, 0.2f);
            // the rotting frond: a forked rachis with small leaflets
            float fa = Range(rng, 0f, 6.3f);
            var fd = UFFlat(fa);
            var leaf = new Color(0.62f, 0.50f, 0.24f);
            var fork = root - fd * s * 0.55f + Vector3.up * s * 0.07f;
            for (int k = -1; k <= 1; k += 2)
            {
                var dir = UFTurn(fd, k * 0.35f);
                var end = fork + dir * s * 1.0f;
                TubeG(b, fork, end, s * 0.025f, s * 0.018f, leaf * 0.8f, 4);
                for (int l = 1; l <= 6; l++)
                {
                    var at = Vector3.Lerp(fork, end, l / 7f);
                    for (int q = -1; q <= 1; q += 2)
                        UFLobe(b, rng, at, UFTurn(dir, q * 1.1f), s * 0.2f, s * 0.07f, s * 0.07f, 0.1f, Shade(rng, leaf, 0.1f), leaf * 0.7f, 0, 0f, gy, s * 0.07f, null, leaf: true, rows: 4);
                }
            }
            // the hyphae
            int n = rng.Next(4, 7);
            for (int i = 0; i < n; i++)
            {
                float a = Range(rng, 0f, 6.3f);
                var pts = UFCrawl(rng, root + Jitter(rng, s * 0.4f), a, s * Range(rng, 0.7f, 1.1f), 8, 0.35f, s * 0.1f);
                for (int j = 0; j < pts.Count; j++) pts[j] += Vector3.up * s * 0.03f * Mathf.Sin(j * 1.3f + i);
                UFClampHypha(b, rng, pts, s * 0.024f, c);
            }
        }

        // Palaeancistrus martinii (Late Carboniferous coal balls): clamped hyphae, drawn enlarged,
        // threading in and out of a broken fern stalk (a zygopterid petiole, its dark H-shaped
        // strand showing at the cut end) lying in the coal-swamp peat
        static void UFPalaeancistrus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float a = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(a);
            var side = Vector3.Cross(Vector3.up, along);
            float len = s * Range(rng, 1.6f, 2f), r = s * 0.17f;
            var p0 = root - along * len * 0.5f + Vector3.up * r * 0.9f;
            var p1 = root + along * len * 0.5f + Vector3.up * r * 0.85f;
            var stalk = new Color(0.40f, 0.30f, 0.18f);
            UFTube(b, new[] { p0, Vector3.Lerp(p0, p1, 0.5f) + Vector3.up * r * 0.05f, p1 }, r, r * 0.92f, stalk, stalk * 0.9f, 10);
            // the cut end: pale ground tissue, dark H-shaped vascular strand
            UFLathe(b, p0, -along, Vector3.up, new[] { new Vector2(0f, 0f), new Vector2(0.75f, 0f), new Vector2(1f, 0f) }, r * 1.01f, 1f,
                    new[] { new Color(0.62f, 0.52f, 0.36f), new Color(0.58f, 0.48f, 0.33f), stalk }, 10, 0f, Mathf.PI * 2f);
            var xy = new Color(0.18f, 0.12f, 0.08f);
            var face = p0 - along * r * 0.02f;
            TubeG(b, face + side * r * 0.45f + Vector3.up * r * 0.4f, face + side * r * 0.45f - Vector3.up * r * 0.4f, r * 0.09f, r * 0.09f, xy, 4);
            TubeG(b, face - side * r * 0.45f + Vector3.up * r * 0.4f, face - side * r * 0.45f - Vector3.up * r * 0.4f, r * 0.09f, r * 0.09f, xy, 4);
            TubeG(b, face + side * r * 0.45f, face - side * r * 0.45f, r * 0.08f, r * 0.08f, xy, 4);
            // hyphae: wrapping over the stalk and out across the peat
            int n = rng.Next(4, 7);
            for (int i = 0; i < n; i++)
            {
                float t = Range(rng, 0.15f, 0.85f), sg = rng.NextDouble() < 0.5 ? -1f : 1f;
                var axisP = Vector3.Lerp(p0, p1, t);
                var pts = new List<Vector3>();
                // over the top of the stalk, then down its flank and away over the ground
                for (int k = 0; k <= 4; k++)
                {
                    float ang = Mathf.Lerp(-1.2f, 1.4f, k / 4f) * sg;
                    pts.Add(axisP + along * (k - 2) * s * 0.06f + (Vector3.up * Mathf.Cos(ang) + side * Mathf.Sin(ang)) * r * 1.08f);
                }
                var last = pts[pts.Count - 1];
                var away = UFCrawl(rng, new Vector3(last.x, 0f, last.z) + side * sg * s * 0.05f, Mathf.Atan2(side.z * sg, side.x * sg) + Range(rng, -0.5f, 0.5f), s * Range(rng, 0.4f, 0.7f), 5, 0.35f, s * 0.03f);
                pts.AddRange(away);
                UFClampHypha(b, rng, pts, s * 0.022f, c);
            }
        }

        // Mycocarpon (Carboniferous coal balls) and Endochaetophora (Triassic Antarctic peat):
        // microscopic round sporocarps (well under 1 mm), drawn enlarged: a little cluster lying in
        // dark peat, each one big spore wrapped in a mantle of woven hyphae (a criss-cross of threads
        // over the ball), one broken open to show the glossy spore inside. Endochaetophora's mantle
        // also bristles with long, forking hyphal appendages (`spiny`)
        static void UFSporocarps(Builder b, System.Random rng, Vector3 root, float s, Color c, bool spiny)
        {
            s *= 1.4f; // tiny balls: a bit bigger than the other clumps so they read on the map
            var peat = new Color(0.30f, 0.22f, 0.15f);
            UFEllipsoid(b, root + Vector3.up * s * 0.02f, Vector3.right, Vector3.forward, Vector3.up, s * 0.9f, s * 0.75f, s * 0.05f, peat, 12, 4, 0.2f);
            var spore = new Color(0.82f, 0.64f, 0.30f);
            var thread = Color.Lerp(c, Color.white, 0.25f);
            int n = rng.Next(3, 6);
            for (int i = 0; i < n; i++)
            {
                float R = s * (i == 0 ? Range(rng, 0.3f, 0.34f) : Range(rng, 0.17f, 0.25f));
                var at = root + (i == 0 ? Vector3.zero : Jitter(rng, s * 0.65f)) + Vector3.up * (s * 0.05f + R * 0.85f);
                var col = Shade(rng, Color.Lerp(c, new Color(0.85f, 0.78f, 0.62f), 0.25f), 0.08f);
                bool open = i == 0;
                if (open)
                {
                    // the broken mantle: a thick cup, the spore sitting in it
                    var cup = new[] { new Vector2(0f, 0f), new Vector2(0.7f, 0.08f), new Vector2(0.97f, 0.4f), new Vector2(1f, 0.62f), new Vector2(0.86f, 0.66f), new Vector2(0.78f, 0.45f), new Vector2(0.5f, 0.24f), new Vector2(0f, 0.2f) };
                    UFLathe(b, at - Vector3.up * R, Vector3.up, Vector3.forward, cup, R, R * 1.6f, new[] { col * 0.8f, col * 0.85f, col, col, thread, col * 0.7f, col * 0.65f, col * 0.6f }, 14, 0f, Mathf.PI * 2f);
                    UFEllipsoid(b, at + Vector3.up * R * 0.05f, Vector3.right, Vector3.forward, Vector3.up, R * 0.74f, R * 0.74f, R * 0.7f, spore, 12, 7, 0.3f);
                }
                else
                {
                    UFEllipsoid(b, at, Vector3.right, Vector3.forward, Vector3.up, R, R * Range(rng, 0.9f, 1f), R * 0.95f, col, 11, 7, 0.3f);
                    // the woven mantle: threads wound round the ball at random tilts
                    for (int w = 0; w < 5; w++)
                    {
                        var ax = Random3(rng).normalized;
                        var u = Vector3.Cross(ax, Vector3.up).normalized; if (u.sqrMagnitude < 0.5f) u = Vector3.right;
                        var v = Vector3.Cross(ax, u);
                        var ring = new List<Vector3>();
                        float a0 = Range(rng, 0f, 6.3f), span = Range(rng, 2.5f, 4f);
                        for (int k = 0; k <= 8; k++)
                        {
                            float an = a0 + span * k / 8f;
                            var p = at + (u * Mathf.Cos(an) + v * Mathf.Sin(an)) * R * 1.02f;
                            if (p.y < root.y + s * 0.05f) break;
                            ring.Add(p);
                        }
                        if (ring.Count > 2) UFTube(b, ring, R * 0.05f, R * 0.05f, thread, thread * 0.95f, 3, false);
                    }
                }
                if (!spiny) continue;
                // forking appendages radiating from the mantle (not underneath)
                int sp = open ? 10 : 12;
                for (int k = 0; k < sp; k++)
                {
                    var d = (Random3(rng) + Vector3.up * 0.55f).normalized;
                    if (open && d.y > 0.6f) d = (d - Vector3.up * 0.6f).normalized; // not through the open top
                    var p0 = at + d * R * 0.95f;
                    var p1 = p0 + d * R * Range(rng, 0.6f, 0.9f);
                    TubeG(b, p0, p1, R * 0.07f, R * 0.05f, thread, 4);
                    var side = Vector3.Cross(d, Random3(rng)).normalized;
                    for (int f = -1; f <= 1; f += 2)
                        TubeG(b, p1, p1 + (d + side * f * 0.6f).normalized * R * Range(rng, 0.3f, 0.45f), R * 0.045f, R * 0.02f, thread * 1.03f, 3);
                }
            }
            // stray hyphae through the peat
            for (int k = rng.Next(3, 6); k > 0; k--)
                UFTube(b, UFCrawl(rng, root + Jitter(rng, s * 0.5f), Range(rng, 0f, 6.3f), s * Range(rng, 0.3f, 0.6f), 4, 0.4f, s * 0.07f), s * 0.012f, s * 0.01f, thread, thread, 3, false);
        }

        // Palaeoblastocladia milleri (Rhynie chert; Blastocladiales, like living Allomyces):
        // microscopic, drawn enlarged: tufts of short, forking threads crowded along a fallen, dying
        // Aglaophyton stem, their tips carrying swollen sporangia (some thick-walled brown resting
        // sporangia) or, on the sexual tufts, a pair of gametangia, the lower one orange
        static void UFPalaeoblastocladia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            // the dead Aglaophyton axis, forking once, lying on the ground
            float a = Range(rng, 0f, 6.3f);
            var along = UFFlat(a);
            float r = s * 0.06f, len = s * Range(rng, 1.1f, 1.4f);
            var stem = new Color(0.42f, 0.40f, 0.22f);
            var p0 = root - along * len * 0.5f + Vector3.up * r;
            var fork = root + along * len * 0.1f + Vector3.up * r;
            UFTube(b, new[] { p0, Vector3.Lerp(p0, fork, 0.5f) + Vector3.up * r * 0.1f, fork }, r, r * 0.95f, stem * 0.85f, stem, 6, true);
            var axes = new List<(Vector3, Vector3)> { (p0, fork) };
            for (int k = -1; k <= 1; k += 2)
            {
                var d = UFTurn(along, k * Range(rng, 0.3f, 0.45f));
                var end = fork + d * len * Range(rng, 0.4f, 0.55f) + Vector3.up * r * 0.1f;
                UFTube(b, new[] { fork, Vector3.Lerp(fork, end, 0.5f), end }, r * 0.95f, r * 0.8f, stem, stem * 1.05f, 6, true);
                axes.Add((fork, end));
            }
            var spor = Color.Lerp(c, Color.white, 0.2f);
            var rest = new Color(0.45f, 0.28f, 0.14f);
            var male = new Color(0.92f, 0.5f, 0.15f);
            int tufts = rng.Next(4, 7);
            for (int i = 0; i < tufts; i++)
            {
                var (q0, q1) = axes[rng.Next(axes.Count)];
                var axisP = Vector3.Lerp(q0, q1, Range(rng, 0.1f, 0.9f));
                var ad = (q1 - q0).normalized;
                var side = Vector3.Cross(Vector3.up, ad);
                float ang = Range(rng, -1f, 1f);
                var outD = (Vector3.up * Mathf.Cos(ang) + side * Mathf.Sin(ang)).normalized;
                bool sexual = rng.NextDouble() < 0.35;
                UFBlastoTuft(b, rng, axisP + outD * r * 0.9f, outD, s * Range(rng, 0.15f, 0.21f), s * 0.016f, c, spor, rest, male, sexual, 2);
            }
        }

        static void UFBlastoTuft(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float rad, Color c, Color spor, Color rest, Color male, bool sexual, int depth)
        {
            var end = at + (dir + Random3(rng) * 0.2f).normalized * len;
            TubeG(b, at, end, rad, rad * 0.85f, c, 3);
            if (depth > 0)
            {
                var sd = Vector3.Cross(dir, Random3(rng)).normalized;
                for (int k = -1; k <= 1; k += 2)
                    UFBlastoTuft(b, rng, end, (dir + sd * k * 0.7f).normalized, len * 0.75f, rad * 0.85f, c, spor, rest, male, sexual, depth - 1);
                return;
            }
            var d = (end - at).normalized;
            if (sexual) // a pair of gametangia: the orange male below the paler female
            {
                UFBead(b, end + d * rad * 2.2f, d, rad * 2.4f, rad * 1.9f, male, 5, 3);
                UFBead(b, end + d * rad * 6.4f, d, rad * 2.2f, rad * 2f, spor * 1.05f, 5, 3);
            }
            else if (rng.NextDouble() < 0.3) // a thick-walled resting sporangium
                UFBead(b, end + d * rad * 2.4f, d, rad * 2.6f, rad * 2.1f, rest, 5, 3);
            else // an elongate zoosporangium
                UFBead(b, end + d * rad * 3f, d, rad * 3.2f, rad * 1.9f, spor, 5, 3);
        }

        // Stemonitis (chocolate tube slime): on a scrap of rotten wood, dense tufts of hair-thin,
        // chocolate-brown cylindrical sporangia (about 15-20 times as long as wide) on short, shiny
        // black stalks, packed at the base and fanning out, the outer ones curving over
        static void UFStemonitis(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float a = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(a);
            float len = s * Range(rng, 1.1f, 1.4f), r = s * 0.15f;
            var p0 = root - along * len * 0.5f + Vector3.up * r * 0.7f;
            var p1 = root + along * len * 0.5f + Vector3.up * r * 0.7f;
            UFTube(b, new[] { p0, Vector3.Lerp(p0, p1, 0.5f), p1 }, r, r * 0.9f, UFRotWood, UFRotWood * 0.9f, 9);
            var stalkCol = new Color(0.08f, 0.06f, 0.05f);
            c = Color.Lerp(c, new Color(0.55f, 0.36f, 0.25f), 0.3f); // milk-chocolate, as the photos
            int tufts = rng.Next(2, 4);
            for (int g = 0; g < tufts; g++)
            {
                var centre = Vector3.Lerp(p0, p1, (g + Range(rng, 0.3f, 0.7f)) / tufts) + Vector3.up * r * 0.95f;
                int n = rng.Next(18, 28);
                float H = s * Range(rng, 0.7f, 0.9f), spread = Range(rng, 0.25f, 0.55f);
                for (int i = 0; i < n; i++)
                {
                    var off = Jitter(rng, s * 0.11f);
                    var foot = centre + off;
                    float out01 = off.magnitude / (s * 0.11f);
                    var outD = off.sqrMagnitude > 1e-8f ? off.normalized : UFFlat(Range(rng, 0f, 6.3f));
                    var dir = (Vector3.up + outD * out01 * spread + Random3(rng) * 0.08f).normalized;
                    float h = H * Range(rng, 0.85f, 1.1f), st = h * Range(rng, 0.25f, 0.32f), sr = h * 0.03f;
                    var top = foot + dir * st;
                    TubeG(b, foot, top, sr * 0.5f, sr * 0.35f, stalkCol, 3);
                    // the sporangium, bending outward and over toward its tip
                    var bend = (dir + outD * out01 * 0.6f - Vector3.up * out01 * 0.35f).normalized;
                    float L = h - st;
                    var m1 = top + dir * L * 0.45f;
                    var m2 = m1 + Vector3.Slerp(dir, bend, 0.5f) * L * 0.35f;
                    var tip = m2 + bend * L * 0.2f;
                    var col = Shade(rng, c, 0.1f);
                    UFTube(b, new[] { top, m1, m2, tip }, sr, sr * 0.85f, col * 0.85f, col, 5);
                }
            }
        }

        // ---- Batch 3: living mushrooms, cups, morels, lichens and a slime mould ----

        // A periodic wobble for UFLathe's `wave`: `lobes` broad waves plus finer ones
        static System.Func<float, Vector2> UFWave(System.Random rng, float rAmp, float hAmp, int lobes)
        {
            float p1 = Range(rng, 0f, 6.3f), p2 = Range(rng, 0f, 6.3f), p3 = Range(rng, 0f, 6.3f);
            return a => new Vector2(rAmp * (0.65f * Mathf.Sin(a * lobes + p1) + 0.35f * Mathf.Sin(a * (lobes + 2) + p2)),
                                    hAmp * (0.7f * Mathf.Sin(a * lobes + p3) + 0.3f * Mathf.Sin(a * (lobes + 1) + p2)));
        }

        // The point of a UFLathe surface at (fractional profile row, angle)
        static Vector3 UFLatheP(Vector3 at, Vector3 up, Vector3 fwd, Vector2[] prof, float R, float H, float row, float a, float widen = 1f, System.Func<float, Vector2> wave = null)
        {
            up.Normalize();
            fwd = (fwd - up * Vector3.Dot(fwd, up)).normalized;
            var side = Vector3.Cross(up, fwd);
            int j = Mathf.Clamp(Mathf.FloorToInt(row), 0, prof.Length - 2);
            var q = Vector2.Lerp(prof[j], prof[j + 1], Mathf.Clamp01(row - j));
            var radial = fwd * Mathf.Cos(a) + side * Mathf.Sin(a) * widen;
            var p = at + radial * q.x * R + up * q.y * H;
            if (wave != null) { var wv = wave(a) * q.x * q.x; p += radial * wv.x * R + up * wv.y * R; }
            return p;
        }

        // A cap from a profile: rows 0..under the underside (gills or pores, facing down), the rest the
        // top (facing up), so domes, flat caps and funnels all show the right side; colours graded from
        // `rim` to `centre` over the top
        static void UFCapLathe(Builder b, Vector3 at, Vector3 up, Vector3 fwd, Vector2[] prof, int under, float R, Color rim, Color centre, Color gill,
                               int segs, float widen = 1f, System.Func<float, Vector2> wave = null)
        {
            var low = new Vector2[under + 1];
            var lowC = new Color[under + 1];
            for (int j = 0; j <= under; j++) { low[j] = prof[j]; lowC[j] = j == under ? rim * 0.9f : gill * Mathf.Lerp(0.78f, 1f, j / Mathf.Max(1f, under - 1f)); }
            int nt = prof.Length - under;
            var high = new Vector2[nt];
            var highC = new Color[nt];
            for (int j = 0; j < nt; j++) { high[j] = prof[under + j]; highC[j] = Color.Lerp(rim, centre, j / Mathf.Max(1f, nt - 1f)); }
            UFLathe(b, at, up, fwd, low, R, R, lowC, segs, 0f, Mathf.PI * 2f, widen, wave, 4f);
            UFLathe(b, at, up, fwd, high, R, R, highC, segs, 0f, Mathf.PI * 2f, widen, wave, -4f);
        }

        static float UFStemR(float t, float sr, float bulb) => sr * (1f + (bulb - 1f) * Mathf.Pow(Mathf.Max(0f, 1f - t * 3.2f), 1.5f)) * (1.06f - 0.12f * t);

        // A stalked mushroom: the stem through `stem` (radius sr, sr * bulb at the foot), a hanging
        // skirt ring at ringT along it (< 0: none), and a UFCapLathe cap (profile in shares of R) on its
        // tip with `gills` blades radiating beneath (0: pores). Returns the cap's frame (at, up, fwd).
        static (Vector3 at, Vector3 up, Vector3 fwd) UFAgaric(Builder b, System.Random rng, IList<Vector3> stem, float sr, float bulb, float ringT, Color ringCol,
            Vector2[] prof, int under, float R, Color rim, Color centre, Color gill, Color stemTop, Color stemFoot, int gills,
            System.Func<float, Vector2> wave = null, int segs = 16)
        {
            int n = stem.Count;
            var rad = new List<float>();
            for (int k = 0; k < n; k++) rad.Add(UFStemR(k / (n - 1f), sr, bulb));
            SmoothTube(b, new List<Vector3>(stem), rad, Gradient(stemFoot, stemTop, n), false, 8);
            var top = stem[n - 1];
            var axis = (top - stem[n - 2]).normalized;
            var fwd = Vector3.Cross(axis, Mathf.Abs(axis.x) < 0.9f ? Vector3.right : Vector3.forward).normalized;
            var at = top - axis * prof[0].y * R;
            UFCapLathe(b, at, axis, fwd, prof, under, R, rim, centre, gill, segs, 1f, wave);
            for (int g = 0; g < gills; g++)
            {
                float a = (g + 0.5f) * Mathf.PI * 2f / gills;
                var p0 = UFLatheP(at, axis, fwd, prof, R, R, 0f, a, 1f, wave);
                var p1 = UFLatheP(at, axis, fwd, prof, R, R, under - 1.15f, a, 1f, wave);
                TubeG(b, p0 - axis * R * 0.01f, p1 - axis * R * 0.03f, R * 0.035f, R * 0.02f, gill * 0.75f, 3);
            }
            if (ringT >= 0f)
            {
                float ft = ringT * (n - 1);
                int k = Mathf.Min((int)ft, n - 2);
                var rp = Vector3.Lerp(stem[k], stem[k + 1], ft - k);
                var rax = (stem[k + 1] - stem[k]).normalized;
                var skirt = new[] { new Vector2(1f, 0.2f), new Vector2(1.5f, -0.5f), new Vector2(2f, -1.6f), new Vector2(2.05f, -2f) };
                float rr = UFStemR(ringT, sr, bulb);
                UFLathe(b, rp, rax, fwd, skirt, rr, rr, new[] { ringCol, ringCol * 0.97f, ringCol * 0.92f, ringCol * 0.85f }, 10, 0f, Mathf.PI * 2f, 1f,
                        UFWave(rng, 0.04f, 0.12f, 4), 3f);
            }
            return (at, axis, fwd);
        }

        // A cut or broken tree stump: bark, a pale cut face with growth rings, flaring roots
        static void UFStump(Builder b, System.Random rng, Vector3 at, float r, float h, Color bark, Color wood)
        {
            var top = at + Vector3.up * h;
            UFTube(b, new[] { at - Vector3.up * r * 0.1f, at + Vector3.up * h * 0.5f, top }, r * 1.08f, r * 0.94f, bark * 0.85f, bark, 12, false);
            var face = new[] { new Vector2(1f, 0f), new Vector2(0.8f, 0.04f), new Vector2(0.5f, 0.07f), new Vector2(0.2f, 0.05f), new Vector2(0f, 0.06f) };
            UFLathe(b, top, Vector3.up, Vector3.forward, face, r * 0.94f, r, new[] { bark * 0.9f, wood * 0.85f, wood, wood * 0.88f, wood * 0.95f }, 12, 0f, Mathf.PI * 2f, 1f,
                    UFWave(rng, 0f, 0.06f, 3), -3f);
            for (int k = rng.Next(3, 6); k > 0; k--) // root flares
            {
                var d = UFFlat(Range(rng, 0f, 6.3f));
                UFTube(b, new[] { at + d * r * 0.6f + Vector3.up * h * 0.25f, at + d * r * 1.25f + Vector3.up * r * 0.05f, at + d * r * 1.9f - Vector3.up * r * 0.12f },
                       r * 0.32f, r * 0.12f, bark * 0.9f, bark * 0.8f, 6, false);
            }
        }

        // Amanita muscaria: scarlet caps (more orange toward the rim) flecked with white warts, on a
        // tall white stem with a hanging skirt ring and a swollen foot girdled by scaly rings of the
        // veil; white gills. A mature flat-convex cap, a younger domed one and a warty button.
        static void UFAmanita(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var flat = new[] { new Vector2(0.14f, 0.16f), new Vector2(0.55f, 0.11f), new Vector2(0.92f, 0.04f), new Vector2(1f, 0.08f), new Vector2(0.97f, 0.17f),
                               new Vector2(0.86f, 0.28f), new Vector2(0.65f, 0.37f), new Vector2(0.38f, 0.42f), new Vector2(0.15f, 0.44f), new Vector2(0f, 0.45f) };
            var dome = new[] { new Vector2(0.14f, 0.24f), new Vector2(0.55f, 0.17f), new Vector2(0.9f, 0.06f), new Vector2(1f, 0.08f), new Vector2(0.98f, 0.2f),
                               new Vector2(0.92f, 0.38f), new Vector2(0.78f, 0.56f), new Vector2(0.55f, 0.69f), new Vector2(0.28f, 0.77f), new Vector2(0f, 0.8f) };
            var button = new[] { new Vector2(0.3f, 0.18f), new Vector2(0.7f, 0.13f), new Vector2(0.95f, 0.1f), new Vector2(1f, 0.28f), new Vector2(0.95f, 0.6f),
                                 new Vector2(0.76f, 0.9f), new Vector2(0.43f, 1.08f), new Vector2(0f, 1.14f) };
            var white = new Color(0.96f, 0.94f, 0.88f);
            var red = Color.Lerp(c, new Color(0.84f, 0.08f, 0.06f), 0.3f);
            var rim = Color.Lerp(red, new Color(0.95f, 0.42f, 0.12f), 0.3f);
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                int stage = i;
                var foot = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(a0 + i * 2.3f) * s * Range(rng, 0.6f, 0.8f));
                float H = s * (stage == 0 ? Range(rng, 1.25f, 1.45f) : stage == 1 ? Range(rng, 0.85f, 1f) : Range(rng, 0.22f, 0.28f));
                float R = s * (stage == 0 ? Range(rng, 0.55f, 0.65f) : stage == 1 ? Range(rng, 0.36f, 0.42f) : Range(rng, 0.26f, 0.3f));
                float sr = stage == 2 ? R * 0.42f : R * (stage == 0 ? 0.15f : 0.18f), bulb = stage == 2 ? 1.25f : 2f;
                var stem = Spine(rng, foot - Vector3.up * s * 0.02f, Vector3.up + Random3(rng) * 0.08f, H, 6, Random3(rng) * 0.1f, 0.03f);
                var prof = stage == 0 ? flat : stage == 1 ? dome : button;
                var (at, up, fwd) = UFAgaric(b, rng, stem, sr, bulb, stage == 2 ? -1f : 0.8f, white, prof, 3, R, Shade(rng, rim, 0.05f), red * 0.85f, white * 0.97f,
                                             white, white * 0.88f, stage == 2 ? 0 : 22);
                // the warts: flat white flecks scattered over the cap, denser and bigger on the button
                int warts = stage == 0 ? 42 : stage == 1 ? 30 : 22;
                for (int k = 0; k < warts; k++)
                {
                    float row = 3f + (prof.Length - 4f) * Mathf.Pow((float)rng.NextDouble(), 0.8f) * 0.97f;
                    var p = UFLatheP(at, up, fwd, prof, R, R, row, Range(rng, 0f, 6.3f));
                    var nrm = (p - (at - up * R * 0.4f)).normalized;
                    float wr = R * (stage == 2 ? Range(rng, 0.07f, 0.11f) : Range(rng, 0.035f, 0.06f));
                    UFBead(b, p + nrm * wr * 0.15f, nrm, wr * 0.4f, wr, white * Range(rng, 0.92f, 1f), 5, 3);
                }
                if (stage == 2) continue;
                // the scaly rings of the volva round the swollen foot
                for (int g = 0; g < 2; g++)
                {
                    float t = 0.05f + g * 0.09f;
                    var cp = foot + Vector3.up * H * t;
                    float rr = UFStemR(t, sr, bulb);
                    for (int k = 0; k < 9; k++)
                    {
                        var d = UFFlat(k * Mathf.PI * 2f / 9f + g * 0.35f);
                        UFBead(b, cp + d * rr, (d + Vector3.up * 0.6f).normalized, rr * 0.12f, rr * 0.22f, white * 0.93f, 5, 3);
                    }
                }
            }
        }

        // Suillus (as S. luteus, the commonest slippery jack): squat boletes, the convex cap glossy
        // chestnut brown, bright yellow pores beneath instead of gills, a short pale-yellow stem with a
        // dark purplish-brown ring; under pines, among fallen needles
        static void UFSuillus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.24f, 0.2f), new Vector2(0.6f, 0.1f), new Vector2(0.93f, 0.05f), new Vector2(1f, 0.13f), new Vector2(0.96f, 0.3f),
                               new Vector2(0.82f, 0.48f), new Vector2(0.58f, 0.6f), new Vector2(0.3f, 0.66f), new Vector2(0f, 0.68f) };
            var brown = Color.Lerp(c, new Color(0.46f, 0.25f, 0.12f), 0.65f);
            var pore = new Color(0.86f, 0.74f, 0.3f);
            var stemC = new Color(0.9f, 0.84f, 0.62f);
            var ringC = new Color(0.36f, 0.24f, 0.26f);
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(a0 + i * 2.4f) * s * Range(rng, 0.55f, 0.75f));
                float H = s * (i == 0 ? Range(rng, 0.85f, 0.95f) : Range(rng, 0.55f, 0.75f)), R = s * (i == 0 ? Range(rng, 0.55f, 0.62f) : Range(rng, 0.36f, 0.46f));
                var stem = Spine(rng, foot - Vector3.up * s * 0.02f, Vector3.up + Random3(rng) * 0.1f, H, 5, Random3(rng) * 0.1f, 0.03f);
                var cap = Shade(rng, brown, 0.07f);
                UFAgaric(b, rng, stem, R * 0.26f, 1.15f, 0.72f, ringC, prof, 3, R, cap * 1.12f, cap * 0.82f, pore, stemC, stemC * 0.85f, 0);
            }
            var needle = new Color(0.58f, 0.38f, 0.2f);
            for (int k = rng.Next(14, 22); k > 0; k--) // fallen pine needles, in pairs
            {
                var p = root + Jitter(rng, s * 1.1f) + Vector3.up * s * 0.01f;
                var d = UFFlat(Range(rng, 0f, 6.3f));
                float L = s * Range(rng, 0.25f, 0.4f);
                TubeG(b, p, p + d * L, s * 0.008f, s * 0.006f, Shade(rng, needle, 0.12f), 3);
                TubeG(b, p, p + UFTurn(d, Range(rng, 0.1f, 0.35f)) * L, s * 0.008f, s * 0.006f, Shade(rng, needle, 0.12f), 3);
            }
        }

        // Armillaria ostoyae: a dense tuft of honey-brown mushrooms rising from the foot of a dead
        // conifer stump, their stems fused at the base, darker downward and curving out; caps convex
        // to flat with dark hairy scales crowded toward the centre, a whitish cottony ring, cream
        // gills; black bootlace cords (rhizomorphs) run off over the ground
        static void UFArmillaria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.18f, 0.18f), new Vector2(0.6f, 0.1f), new Vector2(0.94f, 0.03f), new Vector2(1f, 0.08f), new Vector2(0.94f, 0.2f),
                               new Vector2(0.75f, 0.32f), new Vector2(0.48f, 0.4f), new Vector2(0.2f, 0.45f), new Vector2(0f, 0.48f) };
            var bark = new Color(0.32f, 0.24f, 0.18f);
            float sr0 = s * 0.24f;
            var stumpAt = root + Jitter(rng, s * 0.1f);
            UFStump(b, rng, stumpAt, sr0, s * 0.42f, bark, new Color(0.6f, 0.48f, 0.34f));
            var black = new Color(0.08f, 0.06f, 0.05f);
            for (int k = rng.Next(3, 5); k > 0; k--) // bootlace rhizomorphs
            {
                float a = Range(rng, 0f, 6.3f);
                var pts = UFCrawl(rng, stumpAt + UFFlat(a) * sr0 * 1.1f, a, s * Range(rng, 0.7f, 1.1f), 6, 0.5f, root.y + s * 0.012f);
                UFTube(b, pts, s * 0.014f, s * 0.008f, black, black * 1.3f, 4, false);
            }
            var honey = Color.Lerp(c, new Color(0.72f, 0.52f, 0.28f), 0.4f);
            var scale = new Color(0.3f, 0.2f, 0.12f);
            int tufts = rng.NextDouble() < 0.3 ? 2 : 1;
            for (int t = 0; t < tufts; t++)
            {
                var outD = UFFlat(Range(rng, 0f, 6.3f));
                var basePt = stumpAt + outD * sr0 * 1.05f;
                int n = rng.Next(4, 8);
                for (int i = 0; i < n; i++)
                {
                    var off = Jitter(rng, s * 0.08f);
                    var foot = basePt + off;
                    var o = (outD + off / (s * 0.08f) * 0.6f + Random3(rng) * 0.2f); o.y = 0f; o.Normalize();
                    float H = s * Range(rng, 0.8f, 1.2f), R = s * Range(rng, 0.26f, 0.36f);
                    var stem = Spine(rng, foot, (Vector3.up * 0.8f + o * 0.5f).normalized, H, 6, Vector3.up * 0.5f - o * 0.2f, 0.05f);
                    var cap = Shade(rng, honey, 0.08f);
                    var (at, up, fwd) = UFAgaric(b, rng, stem, R * 0.14f, 1.1f, 0.8f, new Color(0.92f, 0.88f, 0.76f), prof, 3, R, cap, cap * 0.62f,
                                                 new Color(0.9f, 0.84f, 0.7f), new Color(0.86f, 0.78f, 0.6f), new Color(0.38f, 0.28f, 0.18f), 14, null, 12);
                    for (int k = 0; k < 9; k++) // dark scales, crowded at the centre
                    {
                        var p = UFLatheP(at, up, fwd, prof, R, R, Range(rng, 5f, 8f), Range(rng, 0f, 6.3f));
                        UFBead(b, p + up * R * 0.01f, up, R * 0.02f, R * Range(rng, 0.04f, 0.07f), scale * Range(rng, 0.85f, 1.15f), 4, 2);
                    }
                }
            }
        }

        // Omphalotus olearius: a dense clump of bright orange funnel caps with wavy, lobed margins and
        // gills running far down the curved, tapering stems, which fuse at the base on a buried root
        static void UFOmphalotus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.14f, -0.3f), new Vector2(0.45f, -0.06f), new Vector2(0.82f, 0.12f), new Vector2(1f, 0.22f), new Vector2(0.92f, 0.26f),
                               new Vector2(0.62f, 0.15f), new Vector2(0.32f, 0.05f), new Vector2(0.1f, 0f), new Vector2(0f, 0.01f) };
            float ra = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(ra);
            var bark = new Color(0.36f, 0.3f, 0.24f);
            UFTube(b, new[] { root - along * s * 1.1f + Vector3.up * s * 0.03f, root + Vector3.up * s * 0.08f, root + along * s * 1.1f + Vector3.up * s * 0.02f },
                   s * 0.13f, s * 0.09f, bark, bark * 0.9f, 8, false); // the buried root breaking the surface
            var orange = Color.Lerp(c, new Color(0.92f, 0.48f, 0.12f), 0.35f);
            var gill = Color.Lerp(orange, new Color(1f, 0.72f, 0.25f), 0.45f);
            var basePt = root + Vector3.up * s * 0.12f;
            int n = rng.Next(6, 10);
            for (int i = 0; i < n; i++)
            {
                var off = Jitter(rng, s * 0.14f);
                var o = off.sqrMagnitude > 1e-6f ? off.normalized : UFFlat(Range(rng, 0f, 6.3f));
                float H = s * Range(rng, 0.45f, 0.85f), R = s * Range(rng, 0.24f, 0.36f);
                var stem = Spine(rng, basePt + off * 0.5f, (Vector3.up + o * 0.55f).normalized, H, 6, Vector3.up * 0.5f + o * 0.2f, 0.06f);
                var cap = Shade(rng, orange, 0.06f);
                UFAgaric(b, rng, stem, R * 0.15f, 0.7f, -1f, cap, prof, 3, R, cap * 1.05f, cap * 0.78f, gill, cap * 0.95f, cap * 0.8f, 22,
                         UFWave(rng, 0.07f, 0.12f, rng.Next(3, 6)), 14);
            }
        }

        // Cantharellus cibarius: egg-yolk-yellow trumpets in one piece, a solid stem flaring into a
        // funnel with a wavy, lobed margin, the underside ribbed with blunt, forking false gills that
        // run far down the stem; single or a few together in moss and leaf litter
        static void UFCantharellus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0f, 0f), new Vector2(0.2f, 0f), new Vector2(0.2f, 0.2f), new Vector2(0.23f, 0.45f), new Vector2(0.33f, 0.62f),
                               new Vector2(0.55f, 0.76f), new Vector2(0.8f, 0.86f), new Vector2(1f, 0.94f), new Vector2(1.01f, 1f), new Vector2(0.85f, 1.02f),
                               new Vector2(0.55f, 0.9f), new Vector2(0.25f, 0.8f), new Vector2(0f, 0.77f) };
            int n = rng.Next(2, 5);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(a0 + i * 2f) * s * Range(rng, 0.45f, 0.75f)) - Vector3.up * s * 0.02f;
                float H = s * (i == 0 ? Range(rng, 0.75f, 0.9f) : Range(rng, 0.5f, 0.8f)), R = H * Range(rng, 0.55f, 0.68f);
                var up = (Vector3.up + Random3(rng) * 0.15f).normalized;
                var fwd = Vector3.Cross(up, Vector3.right);
                var y = Shade(rng, c, 0.05f);
                var cols = new Color[prof.Length];
                for (int j = 0; j < prof.Length; j++) cols[j] = j < 2 ? y * 0.75f : j <= 7 ? Color.Lerp(y * 0.9f, y, j / 7f) : Color.Lerp(y * 1.05f, y * 0.97f, (j - 8f) / 4f);
                var wave = UFWave(rng, 0.09f, 0.1f, rng.Next(3, 6));
                UFLathe(b, foot, up, fwd, prof, R, H, cols, 18, 0f, Mathf.PI * 2f, 1f, wave);
                // the forking false gills down the underside
                int ridges = 20;
                for (int g = 0; g < ridges; g++)
                {
                    float a = (g + 0.5f) * Mathf.PI * 2f / ridges;
                    var pts = new List<Vector3>();
                    for (float row = 3f; row <= 7.01f; row += 1f)
                    {
                        var p = UFLatheP(foot, up, fwd, prof, R, H, row, a, 1f, wave);
                        var axisP = foot + up * Vector3.Dot(p - foot, up);
                        pts.Add(p + (p - axisP).normalized * R * 0.015f - up * R * 0.02f);
                    }
                    UFTube(b, pts, R * 0.018f, R * 0.03f, y * 0.8f, y * 0.88f, 3, false);
                    if (g % 2 == 0)
                    {
                        var q0 = pts[2];
                        var q1 = UFLatheP(foot, up, fwd, prof, R, H, 6.9f, a + Mathf.PI / ridges, 1f, wave) - up * R * 0.03f;
                        TubeG(b, q0, q1, R * 0.022f, R * 0.028f, y * 0.86f, 3);
                    }
                }
            }
        }

        // Mycena lux-coeli: small, pale bonnet mushrooms, bell-shaped caps 1-3 cm on long, slender
        // stems, in loose troops on a rotting chinquapin log; pale greenish white, the whole
        // mushroom glowing soft green at night
        static void UFMycenaLux(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.16f, 0.3f), new Vector2(0.6f, 0.14f), new Vector2(0.95f, 0f), new Vector2(1f, 0.04f), new Vector2(0.92f, 0.3f),
                               new Vector2(0.74f, 0.6f), new Vector2(0.5f, 0.82f), new Vector2(0.24f, 0.95f), new Vector2(0f, 0.98f) };
            float la = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(la);
            var side = Vector3.Cross(Vector3.up, along);
            float len = s * Range(rng, 1.8f, 2.2f), r = s * 0.22f;
            var p0 = root - along * len * 0.5f + Vector3.up * r * 0.8f;
            var p1 = root + along * len * 0.5f + Vector3.up * r * 0.7f;
            UFTube(b, new[] { p0, Vector3.Lerp(p0, p1, 0.5f) + Vector3.up * r * 0.05f, p1 }, r, r * 0.9f, UFRotWood * 0.85f, UFRotWood, 10, false);
            UFLathe(b, p0, -along, Vector3.up, new[] { new Vector2(0f, 0f), new Vector2(0.7f, 0f), new Vector2(1f, 0f) }, r * 1.01f, 1f,
                    new[] { new Color(0.5f, 0.38f, 0.26f), new Color(0.46f, 0.35f, 0.24f), UFRotWood }, 10, 0f, Mathf.PI * 2f);
            var capC = Color.Lerp(c, new Color(0.96f, 0.97f, 0.9f), 0.35f);
            var centre = Color.Lerp(c, new Color(0.62f, 0.66f, 0.52f), 0.35f);
            var stemC = Color.Lerp(c, new Color(0.95f, 0.95f, 0.9f), 0.25f);
            int n = rng.Next(8, 13);
            for (int i = 0; i < n; i++)
            {
                float t = Range(rng, 0.08f, 0.92f), ang = Range(rng, -0.9f, 0.9f);
                var nrm = (Vector3.up * Mathf.Cos(ang) + side * Mathf.Sin(ang)).normalized;
                var foot = Vector3.Lerp(p0, p1, t) + nrm * r * 0.95f;
                float H = s * Range(rng, 0.32f, 0.58f), R = s * Range(rng, 0.1f, 0.15f);
                var stem = Spine(rng, foot, (nrm * 0.5f + Vector3.up * 0.8f).normalized, H, 6, Vector3.up * 0.4f + Random3(rng) * 0.2f, 0.06f);
                var cap = Shade(rng, capC, 0.05f);
                UFAgaric(b, rng, stem, s * 0.012f, 1.4f, -1f, cap, prof, 3, R, cap, centre, cap * 0.95f, stemC, stemC * 0.85f, 10, null, 12);
            }
        }

        // A thin sheet draped over a surface (height gy) round c, with a wavy edge: a lichen's black
        // prothallus, a slime mould's film
        static void UFDrape(Builder b, System.Random rng, Vector3 c, float R, System.Func<Vector3, float> gy, float lift, Color col, int rings = 4, int segs = 14, float jag = 0.25f)
        {
            var wob = UFWave(rng, jag, 0f, 3);
            var idx = new int[rings + 1, segs];
            var below = new Vector3(c.x, gy(c) - R * 3f, c.z);
            int centre = b.AddVertex(new Vector3(c.x, gy(c) + lift, c.z), Vector3.up, col);
            for (int r = 1; r <= rings; r++)
                for (int i = 0; i < segs; i++)
                {
                    float a = i * Mathf.PI * 2f / segs;
                    var p = c + UFFlat(a) * R * (r / (float)rings) * (1f + wob(a).x);
                    p.y = gy(p) + lift;
                    idx[r, i] = b.AddVertex(p, Vector3.up, col * Range(rng, 0.92f, 1.05f));
                }
            for (int i = 0; i < segs; i++)
            {
                int k = (i + 1) % segs;
                b.AddSharedTri(centre, idx[1, i], idx[1, k], below);
                for (int r = 1; r < rings; r++)
                {
                    b.AddSharedTri(idx[r, i], idx[r + 1, i], idx[r + 1, k], below);
                    b.AddSharedTri(idx[r, i], idx[r + 1, k], idx[r, k], below);
                }
            }
        }

        // Pleurotus ostreatus: overlapping tiers of grey-brown, shell- to fan-shaped caps jutting
        // shelf-like from a standing dead broadleaf trunk, each on a short stub of stem at its back
        // edge, with crowded white gills running down to it
        static void UFPleurotus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.1f, 0.1f), new Vector2(0.5f, 0.05f), new Vector2(0.9f, 0.01f), new Vector2(1f, 0.06f), new Vector2(0.94f, 0.13f),
                               new Vector2(0.65f, 0.19f), new Vector2(0.3f, 0.21f), new Vector2(0f, 0.2f) };
            float r = s * 0.26f, h = s * Range(rng, 0.95f, 1.15f);
            var trunkAt = root + Jitter(rng, s * 0.1f);
            UFStump(b, rng, trunkAt, r, h, new Color(0.46f, 0.43f, 0.38f), new Color(0.62f, 0.52f, 0.4f));
            var top = Color.Lerp(c, new Color(0.5f, 0.46f, 0.43f), 0.5f);
            var gill = new Color(0.93f, 0.9f, 0.84f);
            int tiers = rng.Next(2, 4);
            float ca = Range(rng, 0f, 6.3f);
            for (int t = 0; t < tiers; t++)
            {
                float cy = h * Range(rng, 0.3f + t * 0.2f, 0.42f + t * 0.2f);
                float tierA = ca + Range(rng, -0.7f, 0.7f);
                int n = rng.Next(2, 5);
                for (int j = 0; j < n; j++)
                {
                    var outD = UFFlat(tierA + Range(rng, -0.6f, 0.6f));
                    float R = s * Range(rng, 0.38f, 0.5f) * (j == 0 ? 1f : 0.8f);
                    var wall = trunkAt + Vector3.up * (cy - j * s * 0.09f) + outD * r * 0.95f;
                    var up = (Vector3.up - outD * Range(rng, 0.1f, 0.3f)).normalized;
                    var at = wall + outD * R * 0.78f;
                    var wave = UFWave(rng, 0.08f, 0.07f, rng.Next(2, 4));
                    var cap = Shade(rng, top, 0.07f);
                    UFCapLathe(b, at, up, outD, prof, 3, R, cap * 1.08f, cap * 0.85f, gill, 16, 1f, wave);
                    for (int g = 0; g < 20; g++)
                    {
                        float a = (g + 0.5f) * Mathf.PI * 2f / 20f;
                        var p0 = UFLatheP(at, up, outD, prof, R, R, 0f, a, 1f, wave);
                        var p1 = UFLatheP(at, up, outD, prof, R, R, 1.85f, a, 1f, wave);
                        TubeG(b, p0 - up * R * 0.01f, p1 - up * R * 0.025f, R * 0.03f, R * 0.02f, gill * 0.8f, 3);
                    }
                    TubeG(b, wall - outD * r * 0.1f - up * R * 0.05f, at - outD * R * 0.55f + up * R * 0.02f, R * 0.14f, R * 0.11f, gill * 0.92f, 6); // the stub of stem
                }
            }
        }

        // Ganoderma lucidum: kidney-shaped, lacquered caps, glossy red-brown to mahogany in concentric
        // zones with a broad yellow-white growing margin, each on a long, lacquered, dark-red stalk
        // joined at its back edge, rising from buried roots at the foot of a broadleaf stump; pale
        // cream pores beneath
        static void UFGanoderma(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0f, 0f), new Vector2(0.6f, 0.02f), new Vector2(0.92f, 0.05f), new Vector2(1f, 0.12f), new Vector2(0.96f, 0.18f),
                               new Vector2(0.86f, 0.22f), new Vector2(0.7f, 0.26f), new Vector2(0.52f, 0.28f), new Vector2(0.32f, 0.31f), new Vector2(0f, 0.33f) };
            float r = s * 0.26f;
            var stumpAt = root + Jitter(rng, s * 0.1f);
            UFStump(b, rng, stumpAt, r, s * 0.45f, new Color(0.34f, 0.27f, 0.21f), new Color(0.58f, 0.46f, 0.32f));
            var mahog = Color.Lerp(c, new Color(0.45f, 0.12f, 0.07f), 0.4f);
            var pore = new Color(0.9f, 0.86f, 0.74f);
            var stalkC = new Color(0.3f, 0.09f, 0.05f);
            int n = rng.Next(1, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var outD = UFFlat(a0 + i * Range(rng, 1.6f, 2.4f));
                var foot = stumpAt + outD * r * Range(rng, 1.3f, 1.7f);
                float R = s * (i == 0 ? Range(rng, 0.42f, 0.5f) : Range(rng, 0.3f, 0.4f)), L = s * Range(rng, 0.25f, 0.45f);
                var at = foot + outD * (R * 0.6f + s * 0.12f) + Vector3.up * (L + R * 0.05f);
                var end = at - outD * R * 0.6f;
                UFTube(b, new[] { foot - Vector3.up * s * 0.03f, foot + Vector3.up * L * 0.45f + outD * s * 0.04f, end - Vector3.up * L * 0.2f, end },
                       s * 0.06f, s * 0.05f, stalkC * 0.85f, stalkC, 7, false);
                var up = (Vector3.up + outD * Range(rng, -0.1f, 0.15f) + Random3(rng) * 0.08f).normalized;
                var cols = new Color[prof.Length];
                for (int j = 0; j < prof.Length; j++)
                    cols[j] = j < 3 ? pore : j == 3 ? new Color(0.95f, 0.9f, 0.66f) : j == 4 ? new Color(0.88f, 0.62f, 0.22f)
                            : (j % 2 == 0 ? mahog : mahog * 0.8f) * Mathf.Lerp(1f, 0.75f, (j - 5f) / 4f);
                float ph = Range(rng, 0f, 6.3f);
                System.Func<float, Vector2> notch = a =>
                {
                    float d = Mathf.DeltaAngle(a * Mathf.Rad2Deg, 180f) * Mathf.Deg2Rad;
                    return new Vector2(-0.32f * Mathf.Exp(-d * d / 0.1f) + 0.03f * Mathf.Sin(a * 3f + ph), 0.02f * Mathf.Sin(a * 2f + ph));
                };
                var low = new Vector2[4]; var lowC = new Color[4];
                var high = new Vector2[prof.Length - 3]; var highC = new Color[prof.Length - 3];
                for (int j = 0; j < 4; j++) { low[j] = prof[j]; lowC[j] = cols[j]; }
                for (int j = 3; j < prof.Length; j++) { high[j - 3] = prof[j]; highC[j - 3] = cols[j]; }
                UFLathe(b, at, up, outD, low, R, R, lowC, 18, 0f, Mathf.PI * 2f, 1.2f, notch, 4f);
                UFLathe(b, at, up, outD, high, R, R, highC, 18, 0f, Mathf.PI * 2f, 1.2f, notch, -4f);
            }
        }

        // Sarcoscypha coccinea: deep, stalked cups, vivid scarlet inside, the outside whitish-pink
        // and downy, the rim a little wavy, on short whitish stalks rising from a fallen mossy stick
        static void UFSarcoscypha(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var outer = new[] { new Vector2(0f, 0f), new Vector2(0.32f, 0.04f), new Vector2(0.62f, 0.22f), new Vector2(0.86f, 0.52f), new Vector2(1f, 0.86f), new Vector2(0.98f, 0.94f) };
            var inner = new[] { new Vector2(0.98f, 0.94f), new Vector2(0.88f, 0.84f), new Vector2(0.62f, 0.5f), new Vector2(0.32f, 0.32f), new Vector2(0f, 0.26f) };
            float sa = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(sa);
            var side = Vector3.Cross(Vector3.up, along);
            float len = s * Range(rng, 2f, 2.4f), r = s * 0.08f;
            var stick = new List<Vector3>();
            for (int k = 0; k <= 4; k++) stick.Add(root + along * len * (k / 4f - 0.5f) + side * Range(rng, -0.05f, 0.05f) * s + Vector3.up * r * 0.5f);
            var bark = new Color(0.28f, 0.22f, 0.17f);
            UFTube(b, stick, r, r * 0.8f, bark, bark * 1.1f, 7, false);
            var moss = new Color(0.32f, 0.44f, 0.14f);
            for (int k = rng.Next(3, 6); k > 0; k--)
                AddBlob(b, rng, Vector3.Lerp(stick[0], stick[4], Range(rng, 0.05f, 0.95f)) + Vector3.up * r * 0.5f, s * Range(rng, 0.1f, 0.16f), 0.35f, 0, Shade(rng, moss, 0.1f));
            var scarlet = Color.Lerp(c, new Color(0.88f, 0.06f, 0.08f), 0.3f);
            var felt = new Color(0.93f, 0.8f, 0.76f);
            int n = rng.Next(3, 6);
            for (int i = 0; i < n; i++)
            {
                float t = (i + Range(rng, 0.2f, 0.8f)) / n;
                var foot = Vector3.Lerp(stick[0], stick[4], t) + Vector3.up * r * 0.8f + side * Range(rng, -r, r);
                var up = (Vector3.up + Random3(rng) * 0.35f).normalized;
                float R = s * Range(rng, 0.16f, 0.28f), H = R * Range(rng, 0.75f, 0.95f), st = s * Range(rng, 0.05f, 0.12f);
                TubeG(b, foot - up * r * 0.3f, foot + up * st, s * 0.035f, s * 0.03f, felt * 0.9f, 6);
                var at = foot + up * st * 0.9f;
                var fwd = Vector3.Cross(up, Vector3.right);
                var wave = UFWave(rng, 0.05f, 0.08f, rng.Next(3, 6));
                var cs = Shade(rng, scarlet, 0.05f);
                UFLathe(b, at, up, fwd, outer, R, H, new[] { felt * 0.85f, felt * 0.9f, felt, felt, Color.Lerp(felt, cs, 0.3f), Color.Lerp(felt, cs, 0.6f) }, 16, 0f, Mathf.PI * 2f, 1f, wave);
                UFLathe(b, at, up, fwd, inner, R, H, new[] { cs * 1.05f, cs, cs, cs * 0.9f, cs * 0.82f }, 16, 0f, Mathf.PI * 2f, 1f, wave, -5f);
            }
        }

        // Morchella esculenta: a pale, hollow, slightly swollen stem under an egg- to cone-shaped cap
        // about as tall again, covered in a honeycomb of deep, irregular pits between pale
        // yellow-tan ridges, the cap's lower edge joined straight to the stem
        static void UFMorchella(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.78f, 0f), new Vector2(1f, 0.16f), new Vector2(0.99f, 0.36f), new Vector2(0.9f, 0.56f), new Vector2(0.7f, 0.76f),
                               new Vector2(0.42f, 0.92f), new Vector2(0f, 1f) };
            var ridge = Color.Lerp(c, new Color(0.9f, 0.78f, 0.52f), 0.45f);
            var pit = Color.Lerp(c, new Color(0.42f, 0.34f, 0.22f), 0.45f);
            var stemC = new Color(0.93f, 0.9f, 0.8f);
            int n = rng.Next(1, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(a0 + i * 2.3f) * s * Range(rng, 0.5f, 0.7f)) - Vector3.up * s * 0.02f;
                float H = s * (i == 0 ? Range(rng, 1.1f, 1.3f) : Range(rng, 0.75f, 1f)), R = H * Range(rng, 0.22f, 0.26f);
                var up = (Vector3.up + Random3(rng) * 0.1f).normalized;
                float hs = H * 0.4f, capH = H * 0.6f;
                var stem = new List<Vector3> { foot, foot + up * hs * 0.35f, foot + up * hs * 0.75f, foot + up * hs * 1.05f };
                SmoothTube(b, stem, new List<float> { R * 0.85f, R * 0.68f, R * 0.66f, R * 0.72f }, Gradient(stemC * 0.85f, stemC, 4), false, 10);
                var at = foot + up * hs;
                var fwd = Vector3.Cross(up, Vector3.right);
                var cols = new Color[prof.Length];
                for (int j = 0; j < cols.Length; j++) cols[j] = pit * Mathf.Lerp(0.9f, 1.05f, j / (cols.Length - 1f));
                UFLathe(b, at, up, fwd, prof, R, capH, cols, 14, 0f, Mathf.PI * 2f);
                Vector3 Out(float row, float a)
                {
                    var p = UFLatheP(at, up, fwd, prof, R, capH, row, a);
                    var ax = at + up * Vector3.Dot(p - at, up);
                    return p + (p - ax).normalized * R * 0.06f + up * R * 0.01f;
                }
                int m = 11;
                var angs = new float[m];
                for (int k = 0; k < m; k++) angs[k] = (k + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / m;
                for (int k = 0; k < m; k++) // the long ribs, wavering, and the cross-ridges between them
                {
                    var pts = new List<Vector3>();
                    for (int row = 0; row <= 5; row++) pts.Add(Out(row, angs[k] + Range(rng, -0.12f, 0.12f)));
                    UFTube(b, pts, R * 0.1f, R * 0.06f, ridge * 0.95f, ridge, 4, false);
                    float a1 = angs[(k + 1) % m] + (k == m - 1 ? Mathf.PI * 2f : 0f);
                    for (int row = 0; row < 5; row++)
                        if (rng.NextDouble() < 0.7)
                        {
                            float rr = row + Range(rng, 0.3f, 0.7f);
                            TubeG(b, Out(rr, angs[k]), Out(rr + Range(rng, -0.25f, 0.25f), a1), R * 0.065f, R * 0.065f, Shade(rng, ridge, 0.05f), 4);
                        }
                }
            }
        }

        // Fuligo septica: a bright yellow, frothy cushion (the aethalium) a hand across, lumpy and
        // spongy, spreading over bark chips with a thin whitish film at its edge; an older one dulled
        // to ochre-tan, its crust broken open on the dark spore mass
        static void UFFuligo(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var chip = new Color(0.45f, 0.33f, 0.22f);
            for (int k = rng.Next(8, 13); k > 0; k--)
                AddBlob(b, rng, root + Jitter(rng, s * 1.1f), s * Range(rng, 0.12f, 0.22f), 0.25f, 0, Shade(rng, chip, 0.12f), angular: true);
            var yellow = Color.Lerp(c, new Color(0.98f, 0.84f, 0.1f), 0.55f);
            var ochre = new Color(0.72f, 0.56f, 0.3f);
            int n = rng.NextDouble() < 0.45 ? 2 : 1;
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                bool old = i == 1;
                var centre = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(a0) * s * 0.85f);
                float R = s * (old ? Range(rng, 0.42f, 0.52f) : Range(rng, 0.7f, 0.85f));
                var col = old ? ochre : yellow;
                float g0 = root.y + s * 0.03f;
                UFDrape(b, rng, centre, R * 1.15f, p => g0, s * 0.004f, new Color(0.93f, 0.91f, 0.82f), 3, 14, 0.2f);
                int lumps = rng.Next(8, 13);
                for (int k = 0; k < lumps; k++)
                {
                    var p = centre + UFFlat(Range(rng, 0f, 6.3f)) * R * 0.6f * Mathf.Sqrt((float)rng.NextDouble());
                    float lr = R * Range(rng, 0.38f, 0.52f);
                    p.y = g0 + lr * 0.1f;
                    UFEllipsoid(b, p, Vector3.right, Vector3.forward, Vector3.up, lr, lr * Range(rng, 0.8f, 1.1f), lr * 0.62f, Shade(rng, col, 0.06f), 9, 5);
                }
                for (int k = 0; k < 30; k++) // the frothy surface
                {
                    float d = R * 0.7f * Mathf.Sqrt((float)rng.NextDouble());
                    var p = centre + UFFlat(Range(rng, 0f, 6.3f)) * d;
                    p.y = g0 + R * 0.28f * (1f - d * d / (R * R * 0.7f));
                    UFBead(b, p, Vector3.up, R * 0.05f, R * Range(rng, 0.06f, 0.1f), Shade(rng, col * 1.04f, 0.08f), 5, 3);
                }
                if (!old) continue;
                for (int k = 0; k < 4; k++) // crust broken open on the spores
                {
                    float d = R * 0.5f * Mathf.Sqrt((float)rng.NextDouble());
                    var p = centre + UFFlat(Range(rng, 0f, 6.3f)) * d;
                    p.y = g0 + R * 0.36f * (1f - d * d / (R * R * 0.85f));
                    UFEllipsoid(b, p, Vector3.right, Vector3.forward, Vector3.up, R * 0.18f, R * 0.12f, R * 0.05f, new Color(0.2f, 0.16f, 0.14f), 7, 3);
                }
            }
        }

        // Cladonia rangiferina: low, spongy cushions of finely and repeatedly branched, hollow,
        // grey-white stalks, branching mostly in threes, the outer branchlets all nodding one way
        // with fine brownish tips; on tundra and pine-heath ground
        static void UFCladonia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var grey = Color.Lerp(c, new Color(0.84f, 0.85f, 0.81f), 0.45f);
            var tip = new Color(0.5f, 0.42f, 0.33f);
            var nod = UFFlat(Range(rng, 0f, 6.3f));
            int n = rng.NextDouble() < 0.4 ? 2 : 1;
            for (int i = 0; i < n; i++)
            {
                var centre = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(Range(rng, 0f, 6.3f)) * s * 0.9f);
                float Rc = s * (i == 0 ? Range(rng, 0.6f, 0.75f) : Range(rng, 0.38f, 0.5f)), Hc = Rc * Range(rng, 0.6f, 0.75f);
                UFEllipsoid(b, centre, Vector3.right, Vector3.forward, Vector3.up, Rc * 0.92f, Rc * 0.86f, Hc * 0.72f, grey * 0.78f, 12, 6, 0.45f); // the dense inner tangle
                int stems = Mathf.RoundToInt(44 * Rc / (s * 0.7f));
                for (int k = 0; k < stems; k++)
                {
                    float d = Rc * 0.82f * Mathf.Sqrt((float)rng.NextDouble());
                    var radial = UFFlat(Range(rng, 0f, 6.3f));
                    float dome = Hc * 0.72f * Mathf.Sqrt(Mathf.Max(0f, 1f - (d / (Rc * 0.92f)) * (d / (Rc * 0.92f))));
                    var from = centre + radial * d + Vector3.up * dome * 0.75f;
                    float h = Hc * 0.55f * (1f - (d / Rc) * 0.4f);
                    var dir = (Vector3.up + radial * 0.7f * d / Rc + Random3(rng) * 0.2f).normalized;
                    UFCladBranch(b, rng, from, dir, h * 0.5f, s * 0.026f, 1, Shade(rng, grey, 0.06f), tip, nod);
                }
            }
        }

        static void UFCladBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color col, Color tip, Vector3 nod)
        {
            var to = from + dir * len;
            TubeG(b, from, to, r, r * 0.8f, col, 3);
            if (depth < 0)
            {
                TubeG(b, to, to + (dir + nod * 0.9f - Vector3.up * 0.3f).normalized * len * 0.5f, r * 0.8f, r * 0.3f, tip, 3);
                return;
            }
            int k = rng.NextDouble() < 0.25 ? 2 : 3;
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < k; i++)
            {
                var d = (dir * 0.85f + UFFlat(a0 + i * Mathf.PI * 2f / k) * 0.6f + nod * 0.2f * (2 - depth)).normalized;
                UFCladBranch(b, rng, to, d, len * Range(rng, 0.6f, 0.75f), r * 0.72f, depth - 1, col * 1.02f, tip, nod);
            }
        }

        // Parmelia (as P. sulcata, the commonest): a grey-green leafy rosette of flat, overlapping
        // lobes with blunt, notched tips, the centre crowded and crumbly with pale powdery soralia;
        // the underside black; pressed onto the bark of a fallen branch
        static void UFParmelia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float la = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(la);
            var side = Vector3.Cross(Vector3.up, along);
            float len = s * Range(rng, 1.7f, 2f), r = s * 0.55f, cy = root.y + r * 0.6f;
            var p0 = root - along * len * 0.5f; p0.y = cy;
            var p1 = root + along * len * 0.5f; p1.y = cy;
            var bark = new Color(0.4f, 0.36f, 0.3f);
            UFTube(b, new[] { p0, Vector3.Lerp(p0, p1, 0.5f), p1 }, r, r, bark * 0.9f, bark, 14, false);
            foreach (var (e, d) in new[] { (p0, -along), (p1, along) })
                UFLathe(b, e, d, Vector3.up, new[] { new Vector2(0f, 0f), new Vector2(0.75f, 0f), new Vector2(1f, 0f) }, r * 1.01f, 1f,
                        new[] { new Color(0.62f, 0.52f, 0.38f), new Color(0.58f, 0.48f, 0.34f), bark }, 14, 0f, Mathf.PI * 2f);
            System.Func<Vector3, float> gy = p =>
            {
                float z = Vector3.Dot(p - root, side);
                return z * z < r * r ? cy + Mathf.Sqrt(r * r - z * z) : root.y;
            };
            var top = Color.Lerp(c, new Color(0.62f, 0.7f, 0.66f), 0.25f);
            int n = rng.NextDouble() < 0.6 ? 2 : 1;
            for (int i = 0; i < n; i++)
            {
                var at = root + along * len * (i == 0 ? Range(rng, -0.12f, 0.12f) : Range(rng, 0.28f, 0.36f) * (rng.NextDouble() < 0.5 ? -1f : 1f)) + side * Range(rng, -0.05f, 0.05f) * s;
                float R = s * (i == 0 ? Range(rng, 0.46f, 0.52f) : Range(rng, 0.26f, 0.32f));
                UFRosette(b, rng, at, R, rng.Next(15, 20), 0.3f, 0.22f, Shade(rng, top, 0.05f), new Color(0.1f, 0.09f, 0.08f), 1, 0.45f, gy, s * 0.01f);
                UFRosette(b, rng, at, R * 0.6f, rng.Next(9, 12), 0.34f, 0.3f, Shade(rng, top * 1.04f, 0.05f), new Color(0.1f, 0.09f, 0.08f), 1, 0.5f, gy, s * 0.025f); // younger lobes crowding the centre
                for (int k = 0; k < 14; k++) // pale powdery soralia toward the centre
                {
                    var p = at + UFFlat(Range(rng, 0f, 6.3f)) * R * 0.5f * Mathf.Sqrt((float)rng.NextDouble());
                    p.y = gy(p) + s * 0.03f;
                    UFBead(b, p, Vector3.up, R * 0.025f, R * Range(rng, 0.04f, 0.07f), new Color(0.82f, 0.85f, 0.8f), 5, 2);
                }
            }
        }

        // Rhizocarpon geographicum: on a boulder, crusts of tiny, flat, angular yellow-green tiles
        // (areoles) set in a black base (the prothallus) that shows between them and as a black rim
        // round each thallus, like countries on a map; minute black fruit bodies between the tiles
        static void UFRhizocarpon(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var areole = new[] { new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(0.85f, 0.35f), new Vector2(0f, 0.42f) };
            var black = new Color(0.08f, 0.08f, 0.07f);
            var yg = Color.Lerp(c, new Color(0.76f, 0.84f, 0.26f), 0.35f);
            int stones = rng.NextDouble() < 0.4 ? 2 : 1;
            for (int st = 0; st < stones; st++)
            {
                float k0 = st == 0 ? 1f : 0.65f;
                var centre = root + (st == 0 ? Jitter(rng, s * 0.1f) : UFFlat(Range(rng, 0f, 6.3f)) * s * 1.05f);
                float rx = s * Range(rng, 0.85f, 1.1f) * k0, rz = rx * Range(rng, 0.7f, 0.9f), ry = s * Range(rng, 0.35f, 0.5f) * k0;
                var gy = UFStone(b, centre - Vector3.up * ry * 0.15f, rx, ry, rz, Shade(rng, UFStoneGrey, 0.06f), root.y);
                int thalli = st == 0 ? rng.Next(2, 4) : rng.Next(1, 3);
                for (int t = 0; t < thalli; t++)
                {
                    var tc = centre + (t == 0 ? Jitter(rng, rx * 0.15f) : UFFlat(Range(rng, 0f, 6.3f)) * rx * Range(rng, 0.4f, 0.55f));
                    float R = rx * (t == 0 ? Range(rng, 0.55f, 0.68f) : Range(rng, 0.3f, 0.4f));
                    UFDrape(b, rng, tc, R, gy, s * 0.006f, black, 4, 16, 0.15f);
                    float step = R * 0.21f;
                    var col = Shade(rng, yg, 0.06f);
                    for (float x = -R; x <= R; x += step)
                        for (float z = -R; z <= R; z += step)
                        {
                            var p = tc + new Vector3(x, 0f, z) + Jitter(rng, step * 0.18f);
                            var off = p - tc; off.y = 0f;
                            if (off.magnitude > R * 0.85f || rng.NextDouble() < 0.12) continue;
                            float ar = step * Range(rng, 0.5f, 0.6f);
                            p.y = gy(p) + s * 0.005f;
                            UFLathe(b, p, Vector3.up, UFFlat(Range(rng, 0f, 6.3f)), areole, ar, ar * 0.6f,
                                    new[] { col * 0.6f, col * 0.85f, Shade(rng, col, 0.08f), col * 1.04f }, 5, 0f, Mathf.PI * 2f);
                        }
                    for (int k = rng.Next(4, 8); k > 0; k--) // the black fruit bodies
                    {
                        var p = tc + UFFlat(Range(rng, 0f, 6.3f)) * R * 0.7f * Mathf.Sqrt((float)rng.NextDouble());
                        p.y = gy(p) + s * 0.01f;
                        UFBead(b, p, Vector3.up, step * 0.12f, step * 0.25f, black * 1.3f, 5, 2);
                    }
                }
            }
        }

        // Spongiophyton (Devonian; probably an early lichen): flat, leathery, strap-shaped thalli a
        // few millimetres wide, forking again and again in twos, lying pressed to bare ground in
        // little spreading clumps; their upper surface pitted with pores (too fine to model)
        static void UFSpongiophyton(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float g0 = root.y;
            System.Func<Vector3, float> gy = p => g0;
            var under = Color.Lerp(c, new Color(0.62f, 0.6f, 0.48f), 0.4f);
            int n = rng.Next(2, 4);
            for (int i = 0; i < n; i++)
            {
                var at = root + (i == 0 ? Jitter(rng, s * 0.1f) : Jitter(rng, s * 0.75f));
                int straps = rng.Next(3, 5);
                float a0 = Range(rng, 0f, 6.3f);
                for (int k = 0; k < straps; k++)
                {
                    var dir = UFFlat(a0 + k * Mathf.PI * 2f / straps + Range(rng, -0.3f, 0.3f));
                    float len = s * Range(rng, 0.28f, 0.4f);
                    UFLobe(b, rng, at + dir * s * 0.03f, dir, len, s * 0.07f, s * 0.08f, 0.35f, Shade(rng, c, 0.07f), under, 2, 0.36f, gy, s * 0.006f, null, false, 4);
                }
            }
        }

        // A fallen log or branch lying on the ground in a random direction: a bark tube with cut ends
        // showing the wood. Returns its ends, its direction, the sideways direction and its radius.
        static (Vector3 p0, Vector3 p1, Vector3 along, Vector3 side, float r) UFLog(Builder b, System.Random rng, Vector3 root, float len, float r, Color bark, Color wood, int sides = 12)
        {
            var along = UFFlat(Range(rng, 0f, Mathf.PI));
            var side = Vector3.Cross(Vector3.up, along);
            var p0 = root - along * len * 0.5f + Vector3.up * r * 0.8f;
            var p1 = root + along * len * 0.5f + Vector3.up * r * 0.75f;
            var mid = Vector3.Lerp(p0, p1, 0.5f) + side * Range(rng, -0.08f, 0.08f) * r + Vector3.up * r * 0.03f;
            UFTube(b, new[] { p0, mid, p1 }, r, r * 0.9f, bark * 0.9f, bark, sides, false);
            foreach (var (e, d, rr) in new[] { (p0, -along, r), (p1, along, r * 0.9f) })
                UFLathe(b, e, d, Vector3.up, new[] { new Vector2(0f, 0f), new Vector2(0.75f, 0f), new Vector2(1f, 0f) }, rr * 1.01f, 1f,
                        new[] { wood, wood * 0.92f, bark }, sides, 0f, Mathf.PI * 2f);
            return (p0, p1, along, side, r);
        }

        // The point on a UFLog's surface at t along it, turned `ang` from the top toward `side`
        static (Vector3 p, Vector3 n) UFLogP(Vector3 p0, Vector3 p1, Vector3 side, float r, float t, float ang)
        {
            var n = (Vector3.up * Mathf.Cos(ang) + side * Mathf.Sin(ang)).normalized;
            return (Vector3.Lerp(p0, p1, t) + n * r * Mathf.Lerp(1f, 0.9f, t), n);
        }

        // An open cup fungus (apothecium): the outer skin from the base up to the rim, the inner face
        // (where the spores form) from the rim down to the centre; angles a0..a1 short of a full turn
        // leave it split down one side, as orange-peel cups often are
        static void UFCup(Builder b, Vector3 at, Vector3 up, Vector3 fwd, float R, float H, Color outC, Color inC, int segs, float widen,
                          System.Func<float, Vector2> wave, float a0 = 0f, float a1 = Mathf.PI * 2f)
        {
            var outer = new[] { new Vector2(0f, 0f), new Vector2(0.3f, 0.06f), new Vector2(0.66f, 0.3f), new Vector2(0.9f, 0.66f), new Vector2(1f, 0.94f), new Vector2(0.98f, 1f) };
            var inner = new[] { new Vector2(0.98f, 1f), new Vector2(0.88f, 0.9f), new Vector2(0.62f, 0.6f), new Vector2(0.3f, 0.42f), new Vector2(0f, 0.36f) };
            UFLathe(b, at, up, fwd, outer, R, H, Gradient(outC * 0.8f, outC, outer.Length), segs, a0, a1, widen, wave);
            UFLathe(b, at, up, fwd, inner, R, H, new[] { inC * 1.05f, inC, inC * 0.96f, inC * 0.9f, inC * 0.85f }, segs, a0, a1, widen, wave, -5f);
        }

        // A kidney-shaped cap's outline for UFLathe/UFCapLathe: a notch toward the back (angle pi from
        // fwd, where the stalk joins) and a slight wobble round the margin
        static System.Func<float, Vector2> UFKidney(System.Random rng, float notch)
        {
            float ph = Range(rng, 0f, 6.3f);
            return a =>
            {
                float d = Mathf.DeltaAngle(a * Mathf.Rad2Deg, 180f) * Mathf.Deg2Rad;
                return new Vector2(-notch * Mathf.Exp(-d * d / 0.12f) + 0.04f * Mathf.Sin(a * 3f + ph), 0.04f * Mathf.Sin(a * 4f + ph));
            };
        }

        // Chlorociboria aeruginascens: a fallen, barkless hardwood branch whose rotting wood is stained
        // blue-green right through, dotted with tiny turquoise cups (2-6 mm): shallow discs and little
        // ears on short, often off-centre stalks, many tilted sideways, scattered along its top and
        // flanks, single or in small groups
        static void UFChlorociboria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var teal = Color.Lerp(c, new Color(0.22f, 0.72f, 0.7f), 0.5f);
            var stain = Color.Lerp(UFRotWood * 0.75f, new Color(0.18f, 0.36f, 0.34f), 0.55f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root, s * Range(rng, 2f, 2.4f), s * 0.2f, stain, Color.Lerp(stain, teal, 0.45f), 12);
            for (int k = rng.Next(4, 7); k > 0; k--) // slivers of bleached, flaking wood among the stain, running with the grain
            {
                var (sp, sn) = UFLogP(p0, p1, side, r, Range(rng, 0.1f, 0.9f), Range(rng, -1.2f, 1.2f));
                UFEllipsoid(b, sp, along, Vector3.Cross(sn, along), sn, r * Range(rng, 0.5f, 0.9f), r * Range(rng, 0.12f, 0.2f), r * 0.06f,
                            Shade(rng, new Color(0.5f, 0.45f, 0.36f), 0.08f), 7, 3);
            }
            int n = rng.Next(16, 26);
            Vector3 lastFoot = p0; float lastT = 0.5f;
            for (int i = 0; i < n; i++)
            {
                float t = i > 0 && rng.NextDouble() < 0.45 ? Mathf.Clamp(lastT + Range(rng, -0.06f, 0.06f), 0.05f, 0.95f) : Range(rng, 0.06f, 0.94f);
                var (foot, nrm) = UFLogP(p0, p1, side, r, t, Range(rng, -1.4f, 1.4f));
                lastT = t; lastFoot = foot;
                float R = s * (rng.NextDouble() < 0.3 ? Range(rng, 0.09f, 0.12f) : Range(rng, 0.045f, 0.08f));
                var up = (nrm + Vector3.up * 0.4f + Random3(rng) * 0.45f).normalized;
                float st = R * Range(rng, 0.35f, 0.8f);
                var col = Shade(rng, teal, 0.07f);
                TubeG(b, foot - nrm * r * 0.05f, foot + up * st, R * 0.2f, R * 0.15f, col * 0.82f, 5);
                var fwd = Vector3.Cross(up, along).normalized;
                UFCup(b, foot + up * st * 0.9f - fwd * R * Range(rng, 0f, 0.25f), up, fwd, R, R * Range(rng, 0.3f, 0.45f), col * 0.9f, col * 1.08f, 12,
                      Range(rng, 0.8f, 1.1f), UFWave(rng, 0.08f, 0.1f, rng.Next(2, 4)));
            }
        }

        // Aleuria aurantia: bright orange, stalkless, irregular cups 2-10 cm on bare, disturbed soil and
        // gravel, often several pressed together, contorted, split down one side and splayed open like
        // bits of discarded orange peel; inside smooth vivid orange, outside paler with a whitish down
        static void UFAleuria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var orange = Color.Lerp(c, new Color(1f, 0.45f, 0.06f), 0.3f);
            var outside = Color.Lerp(orange, new Color(1f, 0.84f, 0.66f), 0.42f);
            UFDrape(b, rng, root, s * 1.25f, p => root.y, s * 0.004f, new Color(0.42f, 0.34f, 0.26f), 3, 14, 0.2f); // the bare soil
            for (int k = rng.Next(10, 16); k > 0; k--) // gravel
                AddBlob(b, rng, root + Jitter(rng, s * 1.05f), s * Range(rng, 0.05f, 0.12f), 0.55f, 0, Shade(rng, new Color(0.5f, 0.49f, 0.47f), 0.15f), angular: true);
            int n = rng.Next(3, 7);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(a0 + i * 1.4f + Range(rng, -0.3f, 0.3f)) * s * Range(rng, 0.3f, 0.7f));
                float R = s * (i == 0 ? Range(rng, 0.5f, 0.62f) : Range(rng, 0.28f, 0.45f)), H = R * Range(rng, 0.85f, 1.1f);
                var up = (Vector3.up + Random3(rng) * 0.4f).normalized;
                var fwd = Vector3.Cross(up, Vector3.right).normalized;
                bool split = rng.NextDouble() < 0.5;
                float s0 = Range(rng, 0f, 6.3f), s1 = s0 + (split ? Range(rng, 4.6f, 5.6f) : Mathf.PI * 2f);
                UFCup(b, foot - up * R * 0.04f, up, fwd, R, H, Shade(rng, outside, 0.04f), Shade(rng, orange, 0.04f), 18, Range(rng, 0.75f, 1.2f),
                      UFWave(rng, 0.12f, 0.16f, rng.Next(2, 5)), s0, s1);
            }
        }

        // Panellus stipticus: dense, overlapping shingles of small kidney- to fan-shaped caps 1-3 cm,
        // pale tan to cinnamon with a finely scurfy top, each on a stubby stalk at its back edge,
        // crowded along the flank of a dead hardwood log; the close, forked gills glow green at night
        // (drawn tinted with the glow)
        static void UFPanellus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.1f, 0.12f), new Vector2(0.5f, 0.06f), new Vector2(0.9f, 0f), new Vector2(1f, 0.05f), new Vector2(0.94f, 0.17f),
                               new Vector2(0.7f, 0.27f), new Vector2(0.35f, 0.32f), new Vector2(0f, 0.32f) };
            var bark = new Color(0.36f, 0.3f, 0.25f);
            float r = s * 0.3f, h = s * Range(rng, 0.85f, 1.05f);
            var trunkAt = root + Jitter(rng, s * 0.1f);
            UFStump(b, rng, trunkAt, r, h, bark, new Color(0.6f, 0.5f, 0.38f));
            var tan = Color.Lerp(c, new Color(0.8f, 0.64f, 0.44f), 0.85f);
            var gill = Color.Lerp(c, new Color(0.85f, 0.75f, 0.5f), 0.4f) * 1.2f;
            int groups = rng.Next(2, 4);
            float ca = Range(rng, 0f, 6.3f);
            for (int g = 0; g < groups; g++)
            {
                float ga = ca + Range(rng, -1.2f, 1.2f), gh = h * Range(rng, 0.25f, 0.75f);
                int n = rng.Next(5, 9);
                for (int j = 0; j < n; j++) // a shingled column of caps up the stump's flank
                {
                    var nrm = UFFlat(ga + Range(rng, -0.5f, 0.5f));
                    var wall = trunkAt + nrm * r * 0.96f + Vector3.up * Mathf.Clamp(gh + (j - n * 0.5f) * s * 0.09f, h * 0.08f, h * 0.95f);
                    var outD = nrm;
                    float R = s * Range(rng, 0.11f, 0.18f);
                    var up = (Vector3.up + outD * Range(rng, 0.05f, 0.35f) + Random3(rng) * 0.1f).normalized;
                    var at = wall + outD * R * 0.75f;
                    var wave = UFKidney(rng, 0.3f);
                    var cap = Shade(rng, tan, 0.07f);
                    UFCapLathe(b, at, up, outD, prof, 3, R, cap * 1.06f, cap * 0.86f, gill, 12, 1.2f, wave);
                    for (int k = 0; k < 12; k++)
                    {
                        float a = (k + 0.5f) * Mathf.PI * 2f / 12f;
                        var q0 = UFLatheP(at, up, outD, prof, R, R, 0f, a, 1.2f, wave);
                        var q1 = UFLatheP(at, up, outD, prof, R, R, 1.85f, a, 1.2f, wave);
                        TubeG(b, q0 - up * R * 0.01f, q1 - up * R * 0.025f, R * 0.035f, R * 0.02f, gill * 0.85f, 3);
                    }
                    TubeG(b, wall - nrm * r * 0.05f, at - outD * R * 0.5f - up * R * 0.02f, R * 0.17f, R * 0.13f, cap * 0.92f, 5); // the stub of stalk
                }
            }
        }

        // Neonothopanus gardneri: tight clusters of funnel-shaped caps 2-9 cm, ochre-orange to tawny
        // with a paler, wavy margin, cream gills running down short, off-centre stems fused at the
        // base, rising from the fibrous foot of a young coconut or babassu palm; the whole fruit glows
        // yellow-green at night (the gills drawn tinted with the glow)
        static void UFNeonothopanus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.14f, -0.3f), new Vector2(0.45f, -0.06f), new Vector2(0.82f, 0.12f), new Vector2(1f, 0.22f), new Vector2(0.92f, 0.26f),
                               new Vector2(0.62f, 0.15f), new Vector2(0.32f, 0.05f), new Vector2(0.1f, 0f), new Vector2(0f, 0.01f) };
            var palm = new Color(0.44f, 0.37f, 0.28f);
            var trunkAt = root + Jitter(rng, s * 0.1f);
            float tr = s * 0.3f, th = s * Range(rng, 0.9f, 1.1f);
            UFTube(b, new[] { trunkAt - Vector3.up * s * 0.05f, trunkAt + Vector3.up * th * 0.5f, trunkAt + Vector3.up * th }, tr * 1.2f, tr, palm * 0.8f, palm, 12, true);
            float sa = Range(rng, 0f, 6.3f);
            for (int k = 0; k < 12; k++) // the old leaf-base boots, flat and spiralling up the trunk
            {
                float h = th * (0.2f + k * 0.065f);
                var d = UFFlat(sa + k * 2.4f);
                var at = trunkAt + d * tr * 0.92f + Vector3.up * h;
                UFEllipsoid(b, at, Vector3.Cross(Vector3.up, d), d, (Vector3.up + d * 0.35f).normalized, tr * 0.42f, tr * 0.12f, s * 0.16f, Shade(rng, palm * 1.12f, 0.1f), 7, 4);
            }
            var frond = new Color(0.34f, 0.46f, 0.2f);
            for (int k = 0; k < 5; k++) // a crown of young fronds: arching stalks with paired leaflets
            {
                var d = UFFlat(sa + k * 1.26f + Range(rng, -0.2f, 0.2f));
                var top = trunkAt + Vector3.up * th * 0.98f;
                var rach = Spine(rng, top, (Vector3.up * 0.9f + d * 0.45f).normalized, s * Range(rng, 1.3f, 1.7f), 7, d * 1.2f - Vector3.up * 0.9f, 0.02f);
                UFTube(b, rach, s * 0.05f, s * 0.015f, frond * 0.8f, frond, 5, false);
                var sideD = Vector3.Cross(Vector3.up, d).normalized;
                for (int j = 2; j < rach.Length; j++)
                    for (int q = -1; q <= 1; q += 2)
                    {
                        var dir = (sideD * q + d * 0.5f - Vector3.up * 0.35f).normalized;
                        TubeG(b, rach[j], rach[j] + dir * s * Range(rng, 0.28f, 0.4f) * (1.2f - j * 0.08f), s * 0.03f, s * 0.008f, Shade(rng, frond, 0.08f), 3);
                    }
            }
            for (int k = rng.Next(8, 13); k > 0; k--) // the mat of fibrous roots at the foot
            {
                var d = UFFlat(Range(rng, 0f, 6.3f));
                TubeG(b, trunkAt + d * tr * 0.9f + Vector3.up * s * Range(rng, 0.05f, 0.2f), trunkAt + d * tr * Range(rng, 1.5f, 2f) - Vector3.up * s * 0.02f,
                     s * 0.025f, s * 0.018f, palm * 0.7f, 4);
            }
            var ochre = Color.Lerp(c, new Color(0.8f, 0.5f, 0.2f), 0.82f);
            var rimC = Color.Lerp(ochre, new Color(0.96f, 0.84f, 0.5f), 0.45f);
            var gill = Color.Lerp(c, new Color(0.95f, 0.9f, 0.65f), 0.5f) * 1.1f;
            int clusters = rng.NextDouble() < 0.5 ? 2 : 1;
            float ca = Range(rng, 0f, 6.3f);
            for (int q = 0; q < clusters; q++)
            {
                var od = UFFlat(ca + q * Range(rng, 2f, 3.5f));
                var basePt = trunkAt + od * tr * 1.35f + Vector3.up * s * 0.05f;
                int n = rng.Next(4, 8);
                for (int i = 0; i < n; i++)
                {
                    var off = Jitter(rng, s * 0.12f);
                    var o = (od + (off.sqrMagnitude > 1e-6f ? off.normalized * 0.8f : Vector3.zero)).normalized;
                    float H = s * Range(rng, 0.35f, 0.7f), R = s * Range(rng, 0.22f, 0.36f);
                    var stem = Spine(rng, basePt + off * 0.5f, (Vector3.up + o * 0.5f).normalized, H, 6, Vector3.up * 0.5f + o * 0.15f, 0.05f);
                    var cap = Shade(rng, ochre, 0.06f);
                    UFAgaric(b, rng, stem, R * 0.16f, 0.8f, -1f, cap, prof, 3, R, Shade(rng, rimC, 0.04f), cap * 0.85f, gill, Color.Lerp(cap, Color.white, 0.35f), cap * 0.75f, 20,
                             UFWave(rng, 0.07f, 0.12f, rng.Next(3, 6)), 14);
                }
            }
        }

        // Mycena chlorophos: small, pale bonnets on fallen bamboo and twigs: caps 1-3 cm, convex then
        // flat with a sunken, darker grey-brown centre, translucent and grooved (striate) out to a
        // scalloped margin, pale grey-white; short, thin, translucent white stems; the whole
        // mushroom glows pale green at night (drawn faintly tinted with the glow)
        static void UFMycenaChlorophos(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.12f, 0.2f), new Vector2(0.55f, 0.1f), new Vector2(0.92f, 0.01f), new Vector2(1f, 0.03f), new Vector2(0.94f, 0.12f),
                               new Vector2(0.75f, 0.2f), new Vector2(0.45f, 0.24f), new Vector2(0.2f, 0.22f), new Vector2(0f, 0.18f) };
            var straw = new Color(0.62f, 0.54f, 0.36f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root, s * Range(rng, 2.1f, 2.5f), s * 0.12f, straw, new Color(0.25f, 0.2f, 0.14f), 10);
            for (int k = 0; k < 3; k++) // the bamboo's nodes
            {
                float t = 0.15f + k * 0.33f + Range(rng, -0.04f, 0.04f);
                UFBead(b, Vector3.Lerp(p0, p1, t), along, r * 0.12f, r * Mathf.Lerp(1.08f, 0.98f, t), straw * 0.78f, 10, 3);
            }
            var twigs = new List<(Vector3 a, Vector3 z)>();
            for (int k = 0; k < 2; k++) // fallen twigs across it
            {
                var d = UFTurn(along, Range(rng, 0.8f, 2.3f));
                var m = Vector3.Lerp(p0, p1, Range(rng, 0.2f, 0.8f)) + side * Range(rng, -0.5f, 0.5f) * s;
                var a = m - d * s * 0.8f; a.y = root.y + s * 0.03f;
                var z = m + d * s * 0.8f; z.y = root.y + s * 0.03f;
                TubeG(b, a, z, s * 0.035f, s * 0.025f, new Color(0.32f, 0.24f, 0.17f), 5);
                twigs.Add((a, z));
            }
            var rimC = Color.Lerp(new Color(0.88f, 0.88f, 0.84f), c, 0.22f);
            var centre = Color.Lerp(new Color(0.5f, 0.46f, 0.4f), c, 0.18f);
            var gill = Color.Lerp(new Color(0.95f, 0.95f, 0.92f), c, 0.35f);
            var stemC = Color.Lerp(new Color(0.92f, 0.92f, 0.88f), c, 0.2f);
            int n = rng.Next(7, 12);
            for (int i = 0; i < n; i++)
            {
                Vector3 foot, nrm;
                if (i < 2 && twigs.Count > i) { foot = Vector3.Lerp(twigs[i].a, twigs[i].z, Range(rng, 0.25f, 0.75f)) + Vector3.up * s * 0.03f; nrm = Vector3.up; }
                else (foot, nrm) = UFLogP(p0, p1, side, r, Range(rng, 0.06f, 0.94f), Range(rng, -1f, 1f));
                float H = s * Range(rng, 0.16f, 0.32f), R = s * Range(rng, 0.1f, 0.19f);
                var stem = Spine(rng, foot, (nrm * 0.4f + Vector3.up * 0.8f).normalized, H, 5, Vector3.up * 0.4f + Random3(rng) * 0.25f, 0.06f);
                var cap = Shade(rng, rimC, 0.04f);
                var (at, up, fwd) = UFAgaric(b, rng, stem, R * 0.09f, 1.5f, -1f, cap, prof, 3, R, cap, centre, gill, stemC, stemC * 0.9f, 16, UFWave(rng, 0.03f, 0.02f, 7), 14);
                for (int k = 0; k < 14; k++) // the grooves of the translucent, striate cap
                {
                    float a = (k + 0.5f) * Mathf.PI * 2f / 14f;
                    TubeG(b, UFLatheP(at, up, fwd, prof, R, R, 3.2f, a) + up * R * 0.012f, UFLatheP(at, up, fwd, prof, R, R, 6.4f, a) + up * R * 0.012f,
                         R * 0.014f, R * 0.012f, Color.Lerp(cap, centre, 0.55f), 3);
                }
            }
        }

        // A tuft of mould, hugely enlarged: a cushion of tiny round beads with short hairs standing
        // off it, lying on a surface (height gy) round c
        static void UFFuzz(Builder b, System.Random rng, Vector3 c, float R, System.Func<Vector3, float> gy, Color col, int beads, float hair = 0.4f)
        {
            for (int k = 0; k < beads; k++)
            {
                float d = R * Mathf.Sqrt((float)rng.NextDouble());
                var p = c + UFFlat(Range(rng, 0f, 6.3f)) * d;
                float br = R * Range(rng, 0.14f, 0.24f) * (1.1f - 0.5f * d / R);
                p.y = gy(p) + br * 0.3f;
                UFBead(b, p, Vector3.up, br * 0.6f, br, Shade(rng, col, 0.05f), 6, 3);
                if (rng.NextDouble() < hair)
                {
                    var h = (Vector3.up + Random3(rng) * 0.7f).normalized;
                    TubeG(b, p + h * br * 0.4f, p + h * br * Range(rng, 1.4f, 2.2f), br * 0.12f, br * 0.05f, col * 1.02f, 3);
                }
            }
        }

        // A little brown bat (Myotis) hibernating head-down on a cave wall at `at` (wall normal n),
        // body length L: furred body, head with ears and muzzle, wings folded against its sides, the
        // feet gripping above; with white-nose, a white fuzz of the fungus on the muzzle, ears and
        // forearms
        static void UFBat(Builder b, System.Random rng, Vector3 at, Vector3 n, float L, Color fuzz)
        {
            var u = (Vector3.up - n * Vector3.Dot(Vector3.up, n)).normalized; // toward the feet
            var v = Vector3.Cross(n, u);
            var fur = Shade(rng, new Color(0.46f, 0.34f, 0.22f), 0.08f);
            var skin = new Color(0.2f, 0.15f, 0.12f);
            var body = at + n * L * 0.2f;
            UFEllipsoid(b, body, v, n, u, L * 0.2f, L * 0.17f, L * 0.36f, fur, 10, 6);
            var head = body - u * L * 0.44f + n * L * 0.03f;
            UFEllipsoid(b, head, v, n, u, L * 0.13f, L * 0.12f, L * 0.14f, fur * 0.95f, 9, 5);
            var muzzle = head - u * L * 0.13f + n * L * 0.04f;
            UFBead(b, muzzle, (-u + n * 0.4f).normalized, L * 0.07f, L * 0.06f, skin, 6, 3);
            for (int q = -1; q <= 1; q += 2)
            {
                var earD = (-u * 0.2f + v * q * 0.7f + n * 0.4f).normalized;
                UFBead(b, head + v * q * L * 0.08f + n * L * 0.04f + earD * L * 0.06f, earD, L * 0.08f, L * 0.035f, skin, 5, 3);
                // the folded wing: a dark, flattened sheath along the side, the forearm its ridge
                var wc = body + v * q * L * 0.19f + n * L * 0.02f - u * L * 0.05f;
                UFEllipsoid(b, wc, v, n, u, L * 0.06f, L * 0.13f, L * 0.42f, skin * 1.1f, 7, 4);
                TubeG(b, wc + n * L * 0.1f + u * L * 0.38f, wc + n * L * 0.1f - u * L * 0.4f, L * 0.03f, L * 0.025f, skin * 1.3f, 4);
                TubeG(b, body + u * L * 0.32f + v * q * L * 0.07f, at + u * L * 0.44f + v * q * L * 0.08f + n * L * 0.03f, L * 0.025f, L * 0.02f, skin, 4); // the feet
                for (int k = 0; k < 4; k++) // white fuzz on the forearm
                    UFBead(b, wc + n * L * 0.12f - u * L * Range(rng, -0.3f, 0.35f) + v * q * L * 0.02f, n, L * 0.025f, L * Range(rng, 0.03f, 0.05f), Shade(rng, fuzz, 0.04f), 5, 2);
                UFBead(b, head + v * q * L * 0.1f + n * L * 0.12f, n, L * 0.02f, L * 0.035f, fuzz, 5, 2); // on the ear
            }
            for (int k = 0; k < 6; k++) // the white muzzle
                UFBead(b, muzzle + (Random3(rng) * 0.5f - u * 0.4f + n * 0.4f).normalized * L * 0.06f, n, L * 0.025f, L * Range(rng, 0.03f, 0.045f), Shade(rng, fuzz, 0.04f), 5, 2);
        }

        // Pseudogymnoascus destructans: microscopic, so drawn as a player would know it: the
        // white-nose syndrome of hibernating bats, a fuzzy white bloom on the muzzles, ears and wings
        // of little brown bats hanging on a cold cave wall, and powdery white patches of the mould
        // on the rock between them
        static void UFPseudogymnoascus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var white = Color.Lerp(c, Color.white, 0.2f);
            float rx = s * Range(rng, 0.7f, 0.85f), ry = s * Range(rng, 0.8f, 0.95f), rz = s * Range(rng, 0.5f, 0.6f);
            var rc = root + Jitter(rng, s * 0.08f) + Vector3.up * ry * 0.55f;
            var rock = Shade(rng, new Color(0.5f, 0.47f, 0.43f), 0.05f);
            UFEllipsoid(b, rc, Vector3.right, Vector3.forward, Vector3.up, rx, rz, ry, rock, 14, 8, 0.4f);
            for (int k = rng.Next(3, 6); k > 0; k--) // knobbly rock
            {
                var d = UFFlat(Range(rng, 0f, 6.3f));
                AddBlob(b, rng, rc + new Vector3(d.x * rx, Range(rng, -0.3f, 0.5f) * ry, d.z * rz) * 0.85f, s * Range(rng, 0.2f, 0.32f), 0.8f, 1, Shade(rng, rock, 0.06f));
            }
            (Vector3 p, Vector3 n) Wall(float a, float e)
            {
                var p = rc + new Vector3(Mathf.Cos(e) * Mathf.Cos(a) * rx, Mathf.Sin(e) * ry, Mathf.Cos(e) * Mathf.Sin(a) * rz);
                var n = new Vector3((p.x - rc.x) / (rx * rx), (p.y - rc.y) / (ry * ry), (p.z - rc.z) / (rz * rz)).normalized;
                return (p, n);
            }
            int bats = rng.Next(2, 5);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < bats; i++)
            {
                var (p, n) = Wall(a0 + i * Mathf.PI * 2f / bats + Range(rng, -0.3f, 0.3f), Range(rng, 0f, 0.3f));
                UFBat(b, rng, p, n, s * Range(rng, 0.5f, 0.58f), white);
            }
            for (int k = rng.Next(4, 7); k > 0; k--) // the mould on the rock itself
            {
                var (p, n) = Wall(Range(rng, 0f, 6.3f), Range(rng, -0.4f, 0.6f));
                var t = Vector3.Cross(n, Vector3.up).normalized;
                var w = Vector3.Cross(t, n);
                for (int j = rng.Next(10, 16); j > 0; j--)
                {
                    float d = Mathf.Sqrt((float)rng.NextDouble()), a = Range(rng, 0f, 6.3f);
                    var q = p + (t * Mathf.Cos(a) + w * Mathf.Sin(a)) * d * s * 0.16f;
                    UFBead(b, q, n, s * 0.012f, s * Range(rng, 0.02f, 0.04f) * (1.2f - d * 0.6f), Shade(rng, white * 0.95f, 0.05f), 5, 2);
                }
            }
        }

        // A round mould colony on a surface (height gy): a felt of the coloured, spore-bearing centre
        // in faint concentric zones, ringed by the white margin of new growth
        static void UFColony(Builder b, System.Random rng, Vector3 c, float R, System.Func<Vector3, float> gy, float lift, Color spore, Color rim)
        {
            UFDrape(b, rng, c, R, gy, lift, rim, 2, 12, 0.12f);
            UFDrape(b, rng, c, R * 0.78f, gy, lift * 2f, spore, 2, 12, 0.1f);
            UFDrape(b, rng, c, R * 0.45f, gy, lift * 3f, spore * 0.85f, 1, 10, 0.1f);
            for (int k = 0; k < 8; k++) // the powdery spore heads
            {
                var p = c + UFFlat(Range(rng, 0f, 6.3f)) * R * 0.7f * Mathf.Sqrt((float)rng.NextDouble());
                p.y = gy(p) + lift * 3f;
                UFBead(b, p, Vector3.up, R * 0.04f, R * Range(rng, 0.07f, 0.1f), Shade(rng, spore * 1.05f, 0.06f), 5, 2);
            }
        }

        // Penicillium: microscopic brush-like spore heads, so drawn as a player would know it: velvety
        // blue-green mould colonies with white margins, spread over fallen fruit (dropped under a fruit
        // bats' roost) and a scrap of rotting wood on a damp cave floor
        static void UFPenicillium(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var spore = Color.Lerp(c, new Color(0.28f, 0.58f, 0.56f), 0.5f);
            var rim = new Color(0.93f, 0.93f, 0.88f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root + UFFlat(Range(rng, 0f, 6.3f)) * s * 0.45f, s * Range(rng, 1.1f, 1.4f), s * 0.16f, UFRotWood * 0.85f, UFRotWood * 1.2f, 10);
            System.Func<Vector3, float> logY = p =>
            {
                float z = Vector3.Dot(p - p0, side);
                return z * z < r * r ? p0.y + Mathf.Sqrt(r * r - z * z) : root.y;
            };
            for (int k = rng.Next(2, 4); k > 0; k--)
                UFColony(b, rng, Vector3.Lerp(p0, p1, Range(rng, 0.2f, 0.8f)), r * Range(rng, 0.5f, 0.7f), logY, s * 0.006f, Shade(rng, spore, 0.06f), rim);
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var fc = root + UFFlat(a0 + i * 2.1f) * s * Range(rng, 0.25f, 0.6f);
                float fr = s * Range(rng, 0.2f, 0.28f);
                fc.y = root.y + fr * 0.5f;
                var flesh = Shade(rng, new Color(0.66f, 0.5f, 0.24f), 0.08f);
                UFEllipsoid(b, fc, Vector3.right, Vector3.forward, Vector3.up, fr, fr * Range(rng, 0.85f, 1f), fr * 0.62f, flesh, 12, 7, 0.4f); // a soft, slumping fruit
                var c0 = fc; float cr = fr, cy = fr * 0.62f;
                System.Func<Vector3, float> fy = p =>
                {
                    float dx = (p.x - c0.x) / cr, dz = (p.z - c0.z) / cr, q = 1f - dx * dx - dz * dz;
                    return q > 0f ? c0.y + cy * Mathf.Sqrt(q) : root.y;
                };
                UFColony(b, rng, fc + Jitter(rng, fr * 0.1f), fr * Range(rng, 0.8f, 0.92f), fy, s * 0.008f, Shade(rng, spore, 0.06f), rim);
                for (int k = rng.Next(0, 3); k > 0; k--) // smaller satellite colonies
                    UFColony(b, rng, fc + UFFlat(Range(rng, 0f, 6.3f)) * fr * 0.55f, fr * Range(rng, 0.2f, 0.3f), fy, s * 0.012f, Shade(rng, spore, 0.06f), rim);
            }
        }

        // Histoplasma capsulatum: microscopic, so drawn as a player would know where it lives: heaps of
        // dark bat guano on a cave floor, crumbly with dry pellets, patched with white, cottony tufts of
        // the mould
        static void UFHistoplasma(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var guano = new Color(0.25f, 0.18f, 0.12f);
            var white = Color.Lerp(c, Color.white, 0.2f);
            int heaps = rng.Next(1, 3);
            for (int i = 0; i < heaps; i++)
            {
                var hc = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(Range(rng, 0f, 6.3f)) * s * 0.8f);
                float R = s * (i == 0 ? Range(rng, 0.8f, 0.95f) : Range(rng, 0.4f, 0.5f)), H = R * Range(rng, 0.32f, 0.42f);
                UFEllipsoid(b, hc, Vector3.right, Vector3.forward, Vector3.up, R, R * Range(rng, 0.8f, 0.95f), H, Shade(rng, guano, 0.05f), 14, 6, 0.3f);
                System.Func<Vector3, float> hy = p =>
                {
                    float dx = (p.x - hc.x) / R, dz = (p.z - hc.z) / (R * 0.85f), q = 1f - dx * dx - dz * dz;
                    return q > 0f ? hc.y + H * Mathf.Sqrt(q) : root.y;
                };
                for (int k = (int)(40 * R / s); k > 0; k--) // the dry droppings, rice-grain pellets
                {
                    var p = hc + UFFlat(Range(rng, 0f, 6.3f)) * R * 1.05f * Mathf.Sqrt((float)rng.NextDouble());
                    p.y = hy(p) + s * 0.01f;
                    UFBead(b, p, UFFlat(Range(rng, 0f, 6.3f)) + Vector3.up * 0.3f, s * 0.045f, s * 0.02f, Shade(rng, guano * 1.3f, 0.15f), 5, 3);
                }
                for (int k = (int)(5 * R / s) + 1; k > 0; k--) // the cottony white mould
                {
                    var p = hc + UFFlat(Range(rng, 0f, 6.3f)) * R * 0.65f * Mathf.Sqrt((float)rng.NextDouble());
                    UFFuzz(b, rng, p, s * Range(rng, 0.2f, 0.3f), hy, white, 18, 0.5f);
                }
            }
        }

        // Quatsinoporites cranhamii (Early Cretaceous, a hymenochaetoid polypore known from a petrified
        // fragment): drawn as its living relatives (Phellinus, Fomitiporia) grow: tiers of thin, hard,
        // shelf-like brackets, rusty to dark brown on top in concentric furrows, with a brown pore
        // surface beneath, on a weathered, barkless conifer trunk of the kind washed out to sea
        static void UFQuatsinoporites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var drift = new Color(0.56f, 0.52f, 0.46f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root, s * Range(rng, 2.2f, 2.6f), s * 0.28f, drift, new Color(0.62f, 0.55f, 0.44f), 12);
            for (int k = rng.Next(5, 8); k > 0; k--) // the deep grain of weathered wood
            {
                float ang = Range(rng, -1.4f, 1.4f), t0 = Range(rng, 0f, 0.5f);
                var (a, n) = UFLogP(p0, p1, side, r, t0, ang);
                var (z, _) = UFLogP(p0, p1, side, r, t0 + Range(rng, 0.3f, 0.5f), ang);
                TubeG(b, a + n * r * 0.01f, z + n * r * 0.01f, r * 0.035f, r * 0.03f, drift * 0.72f, 3);
            }
            float sgn = rng.NextDouble() < 0.5 ? 1f : -1f;
            int groups = rng.Next(2, 4);
            for (int g = 0; g < groups; g++)
            {
                float t = (g + Range(rng, 0.3f, 0.7f)) / groups * 0.8f + 0.1f;
                int tiers = rng.Next(2, 4);
                for (int k = 0; k < tiers; k++)
                {
                    var (wall, n) = UFLogP(p0, p1, side, r, t + Range(rng, -0.04f, 0.04f), sgn * Mathf.Lerp(0.5f, 1.5f, k / Mathf.Max(1f, tiers - 1f)));
                    var outD = n; outD.y = 0f; outD = outD.sqrMagnitude < 0.05f ? side * sgn : outD.normalized;
                    float R = s * Range(rng, 0.3f, 0.42f) * (1f - k * 0.15f);
                    UFHoof(b, rng, wall - outD * R * 0.1f, outD, R, R * Range(rng, 0.35f, 0.45f), Shade(rng, c, 0.06f));
                }
            }
        }

        // A coral fungus branch: a smooth, tapering, slightly wavy stalk forking `depth` more times
        // into two or three, ending in blunt rounded tips
        static void UFCoralBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color col, Color tip)
        {
            var mid = from + dir * len * 0.5f + Random3(rng) * len * 0.08f;
            var to = from + dir * len;
            SmoothTube(b, new List<Vector3> { from, mid, to }, new List<float> { r, r * 0.9f, r * 0.8f }, Gradient(col * 0.92f, col, 3), false, 6);
            if (depth <= 0) { UFBead(b, to, dir, r * 1.3f, r * 0.85f, tip, 6, 3); return; }
            int k = rng.NextDouble() < 0.35 ? 3 : 2;
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < k; i++)
            {
                var d = (dir * 1.1f + UFFlat(a0 + i * Mathf.PI * 2f / k) * 0.65f).normalized;
                UFCoralBranch(b, rng, to, d, len * Range(rng, 0.62f, 0.8f), r * 0.75f, depth - 1, col * 1.02f, tip);
            }
        }

        // Paleoclavaria burmitis (Burmese amber, ~99 Ma; a coral fungus like living Clavulinopsis and
        // Clavaria): small, pale cream fruiting bodies forking upward again and again into smooth,
        // round-tipped branches, in tufts on the mossy bark of a fallen branch of the amber forest
        static void UFPaleoclavaria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var bark = new Color(0.34f, 0.27f, 0.2f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root, s * Range(rng, 2f, 2.3f), s * 0.18f, bark, new Color(0.55f, 0.44f, 0.3f), 10);
            var moss = new Color(0.32f, 0.42f, 0.16f);
            for (int k = rng.Next(4, 7); k > 0; k--)
            {
                var (mp, mn) = UFLogP(p0, p1, side, r, Range(rng, 0.05f, 0.95f), Range(rng, -1.2f, 1.2f));
                AddBlob(b, rng, mp, s * Range(rng, 0.1f, 0.16f), 0.35f, 0, Shade(rng, moss, 0.1f));
            }
            var cream = Color.Lerp(c, new Color(0.92f, 0.86f, 0.7f), 0.3f);
            var tip = Color.Lerp(cream, new Color(0.75f, 0.62f, 0.42f), 0.35f);
            int tufts = rng.Next(2, 5);
            for (int i = 0; i < tufts; i++)
            {
                var (foot, n) = UFLogP(p0, p1, side, r, (i + Range(rng, 0.25f, 0.75f)) / tufts, Range(rng, -0.7f, 0.7f));
                int stems = rng.Next(2, 5);
                float h = s * Range(rng, 0.4f, 0.6f);
                for (int k = 0; k < stems; k++)
                {
                    var d = (Vector3.up * 1.2f + n * 0.4f + Random3(rng) * 0.35f).normalized;
                    UFCoralBranch(b, rng, foot + Jitter(rng, s * 0.04f) - n * r * 0.05f, d, h * Range(rng, 0.38f, 0.48f), s * Range(rng, 0.028f, 0.036f), 2, Shade(rng, cream, 0.05f), tip);
                }
            }
        }

        // Palaeoanellus dimorphus (French amber, ~100 Ma; the oldest worm-trapping fungus): drawn
        // hugely enlarged on a damp film of soil: a net of fine pale hyphae carrying small sticky rings
        // on short stalks, roundworms (nematodes) snared in some of them, and clusters of budding,
        // yeast-like cells, its second growth form
        static void UFPalaeoanellus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFDrape(b, rng, root, s * 1.2f, p => root.y, s * 0.004f, new Color(0.36f, 0.29f, 0.21f), 3, 14, 0.2f);
            var hy = Color.Lerp(c, new Color(0.9f, 0.86f, 0.74f), 0.3f);
            var worm = new Color(0.86f, 0.74f, 0.64f);
            float hr = s * 0.015f, y = root.y + s * 0.02f;
            var rings = new List<(Vector3 at, Vector3 axis, float rr)>();
            int threads = rng.Next(4, 7);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < threads; i++)
            {
                var path = UFCrawl(rng, root + Jitter(rng, s * 0.15f), a0 + i * Mathf.PI * 2f / threads + Range(rng, -0.3f, 0.3f), s * Range(rng, 0.8f, 1.1f), 7, 0.35f, y);
                UFTube(b, path, hr, hr * 0.8f, hy * 0.95f, hy, 4, false);
                for (int j = 2; j < path.Count; j += 2) // the sticky rings, on short stalks, standing up
                {
                    var d = (path[j] - path[j - 1]).normalized;
                    var sideD = Vector3.Cross(Vector3.up, d);
                    float rr = s * Range(rng, 0.045f, 0.06f);
                    var stalkTop = path[j] + Vector3.up * s * 0.03f + sideD * s * 0.02f;
                    TubeG(b, path[j], stalkTop, hr * 0.9f, hr * 0.8f, hy, 4);
                    var ax = (sideD + Random3(rng) * 0.3f).normalized; // the ring's axis lies flat, so it stands like a hoop
                    var u = Vector3.Cross(ax, Vector3.up).normalized; var w = Vector3.Cross(ax, u);
                    var centre = stalkTop + Vector3.up * rr;
                    var loop = new List<Vector3>();
                    for (int q = 0; q <= 10; q++) { float a = -Mathf.PI * 0.5f + q * Mathf.PI * 2f / 10f; loop.Add(centre + (u * Mathf.Cos(a) + w * Mathf.Sin(a)) * rr * (w.y < 0f ? -1f : 1f)); }
                    UFTube(b, loop, hr * 1.5f, hr * 1.5f, hy * 1.05f, hy * 1.05f, 4, false);
                    rings.Add((centre, ax, rr));
                }
            }
            int worms = Mathf.Min(rings.Count, rng.Next(2, 4));
            for (int k = 0; k < worms; k++) // nematodes, each snared through a ring and thrashing
            {
                var (at, ax, rr) = rings[rng.Next(rings.Count)];
                float L = s * Range(rng, 0.5f, 0.7f), ph = Range(rng, 0f, 6.3f);
                var perp = Vector3.Cross(Vector3.up, ax).normalized;
                var pts = new List<Vector3>();
                for (int q = 0; q <= 10; q++)
                {
                    float t = q / 10f - 0.35f;
                    var p = at + ax * t * L + perp * Mathf.Sin(t * 9f + ph) * s * 0.07f;
                    p.y = Mathf.Max(y + s * 0.01f, at.y - Mathf.Abs(t) * L * 0.25f);
                    pts.Add(p);
                }
                var radii = new List<float>();
                for (int q = 0; q <= 10; q++) radii.Add(s * 0.024f * Mathf.Sin(Mathf.PI * (0.06f + q / 10f * 0.88f)));
                SmoothTube(b, pts, radii, Gradient(worm, worm * 0.92f, pts.Count), true, 6);
            }
            for (int k = rng.Next(2, 4); k > 0; k--) // clusters of budding yeast-like cells
            {
                var p = root + Jitter(rng, s * 0.9f);
                for (int j = rng.Next(5, 9); j > 0; j--)
                {
                    var q = p + Jitter(rng, s * 0.07f); q.y = y + s * 0.02f;
                    UFBead(b, q, UFFlat(Range(rng, 0f, 6.3f)) + Vector3.up * 0.4f, s * Range(rng, 0.035f, 0.05f), s * 0.026f, Shade(rng, hy * 1.04f, 0.05f), 6, 3);
                }
            }
        }

        // Palaeoagaricites antiquus (Burmese amber, ~100 Ma): a little troop of gilled mushrooms a few
        // millimetres across on the bark of a fallen branch: convex to bell-shaped, tawny caps darker
        // at the centre, pale gills and slender pale stems; one cap blotched dark and furred grey by the
        // fungus parasitising it (Mycetophagites; how it showed outside is inferred)
        static void UFPalaeoagaricites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.14f, 0.3f), new Vector2(0.6f, 0.14f), new Vector2(0.95f, 0.01f), new Vector2(1f, 0.05f), new Vector2(0.95f, 0.28f),
                               new Vector2(0.8f, 0.5f), new Vector2(0.55f, 0.66f), new Vector2(0.28f, 0.75f), new Vector2(0f, 0.78f) };
            var bark = new Color(0.36f, 0.28f, 0.2f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root, s * Range(rng, 1.9f, 2.2f), s * 0.17f, bark, new Color(0.56f, 0.45f, 0.3f), 10);
            var tawny = Color.Lerp(c, new Color(0.72f, 0.52f, 0.3f), 0.4f);
            var gill = new Color(0.86f, 0.8f, 0.68f);
            var stemC = new Color(0.86f, 0.8f, 0.68f);
            int n = rng.Next(3, 6), sick = rng.Next(n);
            for (int i = 0; i < n; i++)
            {
                var (foot, nrm) = UFLogP(p0, p1, side, r, (i + Range(rng, 0.2f, 0.8f)) / n * 0.9f + 0.05f, Range(rng, -0.8f, 0.8f));
                float H = s * Range(rng, 0.35f, 0.55f), R = s * Range(rng, 0.13f, 0.2f);
                var stem = Spine(rng, foot, (nrm * 0.35f + Vector3.up * 0.9f).normalized, H, 5, Vector3.up * 0.4f + Random3(rng) * 0.2f, 0.05f);
                var cap = Shade(rng, tawny, 0.06f);
                var (at, up, fwd) = UFAgaric(b, rng, stem, R * 0.12f, 1.3f, -1f, cap, prof, 3, R, cap * 1.08f, cap * 0.68f, gill, stemC, stemC * 0.8f, 16, null, 14);
                if (i != sick) continue;
                for (int k = 0; k < 16; k++) // the parasite: dark blotches and a grey fur on the cap
                {
                    var p = UFLatheP(at, up, fwd, prof, R, R, Range(rng, 4f, 8f), Range(rng, 0f, 6.3f));
                    var nn = (p - (at - up * R * 0.3f)).normalized;
                    bool fur = k % 2 == 0;
                    UFBead(b, p + nn * R * 0.01f, nn, R * (fur ? 0.05f : 0.015f), R * Range(rng, 0.08f, 0.14f),
                           fur ? Shade(rng, new Color(0.78f, 0.78f, 0.74f), 0.05f) : new Color(0.25f, 0.18f, 0.12f), 5, 2);
                }
            }
        }

        // Archaeomarasmius leggetti (New Jersey amber, ~90 Ma; like living pinwheel mushrooms,
        // Marasmius rotula): tiny pleated parachute caps, deeply grooved out to a scalloped rim with a
        // little navel at the centre, a few widely spaced gills beneath, on long, wiry, shining dark
        // stems, in a troop on fallen leaves and twigs
        static void UFArchaeomarasmius(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.12f, 0.3f), new Vector2(0.55f, 0.18f), new Vector2(0.93f, 0.03f), new Vector2(1f, 0.07f), new Vector2(0.95f, 0.3f),
                               new Vector2(0.78f, 0.5f), new Vector2(0.5f, 0.6f), new Vector2(0.22f, 0.57f), new Vector2(0f, 0.5f) };
            System.Func<Vector3, float> gy = p => root.y;
            var leaf = new Color(0.5f, 0.36f, 0.22f);
            for (int k = rng.Next(4, 7); k > 0; k--) // dead leaves
            {
                var d = UFFlat(Range(rng, 0f, 6.3f));
                UFLobe(b, rng, root + Jitter(rng, s * 0.8f) - d * s * 0.3f, d, s * Range(rng, 0.55f, 0.8f), s * 0.2f, s * 0.2f, 0.15f, Shade(rng, leaf, 0.12f), leaf * 0.8f,
                       0, 0f, gy, s * 0.005f, null, true, 6);
            }
            TubeG(b, root + Jitter(rng, s * 0.6f) + Vector3.up * s * 0.03f, root + Jitter(rng, s * 0.9f) + Vector3.up * s * 0.03f, s * 0.03f, s * 0.025f, new Color(0.3f, 0.22f, 0.16f), 5);
            var capC = Color.Lerp(c, new Color(0.9f, 0.82f, 0.68f), 0.3f);
            var stemDark = new Color(0.14f, 0.1f, 0.08f);
            int n = rng.Next(4, 8);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.1f) : Jitter(rng, s * 0.75f)) + Vector3.up * s * 0.01f;
                float H = s * Range(rng, 0.55f, 0.95f), R = s * Range(rng, 0.12f, 0.18f);
                var stem = Spine(rng, foot, (Vector3.up + Random3(rng) * 0.2f).normalized, H, 6, Random3(rng) * 0.3f, 0.06f);
                var cap = Shade(rng, capC, 0.05f);
                float ph = Range(rng, 0f, 6.3f);
                System.Func<float, Vector2> pleat = a => new Vector2(0f, -0.12f * Mathf.Abs(Mathf.Sin(a * 6f + ph)));
                UFAgaric(b, rng, stem, s * 0.014f, 1.3f, -1f, cap, prof, 3, R, cap, cap * 0.8f, cap * 0.95f, Color.Lerp(stemDark, cap, 0.5f), stemDark, 12, pleat, 36);
            }
        }

        // Paleopyrenomycites devonicus (Rhynie chert, ~407 Ma; the oldest sac fungus): tiny dark
        // flask-shaped fruiting bodies (perithecia) sunk just under the surface of stems of the
        // clubmoss relative Asteroxylon, their necks poking out through its breathing pores; drawn
        // enlarged as black pimples crowding a fallen, decaying leafy stem and the lower parts of
        // standing ones
        static void UFPaleopyrenomycites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var green = new Color(0.34f, 0.42f, 0.2f);
            var dead = Color.Lerp(c, new Color(0.45f, 0.36f, 0.24f), 0.5f);
            var neck = new Color(0.12f, 0.09f, 0.07f);
            void Necks(IList<Vector3> pts, float r, int count, Vector3 up0)
            {
                for (int k = 0; k < count; k++)
                {
                    float t = Range(rng, 0f, pts.Count - 1.001f);
                    int j = (int)t;
                    var p = Vector3.Lerp(pts[j], pts[j + 1], t - j);
                    var ax = (pts[j + 1] - pts[j]).normalized;
                    var o = Vector3.Cross(ax, Random3(rng)).normalized;
                    if (Vector3.Dot(o, up0) < -0.3f) o = -o;
                    UFBead(b, p + o * r * 0.95f, o, r * 0.28f, r * 0.2f, Shade(rng, neck, 0.15f), 5, 3); // the swollen flask showing under the skin
                    TubeG(b, p + o * r * 1.1f, p + o * r * 1.45f, r * 0.1f, r * 0.07f, neck, 4); // its neck through the pore
                }
            }
            void Leaves(IList<Vector3> pts, float r, Color col, int count)
            {
                for (int k = 0; k < count; k++)
                {
                    float t = Range(rng, 0f, pts.Count - 1.001f);
                    int j = (int)t;
                    var p = Vector3.Lerp(pts[j], pts[j + 1], t - j);
                    var ax = (pts[j + 1] - pts[j]).normalized;
                    var o = Vector3.Cross(ax, Random3(rng)).normalized;
                    TubeG(b, p + o * r * 0.8f, p + (o + ax * 0.9f).normalized * r * 3f, r * 0.22f, r * 0.04f, Shade(rng, col, 0.08f), 3);
                }
            }
            // the fallen, decaying stem, crowded with fruiting bodies
            float fa = Range(rng, 0f, 6.3f);
            for (int f = 0; f < 2; f++)
            {
                float fr = s * (f == 0 ? 0.09f : 0.07f), a = fa + f * Range(rng, 0.5f, 1f);
                var fallen = UFCrawl(rng, root - UFFlat(a) * s * 0.9f + UFTurn(UFFlat(a), 1.57f) * s * (f * 0.4f - 0.2f), a, s * (f == 0 ? 1.9f : 1.4f), 6, 0.15f, root.y + fr);
                UFTube(b, fallen, fr, fr * 0.85f, dead * 0.9f, dead, 7, true);
                Leaves(fallen, fr, dead * 0.85f, 20);
                Necks(fallen, fr, f == 0 ? 46 : 30, Vector3.up);
            }
            int n = rng.Next(3, 5);
            for (int i = 0; i < n; i++) // standing stems, forking near the top, necks only low down
            {
                var foot = root + Jitter(rng, s * 0.6f);
                float h = s * Range(rng, 0.55f, 0.75f), r = s * Range(rng, 0.05f, 0.065f);
                var stem = Spine(rng, foot, (Vector3.up + Random3(rng) * 0.15f).normalized, h * 0.7f, 5, Random3(rng) * 0.2f, 0.03f);
                UFTube(b, stem, r, r * 0.85f, green * 0.8f, green, 7, false);
                Leaves(stem, r, green * 1.1f, 30);
                var top = stem[stem.Length - 1];
                for (int q = -1; q <= 1; q += 2)
                {
                    var d = (Vector3.up + UFFlat(Range(rng, 0f, 6.3f)) * 0.5f * q).normalized;
                    var br = Spine(rng, top, d, h * 0.35f, 4, Random3(rng) * 0.2f, 0.03f);
                    UFTube(b, br, r * 0.85f, r * 0.6f, green, green * 1.05f, 6, true);
                    Leaves(br, r * 0.8f, green * 1.1f, 12);
                }
                var low = new List<Vector3> { stem[0], stem[1], stem[2] };
                Necks(low, r, rng.Next(5, 10), Vector3.up);
            }
        }

        // Palaeomyces (Rhynie chert, ~407 Ma): fungi living inside the early plants Aglaophyton and
        // Rhynia; drawn as a clump of their smooth, leafless, forking stems, with fallen, rotting
        // ones split open on crowds of the fungus's round, pale vesicles and spores, and its threads
        // running out over the ground between them (all hugely enlarged)
        static void UFPalaeomyces(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var green = new Color(0.4f, 0.46f, 0.22f);
            var dead = new Color(0.42f, 0.33f, 0.22f);
            var spore = Color.Lerp(c, new Color(0.95f, 0.88f, 0.72f), 0.3f);
            void Axis(Vector3 foot, Vector3 dir, float len, float r, int depth, Color col)
            {
                var pts = Spine(rng, foot, dir, len, 4, Random3(rng) * 0.25f, 0.03f);
                UFTube(b, pts, r, r * 0.9f, col * 0.92f, col, 6, depth == 0);
                if (depth == 0) return;
                var top = pts[pts.Length - 1];
                var sideD = UFFlat(Range(rng, 0f, 6.3f));
                for (int q = -1; q <= 1; q += 2)
                    Axis(top, (dir + sideD * 0.45f * q).normalized, len * Range(rng, 0.7f, 0.85f), r * 0.85f, depth - 1, col * 1.03f);
            }
            int n = rng.Next(5, 8);
            for (int i = 0; i < n; i++)
                Axis(root + Jitter(rng, s * 0.35f), (Vector3.up + Random3(rng) * 0.2f).normalized, s * Range(rng, 0.32f, 0.42f), s * Range(rng, 0.045f, 0.055f), 2, Shade(rng, green, 0.08f));
            for (int f = rng.Next(3, 5); f > 0; f--) // fallen, rotting stems, split open on the fungus inside
            {
                float a = Range(rng, 0f, 6.3f), r = s * 0.065f;
                var pts = UFCrawl(rng, root + UFFlat(a) * s * Range(rng, 0.2f, 0.4f), a, s * Range(rng, 0.8f, 1.1f), 5, 0.25f, root.y + r);
                UFTube(b, pts, r, r * 0.9f, dead, dead * 1.1f, 6, true);
                for (int k = rng.Next(14, 20); k > 0; k--)
                {
                    int j = rng.Next(1, pts.Count);
                    var p = Vector3.Lerp(pts[j - 1], pts[j], Range(rng, 0f, 1f)) + Vector3.up * r * 0.7f + Jitter(rng, r * 0.5f);
                    UFEllipsoid(b, p, Vector3.right, Vector3.forward, Vector3.up, r * Range(rng, 0.55f, 0.8f), r * Range(rng, 0.55f, 0.75f), r * 0.6f, Shade(rng, spore, 0.06f), 8, 4, 0.3f);
                }
                var last = pts[pts.Count - 1];
                var hyph = UFCrawl(rng, last, a + Range(rng, -0.8f, 0.8f), s * Range(rng, 0.4f, 0.6f), 5, 0.4f, root.y + s * 0.012f);
                UFTube(b, hyph, s * 0.009f, s * 0.007f, spore * 0.9f, spore * 0.9f, 3, false);
                var sp = hyph[hyph.Count - 1];
                UFEllipsoid(b, sp + Vector3.up * s * 0.03f, Vector3.right, Vector3.forward, Vector3.up, s * 0.04f, s * 0.04f, s * 0.035f, spore, 8, 4); // a spore at the thread's end
            }
        }

        // Nematoplexus rhyniensis (Rhynie chert, ~407 Ma; a nematophyte of unknown affinity): a loose,
        // felt-like cushion of tangled, branching tubes, the larger ones ringed or spirally banded by
        // thickenings in their walls, some trailing out from the mass over the ground
        static void UFNematoplexus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var tube = Color.Lerp(c, new Color(0.86f, 0.8f, 0.66f), 0.25f);
            float R = s * Range(rng, 0.6f, 0.75f), H = R * Range(rng, 0.42f, 0.5f);
            var cc = root + Jitter(rng, s * 0.08f);
            UFEllipsoid(b, cc, Vector3.right, Vector3.forward, Vector3.up, R * 0.84f, R * 0.77f, H * 0.82f, tube * 0.7f, 12, 6, 0.4f); // the dense core of the felt
            int n = rng.Next(34, 44);
            for (int i = 0; i < n; i++)
            {
                bool big = i % 4 == 0, trail = i % 8 == 0;
                var pts = new List<Vector3>();
                // each tube wanders over and through the cushion's surface, wrapping round it
                float th = Range(rng, 0f, 6.3f), ph = Range(rng, 0.2f, 1.4f), drift = Range(rng, -0.35f, 0.35f);
                for (int k = 0; k < 10; k++)
                {
                    th += drift + Range(rng, -0.3f, 0.3f);
                    ph = Mathf.Clamp(ph + Range(rng, -0.3f, 0.3f), 0.1f, 1.55f);
                    float sc = Range(rng, 0.82f, 1.02f);
                    var q = cc + new Vector3(Mathf.Sin(ph) * Mathf.Cos(th) * R * sc, Mathf.Cos(ph) * H * sc, Mathf.Sin(ph) * Mathf.Sin(th) * R * 0.92f * sc);
                    if (trail && k > 5) { var o = q - cc; o.y = 0f; q = cc + o.normalized * R * (1f + (k - 5) * 0.2f); }
                    q.y = Mathf.Max(q.y, root.y + s * 0.02f);
                    pts.Add(q);
                }
                float r = s * (big ? Range(rng, 0.03f, 0.038f) : Range(rng, 0.014f, 0.02f));
                UFTube(b, pts, r, r * 0.9f, Shade(rng, tube * 0.92f, 0.06f), tube, big ? 6 : 4, true);
                if (!big) continue;
                for (int k = 1; k < pts.Count - 1; k++) // the ring and spiral thickenings
                    for (int q = 0; q < 2; q++)
                    {
                        var d = (pts[k + 1] - pts[k - 1]).normalized;
                        UFBead(b, Vector3.Lerp(pts[k], pts[k + 1], q * 0.5f), d, r * 0.25f, r * 1.2f, tube * 0.8f, 6, 2);
                    }
            }
        }

        // Macrolepiota procera (parasol): a broad, flat, pale buff cap with a dark brown umbo and
        // shaggy brown scales in concentric rings thinning toward the rim, white crowded gills, on a
        // very tall slender stem banded with brown snakeskin zigzags, a bulbous foot and a thick,
        // double, movable ring; beside it a young "drumstick", an egg-shaped closed cap on its stem
        static void UFMacrolepiota(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var flat = new[] { new Vector2(0.12f, 0.1f), new Vector2(0.55f, 0.06f), new Vector2(0.92f, 0f), new Vector2(1f, 0.03f), new Vector2(0.95f, 0.09f),
                               new Vector2(0.78f, 0.15f), new Vector2(0.55f, 0.2f), new Vector2(0.32f, 0.24f), new Vector2(0.17f, 0.3f), new Vector2(0.07f, 0.35f), new Vector2(0f, 0.36f) };
            var bell = new[] { new Vector2(0.14f, 0.16f), new Vector2(0.6f, 0.1f), new Vector2(0.94f, 0.02f), new Vector2(1f, 0.06f), new Vector2(0.96f, 0.2f),
                               new Vector2(0.84f, 0.4f), new Vector2(0.62f, 0.56f), new Vector2(0.36f, 0.66f), new Vector2(0.15f, 0.72f), new Vector2(0f, 0.74f) };
            var egg = new[] { new Vector2(0.34f, 0f), new Vector2(0.8f, 0.03f), new Vector2(1f, 0.16f), new Vector2(0.98f, 0.45f), new Vector2(0.86f, 0.75f),
                              new Vector2(0.58f, 0.97f), new Vector2(0.27f, 1.07f), new Vector2(0f, 1.1f) };
            var buff = Color.Lerp(c, new Color(0.9f, 0.84f, 0.72f), 0.6f);
            var brown = new Color(0.42f, 0.29f, 0.19f);
            var white = new Color(0.95f, 0.93f, 0.88f);
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                int stage = i == 0 ? 0 : i == 1 ? 2 : 1; // 0 open parasol, 1 opening bell, 2 drumstick
                var foot = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(a0 + i * 2.4f) * s * Range(rng, 0.65f, 0.85f));
                float H = s * (stage == 0 ? Range(rng, 1.6f, 1.85f) : stage == 1 ? Range(rng, 1.3f, 1.5f) : Range(rng, 0.9f, 1.1f));
                float R = s * (stage == 0 ? Range(rng, 0.58f, 0.68f) : stage == 1 ? Range(rng, 0.4f, 0.46f) : Range(rng, 0.17f, 0.2f));
                float sr = s * (stage == 2 ? 0.05f : 0.055f);
                var prof = stage == 0 ? flat : stage == 1 ? bell : egg;
                var stem = Spine(rng, foot - Vector3.up * s * 0.02f, Vector3.up + Random3(rng) * 0.06f, H, 7, Random3(rng) * 0.08f, 0.02f);
                var (at, up, fwd) = UFAgaric(b, rng, stem, sr, 1.9f, stage == 2 ? -1f : 0.74f, white, prof, stage == 2 ? 1 : 3, R,
                                             stage == 2 ? brown * 1.15f : buff, brown, white, Color.Lerp(white, brown, 0.35f), Color.Lerp(white, brown, 0.55f),
                                             stage == 2 ? 0 : 24, null, 18);
                // the brown snakeskin bands round the stem, below the ring
                for (int k = 1; k < 9; k++)
                {
                    float t = 0.08f + k * 0.075f;
                    if (t > 0.7f) break;
                    float ft = t * (stem.Length - 1);
                    int j = Mathf.Min((int)ft, stem.Length - 2);
                    var cp = Vector3.Lerp(stem[j], stem[j + 1], ft - j);
                    float rr = UFStemR(t, sr, 1.9f);
                    float ph = k * 0.9f;
                    for (int q = 0; q < 7; q++)
                    {
                        var d = UFFlat(ph + q * Mathf.PI * 2f / 7f);
                        UFBead(b, cp + d * rr * 0.97f, (d + Vector3.up * 1.2f).normalized, rr * 0.16f, rr * 0.55f, Shade(rng, brown, 0.1f), 4, 2);
                    }
                }
                // the scales: a dark umbo, then shaggy brown flecks in rings, sparser toward the rim
                var low = at - up * R * 0.4f;
                var umbo = UFLatheP(at, up, fwd, prof, R, R, prof.Length - 1, 0f);
                UFBead(b, umbo - up * R * 0.02f, up, R * (stage == 2 ? 0.12f : 0.06f), R * (stage == 2 ? 0.5f : 0.2f), brown * 0.8f, 8, 3);
                int rings = stage == 2 ? 5 : 6;
                for (int g = 0; g < rings; g++)
                {
                    float row = prof.Length - 2.2f - g * (prof.Length - (stage == 2 ? 2.5f : 4.6f)) / rings;
                    int m = 9 + g * 6;
                    float ph = Range(rng, 0f, 6.3f);
                    for (int k = 0; k < m; k++)
                    {
                        if (g > 2 && rng.NextDouble() < 0.25) continue;
                        var p = UFLatheP(at, up, fwd, prof, R, R, row + Range(rng, -0.2f, 0.2f), ph + (k + Range(rng, -0.25f, 0.25f)) * Mathf.PI * 2f / m);
                        var nrm = (p - low).normalized;
                        float wr = R * (stage == 2 ? 0.09f : Range(rng, 0.05f, 0.075f)) * (1f - g * 0.06f);
                        UFBead(b, p + nrm * wr * 0.1f, nrm, wr * 0.3f, wr, Shade(rng, brown * Mathf.Lerp(0.95f, 1.2f, g / (float)rings), 0.08f), 5, 2);
                    }
                }
            }
        }

        // A shelf bracket jutting from a wall point: low rows (the pore surface, facing down) and high
        // rows (the top, one colour per row, rim first) through UFLathe, its back half sunk in the wood
        static void UFShelf(Builder b, System.Random rng, Vector3 wall, Vector3 outD, Vector3 up, float R, Vector2[] low, Color pore, Vector2[] high, Color[] highC,
                            int segs, float widen, System.Func<float, Vector2> wave, float fan = 0f)
        {
            // fan > 0: a fan of that half-angle centred on the attachment point (zones arc round it)
            var at = fan > 0f ? wall - outD * R * 0.08f : wall + outD * R * 0.72f;
            float a0 = fan > 0f ? -fan : 0f, a1 = fan > 0f ? fan : Mathf.PI * 2f;
            var lowC = new Color[low.Length];
            for (int j = 0; j < low.Length; j++) lowC[j] = j == low.Length - 1 ? highC[0] * 0.95f : pore * Mathf.Lerp(0.85f, 1f, j / (low.Length - 1f));
            UFLathe(b, at, up, outD, low, R, R, lowC, segs, a0, a1, widen, wave, 4f);
            UFLathe(b, at, up, outD, high, R, R, highC, segs, a0, a1, widen, wave, -4f);
        }

        // Laetiporus sulphureus (chicken of the woods): big, soft, fleshy shelves in overlapping tiers
        // and rosettes on an oak trunk, bright orange on top fading to a sulphur-yellow wavy margin,
        // the pore surface beneath sulphur yellow
        static void UFLaetiporus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var low = new[] { new Vector2(0.1f, 0.06f), new Vector2(0.55f, 0.03f), new Vector2(0.9f, 0.02f), new Vector2(1f, 0.08f) };
            var high = new[] { new Vector2(1f, 0.08f), new Vector2(0.95f, 0.15f), new Vector2(0.82f, 0.21f), new Vector2(0.62f, 0.26f), new Vector2(0.38f, 0.29f), new Vector2(0f, 0.31f) };
            var yellow = new Color(0.98f, 0.86f, 0.3f);
            var orange = Color.Lerp(c, new Color(0.96f, 0.5f, 0.1f), 0.55f);
            float r = s * 0.3f, h = s * Range(rng, 1.05f, 1.25f);
            var trunkAt = root + Jitter(rng, s * 0.08f);
            UFStump(b, rng, trunkAt, r, h, new Color(0.33f, 0.28f, 0.23f), new Color(0.6f, 0.48f, 0.34f));
            float ca = Range(rng, 0f, 6.3f);
            int tiers = rng.Next(5, 8);
            for (int t = 0; t < tiers; t++)
            {
                float y = h * Mathf.Lerp(0.15f, 0.9f, t / (tiers - 1f)) + Range(rng, -0.03f, 0.03f) * h;
                int n = t < 2 ? 3 : rng.Next(2, 4);
                for (int j = 0; j < n; j++)
                {
                    var outD = UFFlat(ca + (j - (n - 1) * 0.5f) * 0.6f + Range(rng, -0.25f, 0.25f));
                    float R = s * Range(rng, 0.34f, 0.46f) * (1f - t * 0.06f);
                    var up = (Vector3.up + outD * Range(rng, 0.05f, 0.3f) + Random3(rng) * 0.1f).normalized;
                    var top = Shade(rng, orange, 0.05f);
                    var hc = new Color[high.Length];
                    for (int k = 0; k < high.Length; k++) hc[k] = Color.Lerp(yellow, top, Mathf.Clamp01(k / 2.5f)) * (k == high.Length - 1 ? 0.9f : 1f);
                    var w = UFWave(rng, 0.06f, 0.08f, rng.Next(2, 4));
                    UFShelf(b, rng, trunkAt + outD * r * 0.9f + Vector3.up * (y - j * s * 0.05f), outD, up, R, low, yellow * 0.95f, high, hc, 18, 1.35f, w);
                }
            }
        }

        // Italian white truffle (Tuber magnatum), after photos: irregular, lumpy, potato-like tubers
        // 2-12 cm, smooth-skinned (no warts, unlike the black truffle), pale ochre-cream to dirty
        // yellow with brownish patches and dents, half sunk in turned soil; one cut open shows pale
        // beige-hazel flesh marbled with fine white veins
        static void UFWhiteTruffle(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            bool close = UWCloseUp;
            var up = Vector3.up;
            var soil = new Color(0.36f, 0.27f, 0.2f);
            AddBlob(b, rng, root, s * 0.6f, 0.15f, 0, soil); // turned-over soil
            for (int i = rng.Next(3, 6); i > 0; i--)
                AddBlob(b, rng, root + Jitter(rng, s * 0.85f) + up * s * 0.02f, s * Range(rng, 0.05f, 0.1f), 0.7f, 0, soil * Range(rng, 0.85f, 1.1f), angular: true);
            var skin = Color.Lerp(c, new Color(0.82f, 0.72f, 0.5f), 0.6f);
            var flesh = new Color(0.64f, 0.5f, 0.36f); // hazel-beige (photos)
            int n = rng.Next(2, 4), nu = close ? 30 : 12, nv = close ? 16 : 7;
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float r = s * (i == 0 ? Range(rng, 0.26f, 0.32f) : Range(rng, 0.16f, 0.24f));
                bool cut = i == n - 1 && rng.NextDouble() < 0.8;
                float a = a0 + i * 2.3f + Range(rng, -0.3f, 0.3f);
                var at = root + (i == 0 ? Jitter(rng, s * 0.08f) : new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * s * Range(rng, 0.42f, 0.52f));
                var off = at - root;
                at.y += 0.1f * s * Mathf.Sqrt(Mathf.Max(0f, 1f - off.sqrMagnitude / (0.36f * s * s))) + (cut ? r * 0.05f : r * Range(rng, 0.1f, 0.3f));
                float sd = Range(rng, 0f, 100f), sq = Range(rng, 0.72f, 0.9f), top = cut ? 0f : 1f;
                // lumps and lobes: noise on the direction, a couple of broad swellings and dents
                float Lump(float ang, float th)
                {
                    float x = Mathf.Cos(ang) * Mathf.Cos(th), y = Mathf.Sin(th), z = Mathf.Sin(ang) * Mathf.Cos(th);
                    return r * (0.65f * UWNoise3(x * 1.6f, y * 1.6f, z * 1.6f, sd) + 0.18f * UWNoise3(x * 3.5f, y * 3.5f, z * 3.5f, sd + 7f));
                }
                Color Skin(float ang, float th)
                {
                    float x = Mathf.Cos(ang) * Mathf.Cos(th), y = Mathf.Sin(th), z = Mathf.Sin(ang) * Mathf.Cos(th); // on the direction: no streaks into the pole
                    float p = UWNoise3(x * 2f, y * 2f, z * 2f, sd + 3f) + 0.5f;
                    return Color.Lerp(skin, skin * new Color(0.75f, 0.62f, 0.45f), Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.5f, 0.68f, p))) * (0.94f + 0.12f * (UWNoise3(x * 6f, y * 6f, z * 6f, sd) + 0.5f));
                }
                float thTop = Mathf.Lerp(0f, Mathf.PI * 0.5f, top); // a cut one is the lower half only
                UWLathe(b, at - up * r * sq, nu, nv,
                        t => { float th = Mathf.Lerp(-Mathf.PI * 0.5f, thTop, t); return new Vector2(r * Mathf.Cos(th), r * sq * (Mathf.Sin(th) + 1f)); },
                        (ang, t) => Lump(ang, Mathf.Lerp(-Mathf.PI * 0.5f, thTop, t)),
                        (ang, t, y) => Skin(ang, Mathf.Lerp(-Mathf.PI * 0.5f, thTop, t)));
                if (cut) // the cut face: marbled flesh, its edge following the lathe's last row (pushed up by the lump)
                    UWLathe(b, at + up * 0.002f * r, nu, close ? 7 : 3,
                            t => new Vector2(r * (1f - t), 0f),
                            (ang, t) => (1f - t) * Lump(ang, 0f),
                            (ang, t, y) => t < 0.04f ? Skin(ang, 0f) * 0.9f
                                : Color.Lerp(flesh, new Color(0.97f, 0.95f, 0.9f), Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.9f, 0.97f, UWRidge(Mathf.Cos(ang) * (1f - t) * 5f + 3.3f, Mathf.Sin(ang) * (1f - t) * 5f + 1.7f, sd)))));
            }
        }

        // Trametes versicolor (turkey tail): thin, leathery, fan-shaped brackets 3-10 cm, crowded in
        // shingled rows along a fallen broadleaf log, the velvety top banded in concentric zones of
        // brown, rust, blue-grey and cream with a pale margin; white pores beneath
        static void UFTrametes(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var low = new[] { new Vector2(0.1f, 0.01f), new Vector2(0.55f, 0.005f), new Vector2(0.92f, 0f), new Vector2(1f, 0.02f) };
            var high = new[] { new Vector2(1f, 0.02f), new Vector2(0.93f, 0.035f), new Vector2(0.84f, 0.048f), new Vector2(0.74f, 0.058f), new Vector2(0.63f, 0.067f),
                               new Vector2(0.52f, 0.075f), new Vector2(0.41f, 0.082f), new Vector2(0.3f, 0.088f), new Vector2(0.18f, 0.093f), new Vector2(0f, 0.095f) };
            var zones = new[] { new Color(0.9f, 0.87f, 0.78f), new Color(0.62f, 0.5f, 0.38f), new Color(0.34f, 0.36f, 0.42f), new Color(0.58f, 0.4f, 0.26f),
                                new Color(0.82f, 0.76f, 0.64f), new Color(0.3f, 0.26f, 0.24f), new Color(0.46f, 0.47f, 0.52f), new Color(0.4f, 0.3f, 0.22f), new Color(0.26f, 0.22f, 0.2f), new Color(0.24f, 0.2f, 0.18f) };
            var pore = new Color(0.94f, 0.92f, 0.86f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root, s * Range(rng, 2f, 2.4f), s * 0.3f, new Color(0.4f, 0.36f, 0.3f), new Color(0.62f, 0.52f, 0.4f), 12);
            var tint = Color.Lerp(Color.white, c * 1.4f, 0.25f);
            int groups = rng.Next(6, 9); // photos: many small fans (1/10-1/4 of the log's width) in crowded tiers on the flanks and top
            for (int g = 0; g < groups; g++)
            {
                float t0 = (g + Range(rng, 0.2f, 0.8f)) / groups * 0.85f + 0.07f;
                float ang = (g % 2 == 0 ? -1f : 1f) * Range(rng, 0.2f, 1.4f);
                int n = rng.Next(6, 10);
                for (int k = 0; k < n; k++)
                {
                    float t = t0 + (k - n * 0.5f) * 0.03f;
                    if (t < 0.03f || t > 0.97f) continue;
                    var (wall, nrm) = UFLogP(p0, p1, side, r, t, ang + Range(rng, -0.25f, 0.25f) + (k % 2) * 0.18f * Mathf.Sign(ang));
                    var outD = nrm; outD.y = 0f; outD = outD.sqrMagnitude < 0.05f ? side * Mathf.Sign(ang) : outD.normalized;
                    float R = s * Range(rng, 0.15f, 0.24f);
                    var up = (Vector3.up + outD * Range(rng, 0.15f, 0.4f) + Random3(rng) * 0.1f).normalized;
                    int sh = rng.Next(0, 3);
                    var hc = new Color[high.Length];
                    for (int j = 0; j < high.Length; j++) hc[j] = zones[j == 0 ? 0 : 1 + (j - 1 + sh) % 8] * tint * Range(rng, 0.94f, 1.06f);
                    UFShelf(b, rng, wall - nrm * r * 0.04f, outD, up, R, low, pore, high, hc, 10, 1f, UFWave(rng, 0.12f, 0.07f, rng.Next(5, 8)), Range(rng, 1.3f, 1.6f));
                }
            }
        }

        // Ground litter round a mushroom: flat fallen leaves (or needles), grass blades, moss
        static void UFLitter(Builder b, System.Random rng, Vector3 root, float R, int leaves, Color leaf, int blades, Color grass, int moss, Color mossC)
        {
            for (int k = 0; k < leaves; k++)
            {
                var p = root + UFFlat(Range(rng, 0f, 6.3f)) * R * Mathf.Sqrt((float)rng.NextDouble());
                var d = UFFlat(Range(rng, 0f, 6.3f));
                float L = R * Range(rng, 0.14f, 0.22f);
                p.y = root.y + L * 0.04f;
                UFEllipsoid(b, p, d, Vector3.Cross(Vector3.up, d), (Vector3.up + Random3(rng) * 0.25f).normalized, L, L * 0.5f, L * 0.03f, Shade(rng, leaf, 0.12f), 7, 2, 0.1f);
            }
            for (int k = 0; k < blades; k++)
            {
                var p = root + UFFlat(Range(rng, 0f, 6.3f)) * R * Mathf.Sqrt((float)rng.NextDouble());
                var lean = UFFlat(Range(rng, 0f, 6.3f)) * Range(rng, 0.2f, 0.6f);
                float L = R * Range(rng, 0.3f, 0.55f);
                TubeG(b, p, p + (Vector3.up + lean).normalized * L, R * 0.012f, R * 0.002f, Shade(rng, grass, 0.12f), 3);
            }
            for (int k = 0; k < moss; k++)
            {
                var p = root + UFFlat(Range(rng, 0f, 6.3f)) * R * 0.85f * Mathf.Sqrt((float)rng.NextDouble());
                AddBlob(b, rng, p, R * Range(rng, 0.1f, 0.16f), 0.4f, 1, Shade(rng, mossC, 0.1f));
            }
        }

        // A closed ring line round a UFLathe cap at profile row `row` (zones, striations' edge)
        static void UFCapRing(Builder b, Vector3 at, Vector3 up, Vector3 fwd, Vector2[] prof, float R, float row, float r, Color col, int segs = 18)
        {
            var pts = new List<Vector3>();
            var low = at - up * R * 0.4f;
            for (int i = 0; i <= segs; i++)
            {
                var p = UFLatheP(at, up, fwd, prof, R, R, row, i * Mathf.PI * 2f / segs);
                pts.Add(p + (p - low).normalized * r * 0.5f);
            }
            UFTube(b, pts, r, r, col, col, 3, false);
        }

        // Russula emetica (the sickener): a shiny scarlet cap, convex then flat with a shallow dip,
        // the rim faintly grooved, crowded pure-white gills and a stout, brittle white stem; in damp
        // sphagnum moss under pines
        static void UFRussula(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var flat = new[] { new Vector2(0.26f, 0.2f), new Vector2(0.62f, 0.13f), new Vector2(0.92f, 0.05f), new Vector2(1f, 0.11f), new Vector2(0.97f, 0.24f),
                               new Vector2(0.86f, 0.36f), new Vector2(0.66f, 0.44f), new Vector2(0.4f, 0.46f), new Vector2(0.16f, 0.44f), new Vector2(0f, 0.43f) };
            var dome = new[] { new Vector2(0.26f, 0.24f), new Vector2(0.62f, 0.15f), new Vector2(0.9f, 0.06f), new Vector2(1f, 0.14f), new Vector2(0.98f, 0.3f),
                               new Vector2(0.88f, 0.5f), new Vector2(0.66f, 0.64f), new Vector2(0.36f, 0.71f), new Vector2(0f, 0.73f) };
            UFLitter(b, rng, root, s * 0.9f, 0, Color.clear, 0, Color.clear, rng.Next(8, 12), new Color(0.46f, 0.6f, 0.24f));
            UFLitter(b, rng, root, s * 1.2f, 0, Color.clear, rng.Next(14, 20), new Color(0.6f, 0.4f, 0.22f), 0, Color.clear); // fallen pine needles
            var red = Color.Lerp(c, new Color(0.86f, 0.1f, 0.12f), 0.3f);
            var white = new Color(0.97f, 0.96f, 0.93f);
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.08f) : UFFlat(a0 + i * 2.3f) * s * Range(rng, 0.55f, 0.75f));
                float R = s * (i == 0 ? Range(rng, 0.42f, 0.5f) : Range(rng, 0.28f, 0.36f)), H = R * Range(rng, 1.25f, 1.5f);
                var prof = i == 0 ? flat : dome;
                var stem = Spine(rng, foot - Vector3.up * s * 0.02f, Vector3.up + Random3(rng) * 0.08f, H, 5, Random3(rng) * 0.06f, 0.02f);
                var cap = Shade(rng, red, 0.05f);
                var (at, up, fwd) = UFAgaric(b, rng, stem, R * 0.3f, 1.1f, -1f, white, prof, 3, R, cap * 1.08f, cap * 0.78f, white, white, white * 0.92f, 30, null, 18);
                UFCapRing(b, at, up, fwd, prof, R, 3.3f, R * 0.025f, cap * 0.75f); // the grooved rim
            }
        }

        // Lactarius indigo: the whole mushroom indigo blue: a cap depressed to a shallow funnel with
        // darker concentric zones and a silvery sheen, crowded blue gills, a short stout blue stem
        // with darker spots; one knocked over shows its gills, oozing drops of blue milk
        static void UFLactariusIndigo(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.24f, -0.06f), new Vector2(0.6f, 0.02f), new Vector2(0.9f, 0.12f), new Vector2(0.97f, 0.16f), new Vector2(0.93f, 0.25f),
                               new Vector2(0.8f, 0.26f), new Vector2(0.6f, 0.2f), new Vector2(0.4f, 0.12f), new Vector2(0.2f, 0.05f), new Vector2(0f, 0.02f) };
            UFLitter(b, rng, root, s * 1.1f, rng.Next(8, 12), new Color(0.5f, 0.36f, 0.2f), 0, Color.clear, 0, Color.clear);
            var blue = Color.Lerp(c, new Color(0.3f, 0.42f, 0.7f), 0.3f);
            var silver = Color.Lerp(blue, new Color(0.72f, 0.76f, 0.82f), 0.35f);
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                bool fallen = i == n - 1 && n > 2;
                var foot = root + (i == 0 ? Jitter(rng, s * 0.08f) : UFFlat(a0 + i * 2.3f) * s * Range(rng, 0.6f, 0.8f));
                float R = s * (i == 0 ? Range(rng, 0.52f, 0.6f) : Range(rng, 0.36f, 0.44f)), H = R * Range(rng, 0.8f, 1f);
                var dir = fallen ? (UFFlat(a0) + Vector3.up * 0.15f).normalized : Vector3.up + Random3(rng) * 0.08f;
                var stem = Spine(rng, foot + (fallen ? Vector3.up * R * 0.25f : -Vector3.up * s * 0.02f), dir, H, 5, Random3(rng) * 0.05f, 0.02f);
                var cap = Shade(rng, blue, 0.05f);
                var (at, up, fwd) = UFAgaric(b, rng, stem, R * 0.24f, 1f, -1f, cap, prof, 3, R, silver, cap * 0.8f, blue * 1.05f, blue * 0.95f, blue * 0.8f, 30, null, 18);
                for (int z = 0; z < 2; z++) UFCapRing(b, at, up, fwd, prof, R, 4.6f + z * 1.6f, R * 0.02f, blue * 0.78f);
                for (int k = 0; k < 6; k++) // the darker spots on the stem
                {
                    var p = Vector3.Lerp(stem[1], stem[stem.Length - 2], (float)rng.NextDouble());
                    var o = Vector3.Cross(dir.normalized, UFFlat(Range(rng, 0f, 6.3f))).normalized;
                    UFBead(b, p + o * R * 0.23f, o, R * 0.02f, R * 0.06f, blue * 0.6f, 4, 2);
                }
                if (!fallen) continue;
                for (int k = 0; k < 5; k++) // blue milk on the broken gills
                {
                    var p = UFLatheP(at, up, fwd, prof, R, R, Range(rng, 0.8f, 2.4f), Range(rng, 0f, 6.3f));
                    UFBead(b, p - up * R * 0.04f, up, R * 0.06f, R * 0.05f, new Color(0.2f, 0.3f, 0.62f), 5, 3);
                }
            }
        }

        // Laccaria amethystina (amethyst deceiver): small, slender mushrooms, deep violet all over
        // when fresh: a thin, convex cap with a dimpled centre, thick, widely spaced violet gills and
        // a tall, tough, fibrous stem; in loose groups among fallen beech leaves
        static void UFLaccaria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0.18f, 0.08f), new Vector2(0.6f, 0.05f), new Vector2(0.93f, 0.01f), new Vector2(1f, 0.05f), new Vector2(0.95f, 0.13f),
                               new Vector2(0.8f, 0.2f), new Vector2(0.58f, 0.24f), new Vector2(0.34f, 0.24f), new Vector2(0.14f, 0.2f), new Vector2(0f, 0.19f) };
            UFLitter(b, rng, root, s * 1.15f, rng.Next(10, 14), new Color(0.62f, 0.42f, 0.22f), 0, Color.clear, 0, Color.clear);
            var violet = Color.Lerp(c, new Color(0.5f, 0.26f, 0.68f), 0.3f);
            int n = rng.Next(3, 6);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.08f) : UFFlat(a0 + i * 1.7f) * s * Range(rng, 0.35f, 0.8f));
                float R = s * (i == 0 ? Range(rng, 0.32f, 0.38f) : Range(rng, 0.2f, 0.3f)), H = R * Range(rng, 2f, 2.5f);
                var stem = Spine(rng, foot - Vector3.up * s * 0.02f, Vector3.up + Random3(rng) * 0.15f, H, 6, Random3(rng) * 0.2f, 0.06f);
                var cap = Shade(rng, violet, 0.06f);
                UFAgaric(b, rng, stem, R * 0.2f, 1.2f, -1f, cap, prof, 3, R, cap * 1.08f, cap * 0.8f, cap * 1.15f, cap * 0.92f, Color.Lerp(cap, Color.white, 0.4f),
                         14, UFWave(rng, 0.05f, 0.04f, rng.Next(3, 5)), 16);
            }
        }

        // Hygrocybe coccinea (scarlet waxcap): small, waxy, blood-red caps, bell-shaped then convex,
        // broad, well-spaced red-orange gills, a red stem fading yellowish at the foot; in short,
        // old, unfertilised grassland
        static void UFHygrocybe(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var bell = new[] { new Vector2(0.22f, 0.2f), new Vector2(0.6f, 0.13f), new Vector2(0.93f, 0.03f), new Vector2(1f, 0.1f), new Vector2(0.96f, 0.34f),
                               new Vector2(0.82f, 0.6f), new Vector2(0.6f, 0.8f), new Vector2(0.32f, 0.92f), new Vector2(0f, 0.95f) };
            var cvx = new[] { new Vector2(0.2f, 0.12f), new Vector2(0.6f, 0.07f), new Vector2(0.93f, 0.01f), new Vector2(1f, 0.06f), new Vector2(0.96f, 0.17f),
                              new Vector2(0.82f, 0.28f), new Vector2(0.58f, 0.36f), new Vector2(0.3f, 0.4f), new Vector2(0f, 0.41f) };
            UFLitter(b, rng, root, s * 1.15f, 0, Color.clear, rng.Next(40, 56), new Color(0.38f, 0.56f, 0.22f), 0, Color.clear);
            var red = Color.Lerp(c, new Color(0.85f, 0.14f, 0.1f), 0.3f);
            var gill = Color.Lerp(red, new Color(0.98f, 0.55f, 0.2f), 0.45f);
            int n = rng.Next(3, 5);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.08f) : UFFlat(a0 + i * 2f) * s * Range(rng, 0.4f, 0.75f));
                float R = s * (i == 0 ? Range(rng, 0.34f, 0.4f) : Range(rng, 0.22f, 0.32f)), H = R * Range(rng, 1.7f, 2.1f);
                var prof = rng.NextDouble() < 0.7 ? bell : cvx;
                var stem = Spine(rng, foot - Vector3.up * s * 0.02f, Vector3.up + Random3(rng) * 0.1f, H, 5, Random3(rng) * 0.12f, 0.03f);
                var cap = Shade(rng, red, 0.05f);
                UFAgaric(b, rng, stem, R * 0.22f, 1f, -1f, cap, prof, 3, R, cap * 1.12f, cap * 0.85f, gill, cap * 1.05f, new Color(0.95f, 0.75f, 0.3f), 16,
                         UFWave(rng, 0.04f, 0.04f, rng.Next(3, 5)), 16);
            }
        }

        // Leucocoprinus birnbaumii (flowerpot parasol): slender, lemon-yellow mushrooms in tufts on
        // rich compost and leaf litter: egg-shaped closed buttons opening to bells with a little umbo,
        // the thin margin finely grooved, the cap dusted with powdery yellow scales; a thin, yellow,
        // club-footed stem with a small ring
        static void UFLeucocoprinus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var egg = new[] { new Vector2(0.4f, 0f), new Vector2(0.85f, 0.04f), new Vector2(1f, 0.2f), new Vector2(0.95f, 0.55f), new Vector2(0.78f, 0.88f),
                              new Vector2(0.48f, 1.12f), new Vector2(0.2f, 1.24f), new Vector2(0f, 1.27f) };
            var bell = new[] { new Vector2(0.18f, 0.24f), new Vector2(0.6f, 0.13f), new Vector2(0.93f, 0.02f), new Vector2(1f, 0.05f), new Vector2(0.92f, 0.26f),
                               new Vector2(0.74f, 0.5f), new Vector2(0.5f, 0.68f), new Vector2(0.26f, 0.8f), new Vector2(0.1f, 0.88f), new Vector2(0f, 0.9f) };
            UFDrape(b, rng, root, s * 0.7f, p => root.y, s * 0.03f, new Color(0.22f, 0.15f, 0.1f), 3, 14, 0.2f); // a mound of dark compost
            UFLitter(b, rng, root, s * 1.1f, rng.Next(8, 12), new Color(0.5f, 0.36f, 0.2f), 0, Color.clear, 0, Color.clear);
            var yellow = Color.Lerp(c, new Color(1f, 0.95f, 0.3f), 0.6f);
            int n = rng.Next(4, 7);
            for (int i = 0; i < n; i++)
            {
                var foot = root + Jitter(rng, s * 0.3f);
                bool button = i % 2 == 1;
                float R = s * (button ? Range(rng, 0.14f, 0.18f) : Range(rng, 0.22f, 0.3f)), H = button ? R * Range(rng, 2.5f, 3.5f) : R * Range(rng, 3f, 3.8f);
                var prof = button ? egg : bell;
                var o = (foot - root); o.y = 0f;
                var stem = Spine(rng, foot, (Vector3.up + o / s * 0.6f + Random3(rng) * 0.08f).normalized, H, 6, -o / s * 0.3f, 0.03f);
                var cap = Shade(rng, yellow, 0.05f);
                var (at, up, fwd) = UFAgaric(b, rng, stem, s * 0.03f, 1.8f, button ? -1f : 0.75f, yellow * 0.95f, prof, button ? 1 : 3, R, cap * 1.05f, cap * 0.85f,
                                             new Color(0.97f, 0.93f, 0.7f), cap, cap * 0.92f, button ? 0 : 16, null, 14);
                if (button) continue;
                for (int k = 0; k < 14; k++) // the grooved margin
                {
                    float a = k * Mathf.PI * 2f / 14f;
                    var p0 = UFLatheP(at, up, fwd, prof, R, R, 3.1f, a);
                    var p1 = UFLatheP(at, up, fwd, prof, R, R, 5.2f, a);
                    var nrm = (p0 - (at - up * R * 0.4f)).normalized;
                    TubeG(b, p0 + nrm * R * 0.01f, p1 + nrm * R * 0.01f, R * 0.02f, R * 0.015f, cap * 0.8f, 3);
                }
                var umbo = UFLatheP(at, up, fwd, prof, R, R, prof.Length - 1, 0f);
                UFBead(b, umbo - up * R * 0.02f, up, R * 0.08f, R * 0.18f, cap * 0.82f, 6, 3);
            }
        }

        // Ramaria aurea (golden coral): a dense, cauliflower-like clump up to 20 cm tall and wide:
        // a short, thick whitish base splitting into many crowded, upright, repeatedly forking
        // golden-orange branches ending in blunt tips of the same colour; in leaf litter
        static void UFRamaria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.1f, rng.Next(8, 12), new Color(0.55f, 0.4f, 0.22f), 0, Color.clear, rng.Next(2, 4), new Color(0.4f, 0.52f, 0.2f));
            var gold = Color.Lerp(c, new Color(1f, 0.6f, 0.12f), 0.6f);
            var baseC = new Color(0.95f, 0.88f, 0.7f);
            int clumps = rng.NextDouble() < 0.15 ? 2 : 1;
            for (int q = 0; q < clumps; q++)
            {
                var at = root + (q == 0 ? Jitter(rng, s * 0.08f) : UFFlat(Range(rng, 0f, 6.3f)) * s * 0.75f);
                float k = q == 0 ? 1f : 0.65f;
                float br = s * 0.17f * k, bh = s * 0.13f * k;
                UFTube(b, new[] { at - Vector3.up * s * 0.03f, at + Vector3.up * bh * 0.5f, at + Vector3.up * bh }, br, br * 0.85f, baseC * 0.9f, Color.Lerp(baseC, gold, 0.4f), 10, true);
                int stems = rng.Next(12, 16);
                for (int i = 0; i < stems; i++)
                {
                    var o = UFFlat(i * Mathf.PI * 2f / stems + Range(rng, -0.3f, 0.3f));
                    float spread = i < 2 ? Range(rng, 0f, 0.2f) : Range(rng, 0.3f, 0.65f);
                    var from = at + Vector3.up * bh * 0.9f + o * br * spread;
                    var d = (Vector3.up * 1.4f + o * spread * 1.2f + Random3(rng) * 0.15f).normalized;
                    UFCoralBranch(b, rng, from, d, s * Range(rng, 0.28f, 0.36f) * k, s * 0.05f * k, 2, Color.Lerp(gold, baseC, 0.15f), gold * 1.05f);
                }
            }
        }

        // Lycoperdon perlatum (common puffball): pear-shaped, white to cream fruit bodies 3-7 cm tall,
        // a round head on a stout, tapering stem-like base, studded with short conical spines (larger
        // ones ringed by smaller) that rub off; an old one turns buff-brown and opens a pore at the
        // top to puff out its olive-brown spores
        static void UFLycoperdon(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var prof = new[] { new Vector2(0f, 0f), new Vector2(0.58f, 0f), new Vector2(0.62f, 0.08f), new Vector2(0.56f, 0.25f), new Vector2(0.6f, 0.42f),
                               new Vector2(0.84f, 0.56f), new Vector2(1f, 0.71f), new Vector2(0.96f, 0.86f), new Vector2(0.72f, 0.97f), new Vector2(0.36f, 1.02f), new Vector2(0f, 1.03f) };
            UFLitter(b, rng, root, s * 1.1f, rng.Next(8, 12), new Color(0.55f, 0.4f, 0.22f), rng.Next(6, 10), new Color(0.4f, 0.55f, 0.22f), 0, Color.clear);
            var white = Color.Lerp(c, new Color(0.96f, 0.94f, 0.88f), 0.5f);
            var buff = new Color(0.72f, 0.6f, 0.44f);
            int n = rng.Next(2, 5);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                bool old = i == n - 1 && n > 2;
                var foot = root + (i == 0 ? Jitter(rng, s * 0.06f) : UFFlat(a0 + i * 2f) * s * Range(rng, 0.38f, 0.6f)) - Vector3.up * s * 0.02f;
                float H = s * (i == 0 ? Range(rng, 0.62f, 0.72f) : Range(rng, 0.4f, 0.56f)), R = H * Range(rng, 0.42f, 0.5f);
                var up = (Vector3.up + Random3(rng) * 0.1f).normalized;
                var fwd = Vector3.Cross(up, Vector3.right).normalized;
                var body = old ? Shade(rng, buff, 0.05f) : Shade(rng, white, 0.03f);
                var cols = new Color[prof.Length];
                for (int j = 0; j < prof.Length; j++) cols[j] = body * Mathf.Lerp(0.82f, 1f, j / (prof.Length - 1f));
                UFLathe(b, foot, up, fwd, prof, R, H, cols, 16, 0f, Mathf.PI * 2f, 1f, null, 0.5f);
                int spines = old ? 50 : 130;
                for (int k = 0; k < spines; k++)
                {
                    float row = Range(rng, 3.5f, prof.Length - 1.3f);
                    float a = Range(rng, 0f, 6.3f);
                    var p = UFLatheP(foot, up, fwd, prof, R, H, row, a);
                    var nrm = (p - (foot + up * H * 0.62f)).normalized;
                    bool big = rng.NextDouble() < 0.4 && row > 5f;
                    float sr = R * (big ? 0.065f : 0.04f);
                    UFBead(b, p + nrm * sr * 0.5f, nrm, sr * (big ? 1.1f : 0.7f), sr * 0.65f, (old ? body * 0.85f : (big ? body * 0.88f : body * 0.97f)), 4, 2);
                }
                if (old) // the apical pore and a puff of spores round it
                {
                    var top = foot + up * H * 1.03f;
                    UFLathe(b, top - up * H * 0.02f, up, fwd, new[] { new Vector2(1f, 0f), new Vector2(0.7f, 0.04f), new Vector2(0.3f, -0.02f), new Vector2(0f, -0.08f) },
                            R * 0.22f, H, new[] { body * 0.8f, new Color(0.35f, 0.3f, 0.18f), new Color(0.28f, 0.24f, 0.14f), new Color(0.2f, 0.17f, 0.1f) }, 10, 0f, Mathf.PI * 2f, 1f, null, -3f);
                }
            }
        }

        // Usnea (beard lichen, drawn as U. filipendula): pale grey-green, threadlike, branching tufts
        // hanging from the twigs of a dead branch, each strand covered in short side fibrils at right
        // angles (a fishbone look), springing from a darker holdfast on the bark
        static void UFUsnea(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var bark = new Color(0.34f, 0.3f, 0.26f);
            var lich = Color.Lerp(c, new Color(0.78f, 0.83f, 0.64f), 0.5f); // pale yellowish grey-green (photos)
            // a dead snag with side twigs
            float h = s * Range(rng, 1.25f, 1.45f);
            var foot = root + Jitter(rng, s * 0.06f);
            var trunk = Spine(rng, foot - Vector3.up * s * 0.05f, Vector3.up + Random3(rng) * 0.1f, h, 5, Random3(rng) * 0.2f, 0.05f);
            UFTube(b, trunk, s * 0.08f, s * 0.035f, bark * 0.9f, bark, 8, true);
            var holds = new List<Vector3>();
            int twigs = rng.Next(4, 6);
            float a0 = Range(rng, 0f, 6.3f);
            for (int t = 0; t < twigs; t++)
            {
                float ft = Mathf.Lerp(0.35f, 0.92f, t / (twigs - 1f));
                int j = Mathf.Min((int)(ft * (trunk.Length - 1)), trunk.Length - 2);
                var from = Vector3.Lerp(trunk[j], trunk[j + 1], ft * (trunk.Length - 1) - j);
                var d = (UFFlat(a0 + t * 2.4f) + Vector3.up * Range(rng, 0.1f, 0.5f)).normalized;
                var tw = Spine(rng, from, d, s * Range(rng, 0.35f, 0.55f) * (1.1f - ft * 0.4f), 3, Random3(rng) * 0.3f, 0.1f);
                UFTube(b, tw, s * 0.025f, s * 0.01f, bark, bark * 1.1f, 5, true);
                for (int k = 1; k < tw.Length; k++) holds.Add(tw[k]);
            }
            holds.Add(trunk[trunk.Length - 2]);
            foreach (var hp in holds)
            {
                int strands = UWCloseUp ? rng.Next(6, 10) : rng.Next(5, 8); // photos: dense tufts and curtains, the lichen outweighing the twigs
                for (int k = 0; k < strands; k++)
                {
                    float L = s * Range(rng, 0.25f, 0.6f);
                    var pts = new List<Vector3> { hp };
                    var dir = (Vector3.down * 0.6f + Random3(rng) * 0.6f).normalized;
                    for (int q = 1; q <= 5; q++)
                    {
                        dir = (dir + Vector3.down * 0.45f + Random3(rng) * 0.2f).normalized;
                        var p = pts[q - 1] + dir * L / 5f;
                        p.y = Mathf.Max(p.y, root.y + s * 0.03f);
                        pts.Add(p);
                    }
                    var sc = Shade(rng, lich, 0.06f);
                    UFTube(b, pts, s * 0.014f, s * 0.007f, sc * 0.9f, sc, 3, false);
                    for (int q = 1; q < pts.Count; q++) // the fishbone fibrils
                    {
                        var along = (pts[q] - pts[q - 1]).normalized;
                        for (int f = 0; f < (UWCloseUp ? 2 : 1); f++)
                        {
                            var side = Vector3.Cross(along, UFFlat(Range(rng, 0f, 6.3f))).normalized;
                            var p = Vector3.Lerp(pts[q - 1], pts[q], Range(rng, 0.2f, 0.9f));
                            TubeG(b, p, p + side * s * Range(rng, 0.03f, 0.06f), s * 0.005f, s * 0.003f, sc * 1.03f, 3);
                        }
                    }
                }
            }
        }

        // An arbuscule: a tiny, bushy tree of repeatedly forking hyphae inside a root cell
        static void UFArbuscule(Builder b, System.Random rng, Vector3 at, Vector3 up, float h, Color col)
        {
            var trunk = at + up * h * 0.35f;
            TubeG(b, at, trunk, h * 0.07f, h * 0.06f, col, 4);
            for (int k = 0; k < 4; k++)
            {
                var d = (up * 1.2f + Vector3.Cross(up, UFFlat(k * 1.57f + Range(rng, -0.3f, 0.3f))).normalized * 0.8f).normalized;
                var p = trunk + d * h * 0.35f;
                TubeG(b, trunk, p, h * 0.05f, h * 0.04f, col, 3);
                for (int j = 0; j < 3; j++)
                {
                    var e = (d + Random3(rng) * 0.9f).normalized;
                    UFBead(b, p + e * h * 0.16f, e, h * 0.17f, h * 0.07f, col * 1.05f, 4, 2);
                }
            }
        }

        // Arbuscular mycorrhiza drawn enlarged: a host root (modern: a pale, finely branching plant
        // root; Devonian: the creeping rhizome of the early land plant Aglaophyton with its leafless,
        // forking green upright axes), split open along part of its length to show the cortex cells
        // with the fungus's bushy arbuscules and oval vesicles; outside, a net of pale hyphae runs
        // into the soil and bears clusters of round, glossy spores (Rhizophagus irregularis:
        // whitish-cream, in irregular clusters; Glomites: larger, thick-walled, amber)
        static void UFMycorrhiza(Builder b, System.Random rng, Vector3 root, float s, Color c, bool devonian)
        {
            var gy = (System.Func<Vector3, float>)(p => root.y);
            UFDrape(b, rng, root, s * 1.15f, gy, s * 0.004f, devonian ? new Color(0.44f, 0.36f, 0.3f) : new Color(0.32f, 0.24f, 0.17f), 3, 14, 0.2f); // soil
            var rootC = devonian ? new Color(0.46f, 0.42f, 0.28f) : new Color(0.86f, 0.78f, 0.62f);
            var cortex = devonian ? new Color(0.62f, 0.62f, 0.44f) : new Color(0.93f, 0.88f, 0.76f);
            var hy = Color.Lerp(c, Color.white, 0.2f);
            var spore = devonian ? new Color(0.8f, 0.55f, 0.24f) : Color.Lerp(c, new Color(0.95f, 0.9f, 0.74f), 0.4f);
            var arb = devonian ? new Color(0.92f, 0.86f, 0.66f) : new Color(0.98f, 0.95f, 0.86f);
            // the host root, lying along the ground
            float ra = Range(rng, 0f, Mathf.PI);
            var along = UFFlat(ra);
            var side = Vector3.Cross(Vector3.up, along);
            float rr = s * (devonian ? 0.1f : 0.11f), L = s * 2f;
            var p0 = root - along * L * 0.5f + side * s * 0.2f + Vector3.up * rr * 0.8f;
            var p1 = root + along * L * 0.5f + side * s * 0.15f + Vector3.up * rr * 0.8f;
            var path = new List<Vector3>();
            for (int k = 0; k <= 6; k++) path.Add(Vector3.Lerp(p0, p1, k / 6f) + side * Mathf.Sin(k * 1.1f) * s * 0.05f);
            // the root before and after the opened stretch (t 0.32..0.62)
            UFTube(b, path.GetRange(0, 3), rr, rr, rootC * 0.9f, rootC, 9, true);
            UFTube(b, path.GetRange(4, 3), rr, rr * 0.8f, rootC, rootC * 0.95f, 9, true);
            var o0 = path[2]; var o1 = path[4];
            var od = (o1 - o0).normalized;
            var oside = Vector3.Cross(Vector3.up, od);
            // the opened stretch: the lower half-pipe of the root, its cut face showing cortex cells
            UFLathe(b, o0, od, Vector3.up, new[] { new Vector2(1f, 0f), new Vector2(1f, 1f) }, rr, (o1 - o0).magnitude,
                    new[] { rootC * 0.9f, rootC * 0.9f }, 10, Mathf.PI * 0.5f, Mathf.PI * 1.5f);
            UFLathe(b, o0 + Vector3.up * rr * 0.02f, od, Vector3.up, new[] { new Vector2(0.94f, 0f), new Vector2(0.94f, 1f) }, rr, (o1 - o0).magnitude,
                    new[] { cortex, cortex }, 10, Mathf.PI * 0.5f, Mathf.PI * 1.5f, 1f, null, 3f);
            TubeG(b, o0 - Vector3.up * rr * 0.45f, o1 - Vector3.up * rr * 0.45f, rr * 0.2f, rr * 0.2f, rootC * 0.75f, 6); // the central vascular strand
            for (int k = 0; k < 7; k++) // cell walls across the cortex
                TubeG(b, Vector3.Lerp(o0, o1, (k + 0.5f) / 7f) - oside * rr * 0.9f - Vector3.up * rr * 0.1f, Vector3.Lerp(o0, o1, (k + 0.5f) / 7f) + oside * rr * 0.9f - Vector3.up * rr * 0.1f,
                     rr * 0.035f, rr * 0.035f, cortex * 0.8f, 3);
            for (int k = 0; k < 7; k++) // arbuscules in the cells, a vesicle here and there
            {
                float sd = (k % 2 == 0 ? -1f : 1f) * Range(rng, 0.35f, 0.6f);
                var at = Vector3.Lerp(o0, o1, (k + 0.2f + Range(rng, 0f, 0.4f)) / 7f) + oside * rr * sd - Vector3.up * rr * 0.6f;
                if (k % 3 == 1) UFBead(b, at + Vector3.up * rr * 0.4f, od, rr * 0.35f, rr * 0.22f, Color.Lerp(arb, spore, 0.5f), 7, 4);
                else UFArbuscule(b, rng, at, Vector3.up, rr * 0.85f, arb);
            }
            // side roots (modern) or upright forking axes (Aglaophyton)
            for (int k = 1; k < 6; k += 2)
            {
                var from = path[k == 3 ? 5 : k];
                if (devonian)
                {
                    var axis = Spine(rng, from, Vector3.up + Random3(rng) * 0.15f, s * Range(rng, 0.5f, 0.7f), 4, Random3(rng) * 0.2f, 0.05f);
                    UFTube(b, axis, rr * 0.75f, rr * 0.65f, rootC, new Color(0.4f, 0.5f, 0.26f), 7, false);
                    var top = axis[axis.Length - 1];
                    var fd = UFFlat(Range(rng, 0f, 6.3f));
                    for (int f = -1; f <= 1; f += 2)
                    {
                        var arm = Spine(rng, top, (Vector3.up + fd * f * 0.6f).normalized, s * Range(rng, 0.3f, 0.4f), 3, -fd * f * 0.3f, 0.05f);
                        UFTube(b, arm, rr * 0.6f, rr * 0.45f, new Color(0.4f, 0.5f, 0.26f), new Color(0.44f, 0.54f, 0.28f), 6, true);
                    }
                }
                else
                {
                    var d = (side * (k % 4 == 1 ? 1f : -1f) + along * Range(rng, -0.4f, 0.4f)).normalized;
                    var sp = UFCrawl(rng, from, Mathf.Atan2(d.z, d.x), s * Range(rng, 0.5f, 0.8f), 4, 0.3f, rr * 0.5f);
                    UFTube(b, sp, rr * 0.5f, rr * 0.25f, rootC, rootC * 0.95f, 6, true);
                }
            }
            // the extraradical hyphae and spore clusters
            int clusters = rng.Next(2, 4);
            for (int q = 0; q < clusters; q++)
            {
                var from = path[rng.Next(1, 6)];
                float a = Mathf.Atan2(side.z, side.x) + (q % 2 == 0 ? 0f : Mathf.PI) + Range(rng, -0.6f, 0.6f);
                var hp = UFCrawl(rng, from, a, s * Range(rng, 0.4f, 0.7f), 5, 0.35f, s * 0.015f);
                UFTube(b, hp, s * 0.011f, s * 0.009f, hy, hy, 4, false);
                for (int j = 1; j < hp.Count - 1; j++)
                    UFTube(b, UFCrawl(rng, hp[j], a + Range(rng, 0.7f, 1.3f) * (j % 2 == 0 ? -1f : 1f), s * Range(rng, 0.12f, 0.25f), 3, 0.4f, s * 0.013f),
                           s * 0.008f, s * 0.006f, hy, hy, 3, false);
                int n = devonian ? rng.Next(2, 4) : rng.Next(5, 9);
                var end = hp[hp.Count - 1];
                for (int i = 0; i < n; i++)
                {
                    float r = s * (devonian ? Range(rng, 0.08f, 0.11f) : Range(rng, 0.06f, 0.09f));
                    var sp = end + Jitter(rng, s * (devonian ? 0.18f : 0.14f));
                    sp.y = root.y + r * 0.95f;
                    var mid = Vector3.Lerp(end, sp, 0.5f); mid.y = root.y + s * 0.015f;
                    UFTube(b, new[] { end, mid, sp }, s * 0.008f, s * 0.012f, hy, hy, 4, false);
                    UFEllipsoid(b, sp, Vector3.right, Vector3.forward, Vector3.up, r, r * Range(rng, 0.88f, 1f), r * 0.95f, Shade(rng, spore, 0.08f), 10, 6, 0.35f);
                    if (devonian) UFCapRing(b, sp - Vector3.up * r * 0.95f, Vector3.up, Vector3.forward, new[] { new Vector2(0f, 0f), new Vector2(1f, 0.95f), new Vector2(0f, 1.9f) },
                                            r, 1f, r * 0.08f, spore * 0.7f, 12); // the thick wall's rim
                }
            }
        }

        // Cyanolichenomycites devonicus (Early Devonian, a cyanolichen known from small charred
        // fragments): drawn as its living look-alikes (Collema, Leptogium): a dark olive, jelly-like
        // leafy thallus of swollen, crinkled, overlapping lobes, its cyanobacterial partner giving the
        // dark colour, on a bare stone by the soil
        static void UFCyanolichen(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            float rx = s * Range(rng, 0.85f, 1.05f), rz = rx * Range(rng, 0.7f, 0.9f), ry = s * 0.26f;
            var gy = UFStone(b, root - Vector3.up * ry * 0.1f, rx, ry, rz, Shade(rng, UFStoneGrey, 0.06f), root.y);
            var dark = Color.Lerp(c, new Color(0.2f, 0.21f, 0.16f), 0.6f); // living Collema/Leptogium: blackish olive to slate (photos)
            int n = rng.Next(2, 4);
            for (int i = 0; i < n; i++)
            {
                var at = root + (i == 0 ? Jitter(rng, s * 0.1f) : UFFlat(Range(rng, 0f, 6.3f)) * s * Range(rng, 0.35f, 0.55f));
                float R = s * (i == 0 ? Range(rng, 0.5f, 0.62f) : Range(rng, 0.25f, 0.35f));
                var tips = UFRosette(b, rng, at, R, rng.Next(7, 10), 0.32f, 0.5f, Shade(rng, dark, 0.06f), dark * 0.6f, 1, 0.5f, gy, s * 0.02f);
                foreach (var (p, d, w) in tips) // swollen, jelly-like lobe ends
                {
                    var q = p - d * w * 0.4f; q.y = gy(q) + w * 0.3f;
                    UFEllipsoid(b, q, d, Vector3.Cross(Vector3.up, d), Vector3.up, w * 0.6f, w * 0.75f, w * 0.32f, Shade(rng, dark * 1.12f, 0.06f), 8, 4, 0.3f);
                }
                for (int k = rng.Next(9, 14); k > 0; k--) // crinkled ridges and granular isidia toward the centre (photos: densely crinkled)
                {
                    var q = at + Jitter(rng, R * 0.55f); q.y = gy(q) + s * 0.04f;
                    UFBead(b, q, UFFlat(Range(rng, 0f, 6.3f)), R * Range(rng, 0.08f, 0.16f), R * 0.06f, dark * Range(rng, 0.8f, 1.05f), 6, 3);
                }
            }
        }

        // A patch of pale limestone cave wall or floor for the cave moulds: a broad, low, knobbly
        // rock face (returns its height function)
        static System.Func<Vector3, float> UFCaveRock(Builder b, System.Random rng, Vector3 root, float s, Color rock)
        {
            float rx = s * Range(rng, 1f, 1.15f), rz = rx * Range(rng, 0.75f, 0.9f), ry = s * Range(rng, 0.45f, 0.55f);
            var cc = root + Jitter(rng, s * 0.05f) - Vector3.up * ry * 0.25f;
            var gy = UFStone(b, cc, rx, ry, rz, rock, root.y);
            for (int k = rng.Next(3, 5); k > 0; k--) // knobs and flowstone bulges
            {
                var p = cc + UFFlat(Range(rng, 0f, 6.3f)) * rx * Range(rng, 0.3f, 0.7f);
                p.y = gy(p) - s * 0.05f;
                AddBlob(b, rng, p, s * Range(rng, 0.14f, 0.22f), 0.45f, 1, Shade(rng, rock, 0.04f));
            }
            return gy;
        }

        // Ochroconis lascauxensis: on the pale limestone of the Lascaux cave, the melanised mould
        // spreads as black stains: crowds of round, fuzzy-edged dark spots a few centimetres
        // across, merging into blotches and streaks, densest along damp hollows
        static void UFOchroconis(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var rock = Shade(rng, new Color(0.82f, 0.78f, 0.68f), 0.04f);
            var gy = UFCaveRock(b, rng, root, s, rock);
            var black = Color.Lerp(c, new Color(0.1f, 0.09f, 0.08f), 0.6f);
            int streaks = rng.Next(2, 4);
            for (int q = 0; q < streaks; q++)
            {
                var a = Range(rng, 0f, 6.3f);
                var start = root + UFFlat(a) * s * Range(rng, 0f, 0.4f);
                var dir = UFFlat(a + Range(rng, -1f, 1f));
                int n = rng.Next(8, 14);
                for (int k = 0; k < n; k++)
                {
                    var p = start + dir * s * 0.75f * k / n + Jitter(rng, s * 0.12f);
                    float R = s * Range(rng, 0.04f, 0.1f) * (k < n / 2 ? 1.3f : 0.8f);
                    var col = Shade(rng, black * Range(rng, 1f, 1.8f), 0.05f);
                    // photos (colonies on agar, stains on the walls): flat roundish spots, dark centre fading out
                    // through a grey-olive halo, not raised lumps
                    UFDrape(b, rng, p, R * 1.5f, gy, s * 0.003f, Color.Lerp(col, rock, 0.72f), 1, 14, 0.12f); // the faint outer halo
                    UFDrape(b, rng, p, R * 1.15f, gy, s * 0.004f, Color.Lerp(col, rock, 0.4f), 1, 14, 0.12f);
                    UFDrape(b, rng, p, R * 0.8f, gy, s * 0.005f, col, 1, 12, 0.15f);
                }
            }
            for (int k = rng.Next(10, 16); k > 0; k--) // scattered single spots
            {
                var p = root + UFFlat(Range(rng, 0f, 6.3f)) * s * Range(rng, 0.2f, 0.95f);
                float r0 = s * Range(rng, 0.025f, 0.05f);
                var sc = Shade(rng, black * 1.3f, 0.06f);
                UFDrape(b, rng, p, r0 * 1.4f, gy, s * 0.003f, Color.Lerp(sc, rock, 0.6f), 1, 10, 0.12f);
                UFDrape(b, rng, p, r0, gy, s * 0.004f, sc, 1, 10, 0.15f);
            }
        }

        // Fusarium solani in caves: the pale, cottony mould that bloomed over the floor and walls
        // of Lascaux in 2001: white, fluffy tufts of aerial threads, merging into a felt over damp
        // clay and rock, creamy where it fruits
        static void UFFusarium(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var rock = Shade(rng, new Color(0.72f, 0.66f, 0.56f), 0.04f);
            var gyR = UFCaveRock(b, rng, root + UFFlat(Range(rng, 0f, 6.3f)) * s * 0.3f, s * 0.75f, rock);
            var clay = new Color(0.5f, 0.4f, 0.3f);
            System.Func<Vector3, float> gy = p => Mathf.Max(gyR(p), root.y);
            UFDrape(b, rng, root, s * 1.15f, p => root.y, s * 0.004f, clay, 3, 14, 0.2f); // damp clay floor
            var white = Color.Lerp(c, Color.white, 0.4f);
            var cream = Color.Lerp(c, new Color(0.92f, 0.86f, 0.7f), 0.5f);
            int n = rng.Next(5, 8);
            for (int k = 0; k < n; k++)
            {
                var p = root + UFFlat(Range(rng, 0f, 6.3f)) * s * Range(rng, 0.1f, 0.85f);
                float R = s * Range(rng, 0.24f, 0.38f);
                UFDrape(b, rng, p, R * 1.15f, gy, s * 0.01f, Color.Lerp(white, clay, 0.2f), 2, 12, 0.3f); // the thin felt at the edge
                var col = k % 3 == 0 ? cream : white;
                var mp = p; mp.y = gy(p);
                UFEllipsoid(b, mp, Vector3.right, Vector3.forward, Vector3.up, R * 0.8f, R * Range(rng, 0.6f, 0.8f), R * 0.32f, col, 12, 5, 0.3f); // the cottony cushion
                UFFuzz(b, rng, p, R * 0.75f, q => gy(q) + R * 0.12f, col, 12, 0.9f);
                for (int h = 0; h < 18; h++) // loose aerial threads standing out of it
                {
                    var hp = mp + UFFlat(Range(rng, 0f, 6.3f)) * R * 0.75f * Mathf.Sqrt((float)rng.NextDouble());
                    hp.y = gy(hp) + R * 0.15f;
                    var hd = (Vector3.up + Random3(rng) * 0.8f).normalized;
                    TubeG(b, hp, hp + hd * R * Range(rng, 0.3f, 0.5f), s * 0.006f, s * 0.003f, col, 3);
                }
            }
        }

        // Boletus edulis (porcini, penny bun): stout boletes, the cap a thick brown bun (paler,
        // whitish rim) over a cream to olive-yellow pore surface; the stem barrel- to club-shaped,
        // as wide as half the cap and swollen toward the foot, whitish with a fine pale net at the
        // top; a mature one, a younger one with the cap barely wider than its fat stem, and a small
        // button; among pine needles and moss
        static void UFBoletus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var cap = new[] { new Vector2(0.36f, 0.12f), new Vector2(0.7f, 0.06f), new Vector2(0.93f, 0.12f), new Vector2(1f, 0.3f), new Vector2(0.98f, 0.58f),
                              new Vector2(0.88f, 0.86f), new Vector2(0.68f, 1.06f), new Vector2(0.38f, 1.17f), new Vector2(0f, 1.2f) };
            var stemP = new[] { new Vector2(0f, 0f), new Vector2(0.6f, 0.01f), new Vector2(0.92f, 0.08f), new Vector2(1f, 0.25f), new Vector2(0.9f, 0.5f),
                                new Vector2(0.72f, 0.78f), new Vector2(0.62f, 1f) };
            UFLitter(b, rng, root, s * 1.1f, 0, Color.clear, rng.Next(16, 24), new Color(0.6f, 0.42f, 0.24f), rng.Next(4, 7), new Color(0.36f, 0.5f, 0.2f));
            var brown = Color.Lerp(c, new Color(0.56f, 0.27f, 0.1f), 0.55f);
            var pore = new Color(0.9f, 0.86f, 0.62f);
            var stemC = new Color(0.94f, 0.9f, 0.8f);
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.08f) : UFFlat(a0 + i * 2.4f) * s * Range(rng, 0.55f, 0.7f)) - Vector3.up * s * 0.03f;
                float R = s * (i == 0 ? Range(rng, 0.42f, 0.48f) : i == 1 ? Range(rng, 0.28f, 0.32f) : Range(rng, 0.17f, 0.2f));
                float H = R * (i == 0 ? Range(rng, 1.55f, 1.75f) : i == 1 ? Range(rng, 1.45f, 1.6f) : 1.1f); // stem height (about the cap's width)
                float sw = R * (i == 0 ? 0.56f : i == 1 ? 0.72f : 0.85f);                                     // stem radius at its swollen foot
                var up = (Vector3.up + Random3(rng) * 0.08f).normalized;
                var fwd = Vector3.Cross(up, Vector3.right).normalized;
                var sc = new Color[stemP.Length];
                for (int j = 0; j < stemP.Length; j++) sc[j] = Color.Lerp(stemC * 0.8f, stemC, j / (stemP.Length - 1f));
                UFLathe(b, foot, up, fwd, stemP, sw, H, sc, 14, 0f, Mathf.PI * 2f, 1f, UFWave(rng, 0.04f, 0f, 3), 0.5f);
                // the pale net (reticulum) on the upper stem: short slanting ridges
                for (int k = 0; k < 18; k++)
                {
                    float a = k * Mathf.PI * 2f / 18f;
                    var p0 = UFLatheP(foot, up, fwd, stemP, sw, H, 4.3f, a);
                    var p1 = UFLatheP(foot, up, fwd, stemP, sw, H, 5.9f, a + 0.25f);
                    var o = (p0 - foot - up * Vector3.Dot(p0 - foot, up)).normalized;
                    TubeG(b, p0 + o * sw * 0.02f, p1 + o * sw * 0.02f, sw * 0.025f, sw * 0.02f, stemC * 1.04f, 3);
                }
                float capR = i == 2 ? R * 1.1f : R;
                var at = foot + up * (H - cap[0].y * capR + R * 0.02f);
                var cc = Shade(rng, brown, 0.06f);
                UFCapLathe(b, at, up, fwd, cap, 3, capR, Color.Lerp(cc, new Color(0.92f, 0.86f, 0.74f), 0.45f), cc * 0.82f, i == 0 ? pore * 0.9f : pore, 18, 1f, UFWave(rng, 0.03f, 0.02f, 3));
                UFCapRing(b, at, up, fwd, cap, capR, 3.4f, capR * 0.02f, Color.Lerp(cc, Color.white, 0.25f)); // the pale rim
            }
        }

        // Clathrus ruber (red cage): a hollow, slightly egg-shaped ball of thick, spongy scarlet
        // arms meeting in a net of 10-20 large rounded meshes (drawn on a dodecahedron bulged onto
        // the sphere), the arms thickest at their joins, dark olive spore slime on their inner faces,
        // the foot sitting in the torn white cup (volva) of the egg it hatched from; an unhatched
        // whitish egg beside it, in leaf litter and mulch
        static void UFClathrus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.1f, rng.Next(10, 14), new Color(0.55f, 0.4f, 0.24f), 0, Color.clear, rng.Next(1, 3), new Color(0.36f, 0.5f, 0.2f));
            float ph = (1f + Mathf.Sqrt(5f)) * 0.5f, ip = 1f / ph;
            var v = new List<Vector3>();
            for (int x = -1; x <= 1; x += 2) for (int y = -1; y <= 1; y += 2) for (int z = -1; z <= 1; z += 2) v.Add(new Vector3(x, y, z));
            for (int a = -1; a <= 1; a += 2) for (int d = -1; d <= 1; d += 2)
                { v.Add(new Vector3(0f, a * ip, d * ph)); v.Add(new Vector3(a * ip, d * ph, 0f)); v.Add(new Vector3(a * ph, 0f, d * ip)); }
            var red = Color.Lerp(c, new Color(0.92f, 0.22f, 0.12f), 0.35f);
            var pale = Color.Lerp(red, new Color(0.98f, 0.62f, 0.5f), 0.45f);
            var slime = new Color(0.27f, 0.25f, 0.12f);
            var volvaC = new Color(0.9f, 0.87f, 0.8f);
            int n = rng.NextDouble() < 0.4 ? 2 : 1;
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.06f) : UFFlat(a0) * s * 0.62f);
                float R = s * (i == 0 ? Range(rng, 0.5f, 0.56f) : Range(rng, 0.32f, 0.36f)), ar = R * 0.25f;
                var cen = foot + Vector3.up * R * 0.92f;
                var q = Quaternion.Euler(Range(rng, -15f, 15f), Range(rng, 0f, 360f), Range(rng, -15f, 15f)) * Quaternion.Euler(31.7f, 0f, 0f);
                System.Func<Vector3, Vector3> onBall = d => { var u = (q * d).normalized; return cen + new Vector3(u.x, u.y * 1.08f, u.z) * R; };
                for (int e0 = 0; e0 < v.Count; e0++)
                    for (int e1 = e0 + 1; e1 < v.Count; e1++)
                    {
                        if (Mathf.Abs((v[e0] - v[e1]).sqrMagnitude - 4f * ip * ip) > 0.05f) continue;
                        var pts = new List<Vector3>();
                        var rad = new List<float>();
                        for (int k = 0; k <= 4; k++)
                        {
                            float t = k / 4f;
                            pts.Add(onBall(Vector3.Lerp(v[e0], v[e1], t)));
                            rad.Add(ar * (0.82f + 0.3f * Mathf.Pow(2f * Mathf.Abs(t - 0.5f), 2f)));
                        }
                        float lowT = Mathf.InverseLerp(cen.y - R, cen.y + R, (pts[0].y + pts[4].y) * 0.5f);
                        var col = Shade(rng, Color.Lerp(pale, red, Mathf.Clamp01(lowT * 1.6f)), 0.04f);
                        SmoothTube(b, pts, rad, Gradient(col, col, pts.Count), false, 7);
                    }
                foreach (var d in v)
                {
                    var p = onBall(d);
                    var o = (p - cen).normalized;
                    float lowT = Mathf.InverseLerp(cen.y - R, cen.y + R, p.y);
                    UFEllipsoid(b, p, Vector3.Cross(o, Vector3.up).normalized, Vector3.Cross(o, Vector3.Cross(o, Vector3.up)).normalized, o,
                                ar * 1.35f, ar * 1.35f, ar * 1.15f, Color.Lerp(pale, red, Mathf.Clamp01(lowT * 1.6f)), 8, 4, 0.15f);
                    if (p.y > cen.y - R * 0.5f) UFBead(b, p - o * ar * 0.95f, o, ar * 0.45f, ar * 0.95f, Shade(rng, slime, 0.1f), 6, 3); // spore slime inside
                }
                var cw = UFWave(rng, 0.1f, 0.35f, rng.Next(3, 5));
                UFCup(b, foot - Vector3.up * R * 0.04f, Vector3.up, Vector3.forward, R * 0.55f, R * 0.3f, volvaC, volvaC * 0.85f, 16, 1f, cw);
            }
            // an unhatched egg, half sunk, faintly veined
            var ep = root + UFFlat(a0 + 2.6f) * s * Range(rng, 0.5f, 0.65f);
            float er = s * Range(rng, 0.14f, 0.18f);
            UFEllipsoid(b, ep + Vector3.up * er * 0.5f, Vector3.right, Vector3.forward, Vector3.up, er, er * 0.95f, er * 0.85f, volvaC, 12, 6, 0.25f);
            for (int k = 0; k < 5; k++)
            {
                var d = UFFlat(k * 1.256f + 0.3f);
                TubeG(b, ep + Vector3.up * er * 1.32f, ep + d * er * 0.95f + Vector3.up * er * 0.6f, er * 0.05f, er * 0.05f, volvaC * 0.86f, 3);
            }
        }

        // Aseroe rubra (starfish fungus): a whitish, spongy, hollow stem 3-6 cm tall rising from a
        // white cup (volva), topped by a flat disc with a dark brown, slimy spore mass round a central
        // hole, and from its edge 5-10 scarlet arms, each split into two long tapering prongs that
        // spread out flat or curl up; in leaf litter and mulch
        static void UFAseroe(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.1f, rng.Next(10, 14), new Color(0.48f, 0.36f, 0.22f), 0, Color.clear, rng.Next(1, 3), new Color(0.36f, 0.5f, 0.2f));
            var red = Color.Lerp(c, new Color(0.95f, 0.34f, 0.24f), 0.45f);
            var stemC = new Color(0.96f, 0.9f, 0.86f);
            var gleba = new Color(0.24f, 0.17f, 0.1f);
            int n = rng.Next(1, 3);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.06f) : UFFlat(a0) * s * 0.6f);
                float k = (i == 0 ? 1f : 0.75f) * 1.4f;
                float H = s * Range(rng, 0.46f, 0.56f) * k, sr = s * 0.1f * k, Rd = sr * 1.9f, L = s * Range(rng, 0.32f, 0.4f) * k;
                var up = (Vector3.up + Random3(rng) * 0.1f).normalized;
                var fwd = Vector3.Cross(up, Vector3.right).normalized;
                var stemP = new[] { new Vector2(0f, 0f), new Vector2(0.9f, 0.02f), new Vector2(1f, 0.15f), new Vector2(0.92f, 0.5f), new Vector2(1f, 0.82f), new Vector2(1.35f, 1f) };
                var sc = new Color[stemP.Length];
                for (int j = 0; j < sc.Length; j++) sc[j] = Color.Lerp(stemC * 0.9f, Color.Lerp(stemC, red, 0.35f), Mathf.Pow(j / (sc.Length - 1f), 2f));
                UFLathe(b, foot - up * s * 0.03f, up, fwd, stemP, sr, H, sc, 12, 0f, Mathf.PI * 2f, 1f, UFWave(rng, 0.05f, 0f, 3), 0.5f);
                UFCup(b, foot - up * s * 0.04f, up, fwd, sr * 1.7f, sr * 1.6f, stemC * 0.95f, stemC * 0.8f, 12, 1f, UFWave(rng, 0.12f, 0.3f, 3));
                var top = foot + up * (H - s * 0.03f);
                // the disc: a dark spore mass round a central hole, a red rim
                var disc = new[] { new Vector2(0.22f, -0.35f), new Vector2(0.3f, 0.02f), new Vector2(0.55f, 0.12f), new Vector2(0.78f, 0.1f), new Vector2(0.95f, 0.04f), new Vector2(1.05f, -0.12f) };
                UFLathe(b, top, up, fwd, disc, Rd, Rd, new[] { gleba * 0.6f, gleba, gleba * 1.15f, Color.Lerp(gleba, red, 0.5f), red, red * 0.9f }, 16, 0f, Mathf.PI * 2f, 1f,
                        UFWave(rng, 0.05f, 0.04f, 5), -2f);
                int arms = rng.Next(6, 10);
                var side = Vector3.Cross(up, fwd);
                float curl = Range(rng, -0.6f, 0.9f); // < 0 arms droop to the ground, > 0 curl up
                for (int g = 0; g < arms; g++)
                {
                    float a = g * Mathf.PI * 2f / arms + Range(rng, -0.08f, 0.08f);
                    var o = fwd * Mathf.Cos(a) + side * Mathf.Sin(a);
                    var basep = top + o * Rd * 0.95f;
                    UFBead(b, basep + up * Rd * 0.06f, up, Rd * 0.12f, Rd * 0.2f, gleba * 1.1f, 5, 2); // slime at the fork
                    for (int f = -1; f <= 1; f += 2)
                    {
                        var d = (o + Vector3.Cross(up, o) * f * Range(rng, 0.12f, 0.22f)).normalized;
                        float la = L * Range(rng, 0.85f, 1.1f), cu = curl + Range(rng, -0.25f, 0.25f);
                        var pts = new List<Vector3>();
                        var rad = new List<float>();
                        for (int j = 0; j <= 6; j++)
                        {
                            float t = j / 6f;
                            var p = basep + d * la * t * (1f - 0.25f * Mathf.Max(0f, cu) * t * t) + up * la * (0.08f * Mathf.Sin(Mathf.PI * t) + cu * 0.35f * t * t * t);
                            if (p.y < root.y + sr * 0.2f) p.y = root.y + sr * 0.2f;
                            pts.Add(p);
                            rad.Add(Mathf.Lerp(sr * 0.5f, sr * 0.08f, Mathf.Pow(t, 0.8f)));
                        }
                        var col = Shade(rng, red, 0.05f);
                        SmoothTube(b, pts, rad, Gradient(col * 0.9f, col * 1.08f, pts.Count), true, 6);
                    }
                }
            }
        }

        // Calvatia gigantea (giant puffball): huge, smooth, white, slightly flattened balls 10-70 cm
        // across, lumpy and often a little wider than tall, sitting on the grass with a short cord
        // into the soil; an old one yellow-brown, its skin cracking and peeling away in flakes
        static void UFCalvatia(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.05f, rng.Next(2, 5), new Color(0.55f, 0.4f, 0.22f), rng.Next(40, 55), new Color(0.38f, 0.56f, 0.2f), rng.Next(3, 5), new Color(0.34f, 0.5f, 0.18f));
            var prof = new[] { new Vector2(0f, 0f), new Vector2(0.55f, 0.03f), new Vector2(0.86f, 0.16f), new Vector2(1f, 0.4f), new Vector2(0.97f, 0.62f),
                               new Vector2(0.82f, 0.82f), new Vector2(0.55f, 0.95f), new Vector2(0.25f, 1f), new Vector2(0f, 1.01f) };
            var white = Color.Lerp(c, new Color(0.97f, 0.96f, 0.92f), 0.5f);
            var old = new Color(0.66f, 0.56f, 0.34f);
            int n = rng.Next(1, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                bool aged = n > 1 && i == n - 1 && rng.NextDouble() < 0.6;
                var foot = root + (i == 0 ? Jitter(rng, s * 0.05f) : UFFlat(a0 + i * 2.2f) * s * Range(rng, 0.6f, 0.75f)) - Vector3.up * s * 0.02f;
                float R = s * (i == 0 ? Range(rng, 0.46f, 0.52f) : Range(rng, 0.24f, 0.32f)), H = R * Range(rng, 1.7f, 1.9f);
                var up = (Vector3.up + Random3(rng) * 0.06f).normalized;
                var fwd = Vector3.Cross(up, Vector3.right).normalized;
                var body = aged ? Shade(rng, old, 0.05f) : Shade(rng, white, 0.02f);
                var cols = new Color[prof.Length];
                for (int j = 0; j < prof.Length; j++) cols[j] = body * Mathf.Lerp(0.8f, 1f, Mathf.Clamp01(j / 4f));
                var wave = UFWave(rng, 0.06f, 0.05f, rng.Next(2, 4));
                UFLathe(b, foot, up, fwd, prof, R, H, cols, 22, 0f, Mathf.PI * 2f, Range(rng, 0.92f, 1.08f), wave, 0.5f);
                if (!aged) continue;
                for (int k = 0; k < 26; k++) // flakes of the old white skin still clinging
                {
                    float row = Range(rng, 3.2f, prof.Length - 1.2f), a = Range(rng, 0f, 6.3f);
                    var p = UFLatheP(foot, up, fwd, prof, R, H, row, a, 1f, wave);
                    var nrm = (p - (foot + up * H * 0.5f)).normalized;
                    float fr = R * Range(rng, 0.1f, 0.18f);
                    UFBead(b, p + nrm * fr * 0.05f, nrm, fr * 0.1f, fr, Shade(rng, white * 0.92f, 0.05f), 6, 2);
                }
            }
        }

        // A thick strip along a path (earthstar rays, flaps): half-widths w, `side` across, `nrm` the
        // top face's normal at each row; the edges lift by curl * w (a gutter), th thick
        static void UFStrip(Builder b, IList<Vector3> path, IList<Vector3> side, IList<Vector3> nrm, IList<float> w, float curl, float th, IList<Color> top, Color under)
        {
            const int cols = 5;
            int rows = path.Count;
            var ti = new int[rows, cols];
            var bi = new int[rows, cols];
            for (int r = 0; r < rows; r++)
                for (int k = 0; k < cols; k++)
                {
                    float x = -1f + 2f * k / (cols - 1f);
                    var p = path[r] + side[r] * x * w[r] + nrm[r] * curl * w[r] * x * x;
                    var n = (nrm[r] - side[r] * x * curl).normalized;
                    ti[r, k] = b.AddVertex(p, n, top[r] * (1f - 0.08f * x * x));
                    bi[r, k] = b.AddVertex(p - nrm[r] * th, -n, under);
                }
            for (int r = 0; r < rows - 1; r++)
                for (int k = 0; k < cols - 1; k++)
                {
                    var o = nrm[r] * (th + w[0] * 4f);
                    var mid = b.Vertex(ti[r, k]);
                    b.AddSharedTri(ti[r, k], ti[r, k + 1], ti[r + 1, k + 1], mid - o);
                    b.AddSharedTri(ti[r, k], ti[r + 1, k + 1], ti[r + 1, k], mid - o);
                    b.AddSharedTri(bi[r, k], bi[r, k + 1], bi[r + 1, k + 1], mid + o);
                    b.AddSharedTri(bi[r, k], bi[r + 1, k + 1], bi[r + 1, k], mid + o);
                }
        }

        // Geastrum triplex (collared earthstar): a pale grey-brown spore sac with a pointed, paler
        // mouth (peristome), seated in a cracked saucer-like collar, on 4-8 thick, pointed, cream to
        // buff rays that split back and arch down to the ground, lifting the whole star; 5-10 cm
        // across, in leaf and needle litter
        static void UFGeastrum(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.1f, rng.Next(10, 14), new Color(0.48f, 0.36f, 0.22f), rng.Next(6, 10), new Color(0.56f, 0.4f, 0.22f), rng.Next(1, 3), new Color(0.36f, 0.5f, 0.2f));
            var cream = Color.Lerp(c, new Color(0.88f, 0.78f, 0.64f), 0.55f);
            var under = new Color(0.46f, 0.36f, 0.26f);
            var sacC = new Color(0.74f, 0.68f, 0.62f);
            int n = rng.Next(1, 3);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                float k = (i == 0 ? 1f : Range(rng, 0.6f, 0.75f)) * 1.3f;
                var foot = root + (i == 0 ? Jitter(rng, s * 0.06f) : UFFlat(a0) * s * 0.65f);
                const float thEnd = 1.35f;
                float rc = s * 0.2f * k, L = s * 0.42f * k, Rc = L / (thEnd + 0.1f), hc = Rc * (1f - Mathf.Cos(thEnd)) * 0.95f;
                var up = Vector3.up;
                var cen = foot + up * hc;
                var col = Shade(rng, cream, 0.05f);
                int nr = rng.Next(5, 8);
                float ra = Range(rng, 0f, 6.3f);
                for (int g = 0; g < nr; g++)
                {
                    float a = ra + g * Mathf.PI * 2f / nr + Range(rng, -0.1f, 0.1f);
                    var o = UFFlat(a);
                    var sd = Vector3.Cross(up, o);
                    var p0 = cen + o * rc * 0.75f;
                    float W0 = Mathf.PI * rc / nr * 1.7f, la = Range(rng, 0.9f, 1.1f);
                    var path = new List<Vector3>(); var sides = new List<Vector3>(); var nrms = new List<Vector3>(); var ws = new List<float>(); var cs = new List<Color>();
                    for (int j = 0; j <= 8; j++)
                    {
                        float t = j / 8f, th = Mathf.Lerp(-0.1f, thEnd, t);
                        var p = p0 + (o * (Mathf.Sin(th) + 0.25f) + up * -(1f - Mathf.Cos(th))) * Rc * la;
                        p.y = Mathf.Max(p.y, root.y + s * 0.01f);
                        path.Add(p);
                        sides.Add(sd);
                        nrms.Add((o * Mathf.Sin(th) + up * Mathf.Cos(th)).normalized);
                        ws.Add(W0 * (Mathf.Pow(1f - t, 0.6f) * (1f + 0.9f * t * (1f - t)) + 0.04f));
                        cs.Add(Color.Lerp(col, col * 0.78f, Mathf.Pow(t, 2f)));
                    }
                    UFStrip(b, path, sides, nrms, ws, 0.12f, rc * 0.12f, cs, under);
                }
                // the collar (a cracked saucer) and the sac sitting in it
                UFCup(b, cen - up * rc * 0.12f, up, Vector3.forward, rc * 1.05f, rc * 0.5f, col * 0.95f, Color.Lerp(col, under, 0.35f), 16, 1f, UFWave(rng, 0.05f, 0.12f, rng.Next(4, 7)));
                float rs = rc * 0.88f;
                var sc = cen + up * rs * 0.62f;
                var sac = Shade(rng, sacC, 0.05f);
                UFEllipsoid(b, sc, Vector3.right, Vector3.forward, Vector3.up, rs, rs, rs * 0.88f, sac, 14, 7, 0.3f);
                var mouth = sc + up * rs * 0.8f;
                UFEllipsoid(b, mouth, Vector3.right, Vector3.forward, Vector3.up, rs * 0.38f, rs * 0.38f, rs * 0.12f, sac * 1.18f, 10, 3, 0.1f);
                UFLathe(b, mouth, up, Vector3.forward, new[] { new Vector2(1f, 0f), new Vector2(0.55f, 0.4f), new Vector2(0.15f, 0.8f), new Vector2(0f, 0.9f) },
                        rs * 0.22f, rs * 0.4f, new[] { sac * 1.1f, sac * 1.05f, sac * 0.9f, sac * 0.7f }, 8, 0f, Mathf.PI * 2f);
            }
        }

        // Hericium erinaceus (lion's mane): a single rounded, white clump 10-25 cm across growing out
        // of a wound in a beech or oak log, hung all over with soft spines 1-5 cm long that all point
        // down, short on top and longest underneath like a beard; cream, yellowing with age
        static void UFHericium(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var bark = new Color(0.36f, 0.32f, 0.28f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root, s * Range(rng, 2f, 2.3f), s * 0.26f, bark, new Color(0.58f, 0.47f, 0.34f), 12);
            UFLitter(b, rng, root, s * 1.15f, rng.Next(8, 12), new Color(0.52f, 0.38f, 0.22f), 0, Color.clear, rng.Next(2, 4), new Color(0.36f, 0.5f, 0.2f));
            var white = Color.Lerp(c, new Color(0.97f, 0.93f, 0.8f), 0.45f);
            int n = rng.NextDouble() < 0.35 ? 2 : 1;
            float sgn = rng.NextDouble() < 0.5 ? -1f : 1f;
            for (int i = 0; i < n; i++)
            {
                float t = i == 0 ? Range(rng, 0.4f, 0.55f) : Range(rng, 0.72f, 0.82f);
                var (wall, nrm) = UFLogP(p0, p1, side, r, t, sgn * Range(rng, 1.0f, 1.3f));
                var outD = nrm; outD.y = 0f; outD.Normalize();
                float Rc = s * (i == 0 ? Range(rng, 0.42f, 0.46f) : Range(rng, 0.26f, 0.3f));
                var cen = wall + outD * Rc * 0.55f + Vector3.up * Rc * 0.15f;
                var body = Shade(rng, i == 0 ? white : Color.Lerp(white, new Color(0.92f, 0.8f, 0.55f), 0.35f), 0.03f);
                UFEllipsoid(b, cen, outD, along, Vector3.up, Rc * 0.75f, Rc * 0.95f, Rc * 0.7f, body * 0.92f, 12, 6, 0.3f);
                for (int k = 0; k < 3; k++) // the lumpy top of the cushion
                {
                    var lp = cen + (outD * Range(rng, -0.1f, 0.4f) + along * Range(rng, -0.6f, 0.6f) + Vector3.up * 0.45f) * Rc;
                    UFEllipsoid(b, lp, outD, along, Vector3.up, Rc * Range(rng, 0.35f, 0.45f), Rc * Range(rng, 0.35f, 0.45f), Rc * 0.3f, body * 0.95f, 10, 5, 0.25f);
                }
                int spines = 380;
                for (int k = 0; k < spines; k++)
                {
                    var d = Random3(rng).normalized;
                    if (Vector3.Dot(d, outD) < -0.35f) d = (d + outD * 0.8f).normalized; // not into the log
                    var p = cen + outD * Vector3.Dot(d, outD) * Rc * 0.75f + along * Vector3.Dot(d, along) * Rc * 0.95f + Vector3.up * d.y * Rc * 0.7f;
                    float low = Mathf.Clamp01(0.5f - d.y * 0.6f);
                    float Ls = Rc * Range(rng, 0.2f, 0.32f) * (0.55f + low);
                    var dir = (Vector3.down * 1.2f + d * 0.35f + Random3(rng) * 0.1f).normalized;
                    var tip = p + dir * Ls;
                    if (tip.y < root.y + s * 0.01f) continue;
                    TubeG(b, p - d * Rc * 0.03f, tip, Rc * 0.045f, Rc * 0.008f, Shade(rng, body, 0.04f), 3);
                }
            }
        }

        // Fomes fomentarius (tinder fungus, hoof fungus): hard, perennial, hoof-shaped brackets up
        // to 40 cm wide on a dead birch, the top grey with concentric ridges of yearly growth, a dark
        // brown band behind a pale buff rounded rim, the pore surface beneath brownish grey;
        // several at different heights on a broken-off snag with white, dark-flecked bark
        static void UFFomes(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var low = new[] { new Vector2(0.1f, 0f), new Vector2(0.6f, 0.02f), new Vector2(0.9f, 0.06f), new Vector2(1f, 0.15f) };
            var high = new[] { new Vector2(1f, 0.15f), new Vector2(0.98f, 0.3f), new Vector2(0.9f, 0.38f), new Vector2(0.87f, 0.48f), new Vector2(0.76f, 0.56f),
                               new Vector2(0.73f, 0.67f), new Vector2(0.6f, 0.77f), new Vector2(0.56f, 0.88f), new Vector2(0.42f, 0.98f), new Vector2(0.26f, 1.08f), new Vector2(0f, 1.15f) };
            var rim = new Color(0.8f, 0.74f, 0.62f);
            var band = new Color(0.42f, 0.32f, 0.22f);
            var grey = Color.Lerp(c, new Color(0.74f, 0.73f, 0.7f), 0.6f);
            var pore = new Color(0.58f, 0.5f, 0.4f);
            var birch = new Color(0.9f, 0.88f, 0.84f);
            float r = s * 0.24f, h = s * Range(rng, 1.25f, 1.45f);
            var trunkAt = root + Jitter(rng, s * 0.06f);
            UFStump(b, rng, trunkAt, r, h, birch, new Color(0.62f, 0.5f, 0.36f));
            for (int k = 0; k < 34; k++) // the dark lenticel dashes and patches of birch bark
            {
                float y = h * Range(rng, 0.08f, 0.97f), a = Range(rng, 0f, 6.3f);
                var o = UFFlat(a);
                var p = trunkAt + Vector3.up * y + o * r * Mathf.Lerp(1.08f, 0.94f, y / h) * 1.01f;
                var tg = Vector3.Cross(Vector3.up, o);
                float l = r * Range(rng, 0.25f, 0.6f);
                TubeG(b, p - tg * l * 0.5f, p + tg * l * 0.5f, r * Range(rng, 0.03f, 0.06f), r * 0.03f, new Color(0.18f, 0.16f, 0.15f), 3);
            }
            for (int k = 0; k < 3; k++) // dark rough bark round the foot
            {
                var o = UFFlat(Range(rng, 0f, 6.3f));
                UFEllipsoid(b, trunkAt + o * r * 0.95f + Vector3.up * h * 0.06f, Vector3.Cross(Vector3.up, o), Vector3.up, o, r * 0.5f, h * 0.08f, r * 0.12f, new Color(0.25f, 0.22f, 0.2f), 8, 4, 0.2f);
            }
            int nb = rng.Next(3, 5);
            float ba = Range(rng, 0f, 6.3f);
            for (int i = 0; i < nb; i++)
            {
                var outD = UFFlat(ba + i * Range(rng, 1.3f, 2.2f));
                float R = s * (i == 0 ? Range(rng, 0.26f, 0.3f) : Range(rng, 0.16f, 0.22f));
                float y = h * Mathf.Lerp(0.15f, 0.8f, (i + Range(rng, 0f, 0.6f)) / nb);
                var hc = new Color[high.Length];
                var gz = Shade(rng, grey, 0.05f);
                for (int j = 0; j < high.Length; j++) hc[j] = j == 0 ? rim : j == 1 ? Color.Lerp(rim, band, 0.4f) : j == 2 ? band : (j % 2 == 1 ? gz : gz * 0.86f) * Mathf.Lerp(1.05f, 0.9f, j / (high.Length - 1f));
                var up = (Vector3.up + Random3(rng) * 0.05f).normalized;
                // fan mode: the lathe's axis sits at the bark, so the hoof is highest where it grows
                // out of the wood and slopes down to the rim
                UFShelf(b, rng, trunkAt + outD * r * 0.92f + Vector3.up * y, outD, up, R * 1.25f, low, pore, high, hc, 18, 1f, UFWave(rng, 0.03f, 0.02f, 3), 1.45f);
            }
        }

        // Coprinus comatus (shaggy ink cap, lawyer's wig): tall white caps, closed like an egg or a
        // judge's wig round a slender hollow white stem, covered in shaggy, upturned white to buff
        // scales with a smooth brownish crown; as they age the cap opens into a bell whose margin
        // blackens and dissolves upward into dripping black ink, curling back; in troops in grass
        static void UFCoprinus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.1f, rng.Next(3, 6), new Color(0.55f, 0.42f, 0.24f), rng.Next(40, 55), new Color(0.38f, 0.56f, 0.2f), rng.Next(2, 4), new Color(0.34f, 0.5f, 0.18f));
            var closed = new[] { new Vector2(0.42f, 0f), new Vector2(0.9f, 0.04f), new Vector2(1f, 0.25f), new Vector2(0.98f, 0.55f), new Vector2(0.86f, 0.8f),
                                 new Vector2(0.62f, 0.94f), new Vector2(0.3f, 1f), new Vector2(0f, 1.01f) };
            var bell = new[] { new Vector2(1.25f, 0.06f), new Vector2(1.12f, 0f), new Vector2(1.08f, 0.22f), new Vector2(0.98f, 0.5f), new Vector2(0.84f, 0.76f),
                               new Vector2(0.6f, 0.92f), new Vector2(0.3f, 0.99f), new Vector2(0f, 1f) };
            var white = Color.Lerp(c, new Color(0.96f, 0.95f, 0.92f), 0.5f);
            var crown = new Color(0.7f, 0.58f, 0.44f);
            var ink = new Color(0.07f, 0.06f, 0.06f);
            int n = rng.Next(3, 6);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                int stage = i == 0 ? 0 : i == n - 1 ? 2 : i % 2; // 0 closed, 1 blackening margin, 2 open dissolving bell
                var foot = root + (i == 0 ? Jitter(rng, s * 0.06f) : UFFlat(a0 + i * 2.3f) * s * Range(rng, 0.35f, 0.7f));
                float R = s * Range(rng, 0.13f, 0.16f), Hc = R * (stage == 2 ? 1.6f : Range(rng, 2.2f, 2.6f));
                float H = s * (stage == 0 ? Range(rng, 0.25f, 0.4f) : Range(rng, 0.45f, 0.62f)); // stem below the cap rim
                var up = (Vector3.up + Random3(rng) * 0.08f).normalized;
                var fwd = Vector3.Cross(up, Vector3.right).normalized;
                var at = foot + up * H;
                var stem = Spine(rng, foot - up * s * 0.03f, up, H + Hc * 0.8f, 5, Vector3.zero, 0.02f);
                UFTube(b, stem, R * 0.3f, R * 0.22f, white * 0.9f, white, 8, false);
                var prof = stage == 2 ? bell : closed;
                var cols = new Color[prof.Length];
                for (int j = 0; j < prof.Length; j++)
                {
                    float t = j / (prof.Length - 1f);
                    var cc = Color.Lerp(white, crown, Mathf.Pow(t, 3f));
                    if (stage == 1 && t < 0.3f) cc = Color.Lerp(ink * 1.5f, white * 0.75f, t / 0.3f);
                    if (stage == 2) cc = t < 0.45f ? Color.Lerp(ink, ink * 2.5f, t / 0.45f) : Color.Lerp(white * 0.7f, crown * 0.9f, (t - 0.45f) / 0.55f);
                    cols[j] = cc;
                }
                var wave = stage == 2 ? UFWave(rng, 0.12f, 0.1f, 7) : null;
                UFLathe(b, at, up, fwd, prof, R, Hc, cols, 16, 0f, Mathf.PI * 2f, 1f, wave, 0.4f);
                if (stage == 2) // the underside of the dissolving bell, black gills
                    UFLathe(b, at + up * Hc * 0.04f, up, fwd, new[] { new Vector2(0.2f, 0.55f), new Vector2(0.7f, 0.3f), new Vector2(1.1f, 0.02f) }, R, Hc,
                            new[] { ink, ink, ink * 1.4f }, 16, 0f, Mathf.PI * 2f, 1f, wave, 3f);
                // the shaggy scales: small recurved flaps, in rings up the cap, browner toward the crown
                int rows = stage == 2 ? 3 : 6;
                for (int rr = 0; rr < rows; rr++)
                {
                    float row = (stage == 2 ? 3.2f : 1.4f) + rr * (stage == 2 ? 0.9f : 0.85f);
                    int per = 11;
                    for (int k = 0; k < per; k++)
                    {
                        float a = (k + 0.5f * (rr % 2)) * Mathf.PI * 2f / per + Range(rng, -0.1f, 0.1f);
                        var p = UFLatheP(at, up, fwd, prof, R, Hc, row, a, 1f, wave);
                        var o = (p - at - up * Vector3.Dot(p - at, up)).normalized;
                        var dn = (-up * 0.85f + o * 0.5f).normalized;
                        float t = row / (prof.Length - 1f);
                        var sc = Color.Lerp(white * 0.98f, crown * 0.95f, Mathf.Pow(t, 1.5f));
                        UFBead(b, p + o * R * 0.05f + dn * R * 0.07f, dn, R * 0.12f, R * 0.07f, Shade(rng, sc, 0.05f), 5, 2);
                    }
                }
                if (stage > 0) // a loose ring low on the stem
                {
                    var rp = foot + up * H * 0.3f;
                    var ring = new List<Vector3>();
                    for (int k = 0; k <= 10; k++) ring.Add(rp + (fwd * Mathf.Cos(k * 0.628f) + Vector3.Cross(up, fwd) * Mathf.Sin(k * 0.628f)) * R * 0.34f);
                    UFTube(b, ring, R * 0.06f, R * 0.06f, white, white, 4, false);
                }
                if (stage == 2) // drops of ink falling from the rim
                    for (int k = 0; k < 5; k++)
                    {
                        float a = Range(rng, 0f, 6.3f);
                        var p = UFLatheP(at, up, fwd, prof, R, Hc, 0.2f, a, 1f, wave);
                        UFBead(b, p - up * R * 0.12f, up, R * 0.1f, R * 0.06f, ink, 5, 2);
                        var g = p; g.y = root.y + s * 0.006f;
                        UFEllipsoid(b, g, Vector3.right, Vector3.forward, Vector3.up, R * 0.18f, R * 0.14f, R * 0.02f, ink, 6, 2, 0f);
                    }
            }
        }

        // Craterellus cornucopioides (horn of plenty, black trumpet): thin, hollow, grey-black
        // trumpets up to 10 cm tall, the tube open right down to the foot, the rim flaring and wavy,
        // often split; inside sooty black-brown and scurfy, the outside smooth to wrinkled ash grey
        // (no gills); in tufts among beech and oak leaves
        static void UFCraterellus(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.1f, rng.Next(14, 20), new Color(0.56f, 0.4f, 0.22f), 0, Color.clear, rng.Next(1, 3), new Color(0.36f, 0.5f, 0.2f));
            var outer = new[] { new Vector2(0.1f, 0f), new Vector2(0.13f, 0.14f), new Vector2(0.17f, 0.36f), new Vector2(0.26f, 0.58f), new Vector2(0.46f, 0.78f),
                                new Vector2(0.78f, 0.93f), new Vector2(1f, 1f), new Vector2(1.04f, 0.95f) };
            var inner = new[] { new Vector2(1.04f, 0.95f), new Vector2(0.82f, 0.95f), new Vector2(0.5f, 0.82f), new Vector2(0.28f, 0.64f), new Vector2(0.15f, 0.44f),
                                new Vector2(0.08f, 0.28f), new Vector2(0f, 0.22f) };
            var grey = Color.Lerp(c, new Color(0.5f, 0.48f, 0.52f), 0.75f);
            var black = new Color(0.1f, 0.08f, 0.08f);
            int n = rng.Next(3, 7);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.05f) : UFFlat(a0 + i * 2.4f) * s * Range(rng, 0.12f, 0.45f)) - Vector3.up * s * 0.03f;
                float H = s * (i == 0 ? Range(rng, 0.85f, 1f) : Range(rng, 0.5f, 0.85f)), R = H * Range(rng, 0.32f, 0.4f);
                var o = foot - root; o.y = 0f;
                var up = (Vector3.up + o / s * 0.5f + Random3(rng) * 0.12f).normalized;
                var fwd = Vector3.Cross(up, Vector3.right).normalized;
                var g = Shade(rng, grey, 0.08f);
                var oc = new Color[outer.Length];
                for (int j = 0; j < outer.Length; j++) oc[j] = Color.Lerp(g * 0.65f, g, j / (outer.Length - 1f));
                var wave = UFWave(rng, 0.14f, 0.12f, rng.Next(3, 6));
                bool split = rng.NextDouble() < 0.3;
                float s0 = split ? 0.35f : 0f, s1 = Mathf.PI * 2f;
                UFLathe(b, foot, up, fwd, outer, R, H, oc, 16, s0, s1, 1f, wave);
                UFLathe(b, foot, up, fwd, inner, R, H, new[] { g * 0.7f, black * 1.4f, black * 1.2f, black, black, black * 0.8f, black * 0.7f }, 16, s0, s1, 1f, wave, -5f);
            }
        }

        // Clavaria zollingeri (violet coral): brittle, smooth tufts 2-10 cm tall of violet to
        // amethyst branches from a short paler base, forking two or three times near the top into
        // short blunt, slightly browner tips; among the grass and moss of old meadows
        static void UFClavaria(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.1f, rng.Next(3, 6), new Color(0.52f, 0.4f, 0.22f), rng.Next(26, 36), new Color(0.38f, 0.56f, 0.2f), rng.Next(4, 7), new Color(0.34f, 0.5f, 0.18f));
            var violet = Color.Lerp(c, new Color(0.78f, 0.52f, 0.84f), 0.5f);
            var tip = Color.Lerp(violet, new Color(0.5f, 0.32f, 0.36f), 0.35f);
            int clumps = rng.NextDouble() < 0.3 ? 2 : 1;
            for (int q = 0; q < clumps; q++)
            {
                var at = root + (q == 0 ? Jitter(rng, s * 0.06f) : UFFlat(Range(rng, 0f, 6.3f)) * s * 0.6f);
                float k = q == 0 ? 1f : 0.7f;
                int stems = rng.Next(14, 20);
                for (int i = 0; i < stems; i++)
                {
                    var o = UFFlat(i * Mathf.PI * 2f / stems * 2.4f + Range(rng, -0.3f, 0.3f));
                    float spread = Mathf.Sqrt((float)rng.NextDouble());
                    var from = at + o * s * 0.12f * spread * k - Vector3.up * s * 0.02f;
                    var d = (Vector3.up * 1.6f + o * spread * 0.9f + Random3(rng) * 0.2f).normalized;
                    UFCoralBranch(b, rng, from, d, s * Range(rng, 0.24f, 0.32f) * k, s * 0.034f * k, rng.NextDouble() < 0.5 ? 2 : 1, Shade(rng, violet, 0.05f), tip);
                }
            }
        }

        // Entoloma hochstetteri (sky-blue mushroom, werewere-kokako): slender mushrooms, the cap a
        // sharp cone 1-4 cm across, the long thin fibrous stem and the whole fruit body an intense
        // sky blue (the gills paler, bluish-grey with a pink tinge as the spores ripen; the stem's
        // foot whitish); in damp leaf litter of New Zealand forest
        static void UFEntoloma(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            UFLitter(b, rng, root, s * 1.1f, rng.Next(12, 16), new Color(0.42f, 0.3f, 0.2f), 0, Color.clear, rng.Next(2, 4), new Color(0.3f, 0.46f, 0.2f));
            var cone = new[] { new Vector2(0.14f, 0.18f), new Vector2(0.6f, 0.08f), new Vector2(0.95f, 0.02f), new Vector2(1f, 0.06f), new Vector2(0.86f, 0.36f),
                               new Vector2(0.64f, 0.72f), new Vector2(0.4f, 1.06f), new Vector2(0.18f, 1.32f), new Vector2(0.05f, 1.44f), new Vector2(0f, 1.46f) };
            var blue = Color.Lerp(c, new Color(0.18f, 0.42f, 0.92f), 0.4f);
            var gill = new Color(0.62f, 0.66f, 0.8f);
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, 6.3f);
            for (int i = 0; i < n; i++)
            {
                var foot = root + (i == 0 ? Jitter(rng, s * 0.05f) : UFFlat(a0 + i * 2.2f) * s * Range(rng, 0.25f, 0.45f));
                float R = s * (i == 0 ? Range(rng, 0.2f, 0.24f) : Range(rng, 0.13f, 0.18f)), H = R * Range(rng, 3.4f, 4f);
                var stem = Spine(rng, foot - Vector3.up * s * 0.02f, Vector3.up + Random3(rng) * 0.12f, H, 6, Random3(rng) * 0.2f, 0.04f);
                var cb = Shade(rng, blue, 0.05f);
                UFAgaric(b, rng, stem, R * 0.13f, 1.25f, -1f, cb, cone, 3, R, cb * 1.05f, cb * 0.85f, gill, cb * 1.1f, Color.Lerp(cb, Color.white, 0.55f), 22, UFWave(rng, 0.03f, 0.02f, 4), 16);
            }
        }

        // Coprinites dominicana (Dominican amber, Miocene): a tiny mushroom known from one fruit body
        // in amber (Poinar & Singer 1990): the cap 3.5 mm wide, convex with a small central dip,
        // brownish pink and finely scaly, the striate margin slightly flared, gills beneath, on a
        // slender stem; drawn alive as a troop of such caps on a rotting Hymenaea branch weeping
        // drops of golden resin
        static void UFCoprinites(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var bark = new Color(0.36f, 0.28f, 0.2f);
            var (p0, p1, along, side, r) = UFLog(b, rng, root, s * Range(rng, 2f, 2.3f), s * 0.2f, bark, new Color(0.6f, 0.48f, 0.32f), 10);
            var resin = new Color(0.95f, 0.62f, 0.12f);
            for (int k = rng.Next(4, 7); k > 0; k--) // resin drops and runs
            {
                var (wp, nrm) = UFLogP(p0, p1, side, r, Range(rng, 0.1f, 0.9f), Range(rng, -1.4f, 1.4f));
                float rr = s * Range(rng, 0.03f, 0.06f);
                UFBead(b, wp + nrm * rr * 0.3f - Vector3.up * rr * 0.4f, Vector3.up, rr * 1.4f, rr, Shade(rng, resin, 0.08f), 6, 3);
            }
            var bellP = new[] { new Vector2(0.16f, 0.22f), new Vector2(0.6f, 0.1f), new Vector2(0.96f, 0f), new Vector2(1.03f, 0.04f), new Vector2(0.93f, 0.2f),
                                new Vector2(0.74f, 0.36f), new Vector2(0.5f, 0.46f), new Vector2(0.24f, 0.47f), new Vector2(0f, 0.42f) };
            var buff = Color.Lerp(c, new Color(0.74f, 0.56f, 0.5f), 0.5f);
            var gill = new Color(0.36f, 0.32f, 0.3f);
            int n = rng.Next(3, 6);
            for (int i = 0; i < n; i++)
            {
                float t = (i + Range(rng, 0.2f, 0.8f)) / n * 0.8f + 0.1f;
                var (wp, nrm) = UFLogP(p0, p1, side, r, t, Range(rng, -0.8f, 0.8f));
                float R = s * Range(rng, 0.1f, 0.15f), H = R * Range(rng, 2.6f, 3.4f);
                var stem = Spine(rng, wp - nrm * r * 0.05f, (Vector3.up * 1.5f + nrm).normalized, H, 5, Vector3.up * 0.3f, 0.03f);
                var cb = Shade(rng, buff, 0.06f);
                var (at, up, fwd) = UFAgaric(b, rng, stem, R * 0.12f, 1.2f, -1f, cb, bellP, 3, R, cb * 1.05f, cb * 0.72f, gill, cb * 1.08f, cb, 18, null, 14);
                for (int k = 0; k < 12; k++) // the radial grooves (plicate margin)
                {
                    float a = k * Mathf.PI * 2f / 12f;
                    var g0 = UFLatheP(at, up, fwd, bellP, R, R, 3.1f, a);
                    var g1 = UFLatheP(at, up, fwd, bellP, R, R, 5.4f, a);
                    var o = (g0 - (at - up * R * 0.4f)).normalized;
                    TubeG(b, g0 + o * R * 0.01f, g1 + o * R * 0.01f, R * 0.03f, R * 0.02f, cb * 0.75f, 3);
                }
            }
        }
    }
}
