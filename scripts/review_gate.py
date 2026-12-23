#!/usr/bin/env python3
"""Verify that a PR has a trusted, independent review on its exact head SHA.

Read-only, fail-closed gate prototype. Accepted independent review confirmations
on the exact current `head_sha` (provided the PR is not a draft, has zero
unresolved review threads, zero active `CHANGES_REQUESTED` reviews from trusted
reviewers, and zero Codex findings on `head_sha`):

1. Codex Code Review (`chatgpt-codex-connector[bot]`):
   summary comment on exact `head_sha` with `status == "completed"`,
   `has_any_findings == False`, and `has_unresolved_findings in (False, None)`.
2. Independent Trusted GitHub PR Approval (`APPROVED` review on exact `head_sha`):
   latest decisive review (`APPROVED` / `CHANGES_REQUESTED` / `DISMISSED`) by a
   GitHub account strictly distinct from `pr_author` that is either a repository
   `OWNER`/`MEMBER`/`COLLABORATOR` or explicitly allowlisted via
   `REVIEW_GATE_TRUSTED_REVIEWERS` / `--trusted-reviewers` (for example, a
   dedicated read-only reviewer GitHub App or bot whose credentials are isolated
   from the coding agent).

No `github-actions` check-run fallback is accepted by default, because a PR can
modify `pull_request` workflow YAML. Author self-review comments, author
`COMMENTED` or `APPROVED` reviews, approvals from untrusted accounts, missing,
stale, pending, skipped, cancelled, failed, or unbacked quota states all fail
closed (non-zero exit code).

Usage:
    python3 scripts/review_gate.py check --pr <PR-number> [--head-sha <SHA>] [--wait 0] [--json]
"""

from __future__ import annotations

import argparse
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from datetime import datetime
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

CODEX_BOT = "chatgpt-codex-connector[bot]"
SUMMARY = "<!-- codex-pull-request-review-summary -->"
STATE = re.compile(r"^<!-- codex-review-state:v1 (.+?) -->$", re.MULTILINE)
FAILED_AT = re.compile(
    r'^\| [^|]*\*\*Code Review\*\* \| [^|]*\*\*Failed\*\* <relative-time datetime="([^"]+)"',
    re.MULTILINE,
)
QUOTA_PREFIXES = (
    "You have reached your Codex usage limits for code reviews.",
    "Codex usage limits have been reached for code reviews.",
)

TRUSTED_ASSOCIATIONS = frozenset({"OWNER", "MEMBER", "COLLABORATOR"})
DECISIVE_REVIEW_STATES = frozenset({"APPROVED", "CHANGES_REQUESTED", "DISMISSED"})
PENDING_CODEX_STATUSES = frozenset({"queued", "pending", "running", "in_progress"})
SKIPPED_CODEX_STATUSES = frozenset({"skipped", "cancelled", "canceled", "neutral"})
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


@dataclass(frozen=True)
class CodexEvaluation:
    state: str  # passed | findings | quota_exhausted | pending | stale | skipped | failed | missing
    message: str
    summary_url: str | None = None
    quota_url: str | None = None


@dataclass(frozen=True)
class GateResult:
    passed: bool
    retryable: bool
    # passed | missing | stale | pending | skipped | failed | quota_unbacked | changes_requested | blocked
    status: str
    head_sha: str
    reason: str
    source: str | None = None
    reviewer: str | None = None
    evidence_url: str | None = None
    quota_url: str | None = None
    unresolved_threads: int = 0
    changes_requested_by: tuple[str, ...] = ()


def _parse_csv(raw: str | None) -> frozenset[str]:
    if not raw:
        return frozenset()
    return frozenset(part.strip() for part in raw.split(",") if part.strip())


