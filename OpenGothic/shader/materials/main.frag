#version 450

#extension GL_ARB_separate_shader_objects : enable
#extension GL_GOOGLE_include_directive : enable

#if defined(VIRTUAL_SHADOW)
#include "virtual_shadow/vsm_common.glsl"
#endif

#include "materials_common.glsl"
#include "foliage_wind.glsl"
#include "window_glow.glsl"
// FLAT_NORMAL: the landscape's variants (a fragment shader is not told MESH_TYPE)
#if defined(GBUFFER) && defined(MATERIAL_MAPS) && defined(FLAT_NORMAL)
#include "grass/grass_ground.glsl"
#if defined(BINDLESS) && !defined(HISTORY_DEPTH) && !defined(ATEST)
#define GRASS_PAINT_PROBE
#endif
#endif
#include "water/gerstner_wave.glsl"
#include "water/water_flow.glsl"
#include "water/water_boil.glsl"
#include "lighting/shadow_sampling.glsl"
#include "lighting/tonemapping.glsl"
#include "lighting/material_brdf.glsl"
#include "lighting/crown_light.glsl"
#if defined(MAT_SUN_SHADOW)
#include "virtual_shadow/vsm_sun_shadow.glsl"
#endif

#if defined(MAT_MOTION) || defined(MAT_CLUSTER_LEVEL)
layout(location = 0) in flat uint materialRef;
uint bucketId;
#elif defined(MAT_VARYINGS)
layout(location = 0) in flat uint bucketId;
#endif
#if defined(MAT_VARYINGS)
layout(location = 1) in Varyings  shInp;
#endif
#if defined(GBUFFER_MOTION) && defined(MATERIAL_MAPS) && defined(ATEST)
// The coarse crown's detail normal is already in its vertices. The tag can decorate a bucket or a payload index.
#define DRAW_MATERIAL_REF (materialRef & ~CanopyVertexNormal)
#define GBUF_HAS_NORMAL ((bucket[bucketId].flags & BK_NORMAL)!=0 && (materialRef & CanopyVertexNormal)==0u)
#else
#define DRAW_MATERIAL_REF materialRef
#define GBUF_HAS_NORMAL ((bucket[bucketId].flags & BK_NORMAL)!=0)
#endif
#if defined(TREE_BOUGH_CARDS) || defined(TREE_BOUGH_JOINT)
#include "tree_bough_dissolve.glsl"
#endif
#if defined(TREE_BOUGH_CARDS)
layout(location = 7) in flat uvec3 boughFadeIn;
layout(location = 8) in flat vec3 boughMaskIn;
#endif
#if defined(TREE_BOUGH_JOINT) && defined(DEPTH_ONLY)
layout(location = 9) in vec2 boughBandCellIn;
layout(location = 10) in flat uvec2 boughBandIn;
#endif
#if defined(VIRTUAL_SHADOW)
layout(location = 3) in flat uint vsmMipId;
#endif

#if DEBUG_DRAW
layout(location = DEBUG_DRAW_LOC) in flat uint debugId;
#endif

#if defined(HISTORY_DEPTH)
#if defined(HISTORY_OWNER)
layout(location = 0) out uint outHistoryOwner;
#endif
#elif defined(GBUFFER)
layout(location = 0) out vec4 outDiffuse;
layout(location = 1) out uint outNormal;
#if defined(MATERIAL_MAPS)
layout(location = 2) out vec4 outOrm;
layout(location = 3) out vec2 outMotion; // Renderer::gbufMotion: after the material maps
#if defined(HISTORY_OWNER)
layout(location = 4) out uint outHistoryOwner;
#endif
#else
layout(location = 2) out vec2 outMotion;
#if defined(HISTORY_OWNER)
layout(location = 3) out uint outHistoryOwner;
#endif
#endif
#elif defined(WATER)
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outDiffuse;
layout(location = 2) out uint outNormal;
#elif !defined(DEPTH_ONLY)
layout(location = 0) out vec4 outColor;
#endif

// The TAA reactive mask (graphics plan 1v, Renderer::taa.reactive): the second attachment of the translucent pass,
// R8. The pass blends it as the colour: the alpha of this output weighs it (Shaders::materialPipeline)
#if (defined(FORWARD) || (defined(EMISSIVE) && !defined(MULTIPLY)) || defined(GHOST) || defined(WATERFALL)) && \
    !defined(DEPTH_ONLY) && !defined(GBUFFER) && !defined(WATER)
#define TAA_REACTIVE
layout(location = 1) out vec4 outReactive;
#if (MESH_TYPE==T_PFX)
layout(push_constant, std430) uniform PushPfx {
  float reactive;    // ParticleFx::taaReactive: 1 for particles, 0 for rain and snow
  float hdrFrom;     // particles.d "hdr" (mainEmissive): the night's gain over a texel's brightness
                     // of a haze (GHOST, mainHaze): its largest shift, cm
  float hdrInvRange; // 1/(to - from); 0: off. Of a haze: one over its noise cell, 1/cm
  float hdrEdge;
  float softDepth;   // soft particle depth fade distance in cm (default 15.0)
  } pushPfx;
#endif
#endif

#if defined(VIRTUAL_SHADOW)
layout(push_constant, std430) uniform Push {
  uint commandId;
  } push;
#endif

#if defined(WATER) || defined(WATERFALL) || defined(GHOST)
float unproject(float depth) {
  mat4 projInv = scene.projectInv;
  vec4 o;
  o.z = depth * projInv[2][2] + projInv[3][2];
  o.w = depth * projInv[2][3] + projInv[3][3];
  return o.z/o.w;
  }
#endif

bool isFlat() {
#if defined(GBUFFER) && defined(FLAT_NORMAL)
  {
    vec3 pos   = shInp.pos;
    vec3 dx    = dFdx(pos);
    vec3 dy    = dFdy(pos);
    vec3 flatN = (cross(dx,dy));
    if(dot(normalize(flatN),scene.sunDir)<=0.01)
      return true;
  }
#endif
  return false;
  }

float encodeHintBits() {
  const int flt  = (isFlat() ? 1 : 0) << 1;
#if defined(ATEST)
  const int atst = (1) << 2;
#else
  const int atst = (0) << 2;
#endif

#if defined(WATER)
  const int water = (gl_FrontFacing) ? 0 : (1 << 3);
#elif defined(LVL_OBJECT)
  // const int water = (bucket.envMapping>0.01 ? 1 : 0) << 3;
  const int water = (0) << 3;
#else
  const int water = (0) << 3;
#endif

  return float(flt | atst | water)/255.0;
  }

#if defined(GBUFFER)
// The vertex normal of the side the pixel shows. A material of two sides (materials.json "two_sided": "flip") turns
// it to the eye on the side away from the winding: Tempest's front face is clockwise and the pipelines cull it, so
// the side every material shows is the back one, and the other side is gl_FrontFacing. A fragment shader is not told
// MESH_TYPE: the bit is set for objects' meshes alone (DrawBuckets::commit)
vec3 sideNormal() {
#if (MESH_TYPE!=T_PFX)
  if(gl_FrontFacing && (bucket[bucketId].flags & BK_TWO_SIDED_FLIP)!=0u)
    return -shInp.normal;
#endif
  return shInp.normal;
  }

vec3 flatNormal() {
#if defined(FLAT_NORMAL)
  vec3 pos   = shInp.pos;
  vec3 dx    = dFdx(pos);
  vec3 dy    = dFdy(pos);
  return normalize(cross(dx,dy));
#else
  return shInp.normal;
#endif
  }
#endif

#if defined(MAT_SUN_SHADOW)
// The sun's shadow for the forward pass: from the virtual shadow map under VSM (the deferred sun's test), else
// from the two cascades. Forward geometry marks no pages: vsmSunShadow takes the next coarser mip that has one.
float sunShadow(const vec3 pos, const vec3 normal) {
  const vec3 dpdx = dFdx(pos);
  const vec3 dpdy = dFdy(pos);
  if(textureSize(vsmPageTbl, 0).z==VSM_PAGE_MIPS) {
    const mat4 m      = scene.viewVirtualShadow;
    const vec4 sh0    = m*vec4(pos, 1);
    const vec4 sh1    = m*vec4(pos + dpdx, 1);
    const vec4 sh2    = m*vec4(pos + dpdy, 1);
    vec3       planeN = cross(dpdx, dpdy);
    planeN = dot(planeN,planeN)>1e-12 ? normalize(planeN) : normal;
    if(dot(planeN, normal)<0)
      planeN = -planeN;
    return vsmSunShadow(sh0.xyz/sh0.w, sh1.xy/sh1.w, sh2.xy/sh2.w, m, planeN, 0.25, vsmPageTbl, vsmPageAtlas);
    }
  return calcShadow(vec4(pos,1), 0, scene, textureSm0, textureSm1);
  }
#endif

#if (defined(FORWARD) || defined(WATER) || defined(WATERFALL)) && !defined(DEPTH_ONLY)
float henyeyGreenstein(float cosTheta, float g) {
  //g = clamp(g, -0.99, 0.99);
  float g2 = g * g;
  float denom = 1.0 + g2 - 2.0 * g * cosTheta;
  return (1.0 - g2) / (4.0 * M_PI * pow(denom, 1.5));
  }

float computeNightWeight() {
  const float sunLum = dot(scene.sunColor, vec3(0.2126, 0.7152, 0.0722));
  const float lowSun = 1.0 - clamp(sunLum * 0.002, 0.0, 1.0);
  return clamp(max(scene.isNight, lowSun), 0.0, 1.0);
  }

vec3 physicalSkyFill(vec3 irr, float nightWeight) {
  const float lum = dot(irr, vec3(0.2126, 0.7152, 0.0722));
  const vec3 silverCool = vec3(lum) * vec3(0.86, 0.92, 1.04);
  const vec3 res = mix(irr, silverCool, 0.90 * nightWeight);
  return mix(res, min(res, vec3(max(lum, 0.0) * 1.15)), nightWeight);
  }

vec3 physicalNightFill(vec3 n, float nightWeight) {
  const float moonLum = dot(NightAmbient, vec3(0.2126, 0.7152, 0.0722)) * Fd_Lambert;
  const vec3  silver  = vec3(moonLum) * vec3(0.84, 0.91, 1.04) * 0.40;
  return silver * (n.y * 0.25 + 0.75) * nightWeight;
  }

// Subtle physically gated primary sunlit rainbow in waterfall mist/aerosol (anti-solar cone ~40..42.5 deg).
// Active ONLY in daytime direct sunlight (nightW < 0.08, shadow > 0.35, sun elevation 7..52 deg).
vec3 mistRainbow(vec3 worldPos, float shadow, float nightW) {
  const float dayGate = (1.0 - smoothstep(0.02, 0.12, nightW)) * smoothstep(0.32, 0.75, shadow) *
                        smoothstep(0.10, 0.22, scene.sunDir.y) * (1.0 - smoothstep(0.72, 0.88, scene.sunDir.y));
  if(dayGate<=0.002)
    return vec3(0.0);
  const vec3  rayDir  = normalize(worldPos - scene.camPos);
  const float antiCos = dot(rayDir, -scene.sunDir);
  // Primary bow centered around cos(41.5 deg) = 0.749, broadened for polydisperse waterfall spray
  const float t       = clamp((antiCos - 0.718) / (0.776 - 0.718), 0.0, 1.0);
  const float env     = smoothstep(0.0, 0.28, t) * (1.0 - smoothstep(0.72, 1.0, t));
  if(env<=0.002)
    return vec3(0.0);
  const vec3 spec = vec3(
    smoothstep(0.05, 0.45, 1.0 - t) * 0.95 + smoothstep(0.70, 0.95, t) * 0.30,
    sin(t * 3.14159265) * 0.90,
    smoothstep(0.25, 0.85, t) * 0.95
  );
  return scene.sunColor * spec * (dayGate * env * 0.085 * Fd_Lambert);
  }
#endif

#if defined(FORWARD)
float lambert(const vec3 normal) {
  return clamp(dot(scene.sunDir,normal), 0.0, 1.0);
  }

#if (MESH_TYPE==T_PFX) && defined(FORWARD) && defined(MATERIAL_MAPS)
// 6-Way Volumetric Lightmap evaluation (R=+X, G=+Y, B=+Z in posL; R=-X, G=-Y, B=-Z in negL)
float eval6WayDir(vec3 dirWorld, vec3 R, vec3 U, vec3 F, vec3 posL, vec3 negL) {
  const vec3 d = vec3(dot(dirWorld, R), dot(dirWorld, U), dot(dirWorld, F));
  return dot(max(d, vec3(0.0)), posL) + dot(max(-d, vec3(0.0)), negL);
  }

vec3 diffuseLight6Way(vec3 posL, vec3 negL) {
  const vec3  R      = normalize(shInp.pfxRight);
  const vec3  U      = normalize(shInp.pfxUp);
  const vec3  F      = normalize(shInp.normal);
  const float shadow = sunShadow(shInp.pos, F);

  const vec3  fromCam = normalize(shInp.pos - scene.camPos);
  const float cosT    = dot(fromCam, scene.sunDir);
  const float mie     = 0.72 * henyeyGreenstein(cosT, 0.65) + 0.28 * henyeyGreenstein(cosT, -0.35);
  const float nightW  = computeNightWeight();

  // Direct sun with real 6-Way directional self-shadowing + Mie forward scattering
  const float sun6    = eval6WayDir(scene.sunDir, R, U, F, posL, negL);
  const float sunTerm = sun6 * 1.18 * Fd_Lambert + mie * (0.42 + 0.58 * sun6) * 1.35;
  const vec3  lcolor  = scene.sunColor * sunTerm * mix(0.18, 1.0, shadow);

  // 6-Way Sky Hemisphere Irradiance: bright sunlit/sky-lit top crest + cool self-shadowed underside!
  const float wUp     = eval6WayDir(vec3(0.0,  1.0, 0.0), R, U, F, posL, negL);
  const float wDn     = eval6WayDir(vec3(0.0, -1.0, 0.0), R, U, F, posL, negL);
  const float wSide   = 0.5 * (eval6WayDir(R, R, U, F, posL, negL) + eval6WayDir(-R, R, U, F, posL, negL));
  const vec3  irrUp   = sampleSkyIrradiance(vec3(0.0,  1.0, 0.0));
  const vec3  irrSide = sampleSkyIrradiance(F);
  const vec3  irrDn   = sampleSkyIrradiance(vec3(0.0, -1.0, 0.0));
  const vec3  skyRaw  = irrUp * (wUp * 0.62) + irrSide * (wSide * 0.34) + irrDn * (wDn * 0.16);
  const vec3  sky     = physicalSkyFill(skyRaw, nightW);

  const float ao6     = clamp(0.45 + 0.55 * (wUp * 0.65 + wSide * 0.35), 0.32, 1.15);
  const vec3  ambient = scene.ambient * ao6 +
                        mix((F.y * 0.25 + 0.75) * NightAmbient * Fd_Lambert * ao6,
                            physicalNightFill(F, nightW) * ao6, nightW);
  return (lcolor + ambient + sky + mistRainbow(shInp.pos, shadow, nightW));
  }
