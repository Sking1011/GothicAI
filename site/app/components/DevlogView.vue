<script setup lang="ts">
import { roadmap } from "../../lib/roadmap";
const { lang } = defineProps<{ lang: Lang }>();
const { url } = useLinks();
const h = site.home[lang];
const ui = UI[lang];
const posts = site.posts.filter(p => p.versions[lang]);
const areas = new Set(posts.map(p => topics[p.slug] || "project"));
</script>

<template>
  <SitePage :lang="lang" :title="h.devlog_title" :description="h.devlog_lede" :here="url(lang, 'posts/')" :other="url(otherLang(lang), 'posts/')" current="devlog">
    <section class="devlog">
      <SectionHead :title="h.devlog_title" :level="1"><a class="arrow" :href="url(lang, 'feed.xml')">{{ ui.feed }}</a></SectionHead>
      <p class="lede">{{ h.devlog_lede }}</p>
      <div class="topic-filter" hidden>
        <button type="button" value="" aria-pressed="true">{{ ui.all_posts }}</button>
        <button v-for="id in areas" :key="id" type="button" :value="id" aria-pressed="false">{{ roadmap.index.get(id)?.[lang].label || ui.project }}</button>
      </div>
      <ol class="cards" reversed>
        <PostCard v-for="(post,i) in posts" :key="post.slug" :post="post" :lang="lang" :level="2" :feature="i===0"/>
      </ol>
    </section>
  </SitePage>
</template>
