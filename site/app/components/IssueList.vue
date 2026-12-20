<script setup lang="ts">
import type { Issue } from "../../lib/issues";
const { lang, tickets } = defineProps<{ lang: Lang; tickets: Issue[] }>();
const ru = lang === "ru";
const repo = site.settings.repo;
</script>

<template>
  <div class="issue-list">
    <details v-for="issue in tickets" :key="issue.number" :id="'issue-' + issue.number" :data-issue="issue.number">
      <summary>
        <span class="issue-meta" :class="{ help: issue.help, working: issue.working }">
          #{{ issue.number }} · {{ issueStatus(issue, lang) }}
          <template v-for="pr in issue.prs" :key="pr"> · PR #{{ pr }}</template>
        </span>
        {{ issue[lang][0] }}
      </summary>
      <p class="assignees">{{ ru ? "Исполнители" : "Assignees" }} · {{ issue.assignees.map(name => '@' + name).join(', ') || (ru ? 'не назначены' : 'none') }}</p>
      <p>{{ issue[lang][1] }}</p>
      <a :href="repo + '/issues/' + issue.number" target="_blank" rel="noopener">Issue #{{ issue.number }} ↗</a>
      <a v-for="pr in issue.prs" :key="pr" :href="repo + '/pull/' + pr" target="_blank" rel="noopener">PR #{{ pr }} ↗</a>
    </details>
    <p v-if="!tickets.length" class="no-issues">{{ ru ? "К этапу пока не привязали задачи." : "No issues linked to this stage yet." }}</p>
  </div>
</template>