#endif

vec3 diffuseLight(float a) {
  vec3  norm   = normalize(shInp.normal);
  float shadow = sunShadow(shInp.pos, norm);
#if (MESH_TYPE==T_PFX)
  const vec3  fromCam = normalize(shInp.pos - scene.camPos);
  const float cosT    = dot(fromCam, scene.sunDir);
  const float mie     = 0.72 * henyeyGreenstein(cosT, 0.65) + 0.28 * henyeyGreenstein(cosT, -0.35);
  const float light   = mie * 1.8 + 0.22 * Fd_Lambert;
  const float nightW  = computeNightWeight();

  const vec3  lcolor  = scene.sunColor * light * shadow;
  const vec3  skyIrr  = mix(sampleSkyIrradiance(vec3(0.0, 1.0, 0.0)), sampleSkyIrradiance(norm), 0.5) * 0.85;
  const vec3  sky     = physicalSkyFill(skyIrr, nightW);
  const vec3  ambient = scene.ambient + mix((norm.y * 0.25 + 0.75) * NightAmbient * Fd_Lambert,
                                            physicalNightFill(norm, nightW), nightW);
  return (lcolor + ambient + sky);
#else
  const float light   = lambert(norm);
  const vec3  lcolor  = scene.sunColor * light * shadow;
  const vec3  ambient = scene.ambient + (norm.y * 0.25 + 0.75) * NightAmbient * Fd_Lambert;
  const vec3  sky     = sampleSkyIrradiance(norm) * 0.8;
  return (lcolor + ambient + sky);
#endif
  }

vec4 dbgLambert() {
  vec3  norm = normalize(shInp.normal);
  float l    = lambert(norm);
  return vec4(l,l,l,1.0);
  }
#endif

#if defined(MATERIAL_MAPS) && defined(MAT_UV) && (MESH_TYPE!=T_PFX) && !defined(WATER) && !defined(WATERFALL)
#define ANTITILE_MATERIAL 1
#include "material_projection.glsl"

// Mikkelsen, Practical Real-Time Hex-Tiling (JCGT 2022), section 2:
// https://jcgt.org/published/0011/03/05/
// Keep the three cells and the albedo-derived weights for every material map.
struct AntitileCell {
  vec2 uv;
  vec2 cs;
  vec2 duvdx, duvdy;
  };

struct MaterialSampling {
  vec2 uv;
  vec2 duvdx, duvdy;
#if defined(GBUFFER)
  vec3 dpdx, dpdy;
#endif
  AntitileCell a, b, c;
  vec3 weights;
  bool antitile;
  Projection proj;
  };

vec3 antitileRandom(ivec2 cell) {
  uint seed = uint(cell.x) * 0x9E3779B9u ^ uint(cell.y) * 0x85EBCA6Bu;
  uint x = wangHash(seed);
  uint y = wangHash(seed);
  uint z = wangHash(seed);
  return vec3(x >> 8, y >> 8, z >> 8) * (1.0 / 16777216.0);
  }

AntitileCell antitileCell(ivec2 id, vec2 uv, vec2 duvdx, vec2 duvdy, float cellSize, bool rotate) {
  vec3 random = antitileRandom(id);
  float angle = rotate ? random.z * (2.0 * M_PI) : 0.0;
  float c = cos(angle), s = sin(angle);
  mat2 rotation = mat2(c,s,-s,c);
  vec2 centre = vec2(float(id.x) + 0.5 * float(id.y),
                     0.86602540378 * float(id.y)) * cellSize;
  AntitileCell cell;
  cell.uv = rotation * (uv - centre) + centre + random.xy;
  cell.cs = vec2(c,s);
  // All maps reuse these gradients; named cells avoid dynamic local arrays.
  cell.duvdx = rotation * duvdx;
  cell.duvdy = rotation * duvdy;
  return cell;
  }

void antitileGrid(inout MaterialSampling maps) {
  const float cellSize = bucket[bucketId].antitileCell;
  // Unit-distance equilateral lattice; its vertices are the hexagon centres.
  // Cell size changes only the lattice, never the source texture's UV scale.
  vec2 grid = maps.uv / cellSize;
  vec2 skew = vec2(grid.x - grid.y * 0.57735026919, grid.y * 1.15470053838);
  ivec2 base = ivec2(floor(skew));
  vec2 f = fract(skew);
  ivec2 a, b, c;
  if(f.x + f.y < 1.0) {
    a = base;
    b = base + ivec2(1,0);
    c = base + ivec2(0,1);
    maps.weights = vec3(1.0 - f.x - f.y, f.x, f.y);
    } else {
    a = base + ivec2(1,1);
    b = base + ivec2(0,1);
    c = base + ivec2(1,0);
    maps.weights = vec3(f.x + f.y - 1.0, 1.0 - f.x, 1.0 - f.y);
    }

  const bool rotate = (bucket[bucketId].flags & BK_ANTITILE_ROTATE)!=0;
  maps.a = antitileCell(a, maps.uv, maps.duvdx, maps.duvdy, cellSize, rotate);
  maps.b = antitileCell(b, maps.uv, maps.duvdx, maps.duvdy, cellSize, rotate);
  maps.c = antitileCell(c, maps.uv, maps.duvdx, maps.duvdy, cellSize, rotate);
  }

vec4 antitileDiffuse(inout MaterialSampling maps, uint tId) {
  antitileGrid(maps);
#if defined(BINDLESS)
  nonuniformEXT uint texId = tId;
#else
  const uint texId = 0;
#endif
  vec4 a = textureGrad(sampler2D(textureMain[texId], samplerMain), maps.a.uv, maps.a.duvdx*scene.mipGradScale, maps.a.duvdy*scene.mipGradScale);
  vec4 b = textureGrad(sampler2D(textureMain[texId], samplerMain), maps.b.uv, maps.b.duvdx*scene.mipGradScale, maps.b.duvdy*scene.mipGradScale);
  vec4 c = textureGrad(sampler2D(textureMain[texId], samplerMain), maps.c.uv, maps.c.duvdx*scene.mipGradScale, maps.c.duvdy*scene.mipGradScale);
  const vec3 luminance = vec3(0.299, 0.587, 0.114);
  vec3 brightness = vec3(dot(a.rgb,luminance), dot(b.rgb,luminance), dot(c.rgb,luminance));
  // The exponent limits ghosting, while luminance breaks up straight seams.
  vec3 w = max(maps.weights,vec3(0));
  vec3 w2 = w * w;
  vec3 w4 = w2 * w2;
  maps.weights = mix(vec3(1.0), brightness, 0.6) * (w4 * w2 * w);
  maps.weights /= dot(maps.weights,vec3(1));
  return a * maps.weights.x + b * maps.weights.y + c * maps.weights.z;
  }
#endif

#if defined(MAT_UV) && (MESH_TYPE!=T_PFX)
// A strand's ribbon (strandRibbon, vertex_process.glsl): its colour is looked up in the hair's ramp by the strand's
// tint, its alpha is the hair's share of the ribbon's width
vec4 strandTexel() {
  const float tint  = floor(shInp.uv.y);
  const float cover = clamp((shInp.uv.y - tint)/0.98, 0.0, 1.0);
#if defined(DEPTH_ONLY)
  return vec4(0,0,0,cover);
#else
#if defined(BINDLESS)
  nonuniformEXT uint tId = bucketId;
#else
  const         uint tId = 0;
#endif
  return vec4(textureLod(sampler2D(textureMain[tId], samplerMain), vec2((tint+0.5)/256.0, 0.5), 0.0).rgb, cover);
#endif
  }
#endif

