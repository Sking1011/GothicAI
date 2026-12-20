<script setup lang="ts">
const props = defineProps<{ lang: Lang; other: string; current?: string }>();
const { url, base } = useLinks();
const ui = UI[props.lang];
const s = site.settings;
const links = [
  ["home", ui.project, ""], ["roadmap", ui.roadmap, "roadmap/"],
  ["tasks", ui.tasks, "roadmap/#tasks"], ["devlog", ui.devlog, "posts/"],
] as const;
</script>

<template>
  <header class="bar">
    <div class="bar-in">
      <a class="mark" :href="url(lang)"><img :src="`${base}static/brand/lockup.svg`" width="127" height="32" :alt="s.title ?? 'Gothic AI'"></a>
      <nav :aria-label="ui.menu">
        <a v-for="[key, label, route] in links" :key="key" :href="url(lang, route)" :aria-current="current === key ? 'page' : undefined">{{ label }}</a>
      </nav>
      <div class="bar-links">
        <a v-if="s.telegram" :href="s.telegram">{{ ui.telegram }}</a>
        <a v-if="s.repo" :href="s.repo" class="repo-link">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5a11.8 11.8 0 0 0-3.7 23c.6.1.8-.3.8-.6v-2.2c-3.3.7-4-1.4-4-1.4-.5-1.4-1.3-1.7-1.3-1.7-1.1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1.1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.7-1.6-2.6-.3-5.3-1.3-5.3-5.9 0-1.3.4-2.3 1.2-3.2-.1-.3-.5-1.5.1-3.1 0 0 1-.3 3.2 1.2a11 11 0 0 1 5.9 0c2.2-1.5 3.2-1.2 3.2-1.2.6 1.6.2 2.8.1 3.1.8.9 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.4 5.9.4.4.8 1.1.8 2.2v3.2c0 .4.2.7.8.6A11.8 11.8 0 0 0 12 .5Z"/></svg>
          GitHub
        </a>
        <a :href="other" :hreflang="ui.other_lang" :lang="ui.other_lang" :aria-label="ui.other">{{ ui.other_lang.toUpperCase() }}</a>
      </div>
    </div>
  </header>
</template>
