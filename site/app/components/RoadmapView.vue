<script setup lang="ts">
import { roadmap } from "../../lib/roadmap";

const { lang } = defineProps<{ lang: Lang }>();
const ru = lang === "ru";
const { url, absolute, base } = useLinks();
const repo = site.settings.repo;
const issues = site.issues;
const orphan = ru ? "Без этапа" : "Unassigned";
const { all, final, remaining } = roadmap;
const title = ru ? "Карта развития" : "Project roadmap";
const lead = ru
  ? "Цель — пройти Gothic I, II и III одной кампанией. Пока герой в Колонии, на материке тоже идёт жизнь."
  : "Our goal is one continuous campaign through Gothic I, II and III. While you’re in the Colony, life continues on the mainland.";
const states = ru
  ? { done: "База готова", active: "В работе", prototype: "Прототип", available: "Можно начать", planned: "Ждёт условий" }
  : { done: "Base ready", active: "In progress", prototype: "Prototype", available: "Ready to start", planned: "Waiting" };
const find = roadmap.get;
const path = (s: typeof final) => [...s.ancestors, s.id].map((k) => find(k)[lang].label).join(" › ");
function relationLabel(key: string) {
  const stage = find(key);
  const label = stage[lang].label;
  return stage.parent && all.some((other) => other !== stage && other[lang].label === label)
    ? `${find(stage.parent)[lang].label} › ${label}`
    : label;
}
const state = (s: typeof final) =>
  s.status === "planned" && s.needs.every((id) => find(id).status === "done") ? "available" : s.status;
const starts = (s: typeof final) =>
  s.parent === "trilogy" || s.id === "modkit"
    ? all.filter((t) => t.ancestors.includes(s.id) && state(t) === "available")
    : [];
const outside = (s: typeof final, keys: string[]) => keys.filter((key) => find(key).parent !== s.id);
const file = (path: string) => `${repo}/blob/main/${path}`;
function draftBody(s: typeof final) {
  const copy = s[lang];
  return [
    `[${path(s)}](${absolute(url(lang, "roadmap/"))}#${s.id})`,
    `## ${ru ? "Что сделать и как проверить" : "Deliverable and verification"}\n${copy.check}`,
    `## ${ru ? "С чего начать" : "Where to start"}\n- [${s.start}](${file(s.start)})\n- [${copy.title || copy.label}](${file(s.source)})`,
  ].join("\n\n");
}

const totals = new Map(site.graph.nodes.map((n) => [n.id, n.total]));
const count = (id: string) => totals.get(id) ?? 0;
const linked = (id: string) => issues.filter((issue) => issue.stage === id);
const other = otherLang(lang);
</script>