#if defined(MAT_UV)
#if defined(ANTITILE_MATERIAL)
vec4 diffuseTex(out MaterialSampling maps
#if defined(GRASS_PAINT_PROBE)
                , bool probePaint, bool skipPaint
#endif
                ) {
#else
vec4 diffuseTex() {
#endif
#if defined(ANTITILE_MATERIAL)
  // Take derivatives before any nonuniform animation/material/cell branch.
  vec2 scaledUv = shInp.uv * bucket[bucketId].uvScale;
  maps.duvdx = dFdx(scaledUv);
  maps.duvdy = dFdy(scaledUv);
#if defined(GBUFFER)
  maps.dpdx = dFdx(shInp.pos);
  maps.dpdy = dFdy(shInp.pos);
#endif
  projectionPlanes(maps.proj);
#if defined(GRASS_PAINT_PROBE)
  if(skipPaint)
    return vec4(0);
#endif
#endif
#if !defined(SIMPLE_MAT) && (MESH_TYPE!=T_PFX)
  ivec2 texAniMapDirPeriod = bucket[bucketId].texAniMapDirPeriod;
  float alphaWeight        = bucket[bucketId].alphaWeight;
#else
  ivec2 texAniMapDirPeriod = ivec2(0);
  float alphaWeight        = 1;
#endif

#if !defined(SIMPLE_MAT)
  vec2 texAnim = vec2(0);
  {
    // FIXME: this not suppose to run for every-single material
    if(texAniMapDirPeriod.x!=0) {
      uint fract = scene.tickCount32 % abs(texAniMapDirPeriod.x);
      texAnim.x  = float(fract)/float(texAniMapDirPeriod.x);
      }
    if(texAniMapDirPeriod.y!=0) {
      uint fract = scene.tickCount32 % abs(texAniMapDirPeriod.y);
      texAnim.y  = float(fract)/float(texAniMapDirPeriod.y);
      }
  }
  vec2 uv = shInp.uv + texAnim;
#else
  vec2 uv = shInp.uv;
#endif

#if defined(MATERIAL_MAPS) && (MESH_TYPE!=T_PFX)
  uv *= bucket[bucketId].uvScale;
#endif

#if defined(ANTITILE_MATERIAL)
  maps.uv = uv;
  maps.antitile = (bucket[bucketId].flags & (BK_MATERIAL_MAPS | BK_ANTITILE)) ==
                  (BK_MATERIAL_MAPS | BK_ANTITILE);
#endif

#if defined(BINDLESS)
  nonuniformEXT uint tId = bucketId;
  if(bucket[bucketId].frameCount!=0)
    tId = bucket[bucketId].diffuseFrames +
          (scene.tickCount32 / bucket[bucketId].frameDuration) % bucket[bucketId].frameCount;
#else
  const         uint tId = 0;
#endif

#if defined(ANTITILE_MATERIAL)
  vec4 tex;
  if(maps.antitile)
    tex = antitileDiffuse(maps, tId);
  else if(maps.proj.on)
    tex = projectionAlbedo(maps.proj, tId);
#if defined(GRASS_PAINT_PROBE)
  else if(probePaint) {
    // At a partial layer, the skip can differ across a quad. Use the gradients taken above.
    tex = textureGrad(sampler2D(textureMain[tId], samplerMain), uv,
                      maps.duvdx*scene.mipGradScale, maps.duvdy*scene.mipGradScale);
    }
#endif
  else
    // The material flag is uniform within the primitive (flat bucketId).
    tex = texture(sampler2D(textureMain[tId], samplerMain),uv,scene.mipBias);
#else
#if (MESH_TYPE==T_PFX) && defined(FORWARD) && defined(MATERIAL_MAPS)
  vec4 tex;
  if(shInp.flip.z>=0.0) {
    // Optical-Flow Motion Vector flipbook interpolation (mv.x in normal.a, mv.y in orm.a, max +/-8 px / 1024)
    const float bl  = shInp.flip.z;
    const vec2  mv0 = (vec2(texture(sampler2D(textureNormal[tId], samplerMain), uv,          scene.mipBias).a,
                            texture(sampler2D(textureOrm[tId],    samplerMain), uv,          scene.mipBias).a) * 2.0 - 1.0) * (8.0 / 1024.0);
    const vec2  mv1 = (vec2(texture(sampler2D(textureNormal[tId], samplerMain), shInp.flip.xy, scene.mipBias).a,
                            texture(sampler2D(textureOrm[tId],    samplerMain), shInp.flip.xy, scene.mipBias).a) * 2.0 - 1.0) * (8.0 / 1024.0);
    const vec4  t0  = texture(sampler2D(textureMain[tId], samplerMain), uv - mv0 * bl,                  scene.mipBias);
    const vec4  t1  = texture(sampler2D(textureMain[tId], samplerMain), shInp.flip.xy + mv1 * (1.0 - bl), scene.mipBias);
    tex = mix(t0, t1, bl);
    } else {
    tex = texture(sampler2D(textureMain[tId], samplerMain), uv, scene.mipBias);
    }
#elif (MESH_TYPE==T_PFX)
  vec4 tex = texture(sampler2D(textureMain[tId], samplerMain),uv,scene.mipBias);
  if(shInp.flip.z>=0.0)
    tex = mix(tex, texture(sampler2D(textureMain[tId], samplerMain), shInp.flip.xy, scene.mipBias), shInp.flip.z);
#else
  vec4 tex = texture(sampler2D(textureMain[tId], samplerMain),uv,scene.mipBias);
#endif
#endif

#if !defined(SIMPLE_MAT)
  tex.a *= alphaWeight;
#endif

  // return vec4(1,1,1, tex.a);
  return tex;
  }
#endif

#if defined(MATERIAL_MAPS) && (MESH_TYPE!=T_PFX) && ((defined(GBUFFER) && !defined(HISTORY_DEPTH)) || defined(WATER) || defined(WATERFALL))
vec3 mappedNormal(vec3 normal, vec3 dpdx, vec3 dpdy, vec2 duvdx, vec2 duvdy, vec3 tangentNormal) {
  // Cotangent frame: Gothic meshes have no stored tangents. This also follows
  // mirrored UVs and uses the same scaled coordinates as all three textures.
  vec3 n = normalize(normal);
  vec3 py = cross(dpdy, n);
  vec3 px = cross(n, dpdx);
  vec3 t = py * duvdx.x + px * duvdy.x;
  vec3 b = py * duvdx.y + px * duvdy.y;
  float len2 = max(dot(t,t), dot(b,b));
  if(len2 <= 1e-20)
    return n;
  return normalize(mat3(t * inversesqrt(len2), b * inversesqrt(len2), n) * tangentNormal);
  }

vec3 mappedNormal(vec3 normal, vec3 dpdx, vec3 dpdy, vec2 duvdx, vec2 duvdy, vec4 tex) {
  vec2 xy = tex.ag * 2.0 - 1.0; // DXT5nm: X in alpha, Y in green (linear).
  vec3 tangentNormal = vec3(xy, sqrt(max(0.0, 1.0 - dot(xy,xy))));
  return mappedNormal(normal, dpdx, dpdy, duvdx, duvdy, tangentNormal);
  }
#endif

#if defined(GBUFFER) && !defined(HISTORY_DEPTH)
#if defined(MATERIAL_MAPS) && (MESH_TYPE!=T_PFX)

vec2 antitileSlope(uint tId, AntitileCell cell) {
#if defined(BINDLESS)
  nonuniformEXT uint texId = tId;
#else
  const uint texId = 0;
#endif
  vec4 nm = textureGrad(sampler2D(textureNormal[texId], samplerMain), cell.uv, cell.duvdx*scene.mipGradScale, cell.duvdy*scene.mipGradScale);
  vec2 xy = nm.ag * 2.0 - 1.0;
  float z = sqrt(max(0.0, 1.0 - dot(xy,xy)));
  // q = R * uv: the height gradient (and normal XY) returns with R^T.
  vec2 rotated = vec2(cell.cs.x * xy.x + cell.cs.y * xy.y,
                     -cell.cs.y * xy.x + cell.cs.x * xy.y);
  return rotated / max(z,1e-3);
  }

vec3 antitileOrm(uint tId, AntitileCell cell) {
#if defined(BINDLESS)
  nonuniformEXT uint texId = tId;
#else
  const uint texId = 0;
#endif
  return textureGrad(sampler2D(textureOrm[texId], samplerMain), cell.uv, cell.duvdx*scene.mipGradScale, cell.duvdy*scene.mipGradScale).rgb;
  }
#endif

#if defined(MATERIAL_MAPS) && (MESH_TYPE!=T_PFX)
// Embers do not flicker like flames: heat creeps over them in patches of about 20-40 cm over seconds, 0.55..1.
// The clock wraps at 20 pi seconds, where every term here completes whole periods.
float emberBreath(vec3 pos) {
  const float t = float(scene.tickCount32 % 62832u)*0.001;
  const float a = sin(pos.x*0.23 + t*1.1) * sin(pos.z*0.19 - t*0.7);
  const float b = sin((pos.x - pos.z)*0.11 + pos.y*0.3 + t*1.9);
  return 0.775 + 0.225*(0.6*a + 0.4*b);
  }
#endif

#if defined(BINDLESS) && defined(MATERIAL_MAPS) && defined(FLAT_NORMAL)
#include "grass/grass_track.glsl"
#endif

#if defined(ANTITILE_MATERIAL)
void mainGBuffer(vec4 t, MaterialSampling maps
#if defined(GRASS_PAINT_PROBE)
                 , bool skipPaint
#endif
                 ) {
#else
void mainGBuffer(vec4 t) {
#endif
  outDiffuse.a   = encodeHintBits();
#if defined(GRASS_PAINT_PROBE)
  if(skipPaint)
    return; // The layer writes every other material channel.
#endif
  outDiffuse.rgb = t.rgb;
  const vec3 normal = sideNormal();
  outNormal      = encodeNormal(normal);
#if defined(MATERIAL_MAPS)
  outOrm = vec4(1,1,0,0);
#if (MESH_TYPE!=T_PFX)
  // The record bit distinguishes own materials even if their ORM equals the
  // defaults, or if the record only replaces albedo. Legacy pixels stay zero.
  outOrm.a = (bucket[bucketId].flags & BK_MATERIAL_MAPS)!=0 ? 1.0 : 0.0;
  const vec2 uv = shInp.uv * bucket[bucketId].uvScale;
  vec3 dpdx = maps.dpdx, dpdy = maps.dpdy;
  vec2 duvdx = maps.duvdx, duvdy = maps.duvdy;
#if defined(BINDLESS)
  nonuniformEXT uint tId = bucketId;
#else
  const uint tId = 0;
#endif
  if(maps.antitile) {
    const bool hasNormal = GBUF_HAS_NORMAL;
    const bool hasOrm = (bucket[bucketId].flags & BK_ORM)!=0;
    const float peak = max(maps.weights.x, max(maps.weights.y, maps.weights.z));
    const uint dominant = maps.weights.x==peak ? 0u : (maps.weights.y==peak ? 1u : 2u);
    vec2 slope = vec2(0);
    vec3 orm = vec3(0);
    if(peak>=0.7) {
      AntitileCell cell;
      if(dominant==0u)
        cell = maps.a;
      else if(dominant==1u)
        cell = maps.b;
      else
        cell = maps.c;
      if(hasNormal)
        slope = antitileSlope(tId, cell);
      if(hasOrm)
        orm = antitileOrm(tId, cell);
      } else {
      // Reach the single-cell result continuously before dropping its two
      // zero-weight fetches. Winner changes happen below the fade interval.
      vec3 winner = dominant==0u ? vec3(1,0,0) : (dominant==1u ? vec3(0,1,0) : vec3(0,0,1));
      vec3 weights = mix(maps.weights, winner, smoothstep(0.6,0.7,peak));
      if(hasNormal)
        slope = weights.x * antitileSlope(tId, maps.a) +
                weights.y * antitileSlope(tId, maps.b) +
                weights.z * antitileSlope(tId, maps.c);
      if(hasOrm)
        orm = weights.x * antitileOrm(tId, maps.a) +
              weights.y * antitileOrm(tId, maps.b) +
              weights.z * antitileOrm(tId, maps.c);
      }
    if(hasNormal)
      outNormal = encodeNormal(mappedNormal(normal, dpdx, dpdy, duvdx, duvdy,
                                           vec3(slope,1)));
    if(hasOrm)
      outOrm.rgb = orm;
    } else if(maps.proj.on) {
    projectionMaps(maps.proj, tId, outNormal, outOrm.rgb);
    } else {
    if(GBUF_HAS_NORMAL) {
      vec4 nm = textureGrad(sampler2D(textureNormal[tId], samplerMain), uv, duvdx*scene.mipGradScale, duvdy*scene.mipGradScale);
      outNormal = encodeNormal(mappedNormal(normal, dpdx, dpdy, duvdx, duvdy, nm));
      }
    if((bucket[bucketId].flags & BK_ORM)!=0)
      outOrm.rgb = textureGrad(sampler2D(textureOrm[tId], samplerMain), uv, duvdx*scene.mipGradScale, duvdy*scene.mipGradScale).rgb;
    }
  if((bucket[bucketId].flags & BK_HAIR)!=0) {
    // Hair cards. The strands run along v, the root at v=0, so the strand's direction on the surface is where v
    // grows: the cotangent frame's b, as in mappedNormal(). It goes into the G-buffer as an angle around the
    // normal, in the channel of metal, which hair has none of; the normal there is the one the light passes will
    // decode. r and g stay the hair map's shade and strand number
    const vec3 n  = normalize(shInp.normal);
    const vec3 py = cross(dpdy, n);
    const vec3 px = cross(n, dpdx);
    vec3 dir = py*duvdx.y + px*duvdy.y;
    // the cotangent frame turns over where the vertex normal looks away from the face the eye sees: a card that
    // stands off the hair's surface near its horizon
    if(dot(n, cross(dpdx, dpdy))<0.0)
      dir = -dir;
    if((bucket[bucketId].flags & BK_STRAND)!=0) {
      // A strand's ribbon. Its direction is the one along which uv.x, -1..1 across the ribbon, stays the same;
      // the ribbon turns the same way to every eye, so the sign holds. The normal carries the baked light in
      // its length (strandRibbon); the strand's number for the highlight comes from its tint
      dir          = dpdy*duvdx.x - dpdx*duvdy.x;
      outNormal    = encodeNormal(n);
      outOrm.r     = clamp(length(shInp.normal)*2.0 - 1.0, 0.0, 1.0);
      outOrm.g     = fract(floor(shInp.uv.y)*0.61803399);
      }
    const vec3 nq = decodeNormal(outNormal);
    dir -= nq*dot(nq, dir);
    if(dot(dir,dir)>1e-20) {
      outOrm.b     = encodeHairAngle(nq, dir);
      outOrm.a     = 1.0;
      outDiffuse.a = float(int(outDiffuse.a*255.0 + 0.5) | GBufHairBit)/255.0;
      } else {
      outOrm.b = 0.0; // a degenerate UV: plain Lambert, not a strand of unknown direction
      }
    }
  if((bucket[bucketId].flags & BK_EYE)!=0u) {
    // An eyeball (eye_brdf.glsl): the lids' shade comes in the length of the normal (vertex_process.glsl). It darkens
    // the albedo down to EyeLidAlbedo, as The Heretic's eyes do, and goes to the light passes in the channel of metal
    // (an eye has none). Without an ORM map the tear film's roughness is EyeRoughness. The roughness grows by how
    // fast the normal turns over the pixel (Kaplanyan and Tokuyoshi's specular antialiasing): a highlight of a pixel
    // or two on the cornea flickers under TAA as the head turns otherwise
    const float EyeLidAlbedo  = 0.65;
    const float EyeRoughness  = 0.08;
    const float EyeIrisDepth  = 0.5;          // cm at b = 1 (eye_cornea.py, DEPTH_MAX_CM)
    const float EyeEta        = 1.0/1.336;    // air to the aqueous humour (the tear film and the cornea add little)
    const float lid = clamp(length(shInp.normal)*2.0 - 1.0, 0.0, 1.0);
    const vec3  n   = normalize(shInp.normal);
    const vec3  dn  = dFdx(n), dm = dFdy(n);
    const float kernel = min(0.5*(dot(dn,dn) + dot(dm,dm)), 0.18);
    const float r0  = (bucket[bucketId].flags & BK_ORM)!=0 ? outOrm.g : EyeRoughness;
    const float a2  = clamp(r0*r0*r0*r0 + kernel, 0.0, 1.0);
    // The iris in its depth under the cornea (eye-shader.md, "Способ" 5; Jimenez 2012): the ORM's b is how deep the
    // iris lies under this point of the dome (scripts/content/npc/eye_cornea.py), 0 off the iris and in older maps. The
    // eye sees it along the ray the cornea bends, so the colour comes from where that ray meets the iris: the map is
    // read that far along the ray's run over the surface. The run goes into the map by the surface gradients of u
    // and v (the cotangent frame of mappedNormal): the two eyes share the map mirrored, the gradients carry the sign
    const float depth = (bucket[bucketId].flags & BK_ORM)!=0 ? outOrm.b*EyeIrisDepth : 0.0;
    // The limit: a ray that comes in through the cornea bends to at most 48.5 degrees off the normal, its run over the
    // surface is at most 1.13 of the depth. Where the interpolated normal looks aside or away from the eye (the dome's
    // edge under a lid, a grazing look at the limbus) the bent ray has no meaning: the shift fades out by the cosine
    // of the view to the normal, 0.25 down to 0
    const vec3  view = normalize(scene.camPos - shInp.pos);
    const float noV  = dot(n, view);
    if(depth>0.0 && noV>0.0) {
      const vec3  ray  = refract(-view, n, EyeEta);
      const vec3  run  = ray * (depth/dot(n, -ray)) * smoothstep(0.0, 0.25, noV);
      const float det  = dot(n, cross(dpdx, dpdy));
      if(abs(det)>1e-20) {
        const vec3 gu = cross(dpdy, n)*duvdx.x + cross(n, dpdx)*duvdy.x;
        const vec3 gv = cross(dpdy, n)*duvdx.y + cross(n, dpdx)*duvdy.y;
        const vec2 shift = vec2(dot(gu, run), dot(gv, run))/det;
        vec3 iris = textureGrad(sampler2D(textureMain[tId], samplerMain), uv + shift,
                                duvdx*scene.mipGradScale, duvdy*scene.mipGradScale).rgb;
#if defined(MAT_COLOR)
        iris *= shInp.color.rgb;
#endif
        outDiffuse.rgb = iris;
        }
      }
    outOrm.g        = sqrt(sqrt(a2));
    outOrm.b        = lid;
    outOrm.a        = 1.0;
    outDiffuse.rgb *= mix(EyeLidAlbedo, 1.0, lid);
    outDiffuse.a    = float(int(outDiffuse.a*255.0 + 0.5) | GBufEyeBit)/255.0;
    }
  if((bucket[bucketId].flags & BK_FOLIAGE)!=0u) {
    // Leaves (foliage_light.glsl): the share of the sun a leaf lets through goes to the sun's pass in the channel
    // of metal, which a leaf has none of, under the foliage bit. With that half switched off (the share is 0) the
    // pixel is any own material's
    const float through = foliageTranslucency(bucket[bucketId].foliage);
    if(through>0.0) {
      outOrm.b     = through;
      outDiffuse.a = float(int(outDiffuse.a*255.0 + 0.5) | GBufFoliageBit)/255.0;
      }
    }
  if((bucket[bucketId].flags & BK_CROWN)!=0u) {
    // A tree's crown (crown_light.glsl): the shade of its depth goes to the light passes in the ORM alpha, under the
    // crown bit (common.glsl, gbufCrownShade); a material without its own maps has no such alpha and no crown
    const float openness = crownOpenness(shInp.normal);
    if((scene.viewFlags & VF_CROWN_MASK)!=0u) {
      outDiffuse.rgb = crownMask(openness, outOrm.b);
      }
    else if(outOrm.a>0.5) {
      outOrm.a     = gbufCrownShadeCode(crownShade(openness));
      outDiffuse.a = float(int(outDiffuse.a*255.0 + 0.5) | GBufCrownBit)/255.0;
      }
    }
  const float glow = bucket[bucketId].emissive;
  if(glow>0.0 && !maps.antitile && (bucket[bucketId].flags & BK_ORM)!=0) {
    // the ORM alpha marks the glowing texels (cracks of a burning log, the ember bed); they breathe slowly. Glowing
    // charcoal is black under its own light: a lamp must not paint the heat as orange wood (r5), so the albedo goes
    // dark by the share and the ambient pass adds the glow in the colour of its heat (emberColour, common.glsl)
    const float mask = textureGrad(sampler2D(textureOrm[tId], samplerMain), uv, duvdx*scene.mipGradScale, duvdy*scene.mipGradScale).a;
    if((bucket[bucketId].flags & BK_WINDOW)!=0) {
      // a window lit of an evening (window_glow.glsl): the candle behind it, by the hour and the window's own
      // numbers; the shutters and the frame keep their albedo
      // only the texels the mask marks ask for the window's numbers
      float light = 0.0;
      if(mask>0.004)
        light = windowLight(bucket[bucketId].foliage, uv, shInp.pos, duvdx, duvdy, dpdx, dpdy,
                            scene.dayHour, scene.tickCount32);
      const float share = clamp(glow*mask*light, 0.0, 1.0);
      if(share>0.0) {
        outOrm.a     = 1.0 - EmissiveOrmCode*share;
        outDiffuse.a = float(int(outDiffuse.a*255.0 + 0.5) | GBufWindowBit)/255.0;
        }
      } else {
      const float share = clamp(glow*mask*emberBreath(shInp.pos), 0.0, 1.0);
      outOrm.a = 1.0 - EmissiveOrmCode*share;
      outDiffuse.rgb *= 1.0 - share;
      }
    }
#endif
#endif
  // outNormal      = vec4(flatNormal()*0.5 + vec3(0.5), 1.0);
#if DEBUG_DRAW
  outDiffuse.rgb *= debugColors[debugId%debugColors.length()];
#endif
  }
#endif

#if defined(MAT_FOG)
// Translucent surfaces don't write depth, so the fog pass, drawn before them, fogs what lies behind.
// Here they take the fog of their own depth: in-scattered light (rgb) and transmittance (a).
vec4 fogOwnDepth() {
  if(scene.fogQuality==0 || scene.underWater!=0)
    return vec4(0,0,0,1);

  const vec2  uv = gl_FragCoord.xy*scene.screenResInv;
  const float dZ = linearDepth(gl_FragCoord.z, scene.clipInfo);
  const float d0 = linearDepth(dFogMin,        scene.clipInfo);
  const float d1 = linearDepth(dFogMax,        scene.clipInfo);
  const float d  = (dZ-d0)/(d1-d0);

  // as fog.frag: the scattering and the transmittance fade in from the camera over half the LUT's first slice
  const float near = min(d*float(textureSize(fogLut,0).z)*2.0, 1.0);
  vec4 val = textureLod(fogLut, vec3(uv,d), 0);
  if(scene.fogQuality==2) {
    // as fog.frag (VOLUMETRIC), without the shadow occlusion of single scattering.
    // Under GI the multiple scattering as fog.frag (FOG_SKY_VIS) lets it: by mix(the sun's bit, 1, the sky over the
    // camera) along the ray. The bits are those of the fog pass for this pixel (32 steps to the opaque surface behind);
    // their lit share stands in for the lit share of the scattering up to this surface (step-2-shade.md, «Дымка
    // прозрачного»). Exactly 1 without GI: the bits are not read
    const vec4 ms = textureLod(fogLutMs, vec3(uv,d), 0);
    float k = 1.0;
    if(scene.fogSkyVis<1.0) {
      const ivec2 occSize  = imageSize(fogOcclusion);
      const ivec2 occRatio = (scene.screenRes + occSize - 1)/occSize;
      const uint  bits     = imageLoad(fogOcclusion, min(ivec2(gl_FragCoord.xy)/occRatio, occSize-1)).r;
      const float lit      = float(bitCount(bits))/32.0;
      k = scene.fogSkyVis + (1.0-scene.fogSkyVis)*lit;
      }
    val = vec4(val.rgb + ms.rgb*k, ms.a);
    }
  return vec4(val.rgb*near*scene.GSunIntensity*scene.exposure, mix(1.0, val.a, near));
  }
#endif

#if defined(SOFT_PARTICLE)
// A sprite fades over the last cm before the opaque scene behind it (a flame against a pot, a log, the ground)
// and next to the camera, so no straight seam shows where its quad cuts through geometry.
float softParticle() {
  const float behind = linearDepth(texelFetch(gbufferDepth, ivec2(gl_FragCoord.xy), 0).r, scene.clipInfo);
  const float own    = linearDepth(gl_FragCoord.z, scene.clipInfo);
#if (MESH_TYPE==T_PFX)
  const float fadeDepth = max(pushPfx.softDepth, 1.0);
#else
  const float fadeDepth = SoftParticleDepth;
#endif
  const float touch  = clamp((behind-own)/fadeDepth, 0.0, 1.0);
  const float near   = clamp((own-SoftParticleNear.x)/(SoftParticleNear.y-SoftParticleNear.x), 0.0, 1.0);
  return touch*touch*(3.0-2.0*touch) * near;
  }
#endif

#if defined(TAA_REACTIVE) && !defined(GHOST)
// the material's weight: particles by their effect, meshes by a texture animation (Material::taaReactive)
float reactiveWeight() {
#if (MESH_TYPE==T_PFX)
  return pushPfx.reactive;
#else
  return bucket[bucketId].reactive;
#endif
  }
#endif

#if defined(FORWARD)
void mainForward(vec4 t) {
  vec3  color = t.rgb;
  float alpha = t.a;

#if defined(ATEST)
  alpha = (alpha-0.5)*2.0;
#endif

  const vec3 albedo = textureAlbedo(color.rgb);
#if (MESH_TYPE==T_PFX) && defined(MATERIAL_MAPS)
  vec3 posL, negL;
  if(shInp.flip.z>=0.0) {
    const float bl  = shInp.flip.z;
    const vec4  n0r = texture(sampler2D(textureNormal[0], samplerMain), shInp.uv,      scene.mipBias);
    const vec4  o0r = texture(sampler2D(textureOrm[0],    samplerMain), shInp.uv,      scene.mipBias);
    const vec4  n1r = texture(sampler2D(textureNormal[0], samplerMain), shInp.flip.xy, scene.mipBias);
    const vec4  o1r = texture(sampler2D(textureOrm[0],    samplerMain), shInp.flip.xy, scene.mipBias);
    const vec2  mv0 = (vec2(n0r.a, o0r.a) * 2.0 - 1.0) * (8.0 / 1024.0);
    const vec2  mv1 = (vec2(n1r.a, o1r.a) * 2.0 - 1.0) * (8.0 / 1024.0);
    const vec2  u0  = shInp.uv - mv0 * bl;
    const vec2  u1  = shInp.flip.xy + mv1 * (1.0 - bl);
    posL = mix(texture(sampler2D(textureNormal[0], samplerMain), u0, scene.mipBias).rgb,
               texture(sampler2D(textureNormal[0], samplerMain), u1, scene.mipBias).rgb, bl);
    negL = mix(texture(sampler2D(textureOrm[0],    samplerMain), u0, scene.mipBias).rgb,
               texture(sampler2D(textureOrm[0],    samplerMain), u1, scene.mipBias).rgb, bl);
    } else {
    posL = texture(sampler2D(textureNormal[0], samplerMain), shInp.uv, scene.mipBias).rgb;
    negL = texture(sampler2D(textureOrm[0],    samplerMain), shInp.uv, scene.mipBias).rgb;
    }
  color = albedo * diffuseLight6Way(posL, negL) * scene.exposure;
#else
  color = albedo * diffuseLight(alpha) * scene.exposure;
#endif
#if (MESH_TYPE==T_PFX)
  // smoke and steam lit by the fires next to them, as light.frag lights a surface
  color += albedo * shInp.pointLight * max(1.0, scene.exposure) * Fd_Lambert * 0.25;
#endif

  const vec4 fog = fogOwnDepth();
  color = color*fog.a + fog.rgb;

#if defined(SOFT_PARTICLE)
  alpha *= softParticle();
#endif
  outColor = vec4(color,alpha);
#if defined(TAA_REACTIVE)
  // SrcAlpha, 1-SrcAlpha: mask = w*a + mask*(1-a), the opacity of the reactive; a still surface in front hides it
  outReactive = vec4(reactiveWeight(), 0, 0, alpha);
#endif
  }
#endif

#if defined(EMISSIVE)
void mainEmissive(vec4 t) {
  vec3 color = textureEmmisive(t.rgb);
#if (MESH_TYPE==T_PFX) && !defined(MULTIPLY)
  // A flame keeps its own luminance, so it reads brighter than the scene as the exposure rises at dusk and at
  // night; the factor leaves it as it was under the noon sun (EmissiveSunRatio, common.glsl). The exposure does
  // not see the fire itself, and the night's is hundreds of times the noon's: the gain stops at EmissiveMaxGain,
  // as an eye that adapts to the fire it looks at.
  float gain = min(EmissiveSunRatio * scene.GSunIntensity * scene.exposure, EmissiveMaxGain);
#if defined(TAA_REACTIVE)
  // particles.d "hdr": the tone curve works by channel, so a gain over the whole sprite turns the orange of a
  // flame into a flat yellow. The dim texels (its edges) take only the share hdrEdge of the gain and keep their
  // hue; the bright ones (its core) take all of it and go to white. At noon the gain is 1 and nothing changes.
  if(pushPfx.hdrInvRange>0.0) {
    const float peak = max(color.r, max(color.g, color.b));
    const float k    = clamp((peak-pushPfx.hdrFrom)*pushPfx.hdrInvRange, 0.0, 1.0);
    gain = 1.0 + (gain-1.0)*mix(pushPfx.hdrEdge, 1.0, k*k*(3.0-2.0*k));
    }
#endif
  color *= gain;
#endif
#if defined(MAT_FOG)
  color *= fogOwnDepth().a;
#endif
  float alpha = t.a;
#if defined(SOFT_PARTICLE)
  alpha *= softParticle();  // additive with SrcAlpha: the alpha weighs the added light
#endif
  outColor = vec4(color,alpha);
#if defined(TAA_REACTIVE)
  // SrcAlpha, One: mask += w*e*a, the added light in shares of Lref (on screen, after the exposure)
  const float e = clamp(dot(color, vec3(0.25, 0.5, 0.25))*scene.reactiveLrefInv, 0.0, 1.0);
  outReactive = vec4(reactiveWeight()*e, 0, 0, alpha);
#endif
  }
#endif

#if defined(GHOST) && (MESH_TYPE==T_PFX)
// The shimmer of hot air over a fire (particles.d "haze"). The sprite has no colour: it shows the finished frame
// behind it (sceneColor is the copy Renderer::drawHaze makes after everything translucent) shifted by a noise that
// rises and changes. The shift is in cm of the world at the sprite's distance, so it shrinks with distance as the
// real one does; it fades to the sprite's rim and with the particle's alpha. A sample that would land on something
// in front of the sprite (a man before the fire) is not shifted, or his outline would smear into the air.
float hazeHash(vec3 p) {
  p = fract(p*vec3(0.1031, 0.1030, 0.0973));
  p += dot(p, p.yxz + 33.33);
  return fract((p.x + p.y)*p.z);
  }

float hazeNoise(vec3 p) {
  const vec3 i = floor(p);
  vec3       f = fract(p);
  f = f*f*(3.0-2.0*f);
  const float a = mix(mix(hazeHash(i),               hazeHash(i+vec3(1,0,0)), f.x),
                      mix(hazeHash(i+vec3(0,1,0)),   hazeHash(i+vec3(1,1,0)), f.x), f.y);
  const float b = mix(mix(hazeHash(i+vec3(0,0,1)),   hazeHash(i+vec3(1,0,1)), f.x),
                      mix(hazeHash(i+vec3(0,1,1)),   hazeHash(i+vec3(1,1,1)), f.x), f.y);
  return mix(a, b, f.z);
  }

void mainGhost(vec4 t) {
  const vec2  uv   = gl_FragCoord.xy*scene.screenResInv;
  const vec2  c    = shInp.uv*2.0 - vec2(1.0);
  const float rim  = clamp(1.0 - dot(c,c), 0.0, 1.0);
  const float k    = rim*rim*shInp.color.a;

  const float own  = linearDepth(gl_FragCoord.z, scene.clipInfo);
  vec4        wpos = scene.viewProjectInv*vec4(uv*2.0-vec2(1.0), gl_FragCoord.z, 1.0);
  wpos.xyz /= wpos.w;

  // hot air rises at about 1 m/s and its cells live for a fraction of a second
  const float time = float(scene.tickCount32 % 1000000u)*0.001;
  vec3        q    = wpos.xyz*pushPfx.hdrInvRange;
  q.y -= time*100.0*pushPfx.hdrInvRange;
  const vec3  morph = vec3(0.0, 0.0, time*1.7);
  // two octaves; the shift is mostly sideways, as of rising streams
  vec2 n = vec2(hazeNoise(q + morph), hazeNoise(q.zyx + vec3(17.3, 5.1, 9.7) - morph)) - vec2(0.5);
  n     += (vec2(hazeNoise(q*2.3 - morph), hazeNoise(q.zyx*2.3 + vec3(3.1, 11.9, 1.3) + morph)) - vec2(0.5))*0.5;
  n     *= vec2(1.0, 0.6);

  // cm of the world to the screen by the size of a pixel at the sprite
  const float cmPerPx = max(length(dFdx(wpos.xyz)), 1e-3);
  vec2 shift = n*(2.0*k*pushPfx.hdrFrom/cmPerPx)*scene.screenResInv;
  const float behind = linearDepth(textureLod(gbufferDepth, uv+shift, 0).r, scene.clipInfo);
  if(behind<own)
    shift = vec2(0.0);

  outColor = vec4(textureLod(sceneColor, uv+shift, 0).rgb, 1.0);
#if defined(TAA_REACTIVE)
  // The frame under a haze changes every frame with no motion vector: the temporal resolve would average the shimmer
  // into a blur with a stipple, so the mask goes up with the shift. Blended over the mask of the flames and smoke
  // under it, which stays where the haze is weak
  outReactive = vec4(1.0, 0, 0, smoothstep(0.0, 0.25, k));
#endif
  }
#elif defined(GHOST)
void mainGhost(vec4 t) {
  vec3  color  = textureAlbedo(t.rgb) * 5.0;
  vec3  normal = normalize(shInp.normal);

  normal = (scene.viewProject*vec4(normal,0.0)).xyz;

  vec2  fragCoord = (gl_FragCoord.xy*scene.screenResInv)*2.0-vec2(1.0);
  fragCoord += normal.xy * 0.01;

  vec4 back = textureLod(sceneColor, (fragCoord*0.5+0.5), 0);

  // sceneColor is stashed after the fog pass, so back.rgb already carries full-ray distance fog.
  const vec4 fog    = fogOwnDepth();
  const vec3 tinted = mix(back.rgb * color, back.rgb, vec3(0.6));
  outColor = vec4(back.rgb + (tinted - back.rgb) * fog.a, t.a);
#if defined(TAA_REACTIVE)
  outReactive = vec4(0); // no blending: the refracted scene behind is not reactive
#endif
  }
#endif

#if defined(WATER)
vec4 underWaterColorDepth(vec3 normal) {
  const vec2  fragCoord = (gl_FragCoord.xy*scene.screenResInv)*2.0-vec2(1.0);
  const float ior       = IorWater;
  //return vec4(0);

  const vec3  camPos = scene.camPos;
  const vec3  view   = normalize(shInp.pos - camPos);
  const vec3  refr   = refract(view, normal, ior);

  vec3        back   = texelFetch(sceneColor,   ivec2(gl_FragCoord.xy), 0).rgb;
  const float depth  = texelFetch(gbufferDepth, ivec2(gl_FragCoord.xy), 0).r;

  const float ground = unproject(depth);
  const float water  = unproject(gl_FragCoord.z);
  float       dist   = (ground-water);

  const vec2 p2 = (gl_FragCoord.xy*scene.screenResInv) + normal.xz * min(dist*0.01,1.0) * 0.1;

  float depth2 = textureLod(gbufferDepth, p2, 0).r;
  if(depth2>gl_FragCoord.z) {
    back   = textureLod(sceneColor, p2, 0).rgb;
    const float ground2 = unproject(depth2);
    dist = (ground2-water);
    } else {
    depth2 = depth;
    }

  vec4 fragPos1 = scene.viewProjectInv*vec4(fragCoord,depth2,1.0);
  fragPos1.xyz /= fragPos1.w;

  //return vec4(back,length(fragPos1.xyz - fragPos0.xyz));
  return vec4(back,length(fragPos1.xyz - shInp.pos.xyz));
  }

vec3 waterScatter(vec3 back, vec3 normal, float len, vec3 absorption, float absorptionDepthCm) {
  vec3  transmittance = waterAbsorptionTransmittance(len, absorption, absorptionDepthCm);
  // note: less sun light and less obsevable light
  transmittance = transmittance*transmittance;

  const float f       = fresnel(scene.sunDir,normal,IorWater);
  const vec3  scatter = f * scene.sunColor * (1-exp(-len/20000.0)) * max(scene.sunDir.y, 0);
  return (back + scatter*scene.exposure)*transmittance;
  }

vec4 waterShading(vec4 t, const vec3 normal, vec3 absorption, float absorptionDepthCm) {
  const bool underWater = (scene.underWater!=0);

  const float ior = underWater ? IorAir : IorWater;

  vec4 camPos = scene.viewProjectInv*vec4(0,0,0,1.0);
  camPos.xyz /= camPos.w;

  const vec3  view   = normalize(shInp.pos - camPos.xyz);
  const vec3  refr   = refract(view, normal, ior);
        vec3  refl   = reflect(view, normal);

  const float f      = fresnel(refl,normal,ior);

  if(underWater) {
    vec3 back = texelFetch(sceneColor, ivec2(gl_FragCoord.xy), 0).rgb;
    return vec4(back.rgb * (1.0-f),1);
    }

  const vec4 back  = underWaterColorDepth(normal);
  const vec3 color = waterScatter(back.rgb, normal, back.a, absorption, absorptionDepthCm) * (1.0-f);
  // color = waterColor(color,normal) * WaterAlbedo ;
  return vec4(color,1);
  }

void mainWater(vec4 t) {
  const float waveMaxAmplitude = bucket[bucketId].waveMaxAmplitude;
  const float turbidity        = bucket[bucketId].turbidity;
  const float turbidityDepth   = bucket[bucketId].turbidityDepth;
  const uint  waterId          = bucket[bucketId].waterId;
  // Water in a pot (it has a turbidity) ripples at the pot's scale: the sea's waves, 25 times smaller and slower.
  const float rippleScale      = turbidity>0.0 ? 25.0 : 1.0;

  const vec3  lx = dFdx(shInp.pos), ly = dFdy(shInp.pos);
  const float minLength = max(length(lx),length(ly));

  const vec3  macroN = normalize(shInp.normal);
  vec3  surfNormal        = macroN;
  vec3  absorption        = vec3(4.0, 2.0, 1.0);
  float absorptionDepthCm = 5000.0;
  float roughness         = turbidity>0.0 ? PotWaterRoughness : WaterRoughness;
  float flowFoam          = 0.0;
  float rawFlowFoam       = 0.0;
  float bowlEdge          = 0.0;
  float scatterK          = 0.0;

  if(waterId!=0u) {
    const WaterParams wp = waterParams[waterId];
    absorption        = vec3(wp.absorptionR, wp.absorptionG, wp.absorptionB);
    absorptionDepthCm = wp.absorptionDepthCm;
    roughness         = wp.roughness;
    scatterK          = wp.foamScatter;

    // Bypass amplitudeMin = 10 cm when WaterParams drives waveScale (0 keeps streams/calm pools flat).
    const float baseAmp = waveMaxAmplitude>0.0 ? waveMaxAmplitude * 0.5 : 18.0;
    const float amp     = wp.waveScale * baseAmp;
    if(amp>0.001) {
      Wave wx = wave(shInp.pos*rippleScale, minLength*rippleScale, waveIterationsHigh, amp);
      // Reorient wx.normal (relative to +Y) onto macroN so 3D boil dome & radial wave slopes are preserved.
      const float mSign = macroN.y<0.0 ? -1.0 : 1.0;
      const vec3  mN    = macroN * mSign;
      const vec3  tRnm  = vec3(mN.xz, mN.y + 1.0);
      const vec3  uRnm  = vec3(-wx.normal.xz, wx.normal.y);
      const vec3  rRnm  = tRnm * (dot(tRnm, uRnm) / max(tRnm.z, 1e-4)) - uRnm;
      surfNormal = normalize(vec3(rRnm.x, rRnm.z, rRnm.y)) * mSign;
      }
#if defined(MATERIAL_MAPS)
    const vec2 detailUv = shInp.uv * wp.detailUvScale;
    const vec2 duvdx    = dFdx(detailUv);
    const vec2 duvdy    = dFdy(detailUv);
#if defined(BINDLESS)
    nonuniformEXT uint tId = bucketId;
#else
    const uint tId = 0u;
#endif
    vec4 flow = vec4(0.5, 0.5, 0.0, 0.0);
    if((wp.flags & WF_HAS_FLOW)!=0u) {
      if(shInp.uv.x>=0.0 && shInp.uv.x<=1.0 && shInp.uv.y>=0.0 && shInp.uv.y<=1.0) {
        flow        = texture(sampler2D(textureOrm[tId], samplerMain), shInp.uv);
        rawFlowFoam = clamp(flow.b * wp.foamStrength, 0.0, 1.0);
        flowFoam    = rawFlowFoam;
        bowlEdge    = flow.a;
        if(wp.boilHeightCm>0.001 && bowlEdge>0.001) {
          const ivec2 flowSz = textureSize(sampler2D(textureOrm[tId], samplerMain), 0);
          const vec2  uvDx   = dFdx(shInp.uv);
          const vec2  uvDy   = dFdy(shInp.uv);
          const float uvDet  = dot(macroN, cross(lx, ly));
          if(flowSz.x>=4 && flowSz.y>=4 && abs(uvDet)>1e-20) {
            const float tBoil = float(scene.tickCount32 % 1000000u) * 0.001;
            const float hPx   = waterBoilUvHeight(textureLodOffset(sampler2D(textureOrm[tId], samplerMain), shInp.uv, 0.0, ivec2( 1,  0)), wp.boilHeightCm, tBoil);
            const float hMx   = waterBoilUvHeight(textureLodOffset(sampler2D(textureOrm[tId], samplerMain), shInp.uv, 0.0, ivec2(-1,  0)), wp.boilHeightCm, tBoil);
            const float hPy   = waterBoilUvHeight(textureLodOffset(sampler2D(textureOrm[tId], samplerMain), shInp.uv, 0.0, ivec2( 0,  1)), wp.boilHeightCm, tBoil);
            const float hMy   = waterBoilUvHeight(textureLodOffset(sampler2D(textureOrm[tId], samplerMain), shInp.uv, 0.0, ivec2( 0, -1)), wp.boilHeightCm, tBoil);
            const float dhdu  = (hPx - hMx) * 0.5 * float(flowSz.x);
            const float dhdv  = (hPy - hMy) * 0.5 * float(flowSz.y);
            const vec3  gu    = cross(ly, macroN) * uvDx.x + cross(macroN, lx) * uvDy.x;
            const vec3  gv    = cross(ly, macroN) * uvDx.y + cross(macroN, lx) * uvDy.y;
            vec3 gradH = (gu * dhdu + gv * dhdv) / uvDet;
            const float gLen  = length(gradH);
            if(gLen>1.2)
              gradH *= 1.2 / gLen;
            surfNormal = normalize(surfNormal - gradH);
            }
          }
        }
      }
    if((wp.flags & WF_HAS_NORMAL)!=0u || (wp.flags & WF_HAS_FLOW)!=0u) {
      vec2 uv0, uv1;
      float blend;
      const vec2 flowVel = flow.rg * 2.0 - 1.0;
      const float phaseNoise = interleavedGradientNoise(floor(shInp.pos.xz * 0.02)) * 0.25;
      waterDualPhase(detailUv, flowVel, wp.flowSpeed, wp.flowDistort, phaseNoise, uv0, uv1, blend);
      if((wp.flags & WF_HAS_NORMAL)!=0u) {
        const vec4 nm0 = textureGrad(sampler2D(textureNormal[tId], samplerMain), uv0, duvdx*scene.mipGradScale, duvdy*scene.mipGradScale);
        const vec4 nm1 = textureGrad(sampler2D(textureNormal[tId], samplerMain), uv1, duvdx*scene.mipGradScale, duvdy*scene.mipGradScale);
        const vec2 xy0 = nm0.ag * 2.0 - 1.0;
        const vec2 xy1 = nm1.ag * 2.0 - 1.0;
        const float normalWt = (wp.flags & WF_HAS_FLOW)!=0u ? bowlEdge : 1.0;
        vec2 xy = mix(xy0, xy1, blend) * normalWt;
        // Outward-propagating plunge-pool ripples driven by ST-FLIP flow direction & core distance (works for 1..N streams)
        if((wp.flags & WF_HAS_FLOW)!=0u && bowlEdge>0.01) {
          const float fLen = length(flowVel);
          if(fLen>0.04) {
            const vec2  outDir   = flowVel / fLen;
            const float distCore = 1.0 - bowlEdge;
            const float tRip     = float(scene.tickCount32 % 1000000u) * 0.001;
            const float phaseJit = dot(xy0 + xy1, vec2(0.85, -0.75));
            const float ring     = (cos(distCore * 38.0 - tRip * 7.6 + phaseJit) * 0.62 +
                                    cos(distCore * 74.0 - tRip * 11.8 - phaseJit * 0.7) * 0.38);
            const float ringEnv  = smoothstep(0.02, 0.20, bowlEdge) * smoothstep(0.02, 0.16, distCore) * (1.0 - rawFlowFoam * 0.50);
            xy += outDir * (ring * 0.28 * ringEnv);
            }
          }
        const vec3 tn = vec3(xy, sqrt(max(0.05, 1.0 - min(dot(xy, xy), 0.95))));
        surfNormal = mappedNormal(surfNormal, lx, ly, duvdx, duvdy, tn);
        }
      if(rawFlowFoam>0.001) {
        // Two-octave lacy Voronoi foam breakup: solid frothy boil at core, crisp lace web & drifting wisps outward.
        const vec3 fa0 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv0, duvdx*scene.mipGradScale, duvdy*scene.mipGradScale).rgb;
        const vec3 fa1 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv1, duvdx*scene.mipGradScale, duvdy*scene.mipGradScale).rgb;
        const vec3 fb0 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv0 * 2.35, duvdx*2.35*scene.mipGradScale, duvdy*2.35*scene.mipGradScale).rgb;
        const vec3 fb1 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv1 * 2.35, duvdx*2.35*scene.mipGradScale, duvdy*2.35*scene.mipGradScale).rgb;
        const float lace = mix(fa0.r, fa1.r, blend);
        const float fine = mix(fb0.g, fb1.g, blend);
        const float pat  = lace * 0.72 + fine * 0.28;
        const float lo   = clamp(0.66 - rawFlowFoam * 0.64, 0.0, 0.74);
        const float hi   = clamp(lo + 0.20, 0.05, 0.98);
        const float boilTex = clamp(pat * 0.72 + fine * 0.45, 0.0, 1.0);
        const float core    = smoothstep(0.58, 0.94, rawFlowFoam) * smoothstep(0.14, 0.72, boilTex) * 0.90;
        flowFoam = clamp(max(smoothstep(lo, hi, pat) * smoothstep(0.02, 0.20, rawFlowFoam), core), 0.0, 1.0);
        }
      }
