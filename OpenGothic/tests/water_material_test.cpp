// Water and waterfall v2 material contract (reports/engine/2026-12-waterfall-st-flip):
// JSON parsing, range validation, kind defaults, GPU struct packing, WaterV2 switch,
// and Material::AlphaFunc::Waterfall pipeline predicates. CPU only: no device, no game data.
#include "graphics/material.h"
#include "graphics/riverflow.h"
#include "graphics/watermaterial.h"
#include "graphics/waterfallstream.h"
#include "asset/worldmesh.h"
#include "physics/dynamicworld.h"
#include "physics/watervelocityfield.h"

#include <rapidjson/document.h>

#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
size_t assertions = 0;

void require(bool condition, const std::string& message) {
  ++assertions;
  if(!condition)
    throw std::runtime_error(message);
  }

bool parseWater(const char* json, WaterMaterial::Params& out, std::string& flow, std::string* vatOut = nullptr) {
  rapidjson::Document d;
  d.Parse(json);
  require(!d.HasParseError(), std::string("test json error: ") + json);
  flow.clear();
  std::string vat;
  auto pathFn = [](const rapidjson::Value& obj, const char* field, std::string& dst) {
    const auto it = obj.FindMember(field);
    if(it==obj.MemberEnd())
      return true;
    if(!it->value.IsString())
      return false;
    dst.assign(it->value.GetString(), it->value.GetStringLength());
    return !dst.empty();
    };
  const bool ok = WaterMaterial::parse(d, out, flow, vat, pathFn, pathFn);
  if(vatOut!=nullptr)
    *vatOut = std::move(vat);
  return ok;
  }

