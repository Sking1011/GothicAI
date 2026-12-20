<script setup lang="ts">
import { roadmap } from "../../lib/roadmap";

type Post = (typeof site.posts)[number];
const props = defineProps<{
  post: Post; lang: Lang; level: 2 | 3; feature?: boolean; compact?: boolean; demo?: { title: string; text: string };
}>();
const { url, base } = useLinks();
const ui = UI[props.lang];
const v = props.post.versions[props.lang]!;
const stage = roadmap.index.get(topics[props.post.slug] ?? "");
</script>

<template>
  <li data-reveal :data-topic="stage?.id || 'project'" :class="{ featured: feature }">
    <a class="card" :href="url(lang, `posts/${post.slug}/`)">
      <span v-if="!compact" class="pic">
        <SitePicture v-if="v.cover" :src="`/media/${post.slug}/${v.cover}`" :width="v.wide ? 1280 : 540" :height="v.wide ? 720 : 960"
          :widths="feature && v.wide ? [720, 1280] : [360, 540]" :sizes="feature ? '(max-width: 48rem) 100vw, 50vw' : '(max-width: 48rem) 85vw, 30vw'"
          :loading="feature ? 'eager' : 'lazy'" decoding="async" />
        <img v-else class="seal" :src="`${base}static/brand/favicon.svg`" width="40" height="40" alt="">
        <span v-if="v.youtube" class="badge">{{ v.wide ? ui.video : ui.short }}</span>
      </span>
      <span class="card-copy">
        <time v-if="!demo" :datetime="post.day">{{ stage?.[lang].label || ui.project }} · {{ post.date[lang] }}</time>
        <component :is="`h${level}`">{{ demo?.title || v.title }}</component>
        <span v-if="!compact" class="sum">{{ demo?.text || v.summary }}</span>
      </span>
    </a>
  </li>
</template>
