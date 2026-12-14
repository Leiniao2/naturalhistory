using UnityEngine;

namespace NaturalHistory.World
{
    // Fliers that live on the ground or the water (avocets, flamingos, ducks, pelicans, kingfishers,
    // ladybirds: Niches.IsFlyer, but a Ground, Float or Fixed map style) walk, swim or sit in their
    // colony, but once risen into the sky (the Air niche) they are on the wing: they take off over a
    // second, circle over the tile (banking into the turn, wings beating) and fly in a loose V when
    // the group moves to another tile, landing again when they sink back. The lift to the cloud deck
    // (DepthOffset, set by HexGrid.ShowGroupsForView) still comes on top.
    //
    // Waders and other walking fliers with a flight model (flamingos, the shoebill, avocets, the
    // secretarybird...) pace about their tile on foot, but go to another tile on the wing: they take
    // off, fly there in formation and land (Trip.fly), as a kingfisher leaves its perch.
    //
    // Perchers (a Soar or Swarm style with a flight model: kingfishers, ladybirds, tsetse flies)
    // sit still on the ground in their resting pose, wings folded or wing cases shut, and take off
    // also to travel to another tile or to strike.
    //
    // Gliders (species.json mapGlide: Coelurosauravus, Icarosaurus, Volaticotherium...) live on the
    // ground the same way and walk wherever the way is level or uphill; only when a move ends on a
    // lower tile do they launch, wings spread, and glide down to it in a straight, falling line
    // without a wing beat, landing as they arrive.
    public partial class ColonyGroup
    {
        private const float FlightHeight = 0.35f; // above the group's root (and so above the deck in the sky view)
        private const float TakeOffTime  = 1.1f;  // seconds to take off / land
        private const float GlideLaunch  = 0.35f; // seconds for a glider to leap off / touch down
        private const float GlideDrop    = 0.08f; // the destination at least this much lower (about half a terrace) to glide
        private const float GlideSpeed   = 1.5f;  // cells per second down the glide

        private float air;       // 0 settled in the colony .. 1 flying
        private int canFly = -1; // -1 not worked out yet

        private bool Glider => Definition != null && Definition.mapGlide && Style == ColonyStyle.Ground;

        // Whether a move from surface height `from` to `to` is a glide
        private bool GlidesDown(float from, float to) => Glider && Layer == MapLayer.Surface && to < from - GlideDrop;

        private bool Gliding => trip != null && trip.glide;

        // a walking flier with a flight model, which flies rather than walks from tile to tile
        private bool FliesAcross => CanFly && !Glider && Style == ColonyStyle.Ground && Layer == MapLayer.Surface
                                    && members.Count > 0 && members[0].flightMesh != null;
        private const float FlySpeed        = 1.5f; // cells per second on the wing
        private const float FlyTakeOffDelay = 0.6f; // seconds it rises before it sets off

        private bool FlyingAcross => trip != null && trip.fly && !trip.arrived;

        private bool Grounded => Style is ColonyStyle.Ground or ColonyStyle.Float or ColonyStyle.Fixed;

        // a Soar or Swarm flier modelled on its perch or the ground (SpeciesColonies: a flight model
        // and Soar or Swarm; kingfishers, ladybirds): on the wing only while it travels or strikes,
        // or up in the sky
        private bool Perches => Style is ColonyStyle.Soar or ColonyStyle.Swarm && members.Count > 0 && members[0].perched;

        private bool CanFly
        {
            get
            {
                if (canFly < 0) canFly = Definition != null && Grounded && Niches.IsFlyer(Definition) ? 1 : 0;
                return canFly == 1;
            }
        }

        // risen into the sky (SpeciesColonies.Shift): a flier, or one its items lift (TraitEffects.skyAccess)
        private bool WantsAir => Niche == Niche.Air && (CanFly || (Grounded && TraitBonuses.Effects(this).skyAccess));

        private void UpdateAir(float dt)
        {
            bool glide = Gliding;
            float to = WantsAir || (Perches && (Niche == Niche.Air || trip != null)) || glide && !trip.arrived || FlyingAcross ? 1f : 0f;
            air = Mathf.MoveTowards(air, to, dt / (glide ? GlideLaunch : TakeOffTime));
        }