#endif
    } else {
    Wave wx = wave(shInp.pos*rippleScale, minLength*rippleScale, waveIterationsHigh, waveAmplitude(waveMaxAmplitude));
    surfNormal = wx.normal;
    }

  if(gl_FrontFacing) {
    // BROKEN: water mesh is two sided
    surfNormal = -surfNormal;
    }

  outColor = waterShading(t, surfNormal, absorption, absorptionDepthCm);
  const float shadow = scene.underWater==0 ? sunShadow(shInp.pos, normalize(shInp.normal)) : 0.0;
  if(turbidity>0.0) {
    // Water in a pot clouded with ash and fat, or a stew: the material's colour, lit like a surface, over the clear water.
    // With a depth (cm) the cloud thickens with the liquid it is seen through (Beer-Lambert): a stew is clearer at the wall.
    float cloud = turbidity;
    if(turbidityDepth>0.0)
      cloud *= 1.0 - exp(-underWaterColorDepth(surfNormal).a/turbidityDepth);
    const vec3  n      = normalize(shInp.normal);
    const vec3  sun    = scene.sunColor * clamp(dot(scene.sunDir,n), 0.0, 1.0) * shadow * Fd_Lambert; // as direct_light.frag
    const float nightW = computeNightWeight();
    const vec3  sky    = physicalSkyFill(sampleSkyIrradiance(n), nightW) * 0.8;
    const vec3  amb    = scene.ambient + mix((n.y*0.25+0.75) * NightAmbient * Fd_Lambert, physicalNightFill(n, nightW), nightW);
    outColor.rgb = mix(outColor.rgb, textureAlbedo(t.rgb) * (sun + amb + sky) * scene.exposure, cloud);
    }
  if(rawFlowFoam>0.001 || flowFoam>0.001) {
    const vec3  n          = surfNormal.y<0.0 ? -surfNormal : surfNormal;
    const vec3  viewDir    = normalize(shInp.pos - scene.camPos);
    const float cosT       = dot(viewDir, scene.sunDir);
    const float mie        = 0.72 * henyeyGreenstein(cosT, 0.65) + 0.28 * henyeyGreenstein(cosT, -0.35);
    const float nightW     = computeNightWeight();
    const float wrapSun    = clamp(dot(scene.sunDir, n) * 0.5 + 0.5, 0.0, 1.0);
    const float foamShadow = mix(shadow, max(shadow, 0.28 + 0.14 * wrapSun),
                                 smoothstep(0.20, 0.88, flowFoam) * scatterK);
    const float subShadow  = mix(shadow, max(shadow, 0.24),
                                 smoothstep(0.10, 0.70, rawFlowFoam) * scatterK);
    const vec3  sunFoam    = scene.sunColor * (clamp(dot(scene.sunDir, n), 0.0, 1.0) * Fd_Lambert + mie * 0.35) * foamShadow;
    const vec3  sunSub     = scene.sunColor * (clamp(dot(scene.sunDir, n), 0.0, 1.0) * Fd_Lambert + mie * 0.35) * subShadow;
    const vec3  skyIrr     = physicalSkyFill(mix(sampleSkyIrradiance(n), sampleSkyIrradiance(vec3(0.0, 1.0, 0.0)), 0.35), nightW);
    const vec3  amb        = scene.ambient + physicalNightFill(n, nightW);
    const vec3  incFoam    = (sunFoam + amb + skyIrr * 0.85) * scene.exposure;
    const vec3  incSub     = (sunSub  + amb + skyIrr * 0.85) * scene.exposure;
    // Underwater entrained bubbles give a cool turquoise aeration glow around the plunge boil before surface lace.
    const float bubbleGlow = smoothstep(0.05, 0.60, rawFlowFoam) * 0.56;
    const vec3  aerateCol  = vec3(0.14, 0.42, 0.46) * incSub;
    outColor.rgb = mix(outColor.rgb, aerateCol, bubbleGlow);
    if(flowFoam>0.001) {
      const vec3 bounceTint = mix(vec3(0.42, 0.64, 0.78), vec3(0.90, 0.94, 0.98), foamShadow);
      const vec3 foamAlbedo = mix(vec3(0.88, 0.93, 0.96), bounceTint, scatterK);
      const vec3 foamColor  = foamAlbedo * incFoam;
      outColor.rgb = mix(outColor.rgb, foamColor, flowFoam * 0.92);
      }
    }
  if(scene.underWater==0) {
    // Sun glint: the sun reflected by the rippled surface, not in shadow (water_reflection.frag adds only the sky).
    // A sharp GGX lobe over the sun's irradiance: in life it is the brightest thing on the water.
    const vec3 view = normalize(scene.camPos - shInp.pos);
    const vec3 n    = surfNormal.y<0.0 ? -surfNormal : surfNormal;
    const vec3 spec = materialSpecular(n, view, scene.sunDir, vec3(WaterF0), roughness);
    outColor.rgb += spec * scene.sunColor * max(dot(n, scene.sunDir), 0.0) * shadow * scene.exposure * (1.0 - flowFoam*0.7);
    }
  outDiffuse.rgb = t.rgb;
  outDiffuse.a   = encodeHintBits();
  outNormal      = encodeNormal(surfNormal);
  }