def _parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        parsed = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def evaluate_codex(head_sha: str, comments: Iterable[dict[str, Any]]) -> CodexEvaluation:
    """Inspect comments authored exclusively by chatgpt-codex-connector[bot]."""
    bot_comments = [
        c for c in comments
        if isinstance(c, dict) and (c.get("user") or {}).get("login") == CODEX_BOT
    ]
    summary = next(
        (c for c in reversed(bot_comments) if str(c.get("body") or "").startswith(SUMMARY)),
        None,
    )
    if summary is None:
        return CodexEvaluation("missing", "No Codex Code Review summary found.")

    body = str(summary.get("body") or "")
    url = summary.get("html_url")
    match = STATE.search(body)
    if not match:
        return CodexEvaluation(
            "missing",
            "Codex summary has no structured review state yet.",
            summary_url=url,
        )
    try:
        payload = json.loads(match[1])
    except ValueError:
        return CodexEvaluation("failed", "Codex summary state JSON is malformed.", summary_url=url)

    review = payload.get("code_review") if isinstance(payload, dict) else None
    if not isinstance(review, dict):
        return CodexEvaluation("failed", "Codex summary is missing code_review metadata.", summary_url=url)

    reviewed_sha = str(review.get("commit_sha") or "")
    if reviewed_sha != head_sha:
        reviewed_short = reviewed_sha[:12] if reviewed_sha else "unknown"
        return CodexEvaluation(
            "stale",
            f"Codex Code Review is stale (reviewed {reviewed_short}, current head is {head_sha[:12]}).",
            summary_url=url,
        )

    status = str(review.get("status") or "").strip().lower()
    if status == "completed":
        has_findings = review.get("has_any_findings")
        has_unresolved = review.get("has_unresolved_findings")
        if has_findings is False and (has_unresolved is False or has_unresolved is None):
            return CodexEvaluation(
                "passed",
                f"Codex Code Review completed without findings on {head_sha[:12]}.",
                summary_url=url,
            )
        if has_findings is True or has_unresolved is True:
            return CodexEvaluation(
                "findings",
                f"Codex Code Review reported findings on {head_sha[:12]}.",
                summary_url=url,
            )
        return CodexEvaluation(
            "failed",
            f"Codex Code Review completed with ambiguous finding flags on {head_sha[:12]}.",
            summary_url=url,
        )

    if status in PENDING_CODEX_STATUSES:
        return CodexEvaluation(
            "pending",
            f"Codex Code Review status is {status!r} on {head_sha[:12]}.",
            summary_url=url,
        )

    if status in SKIPPED_CODEX_STATUSES:
        return CodexEvaluation(
            "skipped",
            f"Codex Code Review status is {status!r} on {head_sha[:12]}; failing closed.",
            summary_url=url,
        )

    if status == "failed":
        failed_match = FAILED_AT.search(body)
        failed_at = _parse_iso(failed_match[1]) if failed_match else None
        if failed_at is not None:
            for comment in reversed(bot_comments):
                c_body = str(comment.get("body") or "")
                if c_body.startswith(QUOTA_PREFIXES):
                    posted = _parse_iso(comment.get("created_at"))
                    if posted is not None and 0 <= (posted - failed_at).total_seconds() <= 60:
                        return CodexEvaluation(
                            "quota_exhausted",
                            f"Codex Code Review quota exhausted on {head_sha[:12]}.",
                            summary_url=url,
                            quota_url=comment.get("html_url"),
                        )
        return CodexEvaluation(
            "failed",
            f"Codex Code Review failed on {head_sha[:12]} without a confirmed quota notice.",
            summary_url=url,
        )

    return CodexEvaluation(
        "failed",
        f"Codex Code Review reported unrecognized status {status!r} on {head_sha[:12]}; failing closed.",
        summary_url=url,
    )


def _is_trusted_reviewer(
    login: str,
    author_association: str,
    pr_author: str,
    trusted_reviewers: frozenset[str],
) -> bool:
    if not login or not pr_author:
        return False
    low = login.casefold()
    if low == pr_author.casefold():
        return False
    if author_association in TRUSTED_ASSOCIATIONS:
        return True
    return low in {r.casefold() for r in trusted_reviewers}


