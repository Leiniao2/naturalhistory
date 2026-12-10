// Floodwater and storm surges (PhenomenonFx.WaterSheet): a see-through sheet of water laid over
// the ground. Vertex colour is the water's colour (foam near the edge, wet silt where it has
// drained away), alpha its opacity, so the sheet thins out smoothly to nothing at its edge instead
// of ending in a hard outline. uv runs (across, along) the flow in cells, so ripples and glints
// drift downstream. Effects set _Color (tint, alpha = opacity) per part with a MaterialPropertyBlock.
Shader "NaturalHistory/FxWater"
{
    Properties
    {
        _Color     ("Tint", Color) = (1, 1, 1, 1)
        _FlowSpeed ("Flow speed (cells per second)", Float) = 0.3
        _Ripple    ("Ripple strength", Range(0, 1)) = 0.35
        _Gloss     ("Glints", Range(0, 2)) = 0.8
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-10" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Fx"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "NHLighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float _FlowSpeed;
                half  _Ripple;
                half  _Gloss;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                half4  color      : COLOR;
                float2 uv         : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                half4  color      : COLOR;
                float2 flow       : TEXCOORD2;
                float  fogFactor  : TEXCOORD3;
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                VertexPositionInputs pos = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS   = TransformObjectToWorldNormal(v.normalOS);
                o.color      = v.color;
                o.flow       = v.uv;
                o.fogFactor  = ComputeFogFactor(pos.positionCS.z);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float u = i.flow.x, v = i.flow.y;
                float t = _Time.y * _FlowSpeed;
                // broad swells carried downstream, wobbling across the flow, and a finer chop over them
                float s1 = sin((v - t) * 21.0 + sin(u * 4.0 + v * 3.0) * 1.8);
                float s2 = sin((v - t * 1.4) * 43.0 + u * 9.0 + sin(v * 7.0 + u * 2.0) * 2.2);
                float s3 = sin((u + v * 0.3 - t * 0.6) * 31.0 + sin(v * 5.0) * 1.5);
                half ripple = saturate(s1 * 0.5 + 0.5) * saturate(s2 * 0.35 + 0.65) * saturate(s3 * 0.3 + 0.7);

                // the ripples tilt the surface a little, so the light catches their slopes
                half3 n = normalize(normalize(i.normalWS) + half3(cos(s1) * 0.12, 0, sin(s2) * 0.12) * _Ripple);
                half3 col = i.color.rgb * _Color.rgb;
                col *= 1.0 + (ripple - 0.3) * _Ripple;
                half3 lit = col * NHLambertLight(i.positionWS, n, NHOcclusion(i.positionCS));

                // the sky mirrored at grazing angles, and the sun glinting off the swells
                float3 view = normalize(GetWorldSpaceViewDir(i.positionWS));
                half fresnel = pow(1.0 - saturate(dot(n, view)), 4.0);
                Light sun = GetMainLight();
                half glint = pow(saturate(dot(n, normalize(sun.direction + view))), 90.0) * _Gloss * (0.4 + ripple);
                lit += fresnel * 0.25 * half3(0.75, 0.85, 0.95) + glint * sun.color;

                half alpha = saturate(i.color.a * _Color.a * (0.85 + 0.15 * fresnel));
                return half4(MixFog(lit, i.fogFactor), alpha);
            }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