#endif

#if defined(WATERFALL)
// Post-fog translucent waterfall pass (reports/engine/2026-12-waterfall-st-flip & xardas-waterfall):
// dual-layer gravity-stretched scrolling + dynamic lateral edge erosion + DXT5nm normals +
// post-water depth intersection fade + skyIrradiance/Mie/SSS + single-pass surface fog + TAA reactive mask.
void mainWaterfall(vec4 t) {
  const WaterParams wp = waterParams[bucket[bucketId].waterId];
  const vec3 dpdx = dFdx(shInp.pos);
  const vec3 dpdy = dFdy(shInp.pos);
  const vec3 view = normalize(scene.camPos - shInp.pos);

  vec3 surfN = normalize(shInp.normal);
  if(dot(surfN, view)<0.0)
    surfN = -surfN;

#if defined(BINDLESS)
  nonuniformEXT uint tId = bucketId;
#else
  const uint tId = 0u;
#endif

#if defined(MATERIAL_MAPS)
  const bool  hasFlow  = (wp.flags & WF_HAS_FLOW)!=0u;
#else
  const bool  hasFlow  = false;
#endif
  // Per-strand UV decoding (v.uv.x = strandId + clamp(localU, 0.002, 0.998)) gated on WF_HAS_FLOW
  // so legacy wrapping waterfalls keep continuous UVs across integer boundaries.
  const float strandId = hasFlow ? floor(shInp.uv.x) : 0.0;
  const float localU   = hasFlow ? (shInp.uv.x - strandId) : shInp.uv.x;
  const float uOff     = hasFlow ? fract(strandId * 0.381966) : 0.0;

  // Physically proportional 360-degree seamless UV tiling on volumetric 3D water columns:
  // Integer horizontal wrap around the full 360 deg perimeter matches vertical texel density 1:1.3
  // on both front and oblique views with zero seam!
  const float fallT   = clamp(shInp.uv.y, 0.0, 1.0);
  const float uTileA  = max(2.0, floor(wp.detailUvScale * 2.85 + 0.5));
  const float uTileB  = max(3.0, floor(wp.detailUvScale * 4.20 + 0.5));
  const vec2  uvBaseA = vec2((localU + uOff) * uTileA,        (shInp.uv.y / (1.0 + 0.20 * fallT)) * wp.detailUvScale * 3.45);
  const vec2  uvBaseB = vec2((localU + uOff + 0.37) * uTileB, (shInp.uv.y / (1.0 + 0.48 * fallT)) * wp.detailUvScale * 5.10);
  const vec2  duvdxA  = dFdx(uvBaseA);
  const vec2  duvdyA  = dFdy(uvBaseA);
  const vec2  duvdxB  = dFdx(uvBaseB);
  const vec2  duvdyB  = dFdy(uvBaseB);

  vec2  flowVel  = vec2(0.0, 1.0);
  float flowFoam = clamp(dot(t.rgb, vec3(0.3, 0.59, 0.11)) * wp.foamStrength, 0.0, 1.0);
  float flowEdge = 1.0;

#if defined(MATERIAL_MAPS)
  if(hasFlow) {
    const vec4 flow = textureGrad(sampler2D(textureOrm[tId], samplerMain),
                                  vec2(localU, shInp.uv.y), dFdx(shInp.uv), dFdy(shInp.uv));
    flowVel = flow.rg * 2.0 - 1.0;
    if(dot(flowVel, flowVel)<1e-4)
      flowVel = vec2(0.0, 1.0);
    flowFoam = clamp(flow.b * wp.foamStrength, 0.0, 1.0);
    flowEdge = flow.a;
    }
#endif

  vec2 curlOffA = vec2(0.0);
  vec2 curlOffB = vec2(0.0);
  if(wp.curlWarp>0.001) {
    const float tSec     = float(scene.tickCount32 % 1000000u) * 0.001;
    const float warpGain = wp.curlWarp * smoothstep(0.05, 0.75, fallT);
    const float spdW     = max(wp.flowSpeed, 0.35);

    // 2pi-periodic long-wavelength organic fluid S-bends around closed 360-degree columns (zero seam!)
    const float angA     = (localU + uOff) * 6.2831853;
    const float yWarpA   = shInp.uv.y * 2.4 - tSec * spdW * 0.45;
    const vec2  curlA1   = vec2(
      sin(yWarpA * 1.7 + cos(angA + tSec * 0.55)),
      cos(angA - sin(yWarpA * 1.4 - tSec * 0.42)) * 0.55
    );
    const vec2  curlA2   = vec2(
      sin(yWarpA * 3.1 + cos(angA * 2.0 - tSec * 0.85)),
      cos(angA * 2.0 - sin(yWarpA * 2.7 + tSec * 0.70)) * 0.55
    ) * 0.35;
    curlOffA = (curlA1 + curlA2) * (warpGain * 0.22);

    const float angB     = (localU + uOff + 0.37) * 6.2831853;
    const float yWarpB   = shInp.uv.y * 2.9 - tSec * spdW * 0.68;
    const vec2  curlB1   = vec2(
      sin(yWarpB * 1.8 - cos(angB - tSec * 0.70)),
      cos(angB + sin(yWarpB * 1.7 + tSec * 0.50)) * 0.55
    );
    const vec2  curlB2   = vec2(
      sin(yWarpB * 3.3 - cos(angB * 2.0 + tSec * 0.95)),
      cos(angB * 2.0 + sin(yWarpB * 3.0 - tSec * 0.80)) * 0.55
    ) * 0.35;
    curlOffB = (curlB1 + curlB2) * (warpGain * 0.26);
    }

  // 3-Layer Internal Parallax Thickness (Death Stranding / UE5 technique):
  // Project view ray into the local cotangent frame so fast outer foam streaks glide over
  // mid-body water clumps and a deeper recessed turbulent under-layer — real optical depth from all angles!
  vec2 parallaxOff = vec2(0.0);
  if(hasFlow) {
    const vec3 pN  = normalize(surfN);
    const vec3 py  = cross(dpdy, pN);
    const vec3 px  = cross(pN, dpdx);
    const vec3 tV  = py * duvdxA.x + px * duvdyA.x;
    const vec3 bV  = py * duvdxA.y + px * duvdyA.y;
    const float l2 = max(dot(tV, tV), dot(bV, bV));
    if(l2 > 1e-18) {
      const float invL  = inversesqrt(l2);
      const vec3  tDir  = tV * invL;
      const vec3  bDir  = bV * invL;
      const float vDotN = max(abs(dot(view, pN)), 0.34);
      parallaxOff = clamp(vec2(dot(view, tDir), dot(view, bDir)) / vDotN, vec2(-1.6), vec2(1.6));
      }
    }

  vec4  texA   = t;
  vec4  texB   = t;
  vec4  texD   = t;
  vec2  uv0A   = uvBaseA + curlOffA, uv1A = uv0A;
  vec2  uv0B   = uvBaseB + curlOffB + parallaxOff * 0.022, uv1B = uv0B;
  vec2  uv0D   = uvBaseA + curlOffA * 0.65 - parallaxOff * 0.095 + vec2(0.19, 0.43), uv1D = uv0D;
  float blendA = 0.0, blendB = 0.0, blendD = 0.0;

  if(wp.flowSpeed>0.001) {
    const float distort = max(wp.flowDistort, hasFlow ? 0.0 : 0.45);
    waterDualPhase(uvBaseA + curlOffA, flowVel, wp.flowSpeed * 0.70, distort, 0.0,  uv0A, uv1A, blendA);
    waterDualPhase(uvBaseB + curlOffB + parallaxOff * 0.022, flowVel, wp.flowSpeed * 1.25, distort, 0.31, uv0B, uv1B, blendB);
    waterDualPhase(uvBaseA + curlOffA * 0.65 - parallaxOff * 0.095 + vec2(0.19, 0.43), flowVel, wp.flowSpeed * 0.50, distort * 0.85, 0.63, uv0D, uv1D, blendD);
    const vec4 a0 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv0A, duvdxA*scene.mipGradScale, duvdyA*scene.mipGradScale);
    const vec4 a1 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv1A, duvdxA*scene.mipGradScale, duvdyA*scene.mipGradScale);
    const vec4 b0 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv0B, duvdxB*scene.mipGradScale, duvdyB*scene.mipGradScale);
    const vec4 b1 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv1B, duvdxB*scene.mipGradScale, duvdyB*scene.mipGradScale);
    const vec4 d0 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv0D, duvdxA*scene.mipGradScale, duvdyA*scene.mipGradScale);
    const vec4 d1 = textureGrad(sampler2D(textureMain[tId], samplerMain), uv1D, duvdxA*scene.mipGradScale, duvdyA*scene.mipGradScale);
    texA = mix(a0, a1, blendA);
    texB = mix(b0, b1, blendB);
    texD = mix(d0, d1, blendD);
    } else {
    const float tSec = float(scene.tickCount32 % 1000000u) * 0.001;
    texB = textureGrad(sampler2D(textureMain[tId], samplerMain),
                       uv0B - vec2(0.0, tSec * 0.55), duvdxB*scene.mipGradScale, duvdyB*scene.mipGradScale);
    texD = texA;
    }