def _latest_decisive_reviews(
    reviews: Iterable[dict[str, Any]],
    pr_author: str,
    trusted_reviewers: frozenset[str],
) -> dict[str, dict[str, Any]]:
    """Return latest decisive review per trusted non-author reviewer.

    Fail-closed timestamp ordering:
    - An `APPROVED` review without a valid timezone-aware `submitted_at` cannot
      be ordered reliably against newer blocks and is ignored.
    - A `CHANGES_REQUESTED` or `DISMISSED` review without a valid `submitted_at`
      sorts to `+inf` so it can never be overwritten by an older `APPROVED`.
    """
    ordered: list[tuple[float, int, dict[str, Any]]] = []
    for idx, rev in enumerate(reviews):
        if not isinstance(rev, dict):
            continue
        state = str(rev.get("state") or "").upper()
        if state not in DECISIVE_REVIEW_STATES:
            continue
        login = str((rev.get("user") or {}).get("login") or "")
        assoc = str(rev.get("author_association") or "").upper()
        if not _is_trusted_reviewer(login, assoc, pr_author, trusted_reviewers):
            continue
        ts = _parse_iso(rev.get("submitted_at"))
        if ts is None:
            if state == "APPROVED":
                continue
            sort_key = float("inf")
        else:
            sort_key = ts.timestamp()
        ordered.append((sort_key, idx, rev))

    ordered.sort(key=lambda item: (item[0], item[1]))
    latest: dict[str, dict[str, Any]] = {}
    for _, _, rev in ordered:
        login = str((rev.get("user") or {}).get("login") or "").casefold()
        latest[login] = rev
    return latest