void testParsing() {
  WaterMaterial::Params p;
  std::string flow;
  require(!p.on, "default WaterMaterial::Params must be off");

  // Waterfall defaults
  require(parseWater(R"({"kind":"waterfall","flow":"wfall_flow.dds"})", p, flow), "valid waterfall record");
  require(p.on && p.kind==WaterMaterial::Kind::Waterfall, "waterfall kind");
  require(flow=="wfall_flow.dds", "flow path preserved");
  require(p.softEdgeCm==40.f && p.waveScale==0.f && p.roughness==0.25f && p.opacity==0.85f &&
          p.curlWarp==0.f && p.boilHeightCm==0.f && p.foamScatter==0.f &&
          p.vatScaleCm==0.f && p.vatFps==24.f,
          "waterfall kind defaults");

  // Stage 4 VAT fields (vat, vat_scale_cm, vat_fps)
  std::string vat;
  require(parseWater(R"({"kind":"waterfall","vat":"xardas-waterfall/wfall_vat.png","vat_scale_cm":160.0,"vat_fps":24.0})", p, flow, &vat),
          "valid waterfall VAT record");
  require(vat=="xardas-waterfall/wfall_vat.png" && std::fabs(p.vatScaleCm - 160.f)<1e-6f && std::fabs(p.vatFps - 24.f)<1e-6f,
          "VAT path and params preserved");

  // New v2 fields (curl_warp, boil_height_cm, foam_scatter)
  require(parseWater(R"({"kind":"waterfall","curl_warp":0.32})", p, flow), "waterfall curl_warp");
  require(std::fabs(p.curlWarp - 0.32f)<1e-6f && p.boilHeightCm==0.f && p.foamScatter==0.f,
          "curl_warp parsed and others default to 0");
  require(parseWater(R"({"kind":"lake","boil_height_cm":52.5,"foam_scatter":0.75})", p, flow),
          "lake boil_height_cm and foam_scatter");
  require(p.curlWarp==0.f && std::fabs(p.boilHeightCm - 52.5f)<1e-6f && std::fabs(p.foamScatter - 0.75f)<1e-6f,
          "boil_height_cm and foam_scatter parsed");
  require(parseWater(R"({"kind":"sea","curl_warp":2.0,"boil_height_cm":250.0,"foam_scatter":1.0})", p, flow),
          "upper boundary values for v2 fields");
  require(std::fabs(p.curlWarp - 2.0f)<1e-6f && std::fabs(p.boilHeightCm - 250.0f)<1e-6f &&
          std::fabs(p.foamScatter - 1.0f)<1e-6f, "upper boundary values preserved");

  // Stream defaults & overrides
  require(parseWater(R"({"kind":"stream","flow_speed":1.8,"flow_distort":0.35,"detail_uv_scale":32,"foam_strength":1.2,"absorption":[3.5,1.8,0.9],"absorption_depth_cm":1200})", p, flow),
          "valid stream record");
  require(p.kind==WaterMaterial::Kind::Stream && p.waveScale==0.f, "stream defaults waveScale to 0");
  require(std::fabs(p.flowSpeed - 1.8f)<1e-6f && std::fabs(p.detailUvScale - 32.f)<1e-6f, "stream overrides");
  require(std::fabs(p.absorption[0] - 3.5f)<1e-6f && std::fabs(p.absorptionDepthCm - 1200.f)<1e-6f, "absorption overrides");

  // Swamp & sea defaults
  require(parseWater(R"({"kind":"swamp","indoor_sky_vis":0.1})", p, flow), "valid swamp record");
  require(p.kind==WaterMaterial::Kind::Swamp && std::fabs(p.waveScale - 0.15f)<1e-6f && std::fabs(p.indoorSkyVis - 0.1f)<1e-6f,
          "swamp defaults and indoor_sky_vis");
  require(parseWater(R"({"kind":"sea","wave_scale":1.25})", p, flow), "valid sea record");
  require(p.kind==WaterMaterial::Kind::Sea && std::fabs(p.waveScale - 1.25f)<1e-6f, "sea wave_scale");
  require(parseWater(R"({"kind":"lake"})", p, flow) && p.kind==WaterMaterial::Kind::Lake, "lake kind");

  // Invalid inputs must be rejected without modifying `out`
  const WaterMaterial::Params kept = p;
  for(const char* bad : {
      "null", "[]", "42",
      R"({"kind":"lava"})",
      R"({"kind":123})",
      R"({"flow_speed":-0.1})",
      R"({"flow_speed":999})",
      R"({"flow_distort":5})",
      R"({"detail_uv_scale":0})",
      R"({"soft_edge_cm":-1})",
      R"({"wave_scale":-0.5})",
      R"({"roughness":0.0})",
      R"({"roughness":1.5})",
      R"({"indoor_sky_vis":1.2})",
      R"({"absorption":[1,2]})",
      R"({"absorption":[1,-1,2]})",
      R"({"absorption_depth_cm":0})",
      R"({"opacity":1.1})",
      R"({"curl_warp":-0.01})",
      R"({"curl_warp":2.01})",
      R"({"curl_warp":"0.3"})",
      R"({"boil_height_cm":-1.0})",
      R"({"boil_height_cm":250.1})",
      R"({"boil_height_cm":true})",
      R"({"foam_scatter":-0.1})",
      R"({"foam_scatter":1.01})",
      R"({"foam_scatter":null})",
      R"({"flow":123})",
      R"({"flow":""})",
      R"({"vat":123})",
      R"({"vat":""})",
      R"({"vat_scale_cm":-1.0})",
      R"({"vat_scale_cm":501.0})",
      R"({"vat_fps":-1.0})",
      R"({"vat_fps":121.0})"
      }) {
    WaterMaterial::Params out = kept;
    require(!parseWater(bad, out, flow), std::string("must reject invalid water json: ") + bad);
    require(out==kept, std::string("rejected json must not mutate out: ") + bad);
    }
  }