#if defined(MATERIAL_MAPS)
  if((wp.flags & WF_HAS_NORMAL)!=0u) {
    if(wp.flowSpeed>0.001) {
      const vec4 nm0A = textureGrad(sampler2D(textureNormal[tId], samplerMain), uv0A, duvdxA*scene.mipGradScale, duvdyA*scene.mipGradScale);
      const vec4 nm1A = textureGrad(sampler2D(textureNormal[tId], samplerMain), uv1A, duvdxA*scene.mipGradScale, duvdyA*scene.mipGradScale);
      const vec4 nm0B = textureGrad(sampler2D(textureNormal[tId], samplerMain), uv0B, duvdxB*scene.mipGradScale, duvdyB*scene.mipGradScale);
      const vec4 nm1B = textureGrad(sampler2D(textureNormal[tId], samplerMain), uv1B, duvdxB*scene.mipGradScale, duvdyB*scene.mipGradScale);
      const vec2 xyA  = mix(nm0A.ag, nm1A.ag, blendA) * 2.0 - 1.0;
      const vec2 xyB  = mix(nm0B.ag, nm1B.ag, blendB) * 2.0 - 1.0;
      const vec2 xy   = xyA * 0.60 + xyB * 0.55;
      const vec3 tn   = vec3(xy, sqrt(max(0.05, 1.0 - min(dot(xy, xy), 0.95))));
      surfN = mappedNormal(surfN, dpdx, dpdy, duvdxA, duvdyA, tn);
      } else {
      const vec4 nm = textureGrad(sampler2D(textureNormal[tId], samplerMain), uv0A, duvdxA*scene.mipGradScale, duvdyA*scene.mipGradScale);
      surfN = mappedNormal(surfN, dpdx, dpdy, duvdxA, duvdyA, nm);
      }
    }