def evaluate_review_gate(
    *,
    pr_author: str,
    head_sha: str,
    is_draft: bool,
    comments: Iterable[dict[str, Any]],
    reviews: Iterable[dict[str, Any]],
    review_threads: Iterable[dict[str, Any]],
    trusted_reviewers: frozenset[str] = frozenset(),
) -> GateResult:
    """Pure deterministic evaluation of the independent review gate on exact head_sha."""
    if not SHA_RE.match(head_sha):
        return GateResult(
            passed=False,
            retryable=False,
            status="failed",
            head_sha=head_sha,
            reason=f"Invalid head SHA: {head_sha!r}.",
        )

    if not pr_author or not pr_author.strip():
        return GateResult(
            passed=False,
            retryable=False,
            status="failed",
            head_sha=head_sha,
            reason="PR author login is missing; failing closed.",
        )

    if is_draft:
        return GateResult(
            passed=False,
            retryable=False,
            status="blocked",
            head_sha=head_sha,
            reason="PR is a draft; mark it ready for review before verification.",
        )

    unresolved_count = sum(
        1 for t in review_threads if not isinstance(t, dict) or t.get("isResolved") is not True
    )

    latest_reviews = _latest_decisive_reviews(reviews, pr_author, trusted_reviewers)
    blocking_reviewers = tuple(
        sorted(
            str((rev.get("user") or {}).get("login") or "")
            for rev in latest_reviews.values()
            if str(rev.get("state") or "").upper() == "CHANGES_REQUESTED"
        )
    )

    if unresolved_count > 0:
        return GateResult(
            passed=False,
            retryable=False,
            status="changes_requested",
            head_sha=head_sha,
            reason=f"{unresolved_count} unresolved review thread(s) remain; address and resolve all threads.",
            unresolved_threads=unresolved_count,
            changes_requested_by=blocking_reviewers,
        )

    if blocking_reviewers:
        return GateResult(
            passed=False,
            retryable=False,
            status="changes_requested",
            head_sha=head_sha,
            reason=f"Active CHANGES_REQUESTED review(s) from: {', '.join(blocking_reviewers)}.",
            changes_requested_by=blocking_reviewers,
        )

    codex = evaluate_codex(head_sha, comments)
    if codex.state == "findings":
        return GateResult(
            passed=False,
            retryable=False,
            status="changes_requested",
            head_sha=head_sha,
            reason=codex.message,
            source="codex",
            reviewer=CODEX_BOT,
            evidence_url=codex.summary_url,
        )

    # Source 1: Clean Codex Code Review on exact head_sha.
    if codex.state == "passed":
        return GateResult(
            passed=True,
            retryable=False,
            status="passed",
            head_sha=head_sha,
            reason=codex.message,
            source="codex",
            reviewer=CODEX_BOT,
            evidence_url=codex.summary_url,
        )

    # Source 2: Independent trusted GitHub PR APPROVED review on exact head_sha.
    stale_approvals: list[tuple[str, str]] = []
    for rev in latest_reviews.values():
        if str(rev.get("state") or "").upper() != "APPROVED":
            continue
        reviewer = str((rev.get("user") or {}).get("login") or "")
        commit_id = str(rev.get("commit_id") or "")
        if commit_id == head_sha:
            return GateResult(
                passed=True,
                retryable=False,
                status="passed",
                head_sha=head_sha,
                reason=f"Independent trusted approval by {reviewer} on exact head SHA {head_sha[:12]}.",
                source="independent_approval",
                reviewer=reviewer,
                evidence_url=rev.get("html_url"),
                quota_url=codex.quota_url,
            )
        stale_approvals.append((reviewer, commit_id[:12] if commit_id else "unknown"))

    # Fail closed on every remaining state.
    if codex.state == "quota_exhausted":
        return GateResult(
            passed=False,
            retryable=False,
            status="quota_unbacked",
            head_sha=head_sha,
            reason=(
                f"Codex quota exhausted on {head_sha[:12]} ({codex.quota_url}), and no independent "
                f"trusted APPROVED review exists on this exact SHA. Author self-review comments "
                f"and untrusted check runs are not accepted."
            ),
            evidence_url=codex.summary_url,
            quota_url=codex.quota_url,
        )

    if codex.state == "skipped":
        return GateResult(
            passed=False,
            retryable=False,
            status="skipped",
            head_sha=head_sha,
            reason=codex.message,
            evidence_url=codex.summary_url,
        )

    if codex.state == "failed":
        return GateResult(
            passed=False,
            retryable=False,
            status="failed",
            head_sha=head_sha,
            reason=codex.message,
            evidence_url=codex.summary_url,
        )

    if codex.state == "stale":
        return GateResult(
            passed=False,
            retryable=True,
            status="stale",
            head_sha=head_sha,
            reason=codex.message,
            evidence_url=codex.summary_url,
        )

    if stale_approvals:
        stale_desc = ", ".join(f"{who}@{sha}" for who, sha in sorted(stale_approvals))
        return GateResult(
            passed=False,
            retryable=True,
            status="stale",
            head_sha=head_sha,
            reason=(
                f"Only stale approval(s) found ({stale_desc}); waiting for an independent "
                f"review on exact head SHA {head_sha[:12]}."
            ),
            evidence_url=codex.summary_url,
        )

    if codex.state == "pending":
        return GateResult(
            passed=False,
            retryable=True,
            status="pending",
            head_sha=head_sha,
            reason=codex.message,
            evidence_url=codex.summary_url,
        )

    return GateResult(
        passed=False,
        retryable=True,
        status="missing",
        head_sha=head_sha,
        reason=codex.message,
        evidence_url=codex.summary_url,
    )


