import type { Issue } from "./issues";
import { roadmap } from "./roadmap";

// x, y, branch radius, starting angle, colour and elevation in Helios world units.
// Landscape and portrait projections share this layout, as do both languages.
const roots: Record<string, [number, number, number, number, string, number]> = {
  modkit: [580, 207, 87, 0.47, "#63d6a1", -24],
  models: [-485, 92, 135, 0.3, "#40d6bc", -80],
  media: [-604, -219, 70, 2.4, "#98aaff", 106],
  visual: [-375, -226, 72, 0.72, "#e597f9", -171],
  engine: [-147, 218, 87, 0.66, "#64b8ff", 108],
  physics: [-157, -46, 85, 2.56, "#ffb169", -39],
  world: [-111, -261, 57, 1.35, "#9bda86", 43],
  ai: [126, 228, 86, 1.1, "#c09aff", -172],
  simulation: [108, -30, 88, -0.35, "#6fdcfa", 112],
  mechanics: [363, 222, 90, 0.85, "#f57f99", 30],
  regions: [290, -15, 66, 1, "#ffdc85", -40],
  trilogy: [493, -137, 145, (-5 * Math.PI) / 6, "#eca576", -85],
  final: [126, -260, 64, 2.5, "#ffcf74", -140],
};

type Point = { id: string; x: number; y: number; z: number; tint: string };
type Edge = [string, string, "contains" | "unlocks" | "issue"];

export function atlasLayout(issues: Issue[]) {
  const edges: Edge[] = [];
  const nodes = roadmap.all.map((s) => {
    if (s.parent) edges.push([s.parent, s.id, "contains"]);
    for (const id of s.needs) edges.push([id, s.id, "unlocks"]);
    const topic = s.ancestors[0] ?? s.id;
    if (!roots[topic]) throw Error("Missing roadmap centre for " + topic);
    return {
      id: s.id,
      parent: s.parent,
      topic,
      depth: s.depth,
      tint: roots[topic][4],
      x: 0,
      y: 0,
      z: 0,
      angle: 0,
      total: 0,
    };
  });
  const index = new Map(nodes.map((n) => [n.id, n]));
  function place(n: (typeof nodes)[number], x: number, y: number, angle: number) {
    const [, , radius, , , z] = roots[n.topic]!;
    Object.assign(n, { x, y, angle, z: z + Math.sin(2 * angle + n.depth) * n.depth * 16 });
    const children = roadmap.get(n.id).children;
    const wide = n.depth === 1 || (n.depth === 2 && ["models", "trilogy"].includes(n.topic));
    const distance =
      n.depth === 1
        ? radius
        : n.depth === 2
          ? n.topic === "trilogy"
            ? 65
            : n.topic === "models"
              ? 53
              : 41
          : n.topic === "trilogy"
            ? 37
            : 25;
    children.forEach((key, i) => {
      const arc = wide ? (2 * Math.PI) / children.length : Math.min(1.38, 3.55 / Math.max(1, children.length - 1));
      const b =
        n.id === "trilogy"
          ? angle - arc * i
          : angle + arc * (wide ? i : i - (children.length - 1) / 2) + 0.087 * Math.sin(7 * i + radius);
      const length = distance * (n.id === "trilogy" ? 1 : 1 + 0.09 * Math.sin(i * 2.7 + angle));
      place(index.get(key)!, x + Math.cos(b) * length, y + Math.sin(b) * length, b);
    });
  }
  for (const n of nodes)
    if (!n.parent) {
      const [x, y, , a] = roots[n.id]!;
      place(n, x, y, a);
    }

  // Sort for stable placement even when unrelated GitHub edits reorder the collector response.
  const tickets: (Point & { issue: Issue })[] = [];
  const counts = new Map<string | null, number>();
  for (const issue of [...issues].sort((a, b) => a.number - b.number)) {
    const id = "issue-" + issue.number;
    if (tickets.at(-1)?.id === id || !Number.isSafeInteger(issue.number)) throw Error("Invalid issue " + id);
    const i = counts.get(issue.stage) ?? 0;
    counts.set(issue.stage, i + 1);
    const tint = "#ffd46f";
    if (!issue.stage) {
      tickets.push({ id, issue, tint, x: 594 + 40 * (i % 3), y: 302 - 40 * Math.floor(i / 3), z: 0 });
      continue;
    }
    const parent = index.get(issue.stage);
    if (!parent) throw Error("Unknown issue stage " + issue.stage);
    for (const key of [parent.id, ...roadmap.get(parent.id).ancestors]) index.get(key)!.total++;
    const b = parent.angle + i * 2;
    const radius = 33 * Math.sqrt(1 + Math.floor(i / 3));
    tickets.push({
      id,
      issue,
      tint,
      x: parent.x + Math.cos(b) * radius,
      y: parent.y + Math.sin(b) * radius,
      z: parent.z + 28,
    });
    edges.push([parent.id, id, "issue"]);
  }

  // Resolve overlaps once at build time, outside the browser's render loop.
  const points: Point[] = [...nodes, ...tickets];
  const gaps = [...nodes.map((n) => [0, 31, 20, 13][n.depth] ?? 11), ...tickets.map(() => 17)];
  for (let tick = 0; tick < 45; tick++) {
    for (let i = 0; i < points.length; i++)
      for (let j = i + 1; j < points.length; j++) {
        const a = points[i]!,
          b = points[j]!;
        const dx = b.x - a.x,
          dy = b.y - a.y,
          gap = gaps[i]! + gaps[j]!;
        if (Math.abs(dx) >= gap || Math.abs(dy) >= gap) continue;
        const d = Math.hypot(dx, dy);
        if (d >= gap) continue;
        const shift = ((gap - d) / Math.max(0.001, d)) * 0.51;
        a.x -= dx * shift;
        a.y -= dy * shift;
        b.x += dx * shift;
        b.y += dy * shift;
      }
  }
  // Avoid publishing a different snapshot for subpixel differences between JS runtimes.
  for (const point of points) {
    point.x = Math.round(point.x * 100) / 100;
    point.y = Math.round(point.y * 100) / 100;
    point.z = Math.round(point.z * 100) / 100;
  }
  return { nodes: nodes.map(({ angle, ...point }) => point), tickets, edges };
}
