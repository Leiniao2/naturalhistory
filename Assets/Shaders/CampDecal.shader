// A painted patch of ground under a habitat camp (HabitatCamp): the texture of what the ground is
// made of there (leaf litter, sand, mud, gravel...), tinted to the tile's own ground, its edge
// faded out in a round soft border so it blends into the tile. Lit like the map's other props.
Shader "NaturalHistory/CampDecal"
{
    Properties
    {
        _BaseMap ("Ground", 2D) = "white" {}
        _Tint ("Tint", Color) = (1, 1, 1, 1)
        _Tiles ("Texture repeats across the patch", Float) = 1.6
        _Fade ("Where the edge starts to fade", Range(0, 1)) = 0.6
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-1" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Decal"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Offset -2, -2
            Cull Off

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            CBUFFER_START(UnityPerMaterial)
                half4 _Tint;
                half  _Tiles;
                half  _Fade;
            CBUFFER_END

            struct Attributes { float4 positionOS : POSITION; float2 uv : TEXCOORD0; };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float  fogFactor  : TEXCOORD2;
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                VertexPositionInputs p = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = p.positionCS;
                o.uv = v.uv;
                o.normalWS = TransformObjectToWorldDir(float3(0, 1, 0));
                o.fogFactor = ComputeFogFactor(p.positionCS.z);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float2 c = i.uv - 0.5;
                half r = length(c) * 2;
                half a = 1 - smoothstep(_Fade, 1, r);
                if (a <= 0.001) discard;
                half3 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv * _Tiles).rgb * _Tint.rgb;
                Light light = GetMainLight();
                half3 n = normalize(i.normalWS);
                half3 lit = tex * (light.color * (saturate(dot(n, light.direction)) * 0.6 + 0.4));
                lit = MixFog(lit, i.fogFactor);
                return half4(lit, a * _Tint.a);
            }
            ENDHLSL
        }
    }
}