class GitHubClient:
    """Read-only GitHub REST + GraphQL client using GITHUB_TOKEN or local `gh` CLI."""

    def __init__(self, repo: str, token: str | None = None, api_url: str | None = None) -> None:
        self.repo = repo
        self.token = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        self.api_url = (api_url or os.environ.get("GITHUB_API_URL") or "https://api.github.com").rstrip("/")

    def _http_request(
        self,
        url: str,
        *,
        method: str = "GET",
        payload: dict[str, Any] | None = None,
        timeout: float = 30.0,
    ) -> tuple[Any, dict[str, str]]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "gothic-ai-review-gate",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        data = None
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            return body, resp_headers

    def _gh_api(self, endpoint: str, *extra: str, timeout: float = 30.0) -> Any:
        out = subprocess.check_output(
            ["gh", "api", endpoint, *extra],
            text=True,
            timeout=timeout,
        )
        return json.loads(out)

    def _next_link(self, link_header: str | None) -> str | None:
        if not link_header:
            return None
        base = urllib.parse.urlparse(self.api_url)
        for part in link_header.split(","):
            part = part.strip()
            if 'rel="next"' in part:
                match = re.search(r"<([^>]+)>", part)
                if match:
                    candidate = match.group(1)
                    parsed = urllib.parse.urlparse(candidate)
                    if (parsed.scheme, parsed.netloc) != (base.scheme, base.netloc):
                        raise RuntimeError(
                            f"Refusing cross-origin pagination link: {candidate!r}"
                        )
                    return candidate
        return None

    def get_json(self, path: str, *, timeout: float = 30.0) -> Any:
        if self.token:
            body, _ = self._http_request(f"{self.api_url}/repos/{self.repo}/{path}", timeout=timeout)
            return body
        return self._gh_api(f"repos/{self.repo}/{path}", timeout=timeout)

    def get_paginated(self, path: str, *, timeout: float = 30.0) -> list[dict[str, Any]]:
        sep = "&" if "?" in path else "?"
        if self.token:
            items: list[dict[str, Any]] = []
            url: str | None = f"{self.api_url}/repos/{self.repo}/{path}{sep}per_page=100"
            seen_urls: set[str] = set()
            while url:
                if url in seen_urls:
                    raise RuntimeError(f"Detected pagination loop for {path}: {url}")
                seen_urls.add(url)
                body, headers = self._http_request(url, timeout=timeout)
                if not isinstance(body, list) or not all(isinstance(item, dict) for item in body):
                    raise RuntimeError(f"Expected JSON list of objects from {path}, got {type(body).__name__}.")
                items.extend(body)
                url = self._next_link(headers.get("link"))
            return items

        pages = self._gh_api(
            f"repos/{self.repo}/{path}{sep}per_page=100",
            "--paginate",
            "--slurp",
            timeout=timeout,
        )
        if not isinstance(pages, list):
            raise RuntimeError(f"Expected paginated list from gh api for {path}, got {type(pages).__name__}.")
        items = []
        for page in pages:
            if not isinstance(page, list) or not all(isinstance(item, dict) for item in page):
                raise RuntimeError(f"Expected list of objects in page for {path}, got {type(page).__name__}.")
            items.extend(page)
        return items

    def get_review_threads(self, pr_number: int, *, timeout: float = 30.0) -> list[dict[str, Any]]:
        owner, name = self.repo.split("/", 1)
        query = """
        query($owner: String!, $name: String!, $number: Int!, $cursor: String) {
          repository(owner: $owner, name: $name) {
            pullRequest(number: $number) {
              reviewThreads(first: 100, after: $cursor) {
                pageInfo { hasNextPage endCursor }
                nodes {
                  id
                  isResolved
                  isOutdated
                  path
                }
              }
            }
          }
        }
        """
        threads: list[dict[str, Any]] = []
        cursor: str | None = None
        seen_cursors: set[str] = set()
        while True:
            variables = {"owner": owner, "name": name, "number": pr_number, "cursor": cursor}
            if self.token:
                body, _ = self._http_request(
                    f"{self.api_url}/graphql",
                    method="POST",
                    payload={"query": query, "variables": variables},
                    timeout=timeout,
                )
            else:
                args = [
                    "graphql",
                    "-f", f"query={query}",
                    "-f", f"owner={owner}",
                    "-f", f"name={name}",
                    "-F", f"number={pr_number}",
                ]
                if cursor is not None:
                    args += ["-f", f"cursor={cursor}"]
                body = self._gh_api(*args, timeout=timeout)

            if not isinstance(body, dict):
                raise RuntimeError(f"Unexpected GraphQL payload type: {type(body).__name__}.")
            if body.get("errors"):
                raise RuntimeError(f"GraphQL error fetching review threads: {body['errors']}")
            pull_request = ((body.get("data") or {}).get("repository") or {}).get("pullRequest")
            if not isinstance(pull_request, dict):
                raise RuntimeError(f"Pull request #{pr_number} not found in {self.repo}.")
            conn = pull_request.get("reviewThreads")
            if not isinstance(conn, dict):
                raise RuntimeError(f"Missing reviewThreads connection for PR #{pr_number}.")
            nodes = conn.get("nodes")
            if not isinstance(nodes, list) or not all(isinstance(n, dict) for n in nodes):
                raise RuntimeError(f"Malformed reviewThreads nodes for PR #{pr_number}.")
            threads.extend(nodes)
            page_info = conn.get("pageInfo")
            if not isinstance(page_info, dict):
                raise RuntimeError(f"Missing reviewThreads pageInfo for PR #{pr_number}.")
            if not page_info.get("hasNextPage"):
                break
            next_cursor = page_info.get("endCursor")
            if not isinstance(next_cursor, str) or not next_cursor:
                raise RuntimeError(f"Missing endCursor with hasNextPage=true for PR #{pr_number}.")
            if next_cursor in seen_cursors:
                raise RuntimeError(f"Detected reviewThreads cursor loop for PR #{pr_number}: {next_cursor!r}.")
            seen_cursors.add(next_cursor)
            cursor = next_cursor
        return threads