void testGpuPackAndSwitch() {
  static_assert(sizeof(WaterMaterial::GpuParams)==80, "WaterParams GPU struct must be 80 bytes std430");
  const auto defWf = WaterMaterial::defaultWaterfall();
  const auto gpu   = WaterMaterial::packGpu(defWf, true, true);
  require((gpu.flags & WaterMaterial::WF_WATERFALL)!=0u, "WF_WATERFALL flag set");
  require((gpu.flags & WaterMaterial::WF_HAS_NORMAL)!=0u, "WF_HAS_NORMAL flag set");
  require((gpu.flags & WaterMaterial::WF_HAS_FLOW)!=0u, "WF_HAS_FLOW flag set");
  require((gpu.flags & WaterMaterial::WF_STREAM)==0u, "WF_STREAM flag clear on waterfall");
  require(gpu.waveScale==0.f && gpu.softEdgeCm==40.f &&
          gpu.curlWarp==0.f && gpu.boilHeightCm==0.f && gpu.foamScatter==0.f &&
          gpu.vatScaleCm==0.f && gpu.vatFps==0.f && (gpu.flags & WaterMaterial::WF_HAS_VAT)==0u,
          "default waterfall GPU params");

  WaterMaterial::Params custom;
  custom.on           = true;
  custom.kind         = WaterMaterial::Kind::Lake;
  custom.curlWarp     = 0.28f;
  custom.boilHeightCm = 54.0f;
  custom.foamScatter  = 0.76f;
  custom.vatScaleCm   = 150.0f;
  custom.vatFps       = 24.0f;
  const auto customGpu = WaterMaterial::packGpu(custom, false, true, false);
  require(std::fabs(customGpu.curlWarp - 0.28f)<1e-6f &&
          std::fabs(customGpu.boilHeightCm - 54.0f)<1e-6f &&
          std::fabs(customGpu.foamScatter - 0.76f)<1e-6f &&
          customGpu.vatScaleCm==0.f && customGpu.vatFps==0.f &&
          (customGpu.flags & WaterMaterial::WF_HAS_VAT)==0u, "packGpu clears VAT when hasVat=false");

  const auto vatGpu = WaterMaterial::packGpu(custom, true, true, true);
  require((vatGpu.flags & WaterMaterial::WF_HAS_VAT)!=0u &&
          std::fabs(vatGpu.vatScaleCm - 150.0f)<1e-6f &&
          std::fabs(vatGpu.vatFps - 24.0f)<1e-6f, "packGpu sets WF_HAS_VAT and params when hasVat=true");

  WaterMaterial::Params off = custom;
  off.on = false;
  const auto offGpu = WaterMaterial::packGpu(off, true, true);
  require(offGpu.curlWarp==0.f && offGpu.boilHeightCm==0.f && offGpu.foamScatter==0.f &&
          offGpu.flags==0u, "packGpu zeroes struct when off");

  WaterMaterial::setEnabled(false);
  require(!WaterMaterial::enabled(), "WaterV2 override off");
  WaterMaterial::setEnabled(true);
  require(WaterMaterial::enabled(), "WaterV2 override on");
  WaterMaterial::clearOverride();
  WaterMaterial::syncSetting(false);
  require(!WaterMaterial::enabled() || std::getenv("OPENGOTHIC_WATER_V2")!=nullptr, "syncSetting off");
  WaterMaterial::syncSetting(true);
  }

void testWaterfallMaterialContract() {
  require(Material::isForwardShading(Material::Waterfall), "Waterfall is forward shaded");
  require(Material::isSceneInfoRequired(Material::Waterfall), "Waterfall reads sceneColor & sceneDepth");
  require(Material::isShadowmapRequired(Material::Waterfall), "Waterfall reads sun shadow maps");
  require(Material::isFogRequired(Material::Waterfall), "Waterfall applies own-depth fog post-fog");
  require(!Material::isTesselated(Material::Waterfall), "Waterfall is not tessellated");
  require(!Material::isTextureInShadowPass(Material::Waterfall), "Waterfall casts no shadow pass");

  Material m;
  m.alpha = Material::Waterfall;
  require(!m.isSolid(), "Waterfall is not solid");
  require(m.taaReactive()==1.f, "Waterfall writes TAA reactive mask = 1");
  }
}

