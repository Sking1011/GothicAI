#include "attachmentgroup.h"

#include "resources.h"
#include "worldbase.h"
#include "world/chunkresidency.h"
#include "world/world.h"

#include <algorithm>
#include <cmath>

using namespace Tempest;

namespace {
Matrix4x4 matrix(const WorldEntities::Pose& pose) {
  const auto& r=pose.rotation;
  const auto& p=pose.position;
  return Matrix4x4(r[0].x,r[1].x,r[2].x,p.x,
                   r[0].y,r[1].y,r[2].y,p.y,
                   r[0].z,r[1].z,r[2].z,p.z,
                   0,0,0,1);
  }
}

AttachmentGroup::AttachmentGroup(World& world, std::string_view name, bool staticDraw)
  :world(world),definition(loadAttachments(name)),nodes(definition->nodes.size()),staticDraw(staticDraw) {
  for(size_t i=0;i<nodes.size();++i) {
    const auto& src=definition->nodes[i];
    auto& node=nodes[i];
    if(src.parent==UINT32_MAX) {
      // A stock root is the socket itself. Layer roots specify an offset from it.
      node.local=definition->slotLocal ? matrix(src.pose) : Matrix4x4::mkIdentity();
      } else {
      node.local=matrix(definition->nodes[src.parent].pose);
      node.local.inverse();
      node.local.mul(matrix(src.pose));
      if(!src.particle.empty())
        nodes[src.parent].hasFire=true;
      }
    }
  world.attachments.push_back(this);
  }

AttachmentGroup::~AttachmentGroup() {
  std::erase(world.attachments,this);
  }

void AttachmentGroup::Node::move() {
  const auto pos=position();
  if(model) {
    model->setObjMatrix(transform);
    model->setTexturePosition(pos);
    }
  if(light) {
    light->setPosition(pos);
    light->setYaw(std::atan2(transform[0][2],transform[0][0]));
    }
  if(collision) collision->setObjMatrix(transform);
  if(particles) particles->setObjMatrix(transform);
  }

void AttachmentGroup::setObjMatrix(const Matrix4x4& socket) {
  for(size_t i=0;i<nodes.size();++i) {
    const auto& src=definition->nodes[i];
    auto& node=nodes[i];
    node.transform=src.parent==UINT32_MAX ? socket : nodes[src.parent].transform;
    node.transform.mul(node.local);
    node.transform.set(3,1,node.transform.at(3,1)+src.up);
    node.move();
    }
  if(!placed) {
    placed=true;
    tick();
    }
  }

void AttachmentGroup::tick() {
  if(!placed) return;
  const auto* residency=world.chunkResidency();
  for(size_t i=0;i<nodes.size();++i) {
    const auto& src=definition->nodes[i];
    auto& node=nodes[i];
    const auto pos=node.position();
    if(src.sound)
      world.sound()->updateAttachment(node.voice,*src.sound,pos);

    bool changed=false;
    // A held torch can cross an empty cell or move outside the landscape table.
    using State=ChunkResidency::State;
    const auto previous=node.model || node.light ? State::Far : State::Outside;
    const bool visible=!residency ||
        residency->desired(ChunkId::fromPosition(pos.x,pos.z),previous)!=State::Outside;
    const bool decal=src.sprite && src.facing==asset::SpriteAlignment::NONE;
    if(src.collision && !node.collision) {
      if(auto* mesh=Resources::loadMesh(src.mesh))
        node.collision.emplace(*mesh,*world.physic(),false,node.transform);
      }
    if(!visible) {
      node.model.reset();
      node.light.reset();
      } else {
      if(!node.model && (!src.mesh.empty() || decal)) {
        if(decal)
          node.model.emplace(world.addDecalView(*src.sprite));
        else if(auto* mesh=Resources::loadMesh(src.mesh))
          node.model.emplace(world.addStaticView(mesh,staticDraw));
        changed=true;
        }
      if(src.light && !node.light && (src.light->on || src.light->is_static)) {
        auto& light=node.light.emplace(world.addLight(*src.light));
        light.configureLamp(*src.light,src.lamp,node.hasFire);
        const float height=-node.local.at(3,1);
        if(src.parent!=UINT32_MAX && height>15 && height<140)
          light.setVolOffsetY(height);
        changed=true;
        }
      }

    if(!src.particle.empty() || (src.sprite && !decal)) {
      if(!world.isInPfxRange(pos))
        node.particles.reset();
      else if(!node.particles) {
        if(src.sprite)
          node.particles.emplace(world,*src.sprite,src.facing,src.bias);
        else
          node.particles.emplace(world,src.particle,src.lamp.flicker.active() ? &src.lamp.flicker : nullptr);
        node.particles->setObjMatrix(node.transform);
        node.particles->setLooped(true);
        node.particles->setActive(true);
        }
      }
    if(changed) node.move();
    }
  }