#endif

  const float lumaA     = dot(texA.rgb, vec3(0.299, 0.587, 0.114));
  const float lumaB     = dot(texB.rgb, vec3(0.299, 0.587, 0.114));
  const float lumaD     = dot(texD.rgb, vec3(0.299, 0.587, 0.114));
  // 3-layer volumetric billow synthesis: recessed cool deep volume (D) visible through gaps
  // between mid-body clumps (A) and fast sunlit surface streaks (B).
  const float billowA   = smoothstep(0.18, 0.88, lumaA);
  const float billowB   = smoothstep(0.22, 0.90, lumaB);
  const float billowD   = smoothstep(0.16, 0.86, lumaD);
  const float clumpSurf = clamp(billowA * 0.58 + billowB * 0.42 + billowA * billowB * 0.28, 0.0, 1.0);
  const float clump     = clamp(mix(billowD * 0.72, clumpSurf, smoothstep(0.10, 0.65, clumpSurf)), 0.0, 1.0);
  const float rawLuma   = mix(lumaD * 0.76, max(lumaA, lumaB), clumpSurf);
  // Subtle deep internal cool scatter in recessed troughs -> pure bright whitewater on raised surface clumps
  const vec3  deepCol   = vec3(0.50, 0.58, 0.65) * mix(0.84, 1.05, billowD);
  const vec3  surfCol   = vec3(0.97, 0.985, 1.00);
  const vec3  albedoTex = mix(deepCol, surfCol, smoothstep(0.16, 0.90, rawLuma));
  const float combAlpha = clamp(mix(max(texA.a, texD.a * 0.85), max(texA.a, texB.a), 0.55), 0.0, 1.0);

  // Post-water gbufferDepth intersection fade where the falling sheet meets rock or the plunge pool
  const vec2  screenUv  = gl_FragCoord.xy * scene.screenResInv;
  const float behind    = linearDepth(texelFetch(gbufferDepth, ivec2(gl_FragCoord.xy), 0).r, scene.clipInfo);
  const float own       = linearDepth(gl_FragCoord.z, scene.clipInfo);
  const float depthGap  = max(behind - own, 0.0);
  const float depthFade = wp.softEdgeCm>0.0 ? smoothstep(0.0, wp.softEdgeCm, depthGap) : 1.0;

  // Height-dependent 360-degree optical thickness & spray dispersion:
  // On closed 3D volumetric water columns, optical path length through the falling stream is proportional
  // to ndotv = |dot(view, geomN)| from EVERY camera azimuth (front, oblique 90 deg, or rear cave!).
  // Near the crest (dispT ~ 0) edges stay compact; near the ground (dispT -> 1) grazing halos widen into airy spray!
  const vec3  geomN     = normalize(shInp.normal);
  const float ndotv     = clamp(abs(dot(view, geomN)), 0.0, 1.0);
  const float dispT     = smoothstep(0.08, 0.95, fallT);
  const float coreWt    = hasFlow ? smoothstep(mix(0.18, 0.30, dispT), mix(0.68, 0.90, dispT), ndotv) : 1.0;
  const float sprayMask = clamp(billowB * 0.62 + clump * 0.38, 0.0, 1.0);
  const float grazeLo   = mix(0.08, 0.22, dispT);
  const float grazeHi   = mix(0.42, 0.86, dispT);
  const float grazeBase = smoothstep(grazeLo, grazeHi, ndotv);
  const float grazeEdge = smoothstep(mix(0.60, 0.05, grazeBase), mix(0.97, 0.45, grazeBase), sprayMask);
  const float viewSoft  = hasFlow ? mix(grazeEdge * grazeBase, 1.0, smoothstep(0.58, 0.92, ndotv)) : 1.0;

  const float streakDen = clamp(clump * 0.68 + combAlpha * 0.32, 0.0, 1.0);
  const float eroded    = clamp(flowEdge * mix(0.45, 1.35, smoothstep(0.14, 0.78, streakDen)), 0.0, 1.0);
  const float edgeMask  = hasFlow ? smoothstep(0.06, 0.52, eroded) * viewSoft : 1.0;
  const float edgeFade  = depthFade * edgeMask;

  // Screen-space refraction of the post-water, post-fog scene behind the stream (stronger in coherent upper stream)
  const float upperStruct = hasFlow ? (1.0 - smoothstep(0.08, 0.42, fallT)) : 0.0;
  vec2 refrUv = screenUv + (scene.viewProject * vec4(surfN, 0.0)).xy * wp.refraction * mix(1.0, 2.2, upperStruct) * edgeFade * (1.0 - coreWt * 0.35);
  const float refrBehind = linearDepth(textureLod(gbufferDepth, refrUv, 0).r, scene.clipInfo);
  if(refrBehind<own)
    refrUv = screenUv;
  const vec3 refrColor = textureLod(sceneColor, refrUv, 0).rgb;

  // Physical volumetric whitewater lighting: bright multiple scattering + 3D cumulus billow relief.
  const float shadow   = sunShadow(shInp.pos, surfN);
  const float nDotL    = clamp(dot(scene.sunDir, surfN), 0.0, 1.0);
  const float wrapSun  = clamp(dot(scene.sunDir, surfN) * 0.45 + 0.55, 0.0, 1.0);
  const float cosTheta = dot(-view, scene.sunDir);
  const float mie      = 0.72 * henyeyGreenstein(cosTheta, 0.62) + 0.28 * henyeyGreenstein(cosTheta, -0.30);
  const float nightW   = computeNightWeight();

  // Medium-high volume 24m waterfall regime (Cumberland / Vernal):
  // Top 0..28% keeps coherent semi-translucent liquid structure (refractive water + foam veins on crests),
  // progressively aerating through mid-fall into billowing whitewater & dispersed fine spray near the ground.
  const float crestShade  = hasFlow ? mix(0.52, 1.0, smoothstep(0.0, 0.14, fallT)) : 1.0;
  const float aerateRamp  = hasFlow ? mix(0.12, 1.0, smoothstep(0.05, 0.48, fallT)) : 1.0;
#if (MESH_TYPE!=T_PFX)
  const float vatSurge    = clamp(shInp.vatSurge, -1.0, 1.0);
#else
  const float vatSurge    = 0.0;
#endif
  // Tactile 3D cumulus billow shading (bright upper crests, cool shadowed undersides; coupled with ST-FLIP VAT surges)
  const float billowShade = mix(0.60, 1.12, clump) *
                            clamp(0.62 + 0.36 * surfN.y + 0.20 * dot(surfN, normalize(vec3(0.35, 0.82, 0.45))), 0.48, 1.16) *
                            clamp(1.0 + 0.16 * vatSurge, 0.80, 1.18);

  const vec3  skyDir   = physicalSkyFill(sampleSkyIrradiance(surfN), nightW);
  const vec3  skyUp    = physicalSkyFill(sampleSkyIrradiance(vec3(0.0, 1.0, 0.0)), nightW);
  const vec3  skyMulti = mix(skyDir, skyUp, 0.45) * mix(0.84, 0.26, nightW);
  const vec3  amb      = scene.ambient * mix(0.95, 0.52, nightW) + physicalNightFill(surfN, nightW);
  const vec3  sunTerm  = scene.sunColor * (nDotL * 0.65 * Fd_Lambert + wrapSun * 0.38 * Fd_Lambert + mie * 0.42) * mix(0.28, 1.0, shadow);
  const vec3  incident = (sunTerm + amb + skyMulti) * crestShade * billowShade * scene.exposure;

  // Coherent upper stream: translucent liquid troughs + white turbulence veins -> full billowing foam below
  const float mistAtomize = smoothstep(0.70, 1.0, fallT);
  const float coreFloor   = mix(0.05, 0.30, coreWt) * aerateRamp;
  const float surgeFoam   = 0.18 * max(vatSurge, 0.0) - 0.14 * max(-vatSurge, 0.0);
  const float streakFoam  = clamp(max(coreFloor, flowFoam * aerateRamp * mix(0.18, 1.05, clump) + mistAtomize * 0.14 + surgeFoam), 0.0, 0.96);
  const vec3  foamLit     = textureAlbedo(albedoTex) * incident + mistRainbow(shInp.pos, shadow, nightW) * (mistAtomize * scene.exposure);

  const vec3  refl       = reflect(-view, surfN);
  const float f          = fresnel(-view, surfN, IorWater);
  const vec3  skyRefl    = physicalSkyFill(sampleSkyIrradiance(refl), nightW) * mix(0.68, 0.28, nightW);
  const vec3  envRefl    = (skyRefl + amb * 0.60) * crestShade * wp.indoorSkyVis * scene.exposure * WaterAlbedo;
  // Smooth glossy sheen on coherent upper liquid (0.20), diffuse aerated scatter below (0.34..0.48) — zero pixel glitter!
  const float wetRough   = mix(mix(0.32, 0.20, upperStruct), 0.48, streakFoam);
  const vec3  spec       = materialSpecular(surfN, view, scene.sunDir, vec3(WaterF0), wetRough) *
                           scene.sunColor * (nDotL * shadow * mix(0.32, 0.55, upperStruct)) * scene.exposure;
  // Subtle natural river-water depth tint only in translucent coherent upper liquid (zero cyan stain on foam!)
  const vec3  liquidTint = mix(vec3(0.82, 0.88, 0.86), vec3(0.86, 0.90, 0.92), aerateRamp);
  vec3 waterCol = mix(refrColor * liquidTint, envRefl, clamp(f * 0.95, 0.0, 0.68)) + spec * (1.0 - streakFoam * 0.78);
  vec3 color    = mix(waterCol, foamLit, streakFoam);

  // sceneColor (refrColor) is stashed post-fog; apply fogOwnDepth only to waterfall's own surface contributions.
  const float refrWeight = (1.0 - clamp(f * 0.95, 0.0, 0.68)) * (1.0 - streakFoam);
  const vec4  fog        = fogOwnDepth();
  color = color * mix(1.0, fog.a, 1.0 - refrWeight) + fog.rgb * (1.0 - refrWeight);

  // Coherent upper liquid stays partially translucent (0.50..0.72); lower dispersed spray feathers smoothly at edges
  const float upperAlpha   = mix(1.0, 0.72, upperStruct * (1.0 - streakFoam * 0.65));
  const float sheetDensity = mix(0.20, 0.86, clamp(streakFoam * 0.65 + coreWt * 0.22 + combAlpha * 0.13, 0.0, 1.0)) *
                             upperAlpha * (1.0 - mistAtomize * 0.14) * clamp(1.0 + 0.18 * vatSurge, 0.78, 1.16);
  const float alpha        = clamp(sheetDensity * wp.opacity * edgeFade, 0.0, 1.0);
  outColor = vec4(color, alpha);
#if defined(TAA_REACTIVE)
  outReactive = vec4(1.0, 0.0, 0.0, alpha);
#endif
  }
#endif

