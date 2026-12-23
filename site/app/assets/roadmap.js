import { camera } from "./roadmap-camera.js";
import { glyph } from "./terrain.js";
import { $, ru, readGraph } from "./roadmap-data.js";

const repo = document.querySelector(".roadmap").dataset.repo;
const t = (r, e) => (ru ? r : e);
const words = ru
  ? { done: "База готова", active: "В работе", prototype: "Прототип", planned: "В плане" }
  : { done: "Base ready", active: "In progress", prototype: "Prototype", planned: "Planned" };
const esc = (x) =>
  String(x ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const anchor = (url, label) =>
  `<a class="action" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)} ↗</a>`;

function drafts(page) {
  const stages = new Map(Array.from(page.querySelectorAll(".road-notes article"), (el) => [el.id, el]));
  const draft = page.querySelector(".road-draft");
  const area = draft.querySelector("select");
  const title = draft.querySelector("[name=title]");
  const body = draft.querySelector("[name=body]");
  const github = draft.querySelector(".button");
  const copy = draft.querySelector(".copy-task");
  const copyLabel = copy.textContent;
  const edits = new Map();
  // Use the native GitHub form as the single source for the editable draft.
  function fill() {
    const form = stages.get(area.value).querySelector(".task-form");
    const source = new URL(edits.get(area.value) || form.action);
    if (!edits.has(area.value)) source.search = new URLSearchParams(new FormData(form));
    title.value = source.searchParams.get("title");
    body.value = source.searchParams.get("body");
    github.href = source.href;
    copy.textContent = copyLabel;
  }
  area.addEventListener("change", fill);
  function edit() {
    const url = new URL(github.href);
    url.searchParams.set("title", title.value);
    url.searchParams.set("body", body.value);
    edits.set(area.value, url.href);
    github.href = url.href;
    copy.textContent = copyLabel;
  }
  title.addEventListener("input", edit);
  body.addEventListener("input", edit);
  github.addEventListener("click", (event) => {
    if (!title.reportValidity() || !body.reportValidity()) event.preventDefault();
  });
  copy.addEventListener("click", async () => {
    if (!title.reportValidity() || !body.reportValidity()) return;
    try {
      await navigator.clipboard.writeText("# " + title.value + "\n\n" + body.value);
      copy.textContent = ru ? "Скопировано" : "Copied";
    } catch {
      body.select();
      copy.textContent = ru ? "Скопируйте выделенный текст" : "Copy the selected text";
    }
  });

  return (key) => {
    area.value = key;
    fill();
    draft.showModal();
  };
}

function inspector({ nodes, get, stages, tickets, parents, path, under, links, deps, unlocks }, go, toggle, draft) {
  const roots = stages.filter((s) => !s.parent);
  const name = (s) => (s.kind === "issue" ? s.Name + " · " + s.title : s.Name);
  const trail = (s) =>
    s.kind === "issue" && !s.parent
      ? t("Без раздела", "Unassigned")
      : parents(s)
          .map((t) => t.Name)
          .join(" › ");
  const ready = (s) => s.status === "planned" && deps(s).every((n) => n.status === "done");
  const state = (s) => s.state || (ready(s) ? t("Можно начать", "Ready to start") : words[s.status]);
  const count = (s) => (s.kind === "issue" ? 0 : under(s).length);
  const forms = new Intl.PluralRules("ru");
  const countLabel = (n, one, few, many) => n + " " + ({ one, few, many }[forms.select(n)] || many);
  $("#total").textContent = ru
    ? countLabel(roots.length, "направление", "направления", "направлений") +
      " · " +
      countLabel(stages.length, "этап", "этапа", "этапов")
    : roots.length + " areas · " + stages.length + " stages";
  $("#issues b").textContent = tickets.length;
  const groups = [...roots, { key: "", Name: t("Без раздела", "Unassigned") }];
  function row(n, full = false, host, note) {
    const isIssue = n.kind === "issue";
    const hint =
      full || isIssue
        ? [trail(n), state(n)].filter(Boolean).join(" · ")
        : n.parent && n.parent !== host?.key
          ? get(n.parent).Name
          : state(n);
    const head = isIssue ? `<strong>${esc(n.Name)}</strong> ${esc(n.title)}` : esc(n.Name);
    return `<a class="row ${isIssue ? "ticket" : ""}" href="#${n.key}" style="--tint:${n.tint}">
      ${glyph(n)}<span>${head}<small>${esc(note || hint)}${n.issue?.prs.length ? " · PR #" + esc(n.issue.prs.join(", #")) : ""}</small></span>${count(n) ? '<b class="tally">' + count(n) + "</b>" : ""}</a>`;
  }
  function card(n) {
    const issue = n.kind === "issue",
      target = issue && n.parent ? get(n.parent) : n;
    const children = links(target, true, "contains"),
      before = deps(target),
      after = unlocks(target);
    const tasks = under(target);
    const first =
      target.key === "modkit" || target.key === "trilogy" || target.parent === "trilogy"
        ? stages.filter((s) => parents(s).includes(target) && ready(s))
        : [];
    const childNote = (s) =>
      [
        state(s),
        before.includes(s)
          ? t("условие этого этапа", "prerequisite")
          : after.includes(s)
            ? t("после этого этапа", "follows this stage")
            : "",
      ]
        .filter(Boolean)
        .join(" · ");
    const external = (s) => issue || s.parent !== target.key;
    const section = (title, rows, kind = "", note) =>
      rows.length
        ? `<section><h3 class="${kind}">${title} <em>${rows.length}</em></h3>${rows.map((a) => row(a, false, target, note?.(a))).join("")}</section>`
        : "";
    $("aside").hidden = false;
    $("aside").style.setProperty("--tint", n.tint);
    $("#overline").innerHTML =
      `${glyph(n)} ${issue ? "GitHub " + esc(n.Name) : esc(n.Name)} <span class="state ${n.status}">${state(n)}</span>`;
    $("#content").innerHTML = `<div class="crumbs">${parents(n)
      .map((p) => '<a href="#' + p.key + '">' + esc(p.Name) + "</a>")
      .join(" › ")}</div>
      <h2>${esc(n.title || n.Name)}</h2>
      ${issue && !n.parent ? "<p>" + t("Задача пока без раздела. Добавьте на GitHub метку нужного этапа.", "Unassigned. Add a stage label on GitHub.") + "</p>" : ""}
      ${n.now ? "<p>" + esc(n.now) + "</p>" : ""}
      ${n.issue?.assignees.length ? "<p>" + t("Исполнители", "Assignees") + " · " + esc(n.issue.assignees.join(", ")) + "</p>" : ""}
      ${issue ? anchor(repo + "/issues/" + n.issue.number, t("Открыть в GitHub", "Open on GitHub")) + n.issue.prs.map((id) => anchor(repo + "/pull/" + id, "PR #" + id)).join("") : ""}
      ${!issue && before.length + after.length ? `<button class="action" id="related">${t("Показать зависимости", "Show dependencies")} <span>${before.length + after.length}</span></button>` : ""}
      ${issue ? "" : section(t("Открытые задачи", "Open issues"), tasks, "work") + section(t("Можно начать", "Ready to start"), first, "prerequisite", (s) => s.task) + section(t("Подразделы", "Subsections"), children, "", childNote)}
      ${section(t("Зависит от", "Requires"), before.filter(external), "prerequisite")}${section(t("Открывает", "Unlocks"), after.filter(external), "enables")}
      ${!issue && n.gaps.length ? "<details><summary>" + t("До финала", "Needed for the full campaign") + " · " + n.gaps.length + "</summary>" + n.gaps.map((key) => row(get(key))).join("") + "</details>" : ""}
      ${n.goal ? "<h3>" + t("Цель", "Goal") + "</h3><p>" + esc(n.goal) + "</p>" : ""}
      ${issue ? "" : "<h3>" + t("Задача для участника", "Task for contributors") + "</h3><p>" + esc(n.task) + "</p>"}
      ${target.check ? "<h3>" + t("Проверка этапа", "Verification") + "</h3><p>" + esc(target.check) + "</p>" : ""}
      ${
        issue
          ? ""
          : `<button class="action" id="draft">${t("Составить задачу", "Draft an issue")}</button>
      <button class="action" id="assign">${t("Привязать существующую задачу", "Link existing issue")}</button>`
      }
      ${[target.source, target.start]
        .filter(Boolean)
        .map((p, i) =>
          anchor(
            p.startsWith("https://") ? p : repo + "/blob/main/" + p,
            i ? t("С чего начать", "Where to start") : t("Исходный материал", "Source"),
          ),
        )
        .join("")}`;
    $("#content").scrollTop = 0;
    if (!issue) {
      $("#draft").onclick = () => draft(n.key);
      $("#assign").onclick = () => find(true, null, "", n.key);
    }
    if ($("#related")) $("#related").onclick = toggle;
  }
  const dialog = $("#find"),
    input = $("#query"),
    out = $("#results");
  const filters = $("#filters"),
    stage = $(".stage-filter"),
    bind = $(".bind-help");
  const norm = (s) => s.toLowerCase().replaceAll("ё", "е");
  function render() {
    const term = norm(input.value.trim());
    const issues = !filters.hidden;
    const status = $(".issue-filter [aria-pressed=true]").dataset.status;
    const list =
      stage.value === "unassigned" ? tickets.filter((n) => !n.parent) : stage.value ? under(get(stage.value)) : tickets;
    const match = (n) => !term || norm([n.key, name(n), n.title, n.alt, path(n)].join(" ")).includes(term);
    const rows = issues
      ? list.filter(
          (n) =>
            match(n) &&
            (!dialog.dataset.assign || n.parent !== dialog.dataset.assign) &&
            (!status || n.issue[status] || (status === "help" && n.issue.beginner)),
        )
      : term
        ? nodes.filter(match).sort((a, b) => +norm(b.Name).includes(term) - +norm(a.Name).includes(term))
        : roots;
    $("#heading").textContent = issues
      ? t("Открытые задачи", "Open issues") + " · " + rows.length
      : t("Поиск по карте", "Search map");
    const html =
      issues && !stage.value
        ? groups
            .map((r) => {
              const subset = rows.filter((n) => n.topic === r.key);
              return subset.length
                ? "<h3>" +
                    esc(r.Name) +
                    " <em>" +
                    subset.length +
                    "</em></h3>" +
                    subset.map((n) => row(n, true)).join("")
                : "";
            })
            .join("")
        : rows.map((n) => row(n, true)).join("");
    out.innerHTML = html || "<p>" + t("Задач или разделов не найдено", "No matching issues or sections") + "</p>";
    if (dialog.dataset.assign) {
      for (const a of out.querySelectorAll("a")) {
        a.href = repo + "/issues/" + get(a.hash.slice(1)).issue.number;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
      }
    }
    out.scrollTop = 0;
  }
  function filter(status) {
    for (const b of filters.querySelectorAll("button"))
      b.setAttribute("aria-pressed", String(b.dataset.status === status));
    render();
  }
  function find(issues = false, branch = null, key = "", assign = "") {
    filters.hidden = !issues;
    stage.value = branch?.key || (key === "unassigned" ? key : "");
    dialog.dataset.assign = assign;
    bind.hidden = !assign;
    bind.querySelector("code").textContent = "stage:" + assign;
    input.value = "";
    filter(key === "help" ? "help" : "");
    if (!dialog.open) dialog.showModal();
    input.focus();
  }
  for (const b of filters.querySelectorAll("button")) b.onclick = () => filter(b.dataset.status);
  stage.onchange = input.oninput = render;
  out.onclick = (e) => {
    const a = e.target.closest("a");
    if (!a || a.target) return;
    e.preventDefault();
    dialog.close();
    go(get(a.hash.slice(1)));
  };
  input.onkeydown = (e) => {
    if (e.key === "Enter") out.querySelector("a")?.click();
  };
  $("[data-close]").onclick = () => dialog.close();
  dialog.onclick = (e) => {
    if (e.target === dialog) dialog.close();
  };
  dialog.onclose = () => {
    if (["#tasks", "#help", "#unassigned"].includes(location.hash)) {
      history.replaceState(null, "", location.pathname + location.search);
      $(".lang").hash = "";
    }
  };
  $("#search").onclick = () => find();
  $("#issues").onclick = () => find(true);
  if (dialog.open) render();
  return {
    card,
    find,
    info: (n) => `<small>${esc([trail(n), state(n)].filter(Boolean).join(" · "))}</small>${esc(name(n))}`,
  };
}

export async function openMap(page) {
  const url = new URL("./graph.json", import.meta.url);
  const draft = drafts(page);
  async function snapshot() {
    const response = await fetch(url, { cache: "no-cache", signal: AbortSignal.timeout(20000) });
    if (!response.ok) throw Error("Roadmap HTTP " + response.status);
    return response.text();
  }
  let last = await snapshot();
  const replace = await camera(await readGraph(JSON.parse(last)), (...args) => inspector(...args, draft));
  page.classList.add("ready");
  page.classList.remove("loading");

  // Only refresh a visible page. Never clear a good graph on a failed or partial Pages update.
  let pending = false;
  async function refresh() {
    if (document.hidden || pending) return;
    pending = true;
    try {
      const data = await snapshot();
      if (data !== last) {
        await replace(await readGraph(JSON.parse(data)));
        last = data;
      }
      $("#refresh-error").hidden = true;
    } catch (error) {
      console.warn("Could not refresh the roadmap", error);
      $("#refresh-error").hidden = false;
    } finally {
      pending = false;
    }
  }
  document.addEventListener("visibilitychange", refresh);
  window.addEventListener("focus", refresh);
  window.setInterval(refresh, 60000);
}