        private float Airborne => Mathf.SmoothStep(0f, 1f, air);

        // Blends the member from its colony pose into flight: circling the tile when settled, in
        // formation behind the heading when travelling (w)
        private void FlightPose(Member m, float t, float w, Quaternion hq, float turnRate, ref Vector3 pos, ref Quaternion rot)
        {
            float k = Airborne;
            if (k <= 0.001f) return;
            if (Gliding)
            {
                // just clear of the ground along the falling path (the root follows the surface
                // heights from the start tile down to the destination), level, keeping formation
                var glidePos = hq * m.slot;
                glidePos.y = 0.04f + m.span * 0.12f;
                pos = Vector3.Lerp(pos, glidePos, k);
                rot = Quaternion.Slerp(rot, hq * Quaternion.Euler(4f, 0f, Mathf.Clamp(-turnRate * 0.2f, -20f, 20f)), k);
                return;
            }
            float height = FlightHeight + m.span * 0.3f + 0.05f * Mathf.Sin(m.phase * 3f);

            // settled: each member circles the tile on its own ring, about half of them the other way
            float flat   = new Vector2(m.basePosition.x, m.basePosition.z).magnitude;
            float radius = Mathf.Clamp(flat, 0.1f, 0.3f) + 0.06f;
            float dir    = Mathf.Sin(m.phase * 7.1f) >= 0f ? 1f : -1f;
            float a      = m.phase + t * 0.55f * dir;
            var ahead    = new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a)) * dir;
            var circlePos = new Vector3(Mathf.Cos(a) * radius, height + Mathf.Sin(t * 0.7f + m.phase) * 0.03f, Mathf.Sin(a) * radius);
            var circleRot = Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 20f * dir);

            // travelling: the formation slot, flying level and banking into turns
            var travelPos = hq * m.slot;
            travelPos.y = height + Mathf.Sin(t * 1.2f + m.phase) * 0.03f;
            var travelRot = hq * Quaternion.Euler(0f, 0f, Mathf.Clamp(-turnRate * 0.25f, -30f, 30f));

            var flyPos = Vector3.Lerp(circlePos, travelPos, w);
            var flyRot = Quaternion.Slerp(circleRot, travelRot, w);
            pos = Vector3.Lerp(pos, flyPos, k);
            rot = Quaternion.Slerp(rot, flyRot, k);
        }

        // Wing beat amplitude: the member's own on the ground or water, a steady beat in the air
        // once its flight model (wings spread) is showing; a folded-wing model doesn't beat
        private float FlapAmplitude(Member m) => m.showingFlight ? m.airFlapAmplitude : m.flapAmplitude;

        // The take-off: a moment after leaving the ground the resting model gives way to the flight
        // model, its wings opening out from folded against the body to full span over a few tenths
        // of a second (the reverse on landing), so the change reads as the bird spreading its wings
        private const float SwapAt = 0.25f, UnfoldTime = 0.3f; // in units of `air`

        private void FlightModel(Member m, ref Vector3 scale)
        {
            if (m.flightMesh == null || m.filter == null) return;
            bool fly = air > SwapAt;
            if (fly != m.showingFlight)
            {
                m.filter.sharedMesh = fly ? m.flightMesh : m.restMesh;
                m.showingFlight = fly;
                // which uv channels the shader may read: an insect's resting mesh has its legs
                // marked in uv3 (LimbMeshes.ForWalker), its flight model none
                if (m.block != null && m.renderer != null)
                {
                    m.block.SetVector(SpeciesColonies.CreatureId, SpeciesColonies.CreatureFlags(m.filter.sharedMesh));
                    m.renderer.SetPropertyBlock(m.block);
                }
            }
            if (!fly) return;
            float open = Mathf.SmoothStep(0f, 1f, (air - SwapAt) / UnfoldTime);
            scale.x *= Mathf.Lerp(0.15f, 1f, open);              // wings opening out
            scale.z *= Mathf.Lerp(0.85f, 1f, open);              // neck and legs stretching out
        }
    }
}