#if defined(GBUFFER)
// Motion vectors of objects (graphics plan 1b): where the point was a frame ago minus where it would be had it stood
// still, texture coordinates, current -> previous (Taa::motionResidual). Landscape and particles: 0
vec2 motionResidual() {
#if defined(MAT_MOTION)
  if(scene.motionVectors==0u)
    return vec2(0);
  const vec3  s  = shInp.prevStatic;
  const vec3  d  = shInp.prevDelta;
  const float w0 = s.z;
  const float w1 = s.z + d.z;
  if(w0<=0.0 || w1<=0.0)
    return vec2(0); // behind the previous camera: no history to point at
  // ((s.xy + d.xy)/w1 - s.xy/w0)*0.5 over one denominator: exactly 0 for d=0, also by the near plane, where the two
  // divisions of the plain form round apart by up to pixels
  return (d.xy*w0 - s.xy*d.z)/(w0*w1)*0.5;
#else
  return vec2(0);
#endif
  }
#endif

// The alpha test's threshold. Our glTF MASK (BK_HASHED_ALPHA: brows, lashes, hair cards) under TAA takes a threshold
// of its own per pixel and frame (reports/content/2026-11-npc-hair): from the pixel's interleaved gradient noise it
// steps by the golden ratio each TAA frame, so a texel of alpha 0.3 stays in 30% of the frames, and the history
// averages the edge to the texel's coverage without sorting. Neighbours differ, so the resolve's 3x3 box takes the
// spread as legit. A hash of the texture cell under the pixel shifts the start: two cards over one pixel take
// different thresholds and their coverages add up, where one threshold would let the front card hide the back.
// The occluders drawn into the main depth ahead of the G-buffer (Renderer::drawHiZ) keep only what no threshold
// drops, else the G-buffer would find the card's depth in front of the skin it lets through. Shadows and frames
// without TAA keep 0.5
float alphaThreshold() {
#if defined(ATEST) && defined(MAT_UV) && (MESH_TYPE!=T_PFX)
  if((scene.viewFlags & VF_TAA)==0u || (bucket[bucketId].flags & BK_HASHED_ALPHA)==0u)
    return 0.5;
#if defined(GBUFFER)
  const uvec2 cell  = uvec2(ivec2(floor(shInp.uv*256.0)) & 0xFFFF);
  const float layer = float(pcgHash(cell.x | (cell.y << 16)) >> 8) * (1.0/16777216.0);
  const float step  = float(scene.taaFrame % 64u) * 0.61803399;
  return max(fract(interleavedGradientNoise(gl_FragCoord.xy) + layer + step), 0.5/255.0);
#elif defined(DEPTH_ONLY) && !defined(VIRTUAL_SHADOW)
  return (scene.viewFlags & VF_HIZ)!=0u ? 1.0 - 0.5/255.0 : 0.5;
#else
  return 0.5;
#endif
#else
  return 0.5;
#endif
  }

void main() {
#if defined(GBUFFER) && !defined(HISTORY_DEPTH)
  const bool treeProbe = (scene.viewFlags & VF_TREE_OCCLUSION_PROBE)!=0u;
#endif
#if defined(TREE_BOUGH_JOINT) && defined(GBUFFER)
  const bool treeJoint = (materialRef & BoughJointTag)!=0u;
  const uint taskRef = DRAW_MATERIAL_REF & ~BoughJointTag;
#endif
#if defined(TREE_BOUGH_CARDS)
  bucketId = DRAW_MATERIAL_REF;
#elif defined(HISTORY_PAYLOAD)
#if defined(TREE_BOUGH_JOINT)
  const uvec4 historyTask = payload[taskRef];
#else
  const uvec4 historyTask = payload[DRAW_MATERIAL_REF];
#endif
  const uint historyOwner = historyTask.w & 0x00FFFFFFu;
  bucketId = historyTask.z;
  uint clusterLevel = historyTask.w >> 24u;
#elif defined(MAT_CLUSTER_LEVEL)
  bucketId = materialRef & 0xffffu;
  uint clusterLevel = DRAW_MATERIAL_REF >> 16u;
#elif defined(MAT_MOTION)
  bucketId = materialRef;
#endif
#if defined(GBUFFER) && defined(MAT_CLUSTER_LEVEL) && !defined(HISTORY_PAYLOAD) && !defined(TREE_BOUGH_CARDS)
  uint probeCluster = 0u;
#if defined(TREE_BOUGH_JOINT)
  if(treeProbe || treeJoint) {
    const uvec4 task = payload[taskRef];
#else
  if(treeProbe) {
    const uvec4 task = payload[DRAW_MATERIAL_REF];
#endif
    bucketId = task.z;
    const bool historyReference = (scene.viewFlags & VF_HIZ_HISTORY_REFERENCE)!=0u;
    probeCluster = historyReference ? ((task.w & 0x00FFFFFFu) - 1u) : task.w;
    clusterLevel = 0u;
    }
#endif

#if defined(GBUFFER) && defined(MATERIAL_MAPS) && defined(FLAT_NORMAL) && defined(BINDLESS) && !defined(HISTORY_DEPTH)
  const Bucket material = bucket[bucketId];
  GrassLayer layer;
  float sward = -1.0, strip = 0.0;
#endif
#if defined(GRASS_PAINT_PROBE)
  // Keep the base path when coverage or G-buffer hints can depend on the painted material.
  const uint extraHints = BK_HAIR | BK_STRAND | BK_EYE | BK_FOLIAGE | BK_CROWN | BK_PROJECTION;
  const bool probePaint = (scene.viewFlags & GrassPartGroundPaint)!=0u &&
                         (material.flags & (BK_GROUND | BK_VERGE))!=0u &&
                         (material.flags & extraHints)==0u && material.emissive<=0.0;
  const vec3 grassDpdx = dFdx(shInp.pos), grassDpdy = dFdy(shInp.pos);
  if(probePaint)
    sward = grassOwnLayers(material, shInp.pos, shInp.normal, grassDpdx, grassDpdy, layer, strip);
  const bool skipPaint = probePaint && sward>=0.0 && layer.share==1.0;
#endif

#if defined(MAT_UV) && (!defined(HISTORY_DEPTH) || defined(ATEST))
#if defined(ANTITILE_MATERIAL)
  MaterialSampling maps;
  vec4 t = diffuseTex(maps
#if defined(GRASS_PAINT_PROBE)
                      , probePaint, skipPaint
#endif
                      );
#else
  vec4 t = diffuseTex();
#endif
#  if (MESH_TYPE!=T_PFX)
  if((bucket[bucketId].flags & BK_STRAND)!=0u)
    t = strandTexel();
#  endif
#  if defined(ATEST) && !(defined(GBUFFER) && defined(MATERIAL_MAPS))
  if(t.a<alphaThreshold())
    discard;
#  endif
#endif

#if defined(TREE_BOUGH_JOINT) && defined(DEPTH_ONLY)
  if(!boughBandCovers(boughBandIn.x, true, uvec2(ivec2(floor(boughBandCellIn))), boughBandIn.y))
    discard;
#endif

#if defined(ATEST) && defined(GBUFFER) && defined(MATERIAL_MAPS)
  const float alphaTest = t.a;
#endif
#if defined(MAT_COLOR)
  t *= shInp.color;
#endif

#if defined(GBUFFER)
#if !defined(HISTORY_DEPTH)
#if defined(ANTITILE_MATERIAL)
  mainGBuffer(t, maps
#if defined(GRASS_PAINT_PROBE)
              , skipPaint
#endif
              );
#else
  mainGBuffer(t);
#endif
  outMotion = motionResidual();
#if defined(MATERIAL_MAPS) && defined(FLAT_NORMAL)
  {
  const uint ground = bucket[bucketId].flags;
#if defined(BINDLESS)
  if((ground & (BK_GROUND | BK_VERGE | BK_TRACK))!=0u) {
#if defined(GRASS_PAINT_PROBE)
    if(!probePaint)
#endif
      sward = grassOwnLayers(material, shInp.pos, shInp.normal, maps.dpdx, maps.dpdy, layer, strip);
    grassOwnGround(material, sward, layer, strip, shInp.uv*material.uvScale, maps.duvdx, maps.duvdy,
                   shInp.pos, shInp.normal, maps.dpdx, maps.dpdy, outDiffuse, outNormal, outOrm);
    }
#else
  const float sward = -1.0;
#endif
  if(sward>-1.5 && ((ground & BK_GRASS)!=0u || sward>0.0))
    grassGround(bucket[bucketId].foliage, shInp.pos, shInp.normal, sward, outDiffuse, outNormal, outOrm);
  }
#endif
#if defined(MATERIAL_MAPS) && (MESH_TYPE!=T_PFX)
  // Smooth per-pixel rock & shoreline wetting around waterfalls/rapids (worlds/<WORLD>/wet-zones.d/*.json).
  if(scene.wetZoneCount>0u &&
     (bucket[bucketId].flags & (BK_FOLIAGE | BK_CROWN | BK_HAIR | BK_EYE | BK_STRAND))==0u &&
     bucket[bucketId].emissive<=0.0) {
    float wet = 0.0;
    const uint nZones = min(scene.wetZoneCount, WET_ZONE_MAX);
    for(uint zi=0u; zi<nZones; ++zi) {
      const vec4 z0 = scene.wetZone[zi*2u + 0u];
      const vec4 z1 = scene.wetZone[zi*2u + 1u];
      const vec3 d  = shInp.pos - z0.xyz;
      const float dr = length(d.xz) - z0.w;
      const float dy = abs(d.y) - z1.x;
      const float sd = max(dr, dy);
      const float zWet = (1.0 - smoothstep(-z1.y * 0.25, z1.y, sd)) * z1.z;
      wet = max(wet, zWet);
      }
    if(wet>0.005) {
      const vec3  wp   = shInp.pos * 0.0075;
      const float wN   = 0.5 + 0.5 * (sin(wp.x * 2.1 + cos(wp.z * 1.9 + wp.y * 1.3)) * 0.6 +
                                      sin(wp.z * 4.7 - wp.y * 3.1 + wp.x * 2.3) * 0.4);
      const float wEff = clamp(wet * (0.72 + 0.42 * wN), 0.0, 1.0);
      outDiffuse.rgb *= mix(1.0, 0.54, wEff);
      const float baseRough = outOrm.a>0.5 ? outOrm.g : 0.92;
      outOrm.g = mix(baseRough, 0.34, wEff);
      if(wEff>0.06)
        outOrm.a = max(outOrm.a, 1.0);
      }
    }
#endif
#endif
#if defined(ATEST) && defined(MATERIAL_MAPS)
  // The history depth pass uses exactly the G-buffer coverage, including hashed TAA alpha.
  if(alphaTest<alphaThreshold())
    discard;
#endif
#if defined(TREE_BOUGH_CARDS)
  const uint joint = boughFadeIn.z;
  const vec3 mask = joint!=0u ? boughMaskCoordinates(boughMaskIn, scene) : boughMaskIn;
  const vec2 boughSample = boughSampleOffset(gl_FragCoord.xy, mask);
  if(joint!=0u && !boughCovers(joint ^ BoughFadeChild, boughJointSeed(boughMaskIn), boughSample))
    discard;
  if(!boughCovers(boughFadeIn.x, boughFadeIn.y, boughSample))
    discard;
#elif defined(TREE_BOUGH_JOINT)
  if(treeJoint) {
    // the impostor joint's 3D side, then the side of a level band, at independent ranks of the same sample
    const Instance instance = pullInstance(payload[taskRef].x);
#if defined(MATERIAL_MAPS) && defined(ATEST)
    const uint fade = boughJointFade(instance.animPtr & ~CanopyVertexNormal) ^ BoughFadeChild;
#else
    const uint fade = boughJointFade(instance.animPtr) ^ BoughFadeChild;
#endif
    const uint seed = boughJointSeed(instance.mat[3]);
    const vec2 sampleOffset = boughSampleOffset(gl_FragCoord.xy, boughMaskCoordinates(instance.mat[3], scene));
    if(!boughCovers(fade, seed, sampleOffset) ||
       !boughBandCovers(boughBandWord(instance), false, uvec2(ivec2(floor(sampleOffset))), seed))
      discard;
    }
#endif
#if !defined(HISTORY_DEPTH)
  if(treeProbe) {
#if defined(HISTORY_PAYLOAD)
    outNormal = historyOwner == 0u ? 0u : (0x80000000u | (historyOwner - 1u));
#elif defined(MAT_CLUSTER_LEVEL) && !defined(TREE_BOUGH_CARDS)
    outNormal = 0x80000000u | probeCluster;
#else
    outNormal = 0u;
#endif
    }
#endif
#if defined(HISTORY_OWNER)
#if defined(HISTORY_PAYLOAD)
  outHistoryOwner = historyOwner;
#else
  // Opaque particles can win the pixel after a mesh and must clear its owner.
  outHistoryOwner = 0u;
#endif
#endif
#elif defined(WATER)
  mainWater(t);
#elif defined(WATERFALL)
  mainWaterfall(t);
#elif defined(FORWARD) && !defined(DEPTH_ONLY)
  mainForward(t);
#elif defined(EMISSIVE) && !defined(DEPTH_ONLY)
  mainEmissive(t);
#elif defined(GHOST) && !defined(DEPTH_ONLY)
  mainGhost(t);
#endif

#if defined(MAT_CLUSTER_LEVEL) && !defined(HISTORY_DEPTH) && !defined(TREE_BOUGH_CARDS)
  if(clusterLevel != 0u) {
    const vec3 color = debugColors[(clusterLevel - 1u) % uint(debugColors.length())];
#if defined(GBUFFER)
    outDiffuse.rgb = color;
#else
    outColor.rgb = color * scene.exposure;
#if defined(WATER)
    outDiffuse.rgb = color;
#endif
#endif
    }
#endif

#if DEBUG_DRAW && !defined(GBUFFER) && !defined(DEPTH_ONLY)
  outColor   = vec4(debugColors[debugId%debugColors.length()],1.0);
#endif
  }
