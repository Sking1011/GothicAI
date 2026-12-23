#pragma once

#include "sceneinstance.h"

#include "mechanism.h"
#include "modkit/entityid.h"
#include "physics/dynamicworld.h"

#include <map>

namespace WorldEntities {

// Registration data survives both windows. The view and Jolt each own their
// instances, so a camera move cannot revoke the player's collision coverage.
class StaticObjects final {
  public:
    struct Parts {
      Model model;
      Collision collision;
      };
    using Registration=std::pair<const Key,Parts>;

    StaticObjects(const std::filesystem::path& directory, bool graphics, Mechanisms& logic, bool stream=true);
    ~StaticObjects();
    const Registration* resolve(const WorldEntities::SceneEntry& source);
    std::optional<Component> takeScene(const Key& key);
    const Pickup* pickup(const Key& key) const;
    const Registration& at(const Key& key) const;
    DynamicWorld::Item place(const Registration& entry, DynamicWorld& physics, const Tempest::Matrix4x4& transform);
    std::string_view placement(const WorldEntities::SceneEntry& source) const;
    // Runtime IDs are rebound by the save loader. The catalogue itself never
    // stores a pointer to a live interaction or an ID from another session.
    void resetRoutes() { routes.clear(); }
    void bind(std::string_view name,modkit::EntityId id);
    std::span<const modkit::EntityId> targets(std::string_view name) const;
    void report() const;

  private:
    std::map<std::string,std::vector<modkit::EntityId>,std::less<>> routes;
    Mechanisms& logic;
    bool stream=true;
    std::string world;
    std::map<Key,Parts> objects;
    std::map<Key,Component> scene;
    std::map<Key,Pickup> pickups;
    std::map<std::string,std::unique_ptr<PhysicMeshShape>> shapes;
    size_t models=0, decals=0, vegetation=0, placements=0;
  };
}