def resolve_repo(explicit: str | None) -> str:
    candidate = explicit or os.environ.get("GITHUB_REPOSITORY")
    if candidate:
        owner, sep, name = candidate.strip().partition("/")
        if not sep or not owner or not name or "/" in name:
            raise ValueError(f"Invalid repository format {candidate!r}; expected owner/name.")
        return f"{owner}/{name}"
    out = subprocess.check_output(
        ["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"],
        text=True,
        timeout=30,
    ).strip()
    owner, sep, name = out.partition("/")
    if not sep or not owner or not name or "/" in name:
        raise RuntimeError("Unable to determine repository; pass --repo owner/name.")
    return f"{owner}/{name}"


def fetch_and_evaluate(
    client: GitHubClient,
    pr_number: int,
    *,
    expected_head_sha: str | None = None,
    trusted_reviewers: frozenset[str] = frozenset(),
) -> GateResult:
    pr = client.get_json(f"pulls/{pr_number}")
    head_sha = str((pr.get("head") or {}).get("sha") or "")
    pr_author = str((pr.get("user") or {}).get("login") or "")
    is_draft = bool(pr.get("draft", False))

    if expected_head_sha and head_sha != expected_head_sha:
        return GateResult(
            passed=False,
            retryable=False,
            status="stale",
            head_sha=head_sha,
            reason=f"PR head SHA changed from {expected_head_sha} to {head_sha}; re-verify the new commit.",
        )

    comments = client.get_paginated(f"issues/{pr_number}/comments")
    reviews = client.get_paginated(f"pulls/{pr_number}/reviews")
    review_threads = client.get_review_threads(pr_number)

    return evaluate_review_gate(
        pr_author=pr_author,
        head_sha=head_sha,
        is_draft=is_draft,
        comments=comments,
        reviews=reviews,
        review_threads=review_threads,
        trusted_reviewers=trusted_reviewers,
    )


