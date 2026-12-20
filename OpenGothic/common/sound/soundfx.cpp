#include <cstdlib>
#include "soundfx.h"
#include "gameservices.h"
#include "loadprobe.h"
#include "utils/ascii.h"

#include <Tempest/Log>
#include <Tempest/SoundDevice>

#include "resources.h"
#include "utils/string_frm.h"

SoundFx::Cache::~Cache() {
  if(LoadProbe::enabled())
    Tempest::Log::i("[sound-cache] bytes=",bytes," peak=",peak," entries=",files.size(),
                    " hits=",hits," evictions=",evictions," bypasses=",bypasses);
  }

SoundFx::Buffer SoundFx::Cache::load(const std::string& file) {
  if(file.empty())
    return {};
  std::unique_lock lock(sync);
  if(auto it=files.find(file); it!=files.end()) {
    ++hits;
    recent.splice(recent.begin(),recent,it->second);
    return it->second->sound;
    }

  // Resource loading can call an external content provider.
  lock.unlock();
  auto decoded=Resources::loadSoundBuffer(file);
  if(decoded.isEmpty())
    return {};
  auto sound=std::make_shared<Tempest::Sound>(std::move(decoded));
  lock.lock();
  const auto size=Tempest::SoundDevice::bufferSize(*sound);
  if(size>budget) {
    ++bypasses;
    return sound;
    }
  auto [it,inserted]=files.try_emplace(file);
  if(!inserted) {
    recent.splice(recent.begin(),recent,it->second);
    return it->second->sound;
    }
  try {
    recent.push_front({file,sound});
    }
  catch(...) {
    files.erase(it);
    throw;
    }
  it->second=recent.begin();
  bytes+=size;
  while(bytes>budget || files.size()>256) {
    bytes-=Tempest::SoundDevice::bufferSize(*recent.back().sound);
    files.erase(recent.back().file);
    recent.pop_back();
    ++evictions;
    }
  peak=std::max(peak,bytes);
  return sound;
  }

SoundFx::SoundFx(Cache& cache, std::string_view s, Source source) : cache(&cache) {
  if(source==Source::File) {
    std::string file(s);
    if(cache.load(file))
      inst.push_back({std::move(file)});
    return;
    }
  debugName = std::string(s);
  if(s.empty())
    return;
  implLoad(s);
  if(inst.size()!=0)
    return;
  // lowcase?
  std::string name = std::string(s);
  for(auto& i:name)
    i = GothicText::asciiUpper(i);

  if(name!=s) {
    implLoad(name);
    if(inst.size()!=0)
      return;
    }

  const auto slash  = s.find_last_of("/\\");
  const auto base   = (slash==std::string_view::npos) ? s : s.substr(slash+1);
  const bool isWav  = name.size()>=4 && name.compare(name.size()-4, 4, ".WAV")==0;
  const bool isOgg  = name.size()>=4 && name.compare(name.size()-4, 4, ".OGG")==0;
  const bool noExt  = base.find('.')==std::string_view::npos;

  if(isWav || isOgg || noExt) {
    if(cache.load(debugName))
      inst.push_back({debugName});
    else if(name!=s && cache.load(name))
      inst.push_back({name});
    }

  if(inst.size()==0)
    Tempest::Log::d("unable to load sound fx: ",name);
  }

SoundFx::Sample SoundFx::selectSample() const {
  if(inst.size()==0)
    return {};
  const auto& var = inst[size_t(std::rand())%inst.size()];
  if(std::getenv("OPENGOTHIC_SOUND_LOG")!=nullptr)
    Tempest::Log::i("sfx play: ",debugName.empty() ? std::string("<raw>") : debugName," vol ",var.vol,var.loop ? " loop" : "");
  return {cache->load(var.file),var.vol,var.loop};
  }

Tempest::SoundEffect SoundFx::load(Tempest::SoundDevice &dev, bool& loop) const {
  const auto sample = selectSample();
  if(sample.sound==nullptr)
    return Tempest::SoundEffect();
  Tempest::SoundEffect effect = dev.load(*sample.sound);
  effect.setVolume(sample.volume);
  loop = sample.loop;
  return effect;
  }

bool SoundFx::addVariant(const Def::SoundEffect& sfx) {
  if(!cache->load(sfx.file))
    return false;
  inst.push_back({sfx.file,float(sfx.vol)/127.f,sfx.loop!=0});
  return true;
  }

void SoundFx::implLoad(std::string_view s) {
  addVariant(GameServices::inst().soundEffect(s));
  for(int i=1;i<100;++i) {
    string_frm name(s,"_A",i);
    if(!addVariant(GameServices::inst().soundEffect(name)))
      break;
    }
  }
