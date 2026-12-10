// A wildfire's flames, embers and smoke (World/Phenomena/FireFx), every one a quad animated here
// from the mesh and two numbers the script sets per frame, so a fire of hundreds of tongues costs
// one draw for the fire and one for the smoke.
// Mesh: the four corners of a quad share its base point (POSITION, in the effect's space);
//   uv0 = corner x (-1..1), corner y (0..1 flames, -1..1 the rest), kind (0 flame, 1 ember, 2 smoke), seed 0..1
//   uv1 = when it catches (0..1 of the effect), size (cell sizes), how long it burns (0..1 of the effect), spare
// _Fire = (u: 0..1 through the effect, seconds since it began, cell size, the effect's length in seconds)
// _Wind = downwind direction (world), unused
// Flames: upright tongues leaning downwind, their shape torn by scrolling noise, white-yellow at
// the root through orange to dark red at the tips, flickering; additive. Embers: sparks rising and
// swirling downwind from the burning ground. Smoke: billows rising in a column that leans
// downwind and spreads, black over the flames, grey from the smouldering ground after, lit orange
// from below while the fire burns; alpha blended (the FireSmoke material).
Shader "NaturalHistory/FxFire"
{
    Properties
    {
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend ("Source blend", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend ("Destination blend", Float) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Fire"
            Tags { "LightMode" = "UniversalForward" }
            Blend [_SrcBlend] [_DstBlend]
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            float4 _Fire;
            float4 _Wind;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float4 uv0        : TEXCOORD0;
                float4 uv1        : TEXCOORD1;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float4 data       : TEXCOORD1; // kind, seed, strength, heat (smoke: how much of it is the fire's)
                float  fogFactor  : TEXCOORD2;
            };

            // How strongly something that catches at `ignite` and burns for `life` burns at u
            float Burning(float u, float ignite, float life)
            {
                float k = (u - ignite) / max(life, 1e-3);
                return (k < 0 || k > 1) ? 0 : smoothstep(0.0, 0.12, k) * (1.0 - smoothstep(0.45, 1.0, k));
            }

            float Hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float Noise(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + float2(1, 1)), f.x), f.y);
            }
            float Fbm(float2 p) { return Noise(p) * 0.55 + Noise(p * 2.1 + 3.7) * 0.3 + Noise(p * 4.3 + 9.1) * 0.15; }

            Varyings vert(Attributes v)
            {
                Varyings o;
                float  u = _Fire.x, t = _Fire.y, s = _Fire.z, seconds = max(_Fire.w, 1.0);
                float2 corner = v.uv0.xy;
                float  kind = v.uv0.z, seed = v.uv0.w;
                float  ignite = v.uv1.x, size = v.uv1.y * s, life = v.uv1.z;
                float3 basePos = TransformObjectToWorld(v.positionOS.xyz);
                float3 wind = normalize(float3(_Wind.x, 0, _Wind.z) + 1e-4);
                float3 toCam = _WorldSpaceCameraPos - basePos;
                float3 camRight = UNITY_MATRIX_V[0].xyz, camUp = UNITY_MATRIX_V[1].xyz;
                float3 pos = basePos;
                float  strength = 0, heat = 0;

                if (kind < 0.5) // a flame: an upright tongue facing the camera round its own axis
                {
                    strength = Burning(u, ignite, life);
                    float flicker = 0.82 + 0.12 * sin(t * 9.0 + seed * 60.0) + 0.08 * sin(t * 23.0 + seed * 17.0);
                    float h = size * (0.45 + 0.55 * strength) * flicker;
                    float3 right = normalize(float3(toCam.z, 0, -toCam.x) + 1e-5);
                    float up = corner.y;
                    pos += right * corner.x * h * 0.4 + float3(0, 1, 0) * up * h
                         + wind * h * 0.4 * up * up + right * sin(t * 3.1 + seed * 11.0) * 0.07 * h * up;
                    heat = strength;
                }
                else if (kind < 1.5) // an ember: rises from the burning ground, swirling downwind
                {
                    float period = 1.6 + seed * 1.4;
                    float k = frac(t / period + seed * 7.3);
                    strength = Burning(u - k * period / seconds, ignite, life) * (1.0 - k);
                    float3 swirl = float3(sin(t * 2.3 + seed * 40.0), 0, cos(t * 1.9 + seed * 31.0)) * 0.06 * s * k;
                    pos += float3(0, 1, 0) * k * (0.35 + 0.5 * seed) * s + wind * k * 0.35 * s + swirl;
                    pos += (camRight * corner.x + camUp * corner.y) * size * (0.6 + 0.4 * sin(t * 17.0 + seed * 90.0));
                }
                else // smoke: puffs rising in a column, leaning downwind and spreading as they go
                {
                    float period = 3.6 + seed * 2.0;
                    float k = frac(t / period + seed * 5.1);
                    float born = u - k * period / seconds;                        // when this puff left the ground
                    float fire = Burning(born, ignite, life);
                    float after = born > ignite + life * 0.5 ? saturate(1.0 - (born - ignite - life * 0.5) / 0.35) : 0; // smoulder
                    strength = max(fire, 0.4 * after) * smoothstep(0.0, 0.06, k) * pow(1.0 - k, 1.1);
                    heat = fire > 0.01 ? fire / max(fire, 0.4 * after) : 0;
                    float rise = (0.2 + k * (2.4 + 1.2 * seed)) * s;
                    float3 drift = wind * (k * k * 2.6 + k * 0.4) * s + float3(sin(seed * 50.0 + t * 0.4), 0, cos(seed * 37.0 + t * 0.3)) * 0.08 * s * k;
                    pos += float3(0, rise, 0) + drift;
                    float r = size * (0.45 + 2.2 * k);
                    pos += (camRight * corner.x + camUp * corner.y) * r;
                    o.uv = corner;
                }
                if (strength < 0.003) pos = basePos; // nothing to draw: a quad of no size

                o.positionCS = TransformWorldToHClip(pos);
                o.uv         = corner;
                o.data       = float4(kind, seed, strength, heat);
                o.fogFactor  = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float t = _Fire.y;
                float kind = i.data.x, seed = i.data.y, strength = i.data.z;
                if (kind < 0.5)
                {
                    float x = i.uv.x, y = saturate(i.uv.y);
                    float n  = Fbm(float2(x * 1.6 + seed * 13.1, y * 2.2 - t * 3.0 + seed * 7.0));
                    float n2 = Noise(float2(x * 4.0 + seed * 5.0, y * 5.0 - t * 5.0));
                    float xd = x + (n - 0.5) * 0.7 * y + (n2 - 0.5) * 0.15;
                    float w  = sqrt(saturate(y * 7.0)) * pow(saturate(1.0 - y), 0.7);
                    float body = saturate(1.0 - abs(xd) / max(w, 1e-3));
                    float heat = body * (1.2 - 0.9 * y) - (n - 0.3) * 0.9 * y;
                    heat = saturate(heat * 1.4) * strength;
                    half3 col = lerp(half3(0.45, 0.04, 0.0), half3(1.0, 0.3, 0.03), smoothstep(0.03, 0.35, heat));
                    col = lerp(col, half3(1.0, 0.72, 0.22), smoothstep(0.35, 0.7, heat));
                    col = lerp(col, half3(1.0, 0.95, 0.78), smoothstep(0.78, 1.0, heat));
                    col *= heat * heat * 1.1; // (additive: many overlap, so each one is faint but for its core)
                    return half4(MixFogColor(col, half3(0, 0, 0), i.fogFactor), 1);
                }
                if (kind < 1.5)
                {
                    float d = length(i.uv);
                    half glow = pow(saturate(1.0 - d), 2.0) * strength;
                    half3 col = lerp(half3(2.6, 0.7, 0.1), half3(3.0, 2.0, 0.8), glow) * glow * 2.0;
                    return half4(MixFogColor(col, half3(0, 0, 0), i.fogFactor), 1);
                }
                // smoke
                float d = length(i.uv);
                float n = Fbm(i.uv * 1.4 + seed * 9.0 + float2(t * 0.05, -t * 0.08));
                float a = saturate((1.0 - d * d) * 1.5 - (1.0 - n) * 0.85);
                a = saturate(a * a * (3.0 - 2.0 * a) * strength * 1.3);
                float heat = i.data.w;
                Light light = GetMainLight();
                half3 col = lerp(half3(0.5, 0.49, 0.47), half3(0.2, 0.19, 0.18), heat);         // pale off the char, dark off the flames
                col *= (0.72 + 0.45 * n + 0.2 * i.uv.y) * lerp(half3(0.75, 0.75, 0.78), light.color, 0.55);
                col += half3(1.0, 0.35, 0.06) * heat * strength * saturate(-i.uv.y * 0.7 + 0.3) * 0.25; // lit from below by the fire
                return half4(MixFog(col, i.fogFactor), a);
            }
            ENDHLSL
        }
    }
}