def _escape_md_cell(text: str) -> str:
    return text.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def format_markdown_summary(pr_number: int, result: GateResult) -> str:
    verdict = "PASS" if result.passed else "FAIL"
    lines = [
        f"## Independent Review Gate Prototype — PR #{pr_number}: {verdict}",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Status | `{result.status}` |",
        f"| Exact head SHA | `{result.head_sha or 'unknown'}` |",
        f"| Source | `{result.source or 'none'}` |",
        f"| Reviewer | `{_escape_md_cell(result.reviewer or 'none')}` |",
        f"| Unresolved threads | `{result.unresolved_threads}` |",
        f"| Reason | {_escape_md_cell(result.reason)} |",
    ]
    if result.evidence_url:
        lines.append(f"| Evidence | {_escape_md_cell(result.evidence_url)} |")
    if result.quota_url:
        lines.append(f"| Quota notice | {_escape_md_cell(result.quota_url)} |")
    lines.append("")
    return "\n".join(lines)


def run_check(args: argparse.Namespace) -> int:
    repo = resolve_repo(args.repo)
    client = GitHubClient(repo)
    raw_trusted = (
        args.trusted_reviewers
        if args.trusted_reviewers is not None
        else os.environ.get("REVIEW_GATE_TRUSTED_REVIEWERS")
    )
    trusted_reviewers = _parse_csv(raw_trusted)

    deadline = time.monotonic() + max(0, args.wait)
    expected_sha = args.head_sha
    last_result: GateResult | None = None
    last_error: Exception | None = None

    while True:
        try:
            result = fetch_and_evaluate(
                client,
                args.pr,
                expected_head_sha=expected_sha,
                trusted_reviewers=trusted_reviewers,
            )
            if expected_sha is None and SHA_RE.match(result.head_sha):
                expected_sha = result.head_sha
            last_result = result
            last_error = None
            print(
                f"[review-gate] status={result.status} sha={result.head_sha[:12]}: {result.reason}",
                file=sys.stderr,
                flush=True,
            )
            if result.passed or not result.retryable:
                break
        except (
            urllib.error.URLError,
            TimeoutError,
            http.client.HTTPException,
            OSError,
            subprocess.CalledProcessError,
            subprocess.TimeoutExpired,
            RuntimeError,
            ValueError,
            KeyError,
        ) as exc:
            last_error = exc
            print(f"[review-gate] transient API error: {exc}", file=sys.stderr, flush=True)

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(max(1, args.interval), remaining))

    if last_result is None:
        last_result = GateResult(
            passed=False,
            retryable=False,
            status="failed",
            head_sha=expected_sha or "",
            reason=f"Could not verify independent review gate: {last_error}",
        )

    if args.summary_file:
        with Path(args.summary_file).open("a", encoding="utf-8") as fh:
            fh.write(format_markdown_summary(args.pr, last_result))

    if args.json:
        print(json.dumps(asdict(last_result), indent=2, sort_keys=True))
    elif last_result.passed:
        print(last_result.head_sha)
    else:
        print(f"Review gate failed ({last_result.status}): {last_result.reason}", file=sys.stderr)
    return 0 if last_result.passed else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    chk = sub.add_parser("check", help="verify independent review on a PR's exact head SHA")
    chk.add_argument("--pr", type=int, required=True, help="pull request number")
    chk.add_argument("--head-sha", default=None, help="expected 40-char PR head SHA")
    chk.add_argument("--repo", default=None, help="GitHub repository (owner/name)")
    chk.add_argument("--wait", type=int, default=0, help="seconds to wait for pending/missing/stale review")
    chk.add_argument("--interval", type=int, default=30, help="polling interval in seconds when --wait > 0")
    chk.add_argument(
        "--trusted-reviewers",
        default=None,
        help="comma-separated allowlisted non-author reviewer logins (e.g., dedicated reviewer bot/App)",
    )
    chk.add_argument("--summary-file", default=None, help="optional path to append Markdown summary")
    chk.add_argument("--json", action="store_true", help="print full JSON gate verdict to stdout")

    args = parser.parse_args(argv)
    if args.command == "check":
        return run_check(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
