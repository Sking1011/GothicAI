#ifndef WATER_BOIL_GLSL
#define WATER_BOIL_GLSL

#if defined(WATER) && (MESH_TYPE!=T_PFX)

float waterBoilUvHeight(vec4 flow, float boilHeightCm, float t) {
  const float bowlEdge = flow.a;
  if(bowlEdge<=0.001)
    return 0.0;
  const float foamDen  = flow.b;
  const float distCore = 1.0 - bowlEdge;
  const float domeEnv  = pow(max(bowlEdge, 1e-4), 1.8) * smoothstep(0.15, 0.85, foamDen) * boilHeightCm;
  const float radEnv   = smoothstep(0.02, 0.18, bowlEdge) * smoothstep(0.02, 0.18, distCore) * (boilHeightCm * 0.35);
  const float radWave  = cos(distCore * 34.0 - t * 6.8) * 0.65 + cos(distCore * 62.0 - t * 10.4) * 0.35;
  return domeEnv * 0.72 + radEnv * radWave;
  }

void applyWaterBoilAndWaves(inout vec3 worldPos, inout vec3 worldNormal, vec2 uv, uint bucketId, out vec3 worldOffset) {
  worldOffset = vec3(0.0);

  const float waveMaxAmplitude = bucket[bucketId].waveMaxAmplitude;
  const uint  waterId          = bucket[bucketId].emberAuto;

  float amp = 0.0;
  if(waterId!=0u) {
    const float baseAmp = waveMaxAmplitude>0.0 ? waveMaxAmplitude * 0.5 : 18.0;
    amp = waterParams[waterId].waveScale * baseAmp;
    } else if(waveMaxAmplitude>0.0) {
    amp = waveAmplitude(waveMaxAmplitude);
    }

  vec3 n = dot(worldNormal, worldNormal)>1e-8 ? normalize(worldNormal) : vec3(0.0, 1.0, 0.0);
  if(amp>0.001) {
    Wave w = wave(worldPos, 0.0, waveIterationsLow, amp);
    worldOffset += w.offset;
    n = w.normal;
    }

#if defined(MATERIAL_MAPS)
  if(waterId!=0u) {
    const WaterParams wp = waterParams[waterId];
    if(wp.boilHeightCm>0.001 && (wp.flags & WF_HAS_FLOW)!=0u &&
       uv.x>=0.0 && uv.x<=1.0 && uv.y>=0.0 && uv.y<=1.0) {
#if defined(BINDLESS)
      nonuniformEXT uint tId = bucketId;
#else
      const uint tId = 0u;
#endif
      const vec4 flow = textureLod(sampler2D(textureOrm[tId], samplerMain), uv, 0.0);
      const float bowlEdge = flow.a;
      if(bowlEdge>0.001) {
        const float foamDen  = flow.b;
        const float distCore = 1.0 - bowlEdge;
        const float t        = float(scene.tickCount32 % 1000000u) * 0.001;
        const vec2  xzM      = worldPos.xz * 0.01;

        // 3D Boil Dome: upward mound + 3 incommensurate turbulent 3D harmonics in pos.xz and t
        const float domeEnv  = pow(max(bowlEdge, 1e-4), 1.8) * smoothstep(0.15, 0.85, foamDen) * wp.boilHeightCm;
        const float p1       = xzM.x * 2.7 + xzM.y * 1.9 - t * 3.1;
        const float p2       = -xzM.x * 3.8 + xzM.y * 4.3 - t * 4.7;
        const float p3       = xzM.x * 6.1 - xzM.y * 5.4 + t * 6.3;
        const float boilHarm = 0.50 * sin(p1) + 0.32 * sin(p2) + 0.18 * sin(p3);
        const float hDome    = domeEnv * (0.72 + 0.34 * boilHarm);

        // Radial 3D Waves: concentric outward crests with subtle azimuthal pos.xz chop
        const float chopPh   = xzM.x * 1.9 - xzM.y * 1.6;
        const float chop     = 0.22 * sin(chopPh);
        const float r1       = distCore * 34.0 - t * 6.8 + chop;
        const float r2       = distCore * 62.0 - t * 10.4 - chop * 0.7;
        const float radEnv   = smoothstep(0.02, 0.18, bowlEdge) * smoothstep(0.02, 0.18, distCore) * (wp.boilHeightCm * 0.35);
        const float hRad     = radEnv * (cos(r1) * 0.65 + cos(r2) * 0.35);

        worldOffset.y += hDome + hRad;

        // Analytical world-space xz derivatives ONLY for pos.xz-based boil/radial harmonics
        // (bowl_flow.dds UV dome/radial slope is applied in mainWater where dFdx/dFdy exist).
        const float dDomeDx  = domeEnv * 0.34 * (0.50 * 2.7 * cos(p1) - 0.32 * 3.8 * cos(p2) + 0.18 * 6.1 * cos(p3)) * 0.01;
        const float dDomeDz  = domeEnv * 0.34 * (0.50 * 1.9 * cos(p1) + 0.32 * 4.3 * cos(p2) - 0.18 * 5.4 * cos(p3)) * 0.01;
        const float dRadChop = radEnv * (-sin(r1) * 0.65 + sin(r2) * 0.35 * 0.7) * (0.22 * cos(chopPh)) * 0.01;
        const float dhdx     = dDomeDx + dRadChop * 1.9;
        const float dhdz     = dDomeDz - dRadChop * 1.6;
        n = normalize(n + vec3(-dhdx, 0.0, -dhdz));
        }
      }
    }
#endif

  worldPos   += worldOffset;
  worldNormal = n;
  }

#endif
#endif
