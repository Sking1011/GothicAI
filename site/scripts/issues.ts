// Run before the Pages build. Only public, displayable issue data goes into the generated site.
import { execFileSync } from "node:child_process";
import { snapshot } from "../lib/issues";

function collect(kind: "issues" | "pullRequests", fields: string) {
  const query = `query($endCursor: String) {
    repository(owner: "kaifaty", name: "GothicAI") {
      ${kind}(first: 50, after: $endCursor, states: OPEN, orderBy: {field: UPDATED_AT, direction: DESC}) {
        nodes { number ${fields} }
        pageInfo { hasNextPage endCursor }
      }
    }
  }`;
  const pages = JSON.parse(execFileSync("gh", ["api", "graphql", "--paginate", "--slurp", "-f", `query=${query}`],
    { encoding: "utf8", maxBuffer: 32 * 1024 * 1024 }));
  return pages.flatMap((page: any) => page.data.repository[kind].nodes);
}

const issues = snapshot(
  collect("issues", "title body bodyText labels(first: 100) { nodes { name } } assignees(first: 100) { nodes { login } }"),
  collect("pullRequests", "body closingIssuesReferences(first: 100) { nodes { number repository { nameWithOwner } } }"),
);
console.log(JSON.stringify(issues));
