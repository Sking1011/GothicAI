import Network from "helios-network";
import { issueStatus } from "../utils/atlas";

export const ru = document.documentElement.lang === "ru";
export const $ = (selector) => document.querySelector(".roadmap " + selector);

// The prerendered articles supply the translated text, source links and task forms.
// The same compact graph snapshot is used for both languages and both projections.
export async function readGraph({ nodes: points, tickets: open, edges }) {
  const stages = points.map(({ id, parent, topic, depth, tint, x, y, z }, i) => {
    const article = document.getElementById(id);
    if (!article?.dataset.status) throw Error("Missing roadmap stage " + id);
    const { label, alt, status, source, start } = article.dataset;
    const text = (selector) => article.querySelector(selector)?.textContent;
    return {
      i,
      key: id,
      parent,
      topic,
      depth,
      tint,
      x,
      y,
      z,
      kind: "stage",
      Name: label,
      alt,
      status,
      source,
      start,
      title: text("h2"),
      now: text(".now"),
      goal: text(".goal"),
      task: text(".task-idea"),
      check: text(".check"),
      gaps: Array.from(article.querySelectorAll(".road-gaps a"), (a) => a.hash.slice(1)),
    };
  });
  const index = new Map(stages.map((n) => [n.key, n]));
  const get = (key) => index.get(key);
  const tickets = open.map(({ id, issue, tint, x, y, z }, i) => {
    const parent = get(issue.stage);
    const [title, now] = ru ? issue.ru : issue.en;
    const n = {
      i: stages.length + i,
      key: id,
      kind: "issue",
      parent: issue.stage,
      topic: parent?.topic ?? "",
      Name: "#" + issue.number,
      title,
      now,
      tint,
      x,
      y,
      z,
      issue,
      state: issueStatus(issue, ru ? "ru" : "en"),
      status: issue.working ? "working" : "open",
    };
    index.set(id, n);
    return n;
  });
  const nodes = [...stages, ...tickets];
  const roots = stages.filter((s) => !s.parent);
  const types = edges.map((e) => e[2]);
  const pairs = edges.map(([from, to]) => [get(from).i, get(to).i]);
  const net = await Network.create({ directed: true, initialNodes: nodes.length });
  try {
    net.addEdges(pairs);
    net.nodeAttribute(
      "Name",
      nodes.map((n) => n.Name),
      { type: "string" },
    );
    net.nodeAttribute(
      "radius",
      nodes.map((n) => (n.issue ? 15 : ([0, 30, 13, 8.5, 6.5][n.depth] ?? 6.5))),
      { type: "float" },
    );
    net.nodeAttribute(
      "ticket",
      nodes.map((n) => Number(!!n.issue)),
      { type: "float" },
    );
    net.nodeAttribute(
      "groupId",
      nodes.map((n) => (n.issue ? roots.length : roots.indexOf(get(n.topic)))),
      { type: "float" },
    );
    for (const name of ["_helios_visuals_position", "plane", "portrait", "space", "portraitSpace"]) {
      const portrait = name.startsWith("portrait");
      const space = name === "space" || name === "portraitSpace";
      const coords = nodes.map((n) => [portrait ? n.y : n.x, portrait ? -n.x : n.y, space ? n.z : 0]);
      net.nodeAttribute(name, coords, { type: "float", dimension: 3 });
    }
    net.edgeAttribute(
      "linkType",
      types.map((t) => ["contains", "unlocks", "issue"].indexOf(t)),
      { type: "float" },
    );
  } catch (error) {
    net.dispose();
    throw error;
  }
  const links = (s, out, kind) => {
    const { nodes: ids, edges } = out ? net.getOutNeighbors(s.i) : net.getInNeighbors(s.i);
    return Array.from(ids, (id, k) => (types[edges[k]] === kind ? nodes[id] : null)).filter(Boolean);
  };
  const parents = (s) => (s.parent ? [...parents(get(s.parent)), get(s.parent)] : []);
  const path = (s) => [...parents(s), s].map((t) => t.Name).join(" › ");
  const byBranch = new Map(stages.map((s) => [s.key, []]));
  for (const t of tickets) for (const s of parents(t)) byBranch.get(s.key).push(t);
  const under = (s) => byBranch.get(s.key) ?? [];
  const deps = (s) => links(s, false, "unlocks");
  const unlocks = (s) => links(s, true, "unlocks");
  return { net, nodes, get, stages, tickets, types, links, parents, path, under, deps, unlocks };
}