<template>
  <SitePage
    :lang="lang"
    :title="title"
    :description="lead"
    :here="url(lang, 'roadmap/')"
    :other="url(other, 'roadmap/')"
    current="roadmap"
    cls="atlas-page"
  >
    <section class="roadmap" :data-helios="base + 'atlas/roadmap.js'" :data-repo="repo">
      <div class="atlas">
        <header>
          <div class="brand">
            <a :href="url(lang)" aria-label="Gothic AI">
              <img :src="base + 'static/brand/favicon.svg'" alt="" />
              <b>Gothic AI</b>
            </a>
            <h1>{{ title }}</h1>
          </div>
          <nav class="tabs" id="layers" :aria-label="ru ? 'Связи' : 'Graph layers'">
            <button data-layer="all" aria-pressed="true">
              <svg viewBox="0 0 24 24"><path d="M3 5l6-3 6 3 6-3v17l-6 3-6-3-6 3zM9 2v17M15 5v17" /></svg>
              {{ ru ? "Карта" : "Map" }}
            </button>
            <button data-layer="tree" aria-pressed="false">
              <svg viewBox="0 0 24 24"><path d="M9 3h6v5H9zM3 16h6v5H3zM15 16h6v5h-6zM6 16v-4h12v4M12 12V8" /></svg>
              {{ ru ? "Иерархия" : "Hierarchy" }}
            </button>
            <button data-layer="deps" aria-pressed="false">
              <svg viewBox="0 0 24 24">
                <path d="M4 5h5q3 0 3 4v6q0 4 4 4h5m-4-4 4 4-4 4M12 11V9q0-4 4-4h5m-4-4 4 4-4 4" />
              </svg>
              {{ ru ? "Зависимости" : "Dependencies" }}
            </button>
          </nav>
          <div class="tools">
            <a class="lang" :href="url(other, 'roadmap/')" :hreflang="other" :lang="other" :aria-label="UI[lang].other">
              {{ other.toUpperCase() }}
            </a>
            <button
              id="search"
              :aria-label="ru ? 'Поиск по карте' : 'Search map'"
              :title="ru ? 'Поиск по карте (/)' : 'Search map (/)'"
            >
              <svg viewBox="0 0 24 24">
                <circle cx="10.5" cy="10.5" r="7" />
                <path d="m16 16 6 6" />
              </svg>
              <span>{{ ru ? "Поиск" : "Search" }}</span>
              <kbd>/</kbd>
            </button>
            <button
              id="issues"
              :aria-label="ru ? 'Открытые задачи' : 'Open issues'"
              :title="ru ? 'Открытые GitHub Issues' : 'Open GitHub issues'"
            >
              <svg viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="9" />
                <circle cx="12" cy="12" r="2" fill="currentColor" />
              </svg>
              {{ ru ? "Задачи" : "Issues" }}
              <b>{{ issues.length }}</b>
            </button>
          </div>
        </header>
        <div class="workspace">
          <section id="map" :aria-label="ru ? 'Интерактивная карта' : 'Interactive roadmap'">
            <div id="canvas"></div>
            <small v-if="site.preview" class="preview">{{ ru ? "Пример привязок" : "Stage preview" }}</small>
            <small id="refresh-error" role="status" hidden>
              {{
                ru ? "Не удалось обновить карту. Показаны последние данные." : "Refresh failed. Showing the last snapshot."
              }}
            </small>
            <canvas id="contours" aria-hidden="true"></canvas>
            <div id="pins"></div>
            <div id="busy" role="status">{{ ru ? "Загружаем карту…" : "Loading map…" }}</div>
            <div id="tip" hidden></div>
            <div id="guides" hidden>
              <span>{{ ru ? "Зависит от" : "Requires" }}</span>
              <span>{{ ru ? "Открывает" : "Unlocks" }}</span>
            </div>
          </section>
          <aside hidden>
            <div class="panel-bar">
              <span id="overline"></span>
              <button :aria-label="ru ? 'Закрыть' : 'Close'" id="close">×</button>
            </div>
            <div id="content"></div>
          </aside>
        </div>
        <footer>
          <div class="left">
            <div class="tabs" id="dimensions">
              <button aria-pressed="true" data-mode="2d">2D</button>
              <button aria-pressed="false" data-mode="3d">3D</button>
            </div>
            <span id="total"></span>
          </div>
          <div class="legend">
            <span class="hier">{{ ru ? "Подраздел" : "Subsection" }}</span>
            <span class="need">{{ ru ? "Зависимость" : "Dependency" }}</span>
            <span hidden class="before">{{ ru ? "Зависит от" : "Requires" }}</span>
            <span hidden class="after">{{ ru ? "Открывает" : "Unlocks" }}</span>
            <span class="badgeKey">
              <b>#</b>
              {{ ru ? "Задачи в ветке" : "Issues in branch" }}
            </span>
          </div>
          <div class="tools">
            <div class="tabs">
              <button id="out" :aria-label="ru ? 'Отдалить' : 'Zoom out'">−</button>
              <button
                id="percent"
                :title="ru ? 'Сбросить масштаб' : 'Reset zoom'"
                :aria-label="ru ? 'Сбросить масштаб' : 'Reset zoom'"
              >
                100%
              </button>
              <button id="in" :aria-label="ru ? 'Приблизить' : 'Zoom in'">+</button>
            </div>
            <button
              id="fit"
              :aria-label="ru ? 'Показать весь граф' : 'Fit graph'"
              :title="ru ? 'Показать весь граф' : 'Fit graph'"
            >
              <svg viewBox="0 0 24 24">
                <path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6" />
                <circle cx="12" cy="12" r="3" />
              </svg>
            </button>
            <button
              id="expand"
              :aria-label="ru ? 'На весь экран' : 'Full screen'"
              :title="ru ? 'На весь экран' : 'Full screen'"
            >
              <svg viewBox="0 0 24 24"><path d="M14 3h7v7m0-7-8 8M3 14v7h7m-7 0 8-8" /></svg>
            </button>
          </div>
        </footer>
        <dialog id="find" aria-labelledby="heading">
          <div class="panel-bar">
            <h2 id="heading">{{ ru ? "Поиск по карте" : "Search map" }}</h2>
            <button :aria-label="ru ? 'Закрыть поиск' : 'Close search'" data-close>×</button>
          </div>
          <input
            type="search"
            id="query"
            :placeholder="ru ? 'Например, анимация или #2154' : 'Try animation or #2154'"
            autocomplete="off"
            :aria-label="ru ? 'Название или номер' : 'Name or number'"
          />
          <div id="filters" hidden>
            <p class="bind-help" hidden>
              {{
                ru
                  ? "Откройте issue на GitHub и оставьте одну метку этапа"
                  : "Open an issue on GitHub and set a single stage label"
              }}
              <code />
              .
            </p>
            <select class="stage-filter" :aria-label="ru ? 'Этап' : 'Stage'">
              <option value="">{{ ru ? "Все этапы" : "All stages" }}</option>
              <option v-for="s in all" :key="s.id" :value="s.id">{{ path(s) }}</option>
              <option value="unassigned">{{ orphan }}</option>
            </select>
            <div class="issue-filter">
              <button type="button" data-status="" aria-pressed="true">{{ ru ? "Все" : "All" }}</button>
              <button type="button" data-status="working" aria-pressed="false">{{ ru ? "В работе" : "In progress" }}</button>
              <button type="button" data-status="help" aria-pressed="false">{{ ru ? "Нужна помощь" : "Help wanted" }}</button>
              <button type="button" data-status="beginner" aria-pressed="false">
                {{ ru ? "Для новичков" : "Good first issue" }}
              </button>
            </div>
          </div>
          <div id="results"></div>
        </dialog>
        <dialog class="road-draft" aria-labelledby="draft-title">
          <form method="dialog"><button :aria-label="ru ? 'Закрыть' : 'Close'">×</button></form>
          <p class="eyebrow">{{ ru ? "Контрибьюторам" : "For contributors" }}</p>
          <h2 id="draft-title">{{ ru ? "Черновик задачи" : "Task draft" }}</h2>
          <label>
            {{ ru ? "Направление" : "Area" }}
            <select>
              <option v-for="s in all" :key="s.id" :value="s.id">{{ path(s) }}</option>
            </select>
          </label>
          <label>
            {{ ru ? "Задача" : "Task" }}
            <textarea name="title" rows="2" required maxlength="160" />
          </label>
          <label>
            {{ ru ? "Описание в Markdown" : "Markdown description" }}
            <textarea name="body" rows="7" required />
          </label>
          <p>
            {{
              ru
                ? "Сохраните ссылку в первой строке, чтобы задача попала на карту после публикации в GitHub."
                : "Keep the first line with the stage link to place the issue on the map after submitting it to GitHub."
            }}
          </p>
          <p>
            {{ ru ? "Перед публикацией проверьте " : "Before submitting, check " }}
            <a :href="repo + '/issues'" target="_blank" rel="noopener">{{ ru ? "открытые задачи" : "open issues" }}</a>
            {{ ru ? "и" : "and" }}
            <a :href="file('CONTRIBUTING.md')" target="_blank" rel="noopener">
              {{ ru ? "правила участия" : "the contributor guide" }}
            </a>
            . {{ ru ? "GitHub откроет форму для проверки." : "GitHub opens a form for review." }}
          </p>
          <div class="actions">
            <a class="button" target="_blank" rel="noopener">{{ ru ? "Открыть в GitHub" : "Open in GitHub" }} ↗</a>
            <button type="button" class="copy-task" aria-live="polite">{{ ru ? "Скопировать" : "Copy draft" }}</button>
          </div>
        </dialog>
      </div>
      <div class="road-notes">
        <h1>{{ title }}</h1>
        <p>{{ lead }}</p>
        <p v-if="site.preview">{{ ru ? "Пример привязок" : "Stage preview" }}</p>
        <p class="no-gpu" role="status">
          {{
            ru
              ? "Интерактивная карта недоступна. Ниже все разделы и задачи."
              : "Interactive map unavailable. Browse all stages and issues below."
          }}
        </p>
        <nav class="road-links">
          <a v-for="s in all.filter((n) => !n.parent)" :key="s.id" :href="'#' + s.id">{{ s[lang].label }}</a>
        </nav>
        <div id="tasks" class="road-links">
          <a id="help" :href="repo + '/issues'">GitHub Issues ↗</a>
          <a v-for="t in issues" :key="t.number" :href="'#issue-' + t.number">#{{ t.number }}</a>
        </div>
        <article v-if="issues.some((i) => !i.stage)" id="unassigned" :data-label="orphan" tabindex="-1">
          <div class="road-status">
            GitHub Issues
            <a href="#main" class="map-return">{{ ru ? "К карте" : "Map" }} ×</a>
          </div>
          <h2>{{ orphan }}</h2>
          <p>
            {{
              ru
                ? "Для привязки оставьте в GitHub одну метку этапа, например stage:physics."
                : "To assign a stage, keep one stage label on GitHub, such as stage:physics."
            }}
          </p>
          <IssueList :lang="lang" :tickets="issues.filter((i) => !i.stage)" />
        </article>
        <article
          v-for="s in all"
          :id="s.id"
          :key="s.id"
          :data-label="s[lang].label"
          :data-alt="s[other].label"
          :data-status="s.status"
          :data-source="s.source"
          :data-start="s.start"
          tabindex="-1"
        >
          <div class="road-status">
            <i :class="state(s)" />
            {{ s[lang].label }} · {{ states[state(s)] }}
            <a href="#main" class="map-return">{{ ru ? "К карте" : "Map" }} ×</a>
            <a class="stage-source" :href="file(s.source)" target="_blank" rel="noopener">
              {{ ru ? "Источник" : "Source" }} ↗
            </a>
          </div>
          <nav v-if="s.ancestors.length" class="crumbs" :aria-label="ru ? 'Путь' : 'Path'">
            <a v-for="key in s.ancestors" :key="key" :href="'#' + key">{{ find(key)[lang].label }}</a>
          </nav>
          <h2>{{ s[lang].title || s[lang].label }}</h2>
          <p class="now" v-if="s[lang].now">{{ s[lang].now }}</p>
          <div v-if="starts(s).length" class="road-links">
            <a v-for="task in starts(s)" :key="task.id" :href="'#' + task.id">
              <i class="available" />
              {{ states.available }} · {{ task[lang].task }}
            </a>
          </div>
          <template v-if="remaining.get(s.id)?.some((stage) => stage.depth > 2)">
            <h3>{{ ru ? "До финала" : "Needed for the full campaign" }}</h3>
            <div class="road-links road-gaps">
              <a v-for="gap in remaining.get(s.id)" :key="gap.id" :href="'#' + gap.id">
                <i :class="state(gap)" :title="states[state(gap)]" />
                {{ gap[lang].label }}
              </a>
            </div>
          </template>
          <template v-if="s.children.length">
            <h3>{{ ru ? "Подразделы" : "Subsections" }} · {{ s.children.length }}</h3>
            <div class="subsections">
              <a v-for="key in s.children" :key="key" :href="'#' + key">
                <i :class="state(find(key))" />
                {{ find(key)[lang].label }}
                <small v-if="s.needs.includes(key)">{{ ru ? "· условие этапа" : "· prerequisite" }}</small>
                <small v-else-if="s.unlocks.includes(key)">{{ ru ? "· после этапа" : "· follows this stage" }}</small>
                <span v-if="count(key)">{{ ru ? "Задачи" : "Issues" }} · {{ count(key) }}</span>
              </a>
            </div>
          </template>

          <div v-if="outside(s, s.needs).length || outside(s, s.unlocks).length" class="road-relations">
            <template v-for="(keys, rel) in { needs: outside(s, s.needs), opens: outside(s, s.unlocks) }" :key="rel">
              <div v-if="keys.length">
                <h3>{{ rel === "needs" ? (ru ? "Зависит от" : "Requires") : ru ? "Открывает" : "Unlocks" }}</h3>
                <div class="road-links">
                  <a v-for="k in keys" :key="k" :href="'#' + k">
                    <i :class="state(find(k))" :title="states[state(find(k))]" />
                    {{ relationLabel(k) }}
                  </a>
                </div>
              </div>
            </template>
          </div>
          <div class="stage-issues">
            <div class="issue-head">
              <h3>{{ site.preview ? (ru ? "Пример привязок" : "Stage preview") : "GitHub Issues" }}</h3>
            </div>
            <IssueList v-if="linked(s.id).length || !count(s.id)" :lang="lang" :tickets="linked(s.id)" />
            <p v-else class="no-issues">
              {{ ru ? "Все открытые задачи находятся в подразделах." : "All open issues are in subsections." }}
            </p>
          </div>

          <h3 v-if="s[lang].goal">
            {{ s.status === "done" ? (ru ? "Что работает" : "What works") : ru ? "Цель этапа" : "Goal" }}
          </h3>
          <p class="goal" v-if="s[lang].goal">{{ s[lang].goal }}</p>
          <div class="idea">
            <h3>{{ ru ? "Идея задачи" : "Task idea" }}</h3>
            <p class="task-idea">{{ s[lang].task }}</p>
            <p class="check">{{ s[lang].check }}</p>
          </div>
          <form class="task-form" method="get" :action="repo + '/issues/new'">
            <input type="hidden" name="title" :value="s[lang].task" />
            <input type="hidden" name="body" :value="draftBody(s)" />
            <input type="hidden" name="labels" :value="'stage:' + s.id" />
            <button type="submit" class="button draft-open">
              <svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M3 21 17 7M7 17l1-7C10 4 15 3 22 2c0 6-2 10-5 12l-4 1 2 1-4 1H7Z" />
              </svg>
              {{ ru ? "Составить задачу" : "Draft a task" }}
            </button>
          </form>
        </article>
      </div>
    </section>
  </SitePage>
</template>

<style src="../assets/roadmap.css"></style>
