using System.Linq;
using System.Collections.Generic;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Players;
using UnityEngine;

namespace NaturalHistory.World
{
    // How a species' group looks and moves on its tile (species.json "mapStyle").
    public enum ColonyStyle
    {
        Drift, // micro-organisms: a cluster hovering over the tile, slowly tumbling and bobbing
        Fixed, // doesn't move: corals, sponges, mounds, and small animals modelled on a perch
        Float, // sits on the water surface (pivot at the waterline), rocking gently
        Ground,// stands on the tile (pivot at the feet) and wanders around its spot
        Soar,  // circles high above the tile, banked into the turn
        Swarm, // a jittery cloud of small fliers
        Swim,  // a school circling just above the water (tiles are opaque, so they can't go under it)
    }

    // How a Ground animal moves between spots (species.json "mapGait").
    // Run: walks while ambling about its spot, gallops with long bounding strides when travelling (big cats).
    public enum ColonyGait { Walk, Hop, Slither, Run }

    // Shows a group of every species that has a map model (species.json "model") on one of its
    // habitat tiles, as a ColonyGroup that can be ordered to move or attack (click it, then a marked
    // neighbouring tile). Groups are children of their cell, so they follow the east–west wrap and are
    // destroyed when the map regenerates. Models face +Z with their pivot as described in
    // tools/blender/nh_model.py; they are rescaled from their mesh bounds, so file units don't matter.
    public class SpeciesColonies : MonoBehaviour
    {
        // count, size (no longer used: MemberSpan sizes every member from its real length), spread
        // radius from the cell centre
        private static readonly Dictionary<ColonyStyle, (int count, float span, float radius)> Layouts = new()
        {
            [ColonyStyle.Drift]  = (7, 0.32f, 0.36f),
            [ColonyStyle.Fixed]  = (3, 0.34f, 0.30f),
            [ColonyStyle.Float]  = (4, 0.26f, 0.32f),
            [ColonyStyle.Ground] = (3, 0.34f, 0.30f),
            [ColonyStyle.Soar]   = (3, 0.42f, 0.45f),
            [ColonyStyle.Swarm]  = (9, 0.11f, 0.30f),
            [ColonyStyle.Swim]   = (5, 0.26f, 0.32f),
        };

        // Map size grows with real body size (the cube root of length in metres, so 1 m is drawn
        // SizeSpanPerMetre cells), so a T. rex towers over a lion; the cube root rather than the
        // square root keeps the small from shrinking away and the big from all hitting MaxSpan.
        // The same for every animal, with one minimum size (MinSpan) and one rule for body shape
        // (the slender are enlarged for their silhouette).
        private const float SizeSpanPerMetre     = 0.75f;
        // Nothing is drawn wider than MaxSpan, swimmers and giants included (a hard cap: the biggest
        // of each age all come out this wide), so they don't spill far over onto the next tiles. Like
        // AgeZoom, this cap itself narrows in the earliest ages: a Quaternary blue whale can fill 2
        // cells, but the Ediacaran's biggest fronds and the Cambrian's first giants didn't tower over
        // their world that way yet, so the ceiling (and the floor, EarlyMinSpan) sit close to 0.5
        // there and fan out to [MinSpan, MaxSpan] by the Quaternary, on the same geometric curve as
        // AgeZoom (see MinSpanAt/MaxSpanAt). This applies to plants too (EraFloraMeshes.PlantSpan).
        private const float MaxSpan              = 2.0f; // in cells, from the Quaternary onward
        private const float EarlyMaxSpan         = MaxSpan; // (Experiment: no age narrows the span, as no age is zoomed: it was 0.75 in the Ediacaran)
        private const float TileSpan             = 1f;   // a tile's width, in cells
        private const float LargeFlierCm         = 90f;  // fliers this long or longer stand alone on their tile
        // Whatever the real size or framing, nothing is drawn smaller than this, the same for every
        // animal, flying or not, insect, vertebrate or microbe, in every age
        private const float MinSpan              = 0.10f; // from the Quaternary onward
        private const float EarlyMinSpan         = MinSpan; // (it was 0.25 in the Ediacaran)
        // ...and however thin its body (a brittle star's five thin arms, a sea lily's fronds, a
        // stick insect), its silhouette is drawn at least about this big: a model is enlarged, up to
        // MaxVisibleBoost times and MaxVisibleSpan, until a square as big as its largest silhouette (from above or the
        // side) is this wide. Measured per model in the editor (Model Visibility, Data/model_visibility).
        private const float MinVisibleSpan       = 0.4f;
        private const float MaxVisibleBoost      = 5f;
        // ...but never past this (in cells): a long slim body (a lizard, a millipede) has a small
        // silhouette for its length too, yet its length already shows
        private const float MaxVisibleSpan       = 1f;
        // ...and only for the very slender (worms, snakes, leeches, long thin millipedes):
        // enlarging every thin-legged or long-tailed body by its silhouette drew a lion or a
        // Velociraptor bigger than an elephant. Slender: a mesh at least this many times
        // longer than its next dimension, a snake's slither, or an invertebrate's body wave (the
        // coiled worms measure short).
        private const float SlenderElongation    = 5f;
        private const float ReserveSpan          = 0.9f; // bigger than this: keep neighbouring tiles free
        // Each species shows several wild colonies spread over its habitat, so browsing the map shows
        // the age's diversity everywhere, not only once near the start. Ages with few species get more
        // of each, aiming at about this many groups in all (see CopiesOf).
        private const int TargetWildGroups       = 800; // 5× the original 160
        private const int MinCopies              = 10;
        private const int MaxCopies              = 30;
        // Every species alive in the period placed wild on the map (the old opening); off, the game
        // starts with only the players' founders and wild groups are born along the way (WildBirths)
        public static bool PlaceAllWild = false;

        // Safari Mode (Admin): every species alive in the period is placed wild, and the player can
        // take control of any group, wild ones too. Switching it off brings back the wild groups that
        // were born in the game (WildBirths) in place of the safari's.
        public static bool SafariMode { get; private set; }
        public static event System.Action<bool> SafariModeChanging; // before the map's groups are rebuilt

        public void SetSafariMode(bool on)
        {
            if (on == SafariMode) return;
            SafariMode = PlaceAllWild = on;
            SafariModeChanging?.Invoke(on);
            if (grid != null && grid.IsGenerated) PlaceColonies();
        }
        private const double RareShare          = 0.5;  // of each period's species, chosen at random, shown as one group only
        private const int TilesPerCopy           = 6;   // a species with little habitat gets fewer copies
        private const int MaxBigCopies           = 10;  // animals spilling over their tile (ReserveSpan)
        // Sizes are relative to the age: the early ages of small animals are drawn zoomed in, so a
        // Cambrian trilobite reads clearly next to Anomalocaris, and the zoom shrinks smoothly over
        // all thirteen periods, from EarlyAgeZoom in the Ediacaran to LateAgeZoom in the Quaternary
        // (AgeZoom). Zoomed-in groups show fewer members.
        // (Experiment: EarlyAgeZoom is 1, so no age is zoomed. A zoom times a cube root of the length
        // drew every animal near the zoom times SizeSpanPerMetre whatever its size. It was 2.5.)
        private const float EarlyAgeZoom         = 1f;
        private const float LateAgeZoom          = 1f;
        private const GeologicalAge ZoomFadeFrom = GeologicalAge.Ediacaran;
        private const GeologicalAge ZoomFadeTo   = GeologicalAge.Quaternary;
        // Shelled snails and cephalopods with an outer shell rest where they are when settled,
        // swaying a little, rather than circling or wandering about the tile
        private static readonly HashSet<string> StillGroups = new()
        {
            "Ammonoid", "Ammonite", "Heteromorph ammonite", "Nautiloid cephalopod", "Bactritid", "Early cephalopod",
            "Sea snail", "Land snail", "Abalone",
        };
        private static bool RestsStill(SpeciesDefinition def) => def != null && StillGroups.Contains(def.group ?? "");

        // Animals living inside a host (tapeworms, flukes, parasitic nematodes, follicle mites): they
        // lie still in the tile, level, and only twitch now and then (ColonyGroup.Twitch) instead of
        // tumbling or wandering
        private static bool LivesInside(SpeciesDefinition def, ColonyStyle style) =>
            def != null && def.kingdom == "Animalia" && def.diet == "Parasite" && (style == ColonyStyle.Drift || def.group == "Fluke");
        // ...and of those, the long worms drawn bunched up (tapeworms: species.json widthCm, their
        // models' head and tail end marked by tools/blender nh_tapeworm.mark_ends): they lie still
        // and only the two ends quiver a little (MapFeature ApplyEnds)
        private static bool Quivers(SpeciesDefinition def, ColonyStyle style) =>
            LivesInside(def, style) && def.widthCm > 0f;

        // Four-legged walkers with legs out to the sides (lizards, salamanders, crocodiles, early
        // synapsids and tetrapods): the trunk swings from side to side with their steps
        private static readonly HashSet<string> SprawlingGroups = new()
        {
            "Lizard", "Squamate", "Rhynchocephalian", "Salamander", "Temnospondyl", "Early tetrapod",
            "Embolomere", "Seymouriamorph", "Reptiliomorph", "Lobe-finned fish", "Early reptile",
            "Procolophonid", "Araeoscelid reptile", "Archosauromorph", "Rhynchosaur", "Drepanosaur",
            "Weigeltisaurid", "Kuehneosaurid", "Phytosaur", "Crocodilian", "Crocodyliform", "Thalattosuchian",
            "Caseid synapsid", "Edaphosaurid synapsid", "Ophiacodontid synapsid", "Sphenacodont synapsid",
            "Varanopid synapsid",
        };


        private const float SoarHeight  = 0.75f;
        private const float SwarmHeight = 0.35f;

        // Wing/fin beat amplitude (radians) by style; soarers only flap in short bursts between glides
        private const float SoarFlap  = 0.45f;
        private const float SwarmFlap = 0.6f;
        private const float SwimFlap  = 0.35f;
        private static readonly int FlapRootId = Shader.PropertyToID("_FlapRoot");
        private static readonly int LashId     = Shader.PropertyToID("_Lash");
        private static readonly int OozeId     = Shader.PropertyToID("_Ooze");
        private static readonly int OozeBodyId = Shader.PropertyToID("_OozeBody");
        private static readonly int ArmsId     = Shader.PropertyToID("_Arms");
        private static readonly int ArmsBodyId = Shader.PropertyToID("_ArmsBody");
        // Sea stars and brittle stars walk on their arms (MapFeatureFlap.cginc ApplyArms): brittle
        // stars row quickly with wide strokes, sea stars step slowly with small ones
        private static readonly HashSet<string> ArmWalkerGroups = new() { "Sea star", "Brittle star" };
        private static readonly int JawBoundsId = Shader.PropertyToID("_JawBounds");
        private static readonly int EndsId      = Shader.PropertyToID("_Ends");
        private const float QuiverReach = 0.02f; // a quivering worm's ends: how far they shiver, of the model's size
        private static readonly int FlapSpanId = Shader.PropertyToID("_FlapSpan");
        private static readonly int FlapZoneId = Shader.PropertyToID("_FlapZone");
        private static readonly int StrideLegsId = Shader.PropertyToID("_StrideLegs");
        private static readonly int StrideModeId = Shader.PropertyToID("_StrideMode");
        private static readonly int StrideLegPosId = Shader.PropertyToID("_StrideLegPos");
        public static readonly int CreatureId    = Shader.PropertyToID("_Creature");

