#pragma once

#include "collisionworld.h"
#include "worldchunkmanifest.h"

#include <Jolt/Physics/Collision/TransformedShape.h>
#include <map>
#include <set>
#include <string>

// The game owns a placement for as long as its VOB exists. Only the native
// body is resident. Model instances and draw cells have no ownership here.
class TerrainObjects final {
  using Body=CollisionWorld::CollisionBody;
  public:
    explicit TerrainObjects(CollisionWorld& world):world(world) {}
    ~TerrainObjects();

    class Entry final {
      public:
        ~Entry();
        void move(const Tempest::Matrix4x4& transform);
        void setPayload(void* value,int type);
        const Tempest::Matrix4x4& matrix() const { return pose; }

      private:
        friend class TerrainObjects;
        Entry(TerrainObjects& index,std::unique_ptr<Body>& body,JPH::ShapeRefC shape,const PhysicVbo& mesh,
              float friction,bool kinematic,std::string_view label,asset::MaterialGroup material);
        void create(std::vector<JPH::BodyID>* batch=nullptr);
        JPH::TransformedShape transformed(const Tempest::Matrix4x4& matrix) const;

        TerrainObjects* index;
        std::unique_ptr<Body>& body;
        const uint64_t id;
        const JPH::ShapeRefC shape;
        const PhysicVbo& mesh;
        const float friction;
        const bool kinematic;
        const std::string label;
        const asset::MaterialGroup material;
        Tempest::Matrix4x4 pose;
        ChunkId lo{},hi{};
        bool indexed=false;
        void* payload=nullptr;
        int payloadType=0;
      };

    std::unique_ptr<Entry> add(std::unique_ptr<Body>& body,JPH::ShapeRefC shape,const PhysicVbo& mesh,
                               const Tempest::Matrix4x4& transform,float friction,bool kinematic,
                               std::string_view label,asset::MaterialGroup material);
    // Gather live poses only at publication. Keep the old set until every
    // entrant and the rest of the terrain transaction have succeeded.
    void publish(ChunkId lo,ChunkId hi,const std::function<void()>& commit);
    struct PublishStats {
      size_t entering=0,leaving=0;
      double selectMs=0,createMs=0,addMs=0,removeMs=0,commitMs=0;
      };
    const PublishStats& lastPublish() const { return publishStats; }
    void reset();
    std::set<const Body*> exportShapes(const std::function<void(const JPH::TransformedShape&,uint8_t)>& visit,bool movers) const;

  private:
    struct ById {
      bool operator()(const Entry* a,const Entry* b) const {return a->id<b->id;}
      };
    using Entries=std::set<Entry*,ById>;
    void unlink(Entry& entry);
    CollisionWorld& world;
    PublishStats publishStats;
    uint64_t nextId=0;
    std::map<std::pair<int32_t,int32_t>,Entries> cells;
    Entries entries;
    ChunkId lo{},hi{};
    bool installed=false;
  };