void testWaterVelocityField() {
  namespace fs = std::filesystem;
  const fs::path tmpRoot = fs::temp_directory_path() / "gothic_water_field_unit_test";
  std::error_code ec;
  fs::remove_all(tmpRoot, ec);
  const fs::path dir = tmpRoot / "water-fields.d";
  fs::create_directories(dir);

  // Build a 4x4x4 linear-ramp velocity grid in Gothic world cm:
  // min=(0,0,0), max=(300,300,300), vx = +2.0 * (ix/3), vy = -6.0, vz = +3.0 * (iz/3)
  const uint32_t nx = 4, ny = 4, nz = 4;
  const float maxSpeed = 10.f;
  std::vector<uint8_t> raw(size_t(nx) * ny * nz * 3u * 2u, 0);
  auto putI16 = [&](size_t idx, float vMs) {
    const int32_t q = int32_t(std::lround(std::clamp(vMs / maxSpeed, -1.f, 1.f) * 32767.f));
    const uint16_t u = uint16_t(int16_t(q));
    raw[idx * 2 + 0] = uint8_t(u & 0xFFu);
    raw[idx * 2 + 1] = uint8_t((u >> 8) & 0xFFu);
    };
  for(uint32_t iz = 0; iz < nz; ++iz)
    for(uint32_t iy = 0; iy < ny; ++iy)
      for(uint32_t ix = 0; ix < nx; ++ix) {
        const size_t base = ((size_t(iz) * ny + iy) * nx + ix) * 3u;
        putI16(base + 0, 2.f * float(ix) / 3.f);
        putI16(base + 1, -6.f);
        putI16(base + 2, 3.f * float(iz) / 3.f);
        }
  {
    std::ofstream bin(dir / "pilot.wvf", std::ios::binary);
    bin.write(reinterpret_cast<const char*>(raw.data()), std::streamsize(raw.size()));
    }
  {
    std::ofstream js(dir / "pilot.json", std::ios::binary);
    js << R"({
      "format": 1,
      "volumes": [
        {
          "name": "pilot",
          "surface_current": true,
          "min_cm": [0, 0, 0],
          "max_cm": [300, 300, 300],
          "dims": [4, 4, 4],
          "max_speed_m_s": 10.0,
          "strength": 1.0,
          "npc_scale": 0.75,
          "air_drag": 0.85,
          "data": "pilot.wvf"
        },
        {
          "name": "bad_traversal",
          "min_cm": [0, 0, 0],
          "max_cm": [100, 100, 100],
          "dims": [2, 2, 2],
          "max_speed_m_s": 5.0,
          "data": "../escape.wvf"
        }
      ]
    })";
    }

  WaterMaterial::setEnabled(true);
  const auto field = WaterVelocityField::load(tmpRoot);
  require(field!=nullptr && field->size()==1u, "loaded valid volume and skipped traversal entry");

  // Midpoint (150, 150, 150) -> exact trilinear midpoint (1.0, -6.0, 1.5)
  const auto mid = field->sample(Tempest::Vec3(150.f, 150.f, 150.f));
  require(std::fabs(mid.velocityMs.x - 1.0f)<0.01f &&
          std::fabs(mid.velocityMs.y + 6.0f)<0.01f &&
          std::fabs(mid.velocityMs.z - 1.5f)<0.01f, "trilinear interpolation at midpoint");
  require(std::fabs(mid.npcScale - 0.75f)<1e-5f && std::fabs(mid.airDrag - 0.85f)<1e-5f,
          "volume npcScale and airDrag preserved");

  // A flat channel has no slope. Moving the map window must not move its current.
  using namespace RiverFlow;
  const std::vector<Tri> flat = {
    makeWaterTri({0,150,0},{300,150,0},{300,150,300},{},{},{},{},false,false),
    makeWaterTri({0,150,0},{300,150,300},{0,150,300},{},{},{},{},false,false)
    };
  auto velocity = [&](int shift) {
    std::vector<uint8_t> pixels;
    std::vector<float> heights;
    const float origin = 150.f-(64.5f+float(shift))*FlowCellSizeCm;
    require(rasterizeFlowField(flat,{},origin,origin,pixels,heights,field.get()),"flat creek mask");
    const auto cell = size_t(64+shift)*(size_t(FlowGridSize)+1u);
    return decodeVel(pixels[cell*4u+1u]);
    };
  const float downstream = velocity(0);
  require(downstream>0.f && downstream==velocity(12),"authored flat current follows world coordinates");

  // Outside AABB -> strictly zero
  const auto out = field->sample(Tempest::Vec3(-5.f, 150.f, 150.f));
  require(out.velocityMs.x==0.f && out.velocityMs.y==0.f && out.velocityMs.z==0.f &&
          out.npcScale==0.f && out.airDrag==0.f, "outside AABB returns zero");

  // A straight, 10 m/s stream crosses a pair of overlapping bodies.
  const auto streamFile = tmpRoot/"waterfall-streams.json";
  std::ofstream(streamFile) << R"({"format":1,"fps":30,"streams":[{
    "hits":[[0,0,1]],"lanes":[[[0,0,1000,0,1000,15],[1,0,0,0,1000,15]]]
  }]})";
  auto crossing = [&](int hz, int count, const DynamicWorld* world = nullptr) {
    WaterfallStream stream;
    stream.load(tmpRoot);
    for(int frame=0;frame<=hz*2;++frame) {
      stream.beginContacts();
      if(frame<=hz/2)
        for(int i=0;i<count;++i)
          stream.obstacle(uint64_t(i+1),{-40,500,0},{70,40,70},{},true);
      stream.advance(world,uint64_t(frame*1000/hz));
      if(frame==hz/2 && count>0)
        require(stream.stats().diverted>0 && stream.stats().landed==0,"impact is delayed");
      }
    return stream.stats();
    };
  const auto one = crossing(30,1);
  const auto both = crossing(60,2);
  require(crossing(30,0).diverted==0,"camera cannot displace water");
  require(one.diverted==one.landed && one.diverted==both.diverted && both.landed==one.landed,
          "each packet reaches the pool once across frame rates and overlapping obstacles");
  const float flight = (std::sqrt(280.f*280.f+2.f*981.f*one.firstContact.y)-280.f)/981.f;
  require(std::abs(one.firstFlight-flight)<1.f/120.f && one.firstImpact.y==0.f &&
          std::abs((one.firstImpact-one.firstContact).length()-
                   std::hypot(one.firstContact.y,360.f*flight))<1.f,"ballistic impact time and position");
  require((both.firstImpact-one.firstImpact).length()<1.f,"consistent impact at 30 and 60 Hz");
  asset::WorldMesh rock;
  rock.vertices = {{100,0,-500},{100,800,-500},{100,800,500},{100,0,500}};
  rock.materials.resize(1);
  rock.materials[0].group = asset::MaterialGroup::STONE;
  rock.polygons.vertex_indices = {0,1,2,0,2,3,2,1,0,3,2,0};
  rock.polygons.material_indices = {0,0,0,0};
  DynamicWorld wall(nullptr,rock);
  auto bounced = crossing(30,1,&wall);
  require(one.firstImpact.x>100 && bounced.rockHits>0 && bounced.firstImpact.x<100 &&
          bounced.diverted==bounced.landed,"rock deflects the stream before the pool");
  // One measured section over a masked pool. Check the delayed response
  // away from the source, after the actual physics step, without a renderer.
  std::ofstream(streamFile) << R"({"format":1,"fps":30,"pool":[0,0,0,25],"frames":2,"mask":")"
                            << std::string(65*65,'1') << R"(","streams":[{
    "hits":[[0,0,1]],"lanes":[[[0,0,1000,0,1000,15],[1,0,0,0,1000,15]]]
  }]})";
  const float profile[]={0,0,10,.2f, 1,0,10,.2f, 0,0,14,.7f, 1,0,14,.7f};
  std::ofstream(tmpRoot/"waterfall-streams.flow",std::ios::binary)
      .write(reinterpret_cast<const char*>(profile),sizeof(profile));
  WaterfallStream waves;
  waves.load(tmpRoot);
  waves.advance(&wall,0);
  require(waves.height({150,0,0})==0,"pool excitation stays local at first");
  float crest=0;
  for(uint64_t t=10;t<1200;t+=10) {
    waves.advance(&wall,t);
    crest=std::max(crest,std::abs(waves.height({150,0,0})));
    }
  require(crest>.001f && waves.height({150,300,0})==0 && waves.height({1000,0,0})==0,
          "waves propagate only inside the receiving lake");
  // A split release transports the same total flux through two trajectories.
  // The second crosses the far side of the gap and misses the obstacle.
  std::ofstream(streamFile) << R"({"format":2,"fps":30,"pool":[0,0,0,25],"frames":2,"mask":")"
                            << std::string(65*65,'1') << R"(","streams":[{
    "hits":[[0,0,1]],"lanes":[[[0,0,1000,0,1000,15],[1,0,0,0,1000,15]],
                               [[0,0,1000,0,1000,15],[1,0,0,0,1000,15]]]
  }]})";
  auto branches = [&](float second, float flux) {
    std::ofstream out(tmpRoot/"waterfall-streams.flow",std::ios::binary);
    for(int i=0;i<8;++i) {
      const float row[]={i<4 ? -40.f : second,0,15,.3f,6,.8f,0,-1000,0,i<4 ? flux : 1.f-flux};
      out.write(reinterpret_cast<const char*>(row),sizeof(row));
      }
    };
  branches(130.f,.25f);
  // A tall obstacle inside the lane bounds but outside both actual streams
  // brings releases into the contact loop early. Compare with deferred
  // flight, including zero and multiple steps, a clock reset and a rock.
  WaterfallStream early, deferred;
  early.load(tmpRoot);
  deferred.load(tmpRoot);
  uint64_t clockMs=4217;
  bool equal=true, bouncedBranch=false;
  for(int frame=0;frame<380;++frame) {
    if(frame==190)
      clockMs=700;
    for(auto* flow : {&early,&deferred}) {
      flow->beginContacts();
      if(flow==&early)
        flow->obstacle(3,{40,850,0},{1,140,1},{},true);
      if(frame%190>=70 && frame%190<92) {
        const float y=500.f+float(frame%12);
        flow->obstacle(1,{-65,y,0},{70,40,70},{},true);
        flow->obstacle(2,{-65,y,0},{70,40,70},{},false);
        }
      flow->advance(&wall,clockMs);
      }
    const auto& x=early.stats();
    const auto& y=deferred.stats();
    bouncedBranch |= x.rockHits>0;
    equal &= x.diverted==y.diverted && x.onActors==y.onActors && x.landed==y.landed &&
             x.rockHits==y.rockHits && x.settled==y.settled && x.firstContact==y.firstContact &&
             x.firstImpact==y.firstImpact && x.firstFlight==y.firstFlight &&
             x.divertedFlux==y.divertedFlux && x.landedFlux==y.landedFlux &&
             x.flyingFlux==y.flyingFlux && x.settledFlux==y.settledFlux;
    for(float px : {-40.f,0.f,100.f,130.f}) {
      const Tempest::Vec3 at(px,0,0);
      equal &= early.height(at)==deferred.height(at) && early.velocity(at)==deferred.velocity(at);
      }
    clockMs+=frame%3==0 ? 1 : (frame%3==1 ? 25 : 11);
    }
  require(equal && deferred.stats().onActors>0 && deferred.stats().landed>0 && bouncedBranch,
          "deferred flight preserves ordered contacts, rock hits, flux and waves");
  // Jump directly to a non-integral phase and compare with ordinary
  // 120 Hz flight. The new obstacle must never affect historical packets.
  WaterfallStream continuous, jumped;
  continuous.load(tmpRoot);
  jumped.load(tmpRoot);
  for(uint64_t ms=0;ms<4217;ms+=19)
    continuous.advance(nullptr,ms);
  // Both paths start including the collider on step 506.
  continuous.advance(nullptr,4216);
  for(uint64_t ms=4217;ms<6400;ms+=17) {
    for(auto* flow : {&continuous,&jumped}) {
      flow->beginContacts();
      if(ms<4620)
        flow->obstacle(1,{-40,500,0},{70,40,70},{},true);
      flow->advance(nullptr,ms);
      }
    }
  const auto& a=continuous.stats();
  const auto& b=jumped.stats();
  require(a.diverted>0 && a.diverted==a.landed && a.diverted==b.diverted && a.landed==b.landed &&
          a.firstContact==b.firstContact && a.firstImpact==b.firstImpact && a.firstFlight==b.firstFlight &&
          a.landedFlux==b.landedFlux,"a flat replay matches continuous flight across the loop boundary");
  const auto split=crossing(30,1);
  require(split.diverted>0 && split.diverted==split.landed &&
          std::abs(split.landedFlux-.25*split.diverted)<1e-5,"only the intersected branch transfers flux");
  branches(-40.f,.25f);
  const auto merged=crossing(60,2);
  require(std::abs(merged.landedFlux-merged.divertedFlux)<1e-5 &&
          std::abs(merged.landedFlux-split.landedFlux*4)<1,"merging preserves the source budget");
  // Repeated bounces in a stone pocket must not inject a second impulse
  // into the lake. Keep enough packets in flight to exercise batched rays.
  asset::WorldMesh pocket;
  pocket.materials=rock.materials;
  pocket.vertices={{-150,200,-110},{100,200,-110},{100,200,110},{-150,200,110},
                   {-150,800,-110},{100,800,-110},{100,800,110},{-150,800,110}};
  pocket.polygons.vertex_indices={0,1,2,0,2,3, 0,5,1,0,4,5, 1,6,2,1,5,6,
                                   2,7,3,2,6,7, 3,4,0,3,7,4};
  pocket.polygons.material_indices.resize(10);
  DynamicWorld trap(nullptr,pocket);
  WaterfallStream trapped;
  trapped.load(tmpRoot);
  bool balanced=true;
  for(uint64_t ms=0;ms<8000;ms+=17) {
    trapped.beginContacts();
    if(ms<1000)
      trapped.obstacle(1,{-65,500,0},{70,40,70},{},true);
    trapped.advance(&trap,ms);
    const auto& s=trapped.stats();
    balanced &= s.divertedFlux==s.settledFlux+s.flyingFlux+s.landedFlux;
    }
  const auto& retained=trapped.stats();
  require(balanced && retained.diverted>48 && retained.diverted==retained.settled &&
          retained.landed==0 && retained.flyingFlux==0,"rock pocket retains the full diverted flux");
  branches(-40.f,0.f);
  const auto dry=crossing(30,1);
  require(dry.diverted>0 && dry.diverted==dry.landed && dry.divertedFlux==dry.diverted,
          "dry branch emits no contacts");
  // Check the final phase at load, even if it is never displayed.
  std::ifstream input(streamFile);
  std::string json((std::istreambuf_iterator<char>(input)),{});
  input.close();
  json.insert(1,R"("surface":[[3,1],[3,1]],)");
  std::ofstream(streamFile) << json;
  auto surface=[&](uint16_t last) {
    std::ofstream out(tmpRoot/"waterfall-streams.surface",std::ios::binary);
    for(int phase=0;phase<2;++phase) {
      const char vertices[36]={};
      const uint16_t indices[]={0,1,phase==0 ? uint16_t(2) : last};
      out.write(vertices,sizeof(vertices));
      out.write(reinterpret_cast<const char*>(indices),sizeof(indices));
      }
    };
  surface(2);
  WaterfallStream complete;
  complete.load(tmpRoot);
  surface(3);
  bool badIndex=false;
  try { WaterfallStream invalid; invalid.load(tmpRoot); }
  catch(const std::runtime_error& e) { badIndex=std::string_view(e.what()).find("phase 1")!=std::string_view::npos; }
  require(badIndex,"reject invalid index in the second surface frame");

  std::ofstream(streamFile) << R"({"format":1,"fps":0,"streams":[{}]})";
  bool rejected = false;
  try { WaterfallStream invalid; invalid.load(tmpRoot); }
  catch(const std::runtime_error&) { rejected = true; }
  require(rejected,"invalid stream timing is rejected");

  // Disabled via OPENGOTHIC_WATER_V2=0 override -> nullptr
  WaterMaterial::setEnabled(false);
  require(WaterVelocityField::load(tmpRoot)==nullptr, "WaterVelocityField disabled when WaterV2 is off");
  WaterMaterial::clearOverride();

  fs::remove_all(tmpRoot, ec);
  }

int main() {
  try {
    testParsing();
    testGpuPackAndSwitch();
    testWaterfallMaterialContract();
    testWaterVelocityField();
    std::cout << "water_material_test: " << assertions << " assertions passed\n";
    return 0;
    }
  catch(const std::exception& e) {
    std::cerr << "water_material_test failed: " << e.what() << "\n";
    return 1;
    }
  }