        // MapFeature's _Creature for an animal's mesh: x 1 (its own shadow is softened), y / z 1 when
        // the mesh has no uv2 / uv3, which the shader must then ignore (see MapFeature.NHMissingChannels)
        public static Vector4 CreatureFlags(Mesh mesh) => new(
            1f,
            mesh != null && !mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord2) ? 1f : 0f,
            mesh != null && !mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord3) ? 1f : 0f,
            0f);
        private static readonly int UndulateBodyId = Shader.PropertyToID("_UndulateBody");
        private static readonly int CoilId         = Shader.PropertyToID("_Coil");

        // Body wave of snakes and eels (heading swing, radians): snakes bend in even S-curves along
        // the whole body; eels swing mostly the back half
        private const float SnakeWave = 0.85f;
        private const float EelWave   = 0.55f;
        private const float ThrashWave = 0.75f; // nematodes (Drift with mapUndulate)
        private const float TailWag   = 0.55f; // sprawling walkers' tail swing at the tip (heading, radians)
        // A resting snake's coil (fractions of its length): inner radius, ring spacing, head held up
        public static readonly Vector4 SnakeCoil = new(1f, 0.06f, 0.055f, 0.07f);

        // Swimmers driven by the tail (fish, sharks, ichthyosaurs, mosasaurs...): the same body wave,
        // but under one wavelength long and growing steeply toward the tail (_UndulateBody.w > 1), so
        // the front stays steady and the tail beats. Whales and sea cows beat their flukes up and
        // down instead (_UndulatePlane). Rays, turtles, plesiosaurs, penguins, sea lions, radiodonts
        // and sea scorpions swim with their fins, flippers or flaps instead (species.json wingBeat:
        // _Flap); chimaeras and guitarfish do both; cephalopods jet (mapBackward).
        private static readonly HashSet<string> TailSwimmerGroups = new()
        {
            "Bony fish", "Reef fish", "Early teleost", "Flying fish", "Gar", "Pachycormid", "Knifefish",
            "Lobe-finned fish", "Lungfish", "Coelacanth", "Jawless vertebrate", "Galeaspid", "Conodont",
            "Placoderm", "Acanthodian", "Palaeospondylid", "Chimaera", "Mackerel shark", "Carpet shark",
            "Xenacanth shark", "Symmoriiform shark", "Eugeneodont", "Cladoselachian shark", "Hybodont shark",
            "Ichthyosaur", "Mosasaur", "Thalattosuchian", "Vetulicolian", "Chordate",
        };
        // Single species that swim another way than their group say so in species.json: mapSwim
        // "Tail" (the sawfish- and guitarfish-like rays Onchopristis and Spathobatis, the true seal
        // Acrophoca sweeping its hind flippers) or "Fins" (below)
        // ...and "Fins" for fish that don't swim with the tail: the ray-shaped placoderm Gemuendina and
        // the flattened petalodont Janassa beat their fins (wingBeat), the ocean sunfish sculls with
        // its tall dorsal and anal fins (the whole-body wag stands in for that)
        private static bool SwimsWith(SpeciesDefinition def, string way) => string.Equals(def.mapSwim, way, System.StringComparison.OrdinalIgnoreCase);
        private static readonly HashSet<string> FlukeSwimmerGroups = new()
        {
            "Archaeocete whale", "Toothed whale", "Baleen whale", "Oceanic dolphin", "Sirenian",
        };
        private const float FishWave  = 0.55f; // tail-tip heading swing, radians
        private const float FlukeWave = 0.75f;
        private static readonly int UndulatePlaneId = Shader.PropertyToID("_UndulatePlane");

        // Leg swing at full stride (radians); hoppers kick both legs together, further
        private const float WalkStride = 0.5f;  // a walk of about 1.4 hip heights a step, as real quadrupeds take
        private const float HopStride  = 0.6f;
        private const float RunStride  = 0.8f; // galloping: about twice the walking stride

        public static SpeciesColonies Instance { get; private set; }

        private HexGrid grid;
        private Material material;

        // The map props' material, marking the animals in the stencil buffer so territory borders
        // (TerritoryBorder shader) are drawn around them, never over them, even under water
        private static readonly int StencilRefId = Shader.PropertyToID("_StencilRef");
        // Shadows cost a second pass over every vertex (the shadow caster runs the same leg, wing and
        // body animation), so on the lower quality levels small animals (most of a swarm or school)
        // cast none: their shadows are a few pixels anyway. Very Low and Low have shadows off already.
        private const float SmallAnimalCm = 30f;
        private const string LastShadowSavingLevel = "Medium";
        private static int shadowSavingUpTo = int.MinValue;
        private static bool CastsShadow(SpeciesDefinition def)
        {
            if (def.sizeCm >= SmallAnimalCm) return true;
            if (shadowSavingUpTo == int.MinValue)
                shadowSavingUpTo = System.Array.IndexOf(QualitySettings.names, LastShadowSavingLevel);
            return QualitySettings.GetQualityLevel() > shadowSavingUpTo;
        }

        private static Material AnimalMaterial()
        {
            var shared = Resources.Load<Material>("Materials/MapFeatures");
            if (shared == null) return null;
            // enableInstancing: the members of a species share mesh and material, so they draw in one
            // call; their own poses travel as per-instance properties (MapFeature.shader NHProps)
            var m = new Material(shared) { name = "MapFeatures (animals)", enableInstancing = true };
            m.SetInt(StencilRefId, 1);
            return m;
        }
        private readonly List<ColonyGroup> groups = new();
        // One group per niche of a tile (see Niches); slots remembers which one each group holds
        private readonly Dictionary<(HexCell, Niche), ColonyGroup> occupants = new();
        private readonly Dictionary<ColonyGroup, (HexCell, Niche)> slots = new();

        // Moves a group along a path the way a player's order does (AI players and wild groups:
        // Players/AiPlayers): the group takes its niche on the tile it ends on
        public bool Travel(ColonyGroup group, IReadOnlyList<HexCell> path)
        {
            if (group == null || !group.MoveAlong(path)) return false;
            Occupy(group);
            return true;
        }

        // A group takes the niche it has on its (new) tile
        // Walks the group along `path` (MoveOrders) and gives it its new tile's niche
        public bool MoveGroup(ColonyGroup group, List<HexCell> path)
        {
            if (group == null || !group.MoveAlong(path)) return false;
            Occupy(group);
            return true;
        }

        // Through the ant nests' tunnels to another nest (Bioworks, ant_nest) and its niche there
        public bool Tunnel(ColonyGroup group, HexCell to)
        {
            if (group == null || !group.TunnelTo(to)) return false;
            Occupy(group);
            return true;
        }

        // Slips away to a neighbouring tile out of turn (Ink) and takes its niche there
        public bool Flee(ColonyGroup group, HexCell to)
        {
            if (group == null || !group.FleeTo(to)) return false;
            Occupy(group);
            return true;
        }

        // Wild groups left where they can't live (the ground changed under them, a layer they can't
        // be in): each moves to a neighbouring tile that suits it, or, with none, is gone.
        // Combat.BeginTurn, every turn. Returns how many were removed.
        public int EvictUnsuited()
        {
            int gone = 0;
            var grid = HexGrid.Instance;
            if (grid == null) return 0;
            foreach (var g in groups.ToList())
            {
                if (g == null || g.Owner != null || g.Cell == null || g.IsBusy || Suits(g, g.Cell)) continue;
                var to = grid.GetNeighbors(g.Cell).FirstOrDefault(n => n != null && ColonyGroup.CanPlace(g.Definition, n) && Suits(g, n)
                                                                      && OpenTo(n, g) && NicheFreeFor(n, g));
                if (to != null && g.CanMove && Flee(g, to)) continue;
                Debug.Log($"[SpeciesColonies] {g.Definition?.commonName} can't live on {g.Cell.name} any more and has nowhere to go: removed");
                DespawnColony(g);
                gone++;
            }
            return gone;
        }

        // Whether g can be on `cell` at all: colonies fixed in place where they could be placed, the
        // others where they could go (unlisted ground is only a cost in HP, TerrainStress: that stays)
        private static bool Suits(ColonyGroup g, HexCell cell) =>
            g.Style == ColonyStyle.Fixed ? ColonyGroup.CanPlace(g.Definition, cell) : g.CanEnter(cell);

        private void Occupy(ColonyGroup group)
        {
            Take(group, group.NicheAt(group.Cell)); // in the layer it was in, where the new tile has it
            TakeOver(group); // much smaller groups of other sides on the tile go over to its side
        }

        private void Take(ColonyGroup group, Niche niche)
        {
            Vacate(group);
            group.Niche = niche;
            occupants[(group.Cell, niche)] = group;
            slots[group] = (group.Cell, niche);
        }

        // Rise / Sink (the unit panel): the group goes up or down into `layer` on its own tile, into
        // its niche there (Niches.In), for an action. It is a move into that layer, by a move's rules
        // (OpenTo): each layer has its own sides and territory, so it can't go where another side's
        // group holds that layer of the tile (unless it takes them over, as a move onto their tile
        // does), and a wild group not into a player's territory there. `free`: putting back the layer
        // a group was in before the map was rebuilt, at no cost and with no checks of other sides.
        public bool Shift(ColonyGroup group, MapLayer layer, bool free = false)
        {
            if (ShiftBlocker(group, layer, free) != null) return false;
            bool freeShift = RealmAbilities.FreeShift(group);
            Take(group, Niches.In(group, group.Cell, layer).Value);
            group.Resettle();
            if (free) return true;
            if (!freeShift) group.SpendActions(1); // (southern_ocean_upwelling: none on the sea)
            TakeOver(group); // the much smaller groups of other sides in that layer go over to its side; re-claims territory
            if (selected == group)
            {
                UnderView.Set(layer); // the view goes with it
                UnderView.Focus.Show(group);
                Select(group);        // where it can go from its new layer
            }
            return true;
        }

        // Why the group can't rise or sink into `layer` now, or null if it can
        public string ShiftBlocker(ColonyGroup group, MapLayer layer, bool free = false)
        {
            if (group == null || group.Definition == null || group.Cell == null || group.Layer == layer) return "";
            var niche = Niches.In(group, group.Cell, layer);
            if (niche == null) return Loc.T("It can't go there from this tile");
            if (!free)
            {
                if (group.JustBorn) return Loc.T("New this turn: it can act from the next turn");
                if (group.IsBusy) return Loc.T("It is on the move");
                if (!group.HasActions() && !RealmAbilities.FreeShift(group)) return Loc.T("No actions left this turn");
            }
            var holder = GroupAt(group.Cell, niche.Value);
            if (holder != null && holder != group) return Loc.F("Another group holds the {0} niche here", Niches.Name(niche.Value));
            if (free) return null;
            var hold = Niches.HoldLayer(layer, group.Cell);
            if (group.Owner == null && WildBarred(group.Cell, hold)) return Loc.T("That layer of the tile is a player's territory");
            return OpenTo(group.Cell, group, hold) ? null : Loc.T("Another side's animals hold that layer of the tile");
        }

        private void Vacate(ColonyGroup group)
        {
            if (!slots.TryGetValue(group, out var slot)) return;
            if (occupants.TryGetValue(slot, out var g) && g == group) occupants.Remove(slot);
            slots.Remove(group);
        }

        // Ordering a group around: click it, then click a tile inside its outlined range to move
        // there, or a tile ringed in red to attack the group on it.
        private ColonyGroup selected;
        private readonly List<HexCell> marked = new();
        private MoveRange range; // the selected group's, while it has orders to give
        private int clickFrame = -1;

        // Choosing a tile for something (where the young of a reproducing group go): the tiles on
        // offer are ringed in blue dashes (MovePathView.ShowPlaces), a click on one of them chooses it, any other click cancels
        private readonly List<HexCell> offered = new();
        private System.Action<HexCell> onChosen;
        public bool IsChoosingTile => onChosen != null;

        public void ChooseTile(IEnumerable<HexCell> tiles, System.Action<HexCell> chosen)
        {
            var keep = selected;
            EndChoosing();
            foreach (var c in marked) if (c != null) c.SetGroupTarget(HexCell.GroupTarget.None); // the move marks give way
            marked.Clear();
            range = null;
            MovePathView.Hide();
            selected = keep;
            foreach (var c in tiles)
                if (c != null) offered.Add(c);
            onChosen = offered.Count > 0 ? chosen : null;
            if (onChosen != null) MovePathView.ShowPlaces(offered);
        }

        // Stops choosing (the Reproduce button, now Cancel): nothing is placed, the group back to its orders
        public void CancelChoosing()
        {
            if (!IsChoosingTile) return;
            var group = selected;
            EndChoosing();
            Select(group != null && group.CanAttack && !group.IsBusy ? group : null);
        }

        private void EndChoosing()
        {
            if (offered.Count > 0) MovePathView.Hide();
            offered.Clear();
            onChosen = null;
        }

        public ColonyGroup Selected => selected;
        public IReadOnlyList<ColonyGroup> Groups => groups;
        public ColonyGroup GroupAt(HexCell cell, Niche niche) => cell != null && occupants.TryGetValue((cell, niche), out var g) ? g : null;

        // One side a tile in each layer: whether `layer` of `cell` (a hold layer, Niches.HoldLayer)
        // holds a group of anyone but `owner` (the wild animals are one side, each player another).
        // Groups of different sides never share a layer of a tile, though one may be underground
        // and another on the surface or in the sky above it: movement, Rise / Sink, births, young
        // and placements all keep to this (MoveRange, Shift, WildBirths, EvolutionManager…).
        public bool HeldByOther(HexCell cell, Player owner, MapLayer layer, ColonyGroup except = null)
        {
            foreach (var g in GroupsAt(cell))
                if (g != except && g.HoldLayer == layer && !SameSide(g.Owner, owner)) return true;
            return false;
        }

        // ... in the layer `def` would hold `cell` in, placed there
        public bool HeldByOther(HexCell cell, Player owner, SpeciesDefinition def) =>
            HeldByOther(cell, owner, Niches.HoldLayer(def, cell));

        // That layer of a tile is a player's territory (TerritoryManager, a territory to each layer):
        // no wild group moves, flees, rises, sinks or is born there
        public static bool WildBarred(HexCell cell, MapLayer layer) =>
            Territory.TerritoryManager.Instance != null && Territory.TerritoryManager.Instance.OwnerOf(cell, layer) != null;

        public static bool SameSide(Player a, Player b) => a == null ? b == null : b != null && a.Index == b.Index;

        // A group of another side too small to fight `big` (more than Combat.MaxSizeRatio times
        // smaller): when `big` comes onto its tile, the tile is big's and the small group goes over
        // to big's side (TakeOver)
        public static bool Takeable(ColonyGroup big, ColonyGroup small) =>
            big != null && small != null && small != big && !SameSide(small.Owner, big.Owner)
            && Combat.SizeRatio(big, small) > Combat.MaxSizeRatio;

        // Whether `group` may go onto `cell` as far as other sides go, in the layer it would hold
        // there (the one it moves in, see ColonyGroup.NicheAt): none of them in that layer, or only
        // ones it takes over. Wild groups never go onto a player's territory (WildBarred).
        public bool OpenTo(HexCell cell, ColonyGroup group) =>
            OpenTo(cell, group, Niches.HoldLayer(Niches.LayerOf(group.NicheAt(cell)), cell));

        public bool OpenTo(HexCell cell, ColonyGroup group, MapLayer layer)
        {
            if (group.Owner == null && WildBarred(cell, layer)) return false;
            foreach (var g in GroupsAt(cell))
                if (g != group && g.HoldLayer == layer && !SameSide(g.Owner, group.Owner) && !Takeable(group, g)) return false;
            return true;
        }

        // Whether `group`'s niche on `cell` (in its layer, see ColonyGroup.NicheAt) is free (one group a niche, whoever it belongs to)
        public bool NicheFreeFor(HexCell cell, ColonyGroup group)
        {
            var holder = GroupAt(cell, group.NicheAt(cell));
            return holder == null || holder == group;
        }

        // A group went over to another side (big, the group, its old owner): for the messages
        public event System.Action<ColonyGroup, ColonyGroup, Player> TakenOver;

        // `big` has taken its layer of its tile: the much smaller groups of other sides there are now its side's
        private void TakeOver(ColonyGroup big)
        {
            if (big == null || big.Cell == null) return;
            var layer = big.HoldLayer;
            foreach (var small in GroupsAt(big.Cell).Where(g => g.HoldLayer == layer && Takeable(big, g)).ToList())
            {
                var was = small.Owner;
                var evolution = Evolution.EvolutionManager.Instance;
                if (evolution != null && !evolution.HasRoomFor(big.Owner, small)) // a player already at MaxSpecies: the group scatters instead
                {
                    Combat.ReportFor(small, Loc.F("A {0} took the tile of your {1}: they scattered", Loc.T(big.Definition.commonName), Loc.T(small.Definition.commonName)));
                    if (big.Owner != null && big.Owner.IsHuman)
                        Combat.ReportFor(big, Loc.F("Your {0} took the tile, but you can't hold more than {1} species: the {2} there scattered",
                                                    Loc.T(big.Definition.commonName), Evolution.EvolutionManager.SpeciesCap(big.Owner.Index), Loc.T(small.Definition.commonName)));
                    evolution.RemoveCopy(small);
                    DespawnColony(small);
                    continue;
                }
                if (evolution != null) evolution.ChangeOwner(small, big.Owner);
                else small.Owner = big.Owner;
                TakenOver?.Invoke(big, small, was);
            }
            Territory.TerritoryManager.Instance?.Refresh();
        }

        // Every group on a tile, in niche order
        public IEnumerable<ColonyGroup> GroupsAt(HexCell cell)
        {
            if (cell == null) yield break;
            foreach (var n in Niches.All)
                if (occupants.TryGetValue((cell, n), out var g) && g != null) yield return g;
        }

        // Any group on the tile (the first by niche), or null if it has none
        public ColonyGroup GroupAt(HexCell cell)
        {
            foreach (var g in GroupsAt(cell)) return g;
            return null;
        }

        // Which group a click on the tile picks: the one the tile shows (UnderView.Focus); clicking
        // the same tile again moves on to its next group of the current layer.
        private static ColonyGroup PickAt(HexCell cell, bool again)
        {
            if (again) UnderView.Focus.Next(cell);
            return UnderView.Focus.Current(cell);
        }
        private HexCell lastClicked;
        // the group the clicks on this tile started with: clicking round to it again picks nothing,
        // so the next click on another tile shows that tile instead of a move of the last pick
        private ColonyGroup cycleStart;

        // A repeated click on the tile has come round to where it started: let go of the pick
        private bool CycledRound(bool again, ColonyGroup picked)
        {
            if (!again) { cycleStart = picked; return false; }
            if (cycleStart == null) { cycleStart = picked; return false; }
            if (picked != cycleStart) return false;
            Select(null);
            lastClicked = null;
            cycleStart = null;
            clickFrame = Time.frameCount;
            return true;
        }

        // Tab: the selected tile shows its next group; a group picked for orders there follows
        public void CycleFocus()
        {
            var cell = CellSelector.Selected;
            if (cell == null) return;
            UnderView.Focus.Next(cell);
            if (selected == null || selected.Cell != cell) return;
            var g = UnderView.Focus.Current(cell);
            Select(g != null && (g.Owner == null || g.Owner.IsHuman) && g.CanAttack && !g.IsBusy ? g : null);
        }

        // Picks one of the player's groups for orders as clicking it would (UnitCycle): shows its
        // layer, selects its tile with it in front and marks where it can go
        // Nothing picked for orders (UnitCycle: none left awaiting them)
        public void Deselect() => Select(null);

        public void Order(ColonyGroup g)
        {
            if (g == null || g.Cell == null) return;
            if (!UnderView.InLayer(g, UnderView.Layer))
                UnderView.Set(UnderView.InLayer(g, MapLayer.Surface) ? MapLayer.Surface : UnderView.InLayer(g, MapLayer.Under) ? MapLayer.Under : MapLayer.Sky);
            CellSelector.SelectCell(g.Cell);
            UnderView.Focus.Show(g);
            lastClicked = g.Cell;
            cycleStart = g;
            Select(g.CanAttack && !g.IsBusy ? g : null);
        }

        // Mountain tiles are only for species that list "Mountain" among their habitats (they live
        // on the slopes, in the surface layer)
        public static bool LivesOnMountains(SpeciesDefinition def) =>
            def != null && def.habitats != null && def.habitats.Contains(nameof(TerrainKind.Mountain));

        // Raised after the groups for the displayed period have been (re)placed; all earlier groups,
        // including player-owned ones, are gone by then.
        public event System.Action ColoniesPlaced;
        public event System.Action ColoniesClearing; // just before PlaceColonies clears the map's groups (WildBirths)

        // True if this click is (or was just) about colonies, so other click handlers (the player
        // ball) should leave it alone. Safe to call before or after this component handles the click.
        public bool HandlesClick(HexCell cell) =>
            clickFrame == Time.frameCount || selected != null || IsChoosingTile || GroupAt(cell) != null;

        // Spawns the component in any scene that has a HexGrid, so Game.unity doesn't need editing.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<SpeciesColonies>() != null) return;
            new GameObject("SpeciesColonies").AddComponent<SpeciesColonies>();
        }

        // Raised as the component wakes, for hooks made before it existed (Combat: the order of
        // RuntimeInitializeOnLoadMethod calls isn't defined)
        public static event System.Action<SpeciesColonies> Created;

        private void Awake() { Instance = this; Created?.Invoke(this); }

        private void Start()
        {
            grid = HexGrid.Instance;
            if (grid == null) { Debug.LogWarning("[SpeciesColonies] No HexGrid in scene."); return; }
            if (GameDataLoader.Species == null) GameDataLoader.Initialize();

            grid.Generated      += PlaceColonies;
            grid.TerrainChanged += PlaceColonies; // another period: different species are alive
            if (grid.IsGenerated) PlaceColonies();
            CellSelector.CellClicked += OnCellClicked;
            if (AgeManager.Instance != null) AgeManager.Instance.TimeChanged += OnTimeChanged;
        }

        private void OnDestroy()
        {
            if (grid != null) { grid.Generated -= PlaceColonies; grid.TerrainChanged -= PlaceColonies; }
            CellSelector.CellClicked -= OnCellClicked;
            if (AgeManager.Instance != null) AgeManager.Instance.TimeChanged -= OnTimeChanged;
            if (Instance == this) Instance = null;
        }

        // Reaching the present day (after the last turn of the Quaternary) ends the Ice Age: the
        // species that died out in the Quaternary (a lastAge) leave the map. Players' groups stay.
        private void OnTimeChanged()
        {
            if (!PresentDay) return;
            foreach (var g in groups.ToArray())
                if (g != null && g.Owner == null && !AliveIn(g.Definition, grid.DisplayedAge)) DespawnColony(g);
        }

        private static bool PresentDay => AgeManager.Instance != null && AgeManager.Instance.IsPresentDay;

        private void OnCellClicked(HexCell cell)
        {
            bool again = cell == lastClicked;
            lastClicked = cell;
            if (IsChoosingTile)
            {
                clickFrame = Time.frameCount;
                var chosen = onChosen;
                bool ok = offered.Contains(cell);
                var group = selected;
                EndChoosing();
                if (ok) chosen(cell);
                Select(group != null && group.CanAttack && !group.IsBusy ? group : null); // back to its orders
                lastClicked = null;
                return;
            }
            if (selected != null)
            {
                clickFrame = Time.frameCount;
                var group = selected;
                // another animal of yours clicked (in the layer in view) is picked, not a tile to move
                // the selected one onto: it used to walk there and report what it found on the way
                var mine = again ? null : UnderView.Focus.Current(cell);
                if (mine != null && mine != group && (SafariMode || (mine.Owner != null && mine.Owner.IsHuman)) && mine.CanAttack && !mine.IsBusy)
                {
                    cycleStart = mine;
                    Select(mine);
                    return;
                }
                if (marked.Contains(cell) && range != null)
                {
                    // A tile with a foreign group it can fight is an attack (Combat: the biggest one
                    // there defends), from the nearest tile it can strike from: it goes there first
                    // and strikes on arrival. Otherwise it moves in along the shortest path.
                    var order = range;
                    Select(null);
                    lastClicked = null;
                    MoveOrders.Cancel(group); // an order of its own replaces a long move
                    if (order.AttackFrom.TryGetValue(cell, out var from))
                    {
                        if (from == group.Cell) { group.Attack(cell); return; }
                        if (!group.MoveAlong(order.PathTo(from))) return;
                        Occupy(group);
                        void StrikeOnArrival(ColonyGroup g)
                        {
                            g.Arrived -= StrikeOnArrival;
                            if (g != null && g.Cell == from) g.Attack(cell);
                        }
                        group.Arrived += StrikeOnArrival;
                    }
                    else if (group.MoveAlong(order.PathTo(cell))) Occupy(group);
                    return;
                }
                var clicked = PickAt(cell, again);
                if (CycledRound(again, clicked)) return;
                bool orderable = clicked != null && (SafariMode || (clicked.Owner != null && clicked.Owner.IsHuman));
                // a tile beyond this turn's reach without an animal of yours to pick: go there over
                // the coming turns (MoveOrders; MovePathView shows how many)
                if (!orderable && cell != group.Cell && !group.JustBorn && MoveOrders.Give(group, cell))
                {
                    Select(null);
                    lastClicked = null;
                    return;
                }
                Select(clicked != group && orderable && clicked.CanAttack && !clicked.IsBusy ? clicked : null);
                return;
            }

            var g = PickAt(cell, again);
            if (CycledRound(again, g)) return;
            // your own animal on this tile lives in another layer (plankton under the sea surface,
            // a soil animal under the land): show that layer and pick it
            if (!again && (g == null || g.Owner == null || !g.Owner.IsHuman))
            {
                var mine = GroupsAt(cell).FirstOrDefault(x => x.Owner != null && x.Owner.IsHuman && x.CanAttack && !x.IsBusy);
                if (mine != null && !UnderView.InLayer(mine, UnderView.Layer))
                {
                    UnderView.Set(UnderView.InLayer(mine, MapLayer.Surface) ? MapLayer.Surface : UnderView.InLayer(mine, MapLayer.Under) ? MapLayer.Under : MapLayer.Sky);
                    UnderView.Focus.Show(mine);
                    g = mine;
                    cycleStart = mine;
                }
            }
            if (g == null) return;
            clickFrame = Time.frameCount;
            if (!SafariMode && (g.Owner == null || !g.Owner.IsHuman)) return; // only your own colonies are yours to order (any in Safari Mode)
            if (g.CanAttack && !g.IsBusy) Select(g); // fixed colonies can't move but can still strike a neighbour
        }

        // Marks the tiles the group can go to with the actions it has left this turn: green to move
        // (only where it would find food and its niche is free), red to attack (a wild or another
        // player's group in its layer there that is within ten times its size, see Combat).
        // The group that would defend `cell` against `group`, if they can fight at all
        internal static ColonyGroup Attackable(ColonyGroup group, HexCell cell)
        {
            var foe = Combat.Defender(group, cell);
            return foe != null && Combat.CanFight(group, foe) ? foe : null;
        }

        // Marks everything the group can reach this turn (MoveRange): the tiles it can move to
        // (outlined, MovePathView, with the path to the tile under the mouse) and the groups it can
        // attack, on their tile or after moving next to them.
        private void Select(ColonyGroup group)
        {
            if (group != selected) EndChoosing();
            foreach (var c in marked) if (c != null) c.SetGroupTarget(HexCell.GroupTarget.None);
            marked.Clear();
            range = null;
            MovePathView.Hide();
            selected = group;
            if (group == null || group.JustBorn) return; // new this turn: its card shows, but no orders yet
            range = MoveRange.For(group, this);
            foreach (var n in range.Destinations) { marked.Add(n); n.SetGroupTarget(HexCell.GroupTarget.Move); }
            foreach (var n in range.AttackFrom.Keys) { marked.Add(n); n.SetGroupTarget(HexCell.GroupTarget.Attack); }
            MovePathView.Show(range);
        }

        // The map is being rebuilt (HexGrid.GenerateSteps): its groups go with the old cells at the
        // end of this frame, so nothing should look at them in the frames before the new map is ready
        public void DropForNewMap()
        {
            Select(null);
            groups.Clear();
            occupants.Clear();
            slots.Clear();
        }

        // Clears the map's groups whenever the period changes (the players' are put back by
        // TerritoryManager/EvolutionManager, the wild ones by WildBirths). With PlaceAllWild it also
        // shows every species alive in the period; normally the wild ones only come from WildBirths.
        private void PlaceColonies()
        {
            ColoniesClearing?.Invoke();
            Select(null);
            foreach (var g in groups) if (g != null) Destroy(g.gameObject); // a regenerated map already destroyed them
            groups.Clear();
            occupants.Clear();
            slots.Clear();
            UnderView.Focus.Reset();
            if (material == null) material = AnimalMaterial();
            if (!PlaceAllWild) { ColoniesPlaced?.Invoke(); return; }
            var age  = grid.DisplayedAge;
            var rng  = new System.Random(grid.WorldSeed ^ 0x5eed ^ ((int)age * 7919));
            var used = new HashSet<(HexCell, Niche)>();
            // which species are rare this period (a single group each, so the map isn't crowded):
            // its own generator, so the choice doesn't shift where the others are placed
            var rare = new System.Random(grid.WorldSeed ^ 0x7a2e ^ ((int)age * 104729));

            // food first, then what eats it (see FoodWeb), so hunters can be placed next to their prey
            var order = new List<SpeciesDefinition>(GameDataLoader.Species);
            order.Sort((a, b) => FoodWeb.Stage(a) != FoodWeb.Stage(b) ? FoodWeb.Stage(a).CompareTo(FoodWeb.Stage(b)) : a.sizeCm.CompareTo(b.sizeCm));
            int alive = order.FindAll(d => !string.IsNullOrEmpty(d.model) && AliveIn(d, age)).Count;
            foreach (var def in order)
            {
                if (string.IsNullOrEmpty(def.model) || !AliveIn(def, age)) continue;
                var mesh = LoadMesh(def);
                if (mesh == null) { Debug.LogWarning($"[SpeciesColonies] No mesh at Resources/{def.model} for {def.id}."); continue; }
                if (!System.Enum.TryParse(def.mapStyle, true, out ColonyStyle style)) style = ColonyStyle.Drift;
                var candidates = HabitatCells(def);
                if (candidates.Count == 0) { Debug.Log($"[SpeciesColonies] No habitat tile with food for {def.id}; skipping."); continue; }
                int copies = rare.NextDouble() < RareShare ? 1 : CopiesOf(alive, candidates.Count);
                var placed = new List<(int q, int r)>();
                for (int i = 0; i < copies; i++)
                {
                    var pick = PickHabitatCell(candidates, placed, def, used, rng);
                    if (pick == null) break;
                    var (cell, q, r) = pick.Value;
                    placed.Add((q, r));
                    used.Add((cell, Niches.Of(def, cell)));
                    // big animals spill over onto the neighbouring tiles; keep other big ones off them
                    if (BuildColony(cell, def, mesh, style, rng) > ReserveSpan)
                    {
                        foreach (var n in grid.GetNeighbors(cell)) used.Add((n, Niches.Of(def, n)));
                        copies = Mathf.Min(copies, MaxBigCopies);
                    }
                }
                Debug.Log($"[SpeciesColonies] Placed {placed.Count} {def.commonName} ({style}) colonies.");
            }
            ColoniesPlaced?.Invoke();
        }

        // ---------- Player-owned colonies (see Territory/TerritoryManager) ----------

        public bool IsAliveNow(SpeciesDefinition def) => AliveIn(def, grid.DisplayedAge);

        // Same habitat test as wild placement: the tile's terrain or its present-day biome is listed.
        public static bool FitsHabitat(SpeciesDefinition def, HexCell cell, Players.Player owner = null) =>
            cell != null && cell.Terrain != null && def.habitats != null && (!cell.IsMountain || LivesOnMountains(def)) &&
            (cell.Terrain.IsWater || UnderView.LandOpenFor(owner)) && // before the Silurian nothing lives on land (borrowdale_tracks: a period sooner)
            UnderView.FitsBelow(def, cell) && // no way into solid bedrock; seabed animals on a seabed
            (def.habitats.Contains(cell.Terrain.kind.ToString()) || def.habitats.Contains(cell.Biome.ToString()));

        // Whether it can be shown on the map at all (a model): a player can have any such species,
        // colonies fixed in place too (starters, reappearing)
        public static bool HasModel(SpeciesDefinition def) => def != null && !string.IsNullOrEmpty(def.model);

        // Whether it moves about the map: a model, and not fixed in place
        public static bool CanTravel(SpeciesDefinition def) =>
            !string.IsNullOrEmpty(def.model) &&
            !(System.Enum.TryParse(def.mapStyle, true, out ColonyStyle style) && style == ColonyStyle.Fixed);

        // Builds a group of `def` on `cell` belonging to `owner`. Null if the model can't be loaded.
        public ColonyGroup SpawnColony(SpeciesDefinition def, HexCell cell, Player owner, int seed)
        {
            if (material == null) material = AnimalMaterial();
            var mesh = LoadMesh(def);
            if (mesh == null) return null;
            if (!System.Enum.TryParse(def.mapStyle, true, out ColonyStyle style)) style = ColonyStyle.Drift;
            BuildColony(cell, def, mesh, style, new System.Random(seed), owner); // owned before it takes its tile, so it isn't taken for a wild newcomer
            var group = groups[groups.Count - 1];
            if (owner == null) group.RestoreCombat(Combat.Carried(def, cell)); // a wild group put back after the map was rebuilt keeps its HP
            return group;
        }

        // Removes a group from the map (a copy that evolved, or a player's groups replaced on loading).
        public void DespawnColony(ColonyGroup group)
        {
            if (group == null) return;
            if (selected == group) Select(null);
            Vacate(group);
            groups.Remove(group);
            Destroy(group.gameObject);
        }

        // firstAge..lastAge inclusive; an empty or unknown firstAge counts as always, an empty lastAge as
        // still alive. In the present day only the still-living species are (any lastAge has passed).
        private static bool AliveIn(SpeciesDefinition def, GeologicalAge age)
        {
            if (System.Enum.TryParse(def.firstAge, true, out GeologicalAge first) && age < first) return false;
            if (System.Enum.TryParse(def.lastAge,  true, out GeologicalAge last)  && (age > last || PresentDay)) return false;
            return true;
        }

        // How much the age's animals are enlarged: EarlyAgeZoom at ZoomFadeFrom down to LateAgeZoom
        // at ZoomFadeTo in a geometric series, each period the same share smaller than the one before
        // (2.5, 2.32, 2.14, 1.98… ×0.93 a period). (Following each age's biggest animal jumped from about 2.3 in the
        // Cambrian to 1 in the Ordovician. In the Quaternary a rabbit is about 0.6 cells, a wolf 0.9,
        // an elephant 1.5 and a blue whale 2.3.)
        public static float AgeZoom(GeologicalAge age) => AgeFade(EarlyAgeZoom, LateAgeZoom, age);

        // The size floor and ceiling at `age`: EarlyMinSpan/EarlyMaxSpan in the Ediacaran, fanning
        // out to MinSpan/MaxSpan by the Quaternary, on the same curve as AgeZoom
        public static float MinSpanAt(GeologicalAge age) => AgeFade(EarlyMinSpan, MinSpan, age);
        public static float MaxSpanAt(GeologicalAge age) => AgeFade(EarlyMaxSpan, MaxSpan, age);

        // A geometric fade from `early` (at ZoomFadeFrom) to `late` (at ZoomFadeTo), the same share
        // smaller (or bigger) each period over all thirteen periods
        private static float AgeFade(float early, float late, GeologicalAge age)
        {
            float t = Mathf.InverseLerp((float)ZoomFadeFrom, (float)ZoomFadeTo, (float)age);
            return early * Mathf.Pow(late / early, t);
        }

        private static Mesh LoadMesh(string path)
        {
            var model = ContentPacks.Load<GameObject>(path); // base game or a DLC pack
            var filter = model != null ? model.GetComponentInChildren<MeshFilter>() : null;
            return filter != null ? filter.sharedMesh : null;
        }

        // A protist's mesh with its flagella and cilia marked so they beat, a cephalopod's with its
        // arms and tentacles marked so they writhe (FlagellaMeshes)
        public static Mesh LoadMesh(SpeciesDefinition def) => LoadMesh(def, def.model);

        // ...its female's (species.json femaleModel), prepared the same way; null if it has none
        private static Mesh FemaleMesh(SpeciesDefinition def) =>
            string.IsNullOrEmpty(def.femaleModel) ? null : LoadMesh(def, def.femaleModel);

        private static Mesh LoadMesh(SpeciesDefinition def, string model)
        {
            var mesh = LoadMesh(model);
            if (mesh == null) return null;
            return def.kingdom == "Protista" ? FlagellaMeshes.For(mesh) : IsCephalopod(def) ? FlagellaMeshes.ForArms(mesh)
                 : Crawls(def) ? LimbMeshes.For(mesh, FusedLegs(def))
                 : StepsInTripod(def) ? LimbMeshes.ForWalker(mesh) : mesh;
        }

        // Six-legged walkers (insects): each leg marked in the mesh, so they step one by one in a
        // tripod instead of everything below the hips swinging (LimbMeshes.ForWalker, ApplyStride)
        public static bool StepsInTripod(SpeciesDefinition def) =>
            def != null && def.mapStyle == "Ground" && def.mapLegs == 3 && def.mapGait != "Slither";

        // Arthropods and lobopodians of the seabed, which swim on the map but would walk and wave
        // their antennae: their legs step in a wave along the body (LimbMeshes). Those that already
        // row with paddles or flaps (sea scorpions, radiodonts: wingBeat) keep to that.
        private static readonly HashSet<string> CrawlerGroups = new()
        {
            "Lobopodian", "Arthropod", "Trilobite", "Stem arthropod", "Stem chelicerate", "Synziphosurine",
            "Horseshoe crab", "Aglaspidid", "Chasmataspidid", "Sea spider", "Scorpion", "Phyllocarid", "Prawn",
            "Lobster", "Ostracod", "Eurypterid",
        };
        private static readonly HashSet<string> FusedLegGroups = new() { "Lobopodian" }; // legs remeshed into the body (Aysheaia, Hallucigenia)
        public static bool FusedLegs(SpeciesDefinition def) => FusedLegGroups.Contains(def?.group ?? "");
        public static bool Crawls(SpeciesDefinition def) =>
            def != null && def.mapStyle == "Swim" && def.wingBeat <= 0f && CrawlerGroups.Contains(def.group ?? "");

        // ...and the soft or long-bodied ones bend gently along their length as they go (heading
        // swing at the tail, radians): lobopodians are worms on legs; the long-trunked arthropods
        // flex a little. Shields and carapaces (trilobites, horseshoe crabs, ostracods) stay stiff.
        private static readonly Dictionary<string, float> BodyFlex = new()
        {
            ["Lobopodian"] = 0.3f, ["Stem arthropod"] = 0.15f, ["Phyllocarid"] = 0.12f, ["Prawn"] = 0.12f, ["Lobster"] = 0.12f, ["Scorpion"] = 0.12f,
            // single species in groups that otherwise keep stiff set mapFlex in species.json
            // (Fuxianhuia, Waptia, Leanchoilia, Kylinxia, Tokummia, Marrella)
        };
        private static bool FlexOf(SpeciesDefinition def, out float flex)
        {
            flex = def.mapFlex;
            return flex > 0f || BodyFlex.TryGetValue(def.group ?? "", out flex);
        }

        private static readonly string[] CephalopodGroups = { "cephalopod", "Ammonoid", "Ammonite", "ammonite", "Belemnite", "Bactritid", "Vampyropod", "Squid", "Octopus", "Cuttlefish", "Nautil" };
        public static bool IsCephalopod(SpeciesDefinition def) =>
            def?.group != null && System.Array.Exists(CephalopodGroups, g => def.group.Contains(g));

        // How many wild colonies of a species to show: more per species in ages with few of them,
        // fewer for species with little habitat.
        private static int CopiesOf(int aliveSpecies, int habitatTiles) =>
            Mathf.Min(Mathf.Clamp(TargetWildGroups / Mathf.Max(1, aliveSpecies), MinCopies, MaxCopies),
                      Mathf.Max(1, habitatTiles / TilesPerCopy));

        // The habitat tiles with food (see FoodWeb) for `def`, with their offset coordinates.
        // Habitats name present-day terrain, so a tile also matches by the biome its climate makes
        // today (a Cretaceous fern prairie is where the plains will be).
        private List<(HexCell cell, int q, int r)> HabitatCells(SpeciesDefinition def)
        {
            var cells = new List<(HexCell, int, int)>();
            if (def.habitats == null) return cells;
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var cell = grid.GetCell(q, r);
                if (cell == null || cell.Terrain == null || (cell.IsMountain && !LivesOnMountains(def))) continue;
                if (!def.habitats.Contains(cell.Terrain.kind.ToString()) && !def.habitats.Contains(cell.Biome.ToString())) continue;
                if (!UnderView.FitsBelow(def, cell) || !ColonyGroup.CanPlace(def, cell)) continue; // where it can move
                if (!FoodWeb.HasFood(def, cell, this, null)) continue;
                cells.Add((cell, q, r));
            }
            return cells;
        }

        // A free tile among `candidates` for the next colony of a species. The first goes near the map
        // centre, where the camera starts; later ones as far as possible from the species' colonies so
        // far (best of a random sample, minding the east–west wrap). Tiles that carry a reef, forest or
        // oasis prop, or that a big neighbouring animal spills onto, are a last resort.
        private (HexCell cell, int q, int r)? PickHabitatCell(List<(HexCell cell, int q, int r)> candidates,
            List<(int q, int r)> placed, SpeciesDefinition def, HashSet<(HexCell, Niche)> used, System.Random rng)
        {
            float Penalty(HexCell cell) =>
                (cell.Feature != TerrainFeature.None ? 1000f : 0f) + (used.Contains((cell, Niches.Of(def, cell))) ? 2000f : 0f);
            var free = candidates.FindAll(c => !occupants.ContainsKey((c.cell, Niches.Of(def, c.cell))));
            if (free.Count == 0) return null;

            if (placed.Count == 0)
            {
                var center = new Vector2((grid.Width - 1) * 0.5f, (grid.Height - 1) * 0.5f);
                free.Sort((a, b) => (Vector2.Distance(new Vector2(a.q, a.r), center) + Penalty(a.cell))
                         .CompareTo(Vector2.Distance(new Vector2(b.q, b.r), center) + Penalty(b.cell)));
                return free[rng.Next(Mathf.Min(5, free.Count))];
            }

            float Spread(int q, int r)
            {
                float nearest = float.MaxValue;
                foreach (var (pq, pr) in placed)
                {
                    int dq = Mathf.Abs(q - pq);
                    dq = Mathf.Min(dq, grid.Width - dq);
                    nearest = Mathf.Min(nearest, new Vector2(dq, r - pr).magnitude);
                }
                return nearest;
            }
            (HexCell, int, int)? best = null;
            float bestScore = float.MinValue;
            for (int i = 0; i < Mathf.Min(24, free.Count); i++)
            {
                var c = free[rng.Next(free.Count)];
                float score = Spread(c.q, c.r) - Penalty(c.cell);
                if (score > bestScore) { bestScore = score; best = c; }
            }
            return best;
        }

        // The size of one member of a species' group on its tile (in cells), and how many members
        // the group shows (`count`, from its style's layout): its real size, the age's zoom and the
        // minimum sizes that keep the small and the thin ones visible (also the Model Visibility scan's)
        public static float MemberSpan(SpeciesDefinition def, Mesh mesh, ColonyStyle style, GeologicalAge age, ref int count) =>
            MemberSpan(def, mesh, style, age, ref count, out _);

        // ...and how much it was enlarged for its silhouette (`boost`, 1 if not)
        public static float MemberSpan(SpeciesDefinition def, Mesh mesh, ColonyStyle style, GeologicalAge age, ref int count, out float boost)
        {
            if (def.colonySize > 0) count = def.colonySize;
            // big birds and pterosaurs (pelicans, condors, flamingos, Pteranodon...): one to a tile
            bool flier = style == ColonyStyle.Soar || !string.IsNullOrEmpty(def.flightModel);
            if (flier && def.sizeCm >= LargeFlierCm) count = 1;
            float zoom = AgeZoom(age);
            count = Mathf.Max(1, Mathf.RoundToInt(count / Mathf.Sqrt(zoom))); // bigger members, fewer of them
            // a snake (or worm) by its resting coil: the coil is sized as an animal as long as the coil
            // is wide, and the snake drawn as long as that coil takes (not a snail, slithering too)
            bool coiled = Coils(def, style) && Elongated(mesh);
            // a long worm whose model lies bunched up (a tapeworm's folds, a bootlace worm's tangle,
            // species.json widthCm): sized by the heap, not its length, as an animal as long as the
            // patch its body covers laid flat in loops is wide (a circle of area length × width)
            bool bunched = !coiled && def.widthCm > 0f && def.sizeCm > def.widthCm;
            float coilShare = coiled ? CoilShare : bunched ? BunchShare(def) : 1f;
            float maxSpan = MaxSpanAt(age), minSpan = MinSpanAt(age);
            float memberSpan = LengthSpan(def, coilShare) * zoom;
            memberSpan = Mathf.Min(memberSpan, maxSpan);
            // wider than a tile: fewer of them, so the group doesn't pile up
            if (memberSpan > TileSpan) count = Mathf.Max(1, Mathf.RoundToInt(count * TileSpan / memberSpan));
            memberSpan = Mathf.Max(memberSpan, minSpan);
            if (coiled) { boost = 1f; return memberSpan / coilShare; } // the coil reads as it is
            if (bunched) { boost = 1f; return memberSpan; } // the model is the heap: drawn that wide
            // slender bodies: enlarged until their silhouette reads (fewer members for it, as above)
            boost = Slender(def, mesh) ? VisibleBoost(def, mesh, style, memberSpan, MinVisibleSpan) : 1f;
            if (boost > 1f)
            {
                float enlarged = Mathf.Min(memberSpan * boost, Mathf.Max(memberSpan, MaxVisibleSpan), maxSpan);
                boost = enlarged / memberSpan;
                count = Mathf.Max(1, Mathf.RoundToInt(count / Mathf.Sqrt(boost)));
                memberSpan = enlarged;
            }
            return memberSpan;
        }

        // Map size from real length before the age's zoom: the cube root of length, anything under
        // MinLengthCm (microbes, mites, tiny worms) counted as that long
        private const float MinLengthCm = 0.1f;
        // (`share`: of its length, a coiled snake's coil)
        private static float LengthSpan(SpeciesDefinition def, float share = 1f) =>
            SizeSpanPerMetre * Mathf.Pow(Mathf.Max(def.sizeCm * share, MinLengthCm) / 100f, 1f / 3f);

        // Whether `def` is slender enough to be enlarged for its silhouette (SlenderElongation)
        private static bool Slender(SpeciesDefinition def, Mesh mesh)
        {
            if (string.Equals(def.mapGait, "Slither", System.StringComparison.OrdinalIgnoreCase)) return true;
            if (def.mapUndulate && !Evolution.EvolutionData.TagsOf(def).Contains("Vertebrate")) return true;
            return Elongated(mesh);
        }

        // Whether a model is long and thin: its longest side SlenderElongation times its middle one
        private static bool Elongated(Mesh mesh)
        {
            if (mesh == null) return false;
            var size = mesh.bounds.size;
            float a = size.x, b = size.y, c = size.z;
            float longest = Mathf.Max(a, Mathf.Max(b, c));
            float middle = a + b + c - longest - Mathf.Min(a, Mathf.Min(b, c));
            return middle > 0f && longest / middle >= SlenderElongation;
        }

        // How much a member `span` cells across must be enlarged for its silhouette to be `least`
        // wide (1: it already is; models not measured yet count as solid)
        public static float VisibleBoost(SpeciesDefinition def, Mesh mesh, ColonyStyle style, float span, float least)
        {
            if (mesh == null || !Visibility.TryGetValue(def.model ?? "", out float share) || share <= 0f) return 1f;
            var size = mesh.bounds.size;
            float meshSpan = MeshSpan(def, mesh);
            float longest = Mathf.Max(size.x, size.y, size.z);
            if (meshSpan <= 0f) return 1f;
            float visible = span * share * longest / meshSpan;
            return visible >= least ? 1f : Mathf.Min(least / visible, MaxVisibleBoost);
        }

        // What of a model's size is the species' sizeCm: the longest side of its body, the height
        // where it stands taller than it is long (a person, a sea pen, a tall tube), so tall models
        // aren't blown up to a giant height; the body without thin parts sticking out (Model
        // Visibility's body share: antennae, tails, tentacles, splayed legs), a protist's cell without
        // its flagella and cilia (FlagellaMeshes.CellSize), which would otherwise take most of the
        // length and leave the body a speck
        public static float MeshSpan(SpeciesDefinition def, Mesh mesh)
        {
            var cell = FlagellaMeshes.CellSize(mesh);
            if (cell != Vector3.zero) return Mathf.Max(cell.x, cell.y, cell.z);
            var size = mesh.bounds.size;
            float longest = Mathf.Max(size.x, size.y, size.z);
            return def != null && BodyShares.TryGetValue(def.model ?? "", out float body) ? longest * Mathf.Min(body, 1f) : longest;
        }

        // A snake rests coiled up (ColonyGroup, the shader's flat spiral of SnakeCoil): how wide the
        // coil is, as a share of its length (the spiral's outer diameter)
        private static float CoilShare => 2f * Mathf.Sqrt(SnakeCoil.y * SnakeCoil.y + SnakeCoil.z / Mathf.PI);
        // A bunched-up worm's heap (MemberSpan), as a share of its length: the diameter of a circle
        // as big as its body laid flat, length × width (a 6 m beef tapeworm 0.6 cm wide: 21 cm)
        private static float BunchShare(SpeciesDefinition def) =>
            2f * Mathf.Sqrt(def.widthCm / (Mathf.PI * def.sizeCm));
        public static bool Coils(SpeciesDefinition def, ColonyStyle style) =>
            style == ColonyStyle.Ground && string.Equals(def.mapGait, "Slither", System.StringComparison.OrdinalIgnoreCase);

        // Data/model_visibility.json: per model, the side of a square as big as its largest
        // silhouette (from above, the side or the front) over its longest dimension (share), and the
        // longest side of its body without thin parts sticking out (antennae, tails, tentacles, legs
        // splayed wide) over its longest dimension (body; MeshSpan)
        [System.Serializable] private class VisibilityEntry { public string model; public float share; public float body; }
        [System.Serializable] private class VisibilityFile { public List<VisibilityEntry> entries = new(); }
        private static Dictionary<string, float> visibility, bodyShares;
        private static Dictionary<string, float> Visibility
        {
            get
            {
                if (visibility != null) return visibility;
                visibility = new Dictionary<string, float>();
                bodyShares = new Dictionary<string, float>();
                foreach (var file in ContentPacks.Layers<VisibilityFile>("Data/model_visibility")) // the base game's, then the packs'
                {
                    var before = new HashSet<string>(visibility.Keys);
                    foreach (var e in file.entries ?? new List<VisibilityEntry>())
                    {
                        if (before.Contains(e.model)) continue;
                        visibility[e.model] = e.share;
                        if (e.body > 0f) bodyShares[e.model] = e.body;
                    }
                }
                return visibility;
            }
        }
        private static Dictionary<string, float> BodyShares { get { _ = Visibility; return bodyShares; } }
        public static void ForgetVisibility() => visibility = bodyShares = null; // after the scan rewrites the file

        // Returns the size of one member on its tile (in cells), before any enlarging for its silhouette.
        private float BuildColony(HexCell cell, SpeciesDefinition def, Mesh mesh, ColonyStyle style, System.Random rng, Players.Player owner = null)
        {
            float R(float min, float max) => min + (float)rng.NextDouble() * (max - min);
            var (count, memberSpan, colonyRadius) = Layouts[style];
            memberSpan = MemberSpan(def, mesh, style, grid.DisplayedAge, ref count, out float boost);
            // a snake rests coiled up (see ColonyGroup), so it takes the room of its coil, not its length
            bool coiled = Coils(def, style);
            float footprint = coiled ? memberSpan * CoilShare : memberSpan;
            colonyRadius = Mathf.Max(colonyRadius, footprint * 0.7f); // big animals need room
            var root = new GameObject($"Colony_{def.id}").transform;
            root.SetParent(cell.transform, false);
            root.localPosition = Niches.Spot(Niches.Of(def, cell)) + Vector3.up * cell.SurfaceHeight; // its niche's spot on the tile
            if (!System.Enum.TryParse(def.mapGait, true, out ColonyGait gait)) gait = ColonyGait.Walk;
            var group = root.gameObject.AddComponent<ColonyGroup>();
            group.Init(def, style, gait, cell, memberSpan);
            group.Owner = owner; // before Occupy: a new group of yours mustn't take over your smaller animals on the tile as if it were wild
            groups.Add(group);
            Occupy(group);

            // Sized by the model's longest side (protists by their cell alone: MeshSpan)
            var size = mesh.bounds.size;
            float meshSpan = MeshSpan(def, mesh);
            float schoolSpeed = rng.NextDouble() < 0.5 ? 0.18f : -0.18f; // Swim: radians per second
            float halfSpan = Mathf.Max(-mesh.bounds.min.x, mesh.bounds.max.x);
            // a flier modelled sitting on its perch (a kingfisher on its stump, a beetle on the ground
            // with its wing cases shut), with a flight model: it sits still there, and takes to the
            // air only to travel, strike or rise into the sky
            bool perched = style is ColonyStyle.Soar or ColonyStyle.Swarm && !string.IsNullOrEmpty(def.flightModel);
            // the female and her flight model, where she looks quite different (species.json femaleModel)
            var femaleMesh   = FemaleMesh(def);
            var femaleFlight = femaleMesh != null && !string.IsNullOrEmpty(def.femaleFlightModel) ? LoadMesh(def.femaleFlightModel) : null;
            // its other castes and life stages (species.json forms), each with its share of the members
            var forms      = def.forms?.Where(f => f != null && !string.IsNullOrEmpty(f.model) && f.share > 0f).ToArray() ?? System.Array.Empty<SpeciesForm>();
            var formMeshes = forms.Select(f => LoadMesh(def, f.model)).ToArray();
            float flapAmplitude = style switch
            {
                ColonyStyle.Soar  => SoarFlap,
                ColonyStyle.Swarm => SwarmFlap,
                ColonyStyle.Swim  => SwimFlap,
                _                 => 0f,
            };

            for (int i = 0; i < count; i++)
            {
                // every second member the female where the sexes differ (stable across redraws);
                // drawn at the male's scale, so she keeps her size beside him
                // ...or one of its other forms (a queen, a tadpole) for that form's share of the members,
                // picked by a golden-ratio spread so each share holds in small groups too (never the middle one)
                SpeciesForm form = null; Mesh formMesh = null;
                if (i > 0 && forms.Length > 0)
                {
                    float u = Mathf.Repeat(i * 0.618034f + 0.31f, 1f), sum = 0f;
                    for (int k = 0; k < forms.Length && form == null; k++)
                        if (u < (sum += forms[k].share) && formMeshes[k] != null) { form = forms[k]; formMesh = formMeshes[k]; }
                }
                bool female = form == null && femaleMesh != null && (i & 1) == 1;
                string altModel = form != null ? form.model : female ? def.femaleModel : null; // its own normal map and LODs
                var body    = formMesh != null ? formMesh : female ? femaleMesh : mesh;
                float bodyHalf = body != mesh ? Mathf.Max(-body.bounds.min.x, body.bounds.max.x) : halfSpan;
                // One member in the middle, the rest scattered around it
                float angle = (i / (float)Mathf.Max(1, count - 1) + R(-0.06f, 0.06f)) * Mathf.PI * 2f;
                float dist  = i == 0 ? 0f : colonyRadius * R(0.55f, 1f);
                float span  = memberSpan * R(0.8f, 1.12f);
                var pos     = new Vector3(Mathf.Cos(angle) * dist, 0f, Mathf.Sin(angle) * dist);
                var member  = new ColonyGroup.Member
                {
                    span         = span,
                    phase        = R(0f, Mathf.PI * 2f),
                    baseRotation = Quaternion.Euler(0f, R(0f, 360f), 0f),
                };
                bool oozes = false;
                // a flier's stage that can't fly (species.json forms: grounded) sits on the ground below the swarm
                bool grounded = form != null && form.grounded && style is ColonyStyle.Swarm or ColonyStyle.Soar;
                if (grounded) pos.y = -body.bounds.min.y * (span / meshSpan);
                else switch (style)
                {
                    case ColonyStyle.Drift:
                        pos.y        = span * R(0.35f, 0.5f);
                        // worms that wriggle (nematodes: mapUndulate) stay level, turning slowly as they
                        // thrash; the rest tumble, but those inside a host lie level (LivesInside)
                        bool level = def.mapUndulate || LivesInside(def, style);
                        member.axis  = level ? Vector3.up : new Vector3(R(-1f, 1f), 1f, R(-1f, 1f)).normalized;
                        member.baseRotation = level ? Quaternion.Euler(0f, R(0f, 360f), 0f) : Quaternion.identity;
                        // protists swim with their flagella or crawl on pseudopods (ColonyGroup.Microbes)
                        member.microbe = ColonyGroup.MicrobeOf(def, body, out oozes, out member.swimAxis, out member.microbeRolls);
                        if (member.microbe == ColonyGroup.Microbe.None) break;
                        member.radius   = colonyRadius * 1.1f;
                        member.lashRate = FlagellaMeshes.Rate(body);
                        if (member.microbe == ColonyGroup.Microbe.Flagellate) { member.speed = span * R(0.6f, 0.9f); break; }
                        member.speed = span * R(0.1f, 0.16f);
                        pos.y = -body.bounds.min.y * (span / meshSpan) * 0.95f; // on the floor
                        break;
                    case ColonyStyle.Swarm when !perched:
                        pos   *= 0.8f;
                        pos.y  = SwarmHeight + R(-0.12f, 0.12f);
                        break;
                    case ColonyStyle.Soar or ColonyStyle.Swarm when perched:
                        pos.y          = -body.bounds.min.y * (span / meshSpan); // on the ground
                        member.perched = true;
                        break;
                    case ColonyStyle.Soar:
                        pos.y         = SoarHeight + span * 0.3f + R(-0.1f, 0.15f); // big wings fly higher
                        member.radius = colonyRadius * R(0.6f, 1.1f);
                        member.speed  = R(0.25f, 0.4f) * (rng.NextDouble() < 0.8 ? 1f : -1f);
                        member.phase  = angle;
                        break;
                    case ColonyStyle.Swim:
                        // the whole school circles the same way, about three quarters above the
                        // surface (the opaque tile would hide anything deeper), at slightly different depths
                        pos.y         = (-body.bounds.min.y - 0.25f * body.bounds.size.y) * (span / meshSpan) + R(0f, 0.02f);
                        member.radius = i == 0 ? colonyRadius * 0.35f : dist;
                        member.speed  = schoolSpeed * R(0.9f, 1.1f);
                        member.phase  = angle;
                        break;
                    case ColonyStyle.Ground:
                        // big animals amble slowly over a wider patch; small ones scurry about their spot
                        member.radius    = Mathf.Clamp(span * 0.3f, 0.06f, 0.25f);
                        member.speed     = Mathf.Clamp(span * 0.15f, 0.03f, 0.15f) * (gait == ColonyGait.Hop ? 2f : 1f);
                        member.heading   = member.baseRotation.eulerAngles.y;
                        member.position  = member.target = pos;
                        member.restUntil = Time.time + R(0f, 4f);
                        break;
                }
                member.basePosition = pos;
                member.still = grounded || RestsStill(def) || LivesInside(def, style);

                var go = new GameObject(def.id);
                go.transform.SetParent(root, false);
                go.transform.localPosition = pos;
                go.transform.localRotation = member.baseRotation;
                go.transform.localScale    = Vector3.one * (span / meshSpan);
                var filter = go.AddComponent<MeshFilter>();
                filter.sharedMesh = body;
                var mr = go.AddComponent<MeshRenderer>(); // no collider: clicks reach the hex below
                mr.sharedMaterial = material;
                if (!CastsShadow(def)) mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                var block = new MaterialPropertyBlock();
                if (FlagellaMeshes.Beats(body) && member.microbe != ColonyGroup.Microbe.Amoeba) block.SetFloat(LashId, FlagellaMeshes.Rate(body)); // an amoeba's fine pseudopods don't whip
                if (oozes)
                {
                    var cellBounds = body.bounds;
                    block.SetVector(OozeId, new Vector4(ColonyGroup.OozeAmount, member.phase, ColonyGroup.OozeRate, 1f));
                    block.SetVector(OozeBodyId, new Vector4(cellBounds.center.x, cellBounds.center.y, cellBounds.center.z,
                                                            Mathf.Max(cellBounds.extents.x, cellBounds.extents.z)));
                }
                if (ArmWalkerGroups.Contains(def.group ?? ""))
                {
                    var b = body.bounds;
                    bool rows = def.group == "Brittle star";
                    block.SetVector(ArmsId, new Vector4(rows ? 0.32f : 0.16f, member.phase, (rows ? 0.55f : 0.28f) * R(0.9f, 1.1f), rows ? 0.07f : 0.05f));
                    block.SetVector(ArmsBodyId, new Vector4(b.center.x, b.min.y, b.center.z, Mathf.Max(b.extents.x, b.extents.z)));
                }
                float v = R(0.92f, 1.06f);
                block.SetColor("_Color", new Color(v, v * R(0.97f, 1.02f), v * R(0.94f, 1.0f)));
                block.SetVector(AnimalFur.FurId, AnimalFur.Of(def, body));
                block.SetVector(CreatureId, CreatureFlags(body));
                SpeciesDetail.ApplyNormalMap(block, def, SpeciesDetail.Strength(def), altModel); // baked scales/wrinkles, if the species has them
                if (Quivers(def, style))
                {
                    // a tapeworm in its host only shivers at the head and tail end (MapFeature
                    // ApplyEnds; the ends are marked like a jaw, so it gets none) instead of twisting
                    member.quivers = true;
                    float longest = Mathf.Max(body.bounds.size.x, body.bounds.size.y, body.bounds.size.z);
                    block.SetVector(EndsId, new Vector4(QuiverReach * longest, R(5f, 7f), R(0f, 6.283f), 0f));
                }
                else if (ColonyGroup.HasJaw(body)) { member.hasJaw = true; block.SetVector(JawBoundsId, ColonyGroup.JawBounds(body)); } // its mouth opens (ColonyGroup.Jaw)
                if (grounded) { } // no wings to beat
                else if (def.wingBeat > 0f && flapAmplitude > 0f && !perched)
                {
                    block.SetFloat(FlapRootId, (def.wingRoot > 0f ? def.wingRoot : 0.15f) * bodyHalf);
                    block.SetFloat(FlapSpanId, bodyHalf);
                    member.flapRate      = def.wingBeat * R(0.9f, 1.1f) * Mathf.PI * 2f;
                    member.flapAmplitude = member.airFlapAmplitude = def.wingFlap > 0f ? def.wingFlap : flapAmplitude;
                    if (def.finZone is { Length: 2 })
                    {
                        // fractions from the snout (max z: models face +Z) to the tail
                        var b = body.bounds;
                        float len = b.size.z;
                        block.SetVector(FlapZoneId, new Vector4(b.max.z - def.finZone[1] * len, b.max.z - def.finZone[0] * len, 0.05f * len, 1f));
                    }
                    else if (def.wingAbove > 0f)
                    {
                        var b = mesh.bounds;
                        block.SetVector(FlapZoneId, new Vector4(b.min.y + def.wingAbove * b.size.y, 0f, 0.04f * b.size.y, 2f));
                    }
                }
                else if (perched || style is ColonyStyle.Ground or ColonyStyle.Float or ColonyStyle.Fixed && Niches.IsFlyer(def))
                {
                    // a flier that walks, swims or sits in its colony: still in the colony, beating
                    // its wings once it takes off in the sky view (ColonyGroup.Flight)
                    // its flight model, wings spread, is swapped in on take-off and beats them
                    var flight = form != null ? (string.IsNullOrEmpty(form.flightModel) ? null : LoadMesh(form.flightModel))
                               : female && femaleFlight != null ? femaleFlight : string.IsNullOrEmpty(def.flightModel) ? null : LoadMesh(def.flightModel);
                    float wingHalf = flight != null ? Mathf.Max(-flight.bounds.min.x, flight.bounds.max.x) : bodyHalf;
                    block.SetFloat(FlapRootId, (def.wingRoot > 0f ? def.wingRoot : 0.15f) * wingHalf);
                    block.SetFloat(FlapSpanId, wingHalf);
                    member.restMesh         = body;
                    member.flightMesh       = flight;
                    member.flapRate         = (def.wingBeat > 0f ? def.wingBeat : 2.5f) * R(0.9f, 1.1f) * Mathf.PI * 2f;
                    member.flapAmplitude    = 0f;
                    member.airFlapAmplitude = def.mapGlide ? 0f : SoarFlap * 0.7f; // gliders hold their wings out
                }
                if (style == ColonyStyle.Ground && gait != ColonyGait.Slither)
                {
                    // everything below the hips swings as legs (see MapFeatureFlap.cginc)
                    // (the female's own femaleMapHip where her height differs in shape, not just size:
                    // a peahen without the peacock's train, a doe without antlers)
                    var b      = body.bounds;
                    float hip  = form != null && form.mapHip > 0f ? form.mapHip : female && def.femaleMapHip > 0f ? def.femaleMapHip : def.mapHip;
                    float hipY = b.min.y + (hip > 0f ? hip : 0.45f) * b.size.y;
                    block.SetVector(StrideLegsId, new Vector4(hipY, hipY - b.min.y, b.min.z, b.max.z));
                    // where the legs are along the body, for long necks and tails (mapLegFront / mapLegRear,
                    // from the snout); the shader's z runs from the tail (min) to the snout (max). Unset: the
                    // pairs stay evenly spaced over the whole length, as before. An insect's legs are
                    // marked one by one in its mesh instead (on = 2: LimbMeshes.ForWalker)
                    block.SetVector(StrideLegPosId, LimbMeshes.Walks(body) ? new Vector4(0f, 0f, 0f, 2f)
                        : def.mapLegFront > 0f && def.mapLegRear > def.mapLegFront
                        ? new Vector4(1f - def.mapLegRear, 1f - def.mapLegFront, def.mapLegBand > 0f ? def.mapLegBand : 0.2f, 1f)
                        : Vector4.zero);
                    block.SetVector(StrideModeId, new Vector4(def.mapLegs > 0 ? def.mapLegs : 2, gait == ColonyGait.Hop ? 1f : 0f, 0f, 0f));
                    member.strideAmplitude = gait == ColonyGait.Hop ? HopStride : WalkStride;
                    member.legPairs        = def.mapLegs > 0 ? def.mapLegs : 2;
                    member.sprawls         = member.legPairs == 2 && SprawlingGroups.Contains(def.group ?? "");
                    if (gait == ColonyGait.Run) member.runAmplitude = RunStride;
                    if (gait == ColonyGait.Hop)
                    {
                        // two-legged hoppers (kangaroos) bound along with hardly a pause; frogs and
                        // toads sit between long, high leaps
                        bool bounds = def.mapLegs == 1;
                        member.jumps      = true;
                        member.jumpLength = Mathf.Max(span * (bounds ? 0.9f : 1.2f), 0.12f);
                        member.jumpTime   = bounds ? 0.42f : 0.32f;
                        member.jumpHeight = member.jumpLength * (bounds ? 0.25f : 0.45f);
                        member.jumpPause  = bounds ? 0f : 0.25f;
                    }
                    member.legLength       = (hipY - b.min.y) * (span / meshSpan);
                    // how many strides a second its legs can comfortably make: animals of different
                    // sizes walk alike (the same Froude number) at about 1.1 / sqrt(hip height in m)
                    // strides a second, from the real hip height; sprawlers (salamanders, lizards)
                    // plod slower. Kept between a big animal's slow stride and a quick trot, so small
                    // animals take longer steps instead of pattering (ColonyGroup.Locomote)
                    float realHip = member.legLength / Mathf.Max(span, 1e-4f) * Mathf.Max(def.sizeCm, 1f) / 100f;
                    member.maxCadence = Mathf.Clamp(1.1f / Mathf.Sqrt(Mathf.Max(realHip, 0.005f)), 0.7f, 2.4f) * (member.sprawls ? 0.75f : 1f);
                }
                if (style == ColonyStyle.Ground && gait == ColonyGait.Slither || def.mapUndulate)
                {
                    // the straight model is bent into a travelling wave (see MapFeatureFlap.cginc)
                    var b    = body.bounds;
                    bool eel = style != ColonyStyle.Ground;
                    // a nematode drifting in water or soil water thrashes all the time in a deep S,
                    // about once a second (it has no tail to swim with, only the whole body)
                    bool thrash = style == ColonyStyle.Drift;
                    member.undulateAmplitude = thrash ? ThrashWave : eel ? EelWave : SnakeWave;
                    member.undulateWaves     = eel ? 1f : 1.5f;
                    member.undulateInWater   = eel;
                    // a swimming worm (a bristle or ribbon worm, not an eel) keeps wriggling as it rests,
                    // in a full wave, about twice as fast as an eel idling
                    bool worm = eel && !thrash && !Evolution.EvolutionData.TagsOf(def).Contains("Vertebrate");
                    member.undulateIdleBeat  = thrash ? 1.1f : worm ? 0.8f : 0.4f;
                    member.undulateRests     = worm;
                    member.bodyLength        = b.size.z * (span / meshSpan);
                    // snakes coil up to rest; an earthworm or another worm on land lies out at length
                    member.coils             = !eel && Evolution.EvolutionData.TagsOf(def).Contains("Vertebrate");
                    member.coilShape         = SnakeCoil;
                    if (def.mapRear > 0f) member.coilShape.w = -def.mapRear; // a cobra rears out of its coil (the shader's negative head rise)
                    block.SetVector(UndulateBodyId, new Vector4(b.min.z, b.max.z, member.undulateWaves, eel ? 0.75f : 0.2f));
                    if (member.coils) block.SetVector(CoilId, member.coilShape);
                }
                else if (style == ColonyStyle.Swim && !def.mapBackward && !member.still && !SwimsWith(def, "Fins") &&
                         (TailSwimmerGroups.Contains(def.group ?? "") || SwimsWith(def, "Tail") || FlukeSwimmerGroups.Contains(def.group ?? "")))
                {
                    // the tail beats all the time, quicker for small fish; the front stays steady
                    var b     = body.bounds;
                    bool fluke = FlukeSwimmerGroups.Contains(def.group ?? "");
                    member.undulateAmplitude = fluke ? FlukeWave : FishWave;
                    member.undulateWaves     = fluke ? 0.6f : 0.85f;
                    member.undulateInWater   = true;
                    member.undulateIdleBeat  = 0.9f / Mathf.Sqrt(Mathf.Max(span, 0.25f));
                    member.bodyLength        = b.size.z * (span / meshSpan);
                    block.SetVector(UndulateBodyId, new Vector4(b.min.z, b.max.z, member.undulateWaves, fluke ? 2.2f : 2f));
                    if (fluke) block.SetFloat(UndulatePlaneId, 1f);
                }
                else if (style == ColonyStyle.Swim && Crawls(def) &&
                         FlexOf(def, out float flex))
                {
                    // a slow, even wave along the whole body, kept up while it hangs in place
                    var b = body.bounds;
                    member.undulateAmplitude = flex;
                    member.undulateWaves     = 1f;
                    member.undulateInWater   = true;
                    member.undulateIdleBeat  = 0.35f;
                    member.bodyLength        = b.size.z * (span / meshSpan);
                    block.SetVector(UndulateBodyId, new Vector4(b.min.z, b.max.z, member.undulateWaves, 0.4f));
                }
                else if (style == ColonyStyle.Ground && member.sprawls)
                {
                    // sprawling walkers (lizards, salamanders, early synapsids, Weigeltisaurus) flex
                    // the whole trunk in an S as they stride, not just the tail: the body wave now
                    // grows almost evenly from the shoulders back (a shallow curve, not the old steep
                    // one that left the trunk rigid and only a yaw of the whole root transform swung
                    // it - which read as the body pivoting as one stiff block instead of a spine
                    // bending), its phase the stride's (ColonyGroup.Locomote, tailWag)
                    var b = body.bounds;
                    member.tailWag       = TailWag;
                    member.undulateWaves = 0.65f;
                    member.bodyLength    = b.size.z * (span / meshSpan);
                    block.SetVector(UndulateBodyId, new Vector4(b.min.z, b.max.z, member.undulateWaves, 1.15f));
                }
                else if (style == ColonyStyle.Ground && !member.jumps && member.strideAmplitude > 0f)
                {
                    // other walkers swish the tail now and then at rest (ColonyGroup.Idle): the same wave,
                    // not used on the move
                    var b = body.bounds;
                    member.idleTail      = TailWag * 0.6f;
                    member.undulateWaves = 0.5f;
                    member.bodyLength    = b.size.z * (span / meshSpan);
                    block.SetVector(UndulateBodyId, new Vector4(b.min.z, b.max.z, member.undulateWaves, 2.5f));
                }
                if (LimbMeshes.Crawls(body))
                {
                    // legs and antennae (ColonyGroup.Limbs): quicker for small animals, each out of step
                    member.limbRate  = LimbMeshes.Beats / Mathf.Sqrt(Mathf.Clamp(span, 0.15f, 2f));
                    member.limbPhase = R(0f, Mathf.PI * 2f);
                    block.SetFloat(LashId, member.limbPhase + 1e-3f);
                }
                mr.SetPropertyBlock(block);

                member.transform = go.transform;
                member.renderer  = mr;
                member.filter    = filter;
                member.block     = block;
                member.lodMeshes = SpeciesDetail.Lods(def, body, altModel);
                if (member.limbRate > 0f) member.lodMeshes = LimbMeshes.For(member.lodMeshes, FusedLegs(def));
                else if (LimbMeshes.Walks(body)) member.lodMeshes = LimbMeshes.ForWalker(member.lodMeshes);
                // the resting model, if the species has one (a Neanderthal sitting knapping a stone)
                var restPath = form != null ? null : female && !string.IsNullOrEmpty(def.femaleRestModel) ? def.femaleRestModel : def.restModel;
                if (!string.IsNullOrEmpty(restPath) && LoadMesh(restPath) is { } sit)
                {
                    member.sitMeshes = SpeciesDetail.Lods(def, sit, restPath) ?? new[] { sit };
                    member.walkMesh  = body;
                    member.restPath  = restPath;
                    member.walkPath  = altModel;
                }
                group.AddMember(member);
            }
            return footprint / boost; // (a thin body enlarged for its silhouette doesn't crowd its neighbours)
        }
    }
}
