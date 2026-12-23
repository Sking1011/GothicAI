<script setup lang="ts">
const { lang } = defineProps<{ lang: Lang }>();
const h = site.home[lang];
const hero = site.hero;
const { base } = useLinks();
const ru = lang === "ru";
const lines = h.dialogue as { hero?: boolean; name: string; text: string }[];
</script>

<template>
  <section class="scene">
    <div class="scene-in">
      <div class="scene-head">
        <ShortPlayer :youtube="hero.youtube" :poster="`/static/${hero.poster}`" :loop="`${base}static/${hero[`loop_${lang}`]}`" :label="UI[lang].play" :alt="h.video_alt" />
        <p class="note">{{ h.dialogue_note }}</p>
      </div>
      <div class="dialogue">
        <SectionHead :title="ru ? 'Разговор с Ксардасом' : 'Speaking to Xardas'" :eyebrow="h.dialogue_label"/>
        <p v-for="line in lines.slice(0, 2)" :key="line.text" class="line" :class="line.hero ? 'by-hero' : 'by-npc'">
          <span class="who">{{ line.name }}</span><span class="said">{{ line.text }}</span>
        </p>
        <details>
          <summary>{{ ru ? "Читать разговор целиком" : "Read the full exchange" }}</summary>
          <p v-for="line in lines.slice(2)" :key="line.text" class="line" :class="line.hero ? 'by-hero' : 'by-npc'">
            <span class="who">{{ line.name }}</span><span class="said">{{ line.text }}</span>
          </p>
          <p class="claim-text" data-words>{{ h.claim }}</p>
        </details>
        <details>
          <summary>{{ h.how_title }}</summary>
          <DiaryFlow :lang="lang" />
          <ColonyPeople :lang="lang" />
        </details>
      </div>
    </div>
  </section>
</template>
