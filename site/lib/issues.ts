import { issues as preview } from "../content/roadmap";
import { roadmap } from "./roadmap";

export type Issue = {
  number: number;
  stage: string | null;
  prs: number[];
  working: boolean;
  help: boolean;
  beginner: boolean;
  assignees: string[];
  en: string[];
  ru: string[];
};

export const previewIssues: Issue[] = preview.map(i => ({
  ...i, stage: roadmap.assignments.get(i.number) ?? null, prs: i.pr ? [i.pr] : [], working: !!i.pr, help: !!i.help, beginner: false, assignees: [],
}));

type Ticket = {
  number: number; title: string; body: string; bodyText: string;
  labels: { nodes: { name: string }[] };
  assignees: { nodes: { login: string }[] };
};
type Pull = {
  number: number; body: string;
  closingIssuesReferences: { nodes: { number: number; repository: { nameWithOwner: string } }[] };
};

// Use explicit same-repository references. Incidental mentions in discussions are not work signals.
export function snapshot(tickets: Ticket[], pulls: Pull[]): Issue[] {
  const links = pulls.map(pr => {
    const ids = new Set(pr.closingIssuesReferences.nodes
      .filter(i => i.repository.nameWithOwner.toLowerCase() === "kaifaty/gothicai").map(i => i.number));
    const text = pr.body.replace(/```[^]*?```|<!--[^]*?-->|^>.*$/gm, "");
    for (const m of text.matchAll(/\b(?:refs?|closes?|fix(?:es)?|resolves?)\s*:?\s*((?:(?:kaifaty\/GothicAI)?#\d+[\t ,]*)+)/gi)) {
      for (const n of m[1]!.matchAll(/#(\d+)/g)) ids.add(Number(n[1]));
    }
    return { number: pr.number, ids };
  });
  return tickets.map(ticket => {
    const labels = ticket.labels.nodes.map(l => l.name.toLowerCase());
    const stages = labels.filter(l => l.startsWith("stage:")).map(l => l.slice(6));
    // Contributors without label permission can still use the first line of the site's task draft.
    // An explicit label overrides the original draft, including a move to a different stage.
    const body = ticket.body.trimStart().replace(/^# [^\r\n]+\r?\n\s*/, "");
    const draft = body.match(/^\[[^\]\r\n]+\]\(https:\/\/kaifaty\.github\.io\/GothicAI\/(?:ru\/)?roadmap\/#([a-z0-9-]+)\)[ \t]*(?:\r?\n|$)/)?.[1];
    const candidate = stages.length ? stages[0] : draft ?? roadmap.assignments.get(ticket.number);
    const stage = stages.length <= 1 && candidate && roadmap.index.has(candidate) ? candidate : null;
    const prs = links.filter(p => p.ids.has(ticket.number)).map(p => p.number);
    const excerpt = ticket.bodyText.replace(/\s+/g, " ").trim();
    const copy = [ticket.title, excerpt.length > 300 ? excerpt.slice(0, 300) + "…" : excerpt];
    return {
      number: ticket.number, stage, prs, working: labels.includes("in progress") || prs.length > 0,
      help: labels.includes("help wanted"), beginner: labels.includes("good first issue"),
      assignees: ticket.assignees.nodes.map(a => a.login), en: copy, ru: copy,
    };
  });
}
