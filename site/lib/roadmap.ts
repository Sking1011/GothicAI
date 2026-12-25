import data from "../content/roadmap.json";

type Copy = { label: string; title?: string; now?: string; goal?: string; task: string; check: string };
type Stage = {
  id: string; parent: string | null; needs: string[]; status: string; issues?: number[];
  source: string; start: string; ru: Copy; en: Copy;
};
type Milestone = Stage & {
  ancestors: string[]; children: string[]; unlocks: string[]; depth: number;
};

// Containment determines what appears as the reader zooms. Only explicit prerequisites block work.
export function plan(input: Stage[]) {
  const assignments = new Map<number, string>();
  const index = new Map<string, Milestone>();
  for (const stage of input) {
    const { id, status } = stage;
    if (index.has(id) || !/^[a-z][a-z0-9-]*$/.test(id) || ["map", "tasks", "help", "unassigned"].includes(id) || id.startsWith("issue-")) {
      throw new Error(`Invalid or duplicate stage: ${id}`);
    }
    if (stage.parent !== null && !stage.parent) throw new Error(`Missing parent for ${id}`);
    if (!["done", "active", "prototype", "planned"].includes(status)) throw new Error(`Invalid status for ${id}`);
    for (const number of stage.issues ?? []) {
      if (!Number.isSafeInteger(number) || number < 1 || assignments.has(number)) {
        throw new Error(`Invalid or duplicate issue ${number} for ${id}`);
      }
      assignments.set(number, id);
    }
    index.set(id, { ...stage, ancestors: [], children: [], unlocks: [], depth: 1 });
  }
  const get = (id: string) => {
    const node = index.get(id);
    if (!node) throw new Error(`Unknown stage: ${id}`);
    return node;
  };
  const all = [...index.values()];
  const visiting = new Set<string>(), checked = new Set<string>();
  function visit(stage: Milestone) {
    if (checked.has(stage.id)) return;
    if (visiting.has(stage.id)) throw new Error(`Dependency cycle at ${stage.id}`);
    visiting.add(stage.id);
    for (const key of stage.needs) {
      const before = get(key);
      visit(before);
      before.unlocks.push(stage.id);
    }
    visiting.delete(stage.id);
    checked.add(stage.id);
  }
  for (const node of all) {
    visit(node);
    if (node.parent) get(node.parent).children.push(node.id);
    for (let parent = node.parent; parent; parent = get(parent).parent) {
      if (node.ancestors.includes(parent)) throw new Error(`Hierarchy cycle at ${parent}`);
      node.ancestors.unshift(parent);
    }
    node.depth = node.ancestors.length + 1;
  }
  const final = get("final");
  if (final.parent || final.unlocks.length) throw new Error("Final must be a top-level goal");
  // Follow only the dependencies of the campaign. Optional experiments stay in their branch.
  const required = new Set<string>();
  function include(id: string) {
    if (required.has(id)) return;
    required.add(id);
    get(id).needs.forEach(include);
  }
  include(final.id);
  const remaining = new Map<string, Milestone[]>();
  for (const stage of all) {
    const root = stage.ancestors[0];
    if (!root || stage.status !== "planned" || !required.has(stage.id)) continue;
    if (!remaining.has(root)) remaining.set(root, []);
    remaining.get(root)!.push(stage);
  }
  const levels = Math.max(...all.map(s => s.depth));
  return { all, index, final, levels, get, assignments, remaining };
}

export const roadmap = plan(data.stages);
