#pragma once

#include <Tempest/SoundEffect>
#include <Tempest/Sound>
#include <list>
#include <memory>
#include <mutex>
#include <unordered_map>
#include <vector>

#include "records/definitions.h"

class SoundFx {
  public:
    using Buffer = std::shared_ptr<const Tempest::Sound>;

    // Effects have stable addresses in the game. Only their decoded samples
    // participate in eviction. A selected sample owns its buffer until use.
    class Cache {
      public:
        explicit Cache(size_t budget = 16*1024*1024) : budget(budget) {}
        ~Cache();
        Buffer load(const std::string& file);

      private:
        struct Entry {
          std::string file;
          Buffer      sound;
          };
        const size_t budget;
        size_t bytes=0, peak=0, hits=0, evictions=0, bypasses=0;
        std::mutex sync;
        std::list<Entry> recent;
        std::unordered_map<std::string,std::list<Entry>::iterator> files;
      };

    enum class Source { Effect, File };
    SoundFx(Cache& cache, std::string_view name, Source source=Source::Effect);
    SoundFx(SoundFx&&)=default;
    SoundFx& operator=(SoundFx&&)=default;

    struct Sample {
      Buffer                sound;
      float                 volume = 0.f;
      bool                  loop = false;
      };

    // A silent simulation still selects the native variant (including its RNG draw).
    Sample selectSample() const;
    Tempest::SoundEffect load(Tempest::SoundDevice& dev, bool& loop) const;

  private:
    struct SoundVar {
      std::string file;
      float       vol  = 1.f;
      bool        loop = false;
      };

    Cache*                cache;
    std::vector<SoundVar> inst;
    std::string           debugName;
    void implLoad    (std::string_view name);
    bool addVariant  (const Def::SoundEffect& sfx);
  };

