"""Unit tests for the read-only, fail-closed independent review gate."""

import argparse
import http.client
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "review_gate.py"
SPEC = importlib.util.spec_from_file_location("review_gate", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
gate = importlib.util.module_from_spec(SPEC)
sys.modules["review_gate"] = gate
SPEC.loader.exec_module(gate)

HEAD = "a" * 40
OLD_HEAD = "b" * 40
QUOTA_OLD = "You have reached your Codex usage limits for code reviews. You can see your limits in the dashboard."
QUOTA_NEW = "Codex usage limits have been reached for code reviews. Please check with the admins of this repo."


def make_comment(body: str, second: int = 10, login: str = gate.CODEX_BOT) -> dict:
    return {
        "user": {"login": login},
        "body": body,
        "html_url": f"https://example.test/comment/{second}",
        "created_at": f"2026-12-23T03:04:{second:02d}Z",
    }


def make_codex_summary(
    commit_sha: str = HEAD,
    *,
    status: str = "completed",
    has_any_findings: object = False,
    has_unresolved_findings: object = False,
    include_unresolved: bool = True,
    login: str = gate.CODEX_BOT,
    failed_row: bool = False,
) -> dict:
    payload = {"commit_sha": commit_sha, "status": status}
    if has_any_findings is not ...:
        payload["has_any_findings"] = has_any_findings
    if include_unresolved:
        payload["has_unresolved_findings"] = has_unresolved_findings

    body = (
        f"{gate.SUMMARY}\n"
        f"<!-- codex-review-state:v1 {json.dumps({'code_review': payload})} -->\n"
    )
    if failed_row:
        body += (
            '| 📝 **Code Review** | ❌ **Failed** '
            '<relative-time datetime="2026-12-23T03:04:05.5Z">2026-12-23T03:04:05.5Z</relative-time>'
            f" | `{commit_sha[:7]}` | PR opened |\n"
        )
    return make_comment(body, second=9, login=login)


def make_review(
    login: str,
    state: str,
    *,
    commit_id: str = HEAD,
    author_association: str = "COLLABORATOR",
    second: int = 20,
) -> dict:
    return {
        "user": {"login": login},
        "state": state,
        "commit_id": commit_id,
        "author_association": author_association,
        "submitted_at": f"2026-12-23T03:05:{second:02d}Z",
        "html_url": f"https://example.test/review/{login}/{second}",
    }


class ReviewGateTest(unittest.TestCase):
    def test_codex_clean_pass_on_exact_head_sha(self) -> None:
        res = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[make_codex_summary(HEAD, status="completed", has_any_findings=False, has_unresolved_findings=False)],
            reviews=[],
            review_threads=[],
        )
        self.assertTrue(res.passed)
        self.assertFalse(res.retryable)
        self.assertEqual(res.status, "passed")
        self.assertEqual(res.source, "codex")
        self.assertEqual(res.reviewer, gate.CODEX_BOT)

    def test_codex_clean_pass_when_has_unresolved_omitted(self) -> None:
        res = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[make_codex_summary(HEAD, status="completed", has_any_findings=False, include_unresolved=False)],
            reviews=[],
            review_threads=[],
        )
        self.assertTrue(res.passed)
        self.assertEqual(res.source, "codex")

    def test_codex_findings_block_even_with_collaborator_approval(self) -> None:
        for kwargs in (
            {"has_any_findings": True, "has_unresolved_findings": False},
            {"has_any_findings": False, "has_unresolved_findings": True},
        ):
            with self.subTest(kwargs=kwargs):
                res = gate.evaluate_review_gate(
                    pr_author="kaifaty",
                    head_sha=HEAD,
                    is_draft=False,
                    comments=[make_codex_summary(HEAD, status="completed", **kwargs)],
                    reviews=[make_review("reviewer-a", "APPROVED", commit_id=HEAD)],
                    review_threads=[],
                )
                self.assertFalse(res.passed)
                self.assertFalse(res.retryable)
                self.assertEqual(res.status, "changes_requested")

    def test_missing_review_fails_closed(self) -> None:
        res = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[],
            review_threads=[],
        )
        self.assertFalse(res.passed)
        self.assertTrue(res.retryable)
        self.assertEqual(res.status, "missing")

        no_state = make_comment(f"{gate.SUMMARY}\nPending summary without JSON\n")
        res2 = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[no_state],
            reviews=[],
            review_threads=[],
        )
        self.assertFalse(res2.passed)
        self.assertTrue(res2.retryable)
        self.assertEqual(res2.status, "missing")

    def test_stale_codex_and_stale_approval_fail_closed(self) -> None:
        stale_codex = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[make_codex_summary(OLD_HEAD, status="completed", has_any_findings=False)],
            reviews=[],
            review_threads=[],
        )
        self.assertFalse(stale_codex.passed)
        self.assertTrue(stale_codex.retryable)
        self.assertEqual(stale_codex.status, "stale")

        stale_approval = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[make_review("reviewer-a", "APPROVED", commit_id=OLD_HEAD)],
            review_threads=[],
        )
        self.assertFalse(stale_approval.passed)
        self.assertTrue(stale_approval.retryable)
        self.assertEqual(stale_approval.status, "stale")

    def test_pending_codex_statuses_are_retryable_failures(self) -> None:
        for status in ("queued", "pending", "running", "in_progress"):
            with self.subTest(status=status):
                res = gate.evaluate_review_gate(
                    pr_author="kaifaty",
                    head_sha=HEAD,
                    is_draft=False,
                    comments=[make_codex_summary(HEAD, status=status)],
                    reviews=[],
                    review_threads=[],
                )
                self.assertFalse(res.passed)
                self.assertTrue(res.retryable)
                self.assertEqual(res.status, "pending")

    def test_skipped_cancelled_neutral_fail_closed_immediately(self) -> None:
        for status in ("skipped", "cancelled", "canceled", "neutral"):
            with self.subTest(status=status):
                res = gate.evaluate_review_gate(
                    pr_author="kaifaty",
                    head_sha=HEAD,
                    is_draft=False,
                    comments=[make_codex_summary(HEAD, status=status)],
                    reviews=[],
                    review_threads=[],
                )
                self.assertFalse(res.passed)
                self.assertFalse(res.retryable)
                self.assertEqual(res.status, "skipped")

    def test_failed_malformed_ambiguous_unknown_codex_fail_closed_immediately(self) -> None:
        cases = [
            make_codex_summary(HEAD, status="failed", failed_row=True),
            make_codex_summary(HEAD, status="completed", has_any_findings=None, has_unresolved_findings=None),
            make_codex_summary(HEAD, status="completed", has_any_findings=False, has_unresolved_findings=0),
            make_codex_summary(HEAD, status="timed_out"),
            make_comment(f"{gate.SUMMARY}\n<!-- codex-review-state:v1 {{broken-json -->\n"),
            make_comment(f"{gate.SUMMARY}\n<!-- codex-review-state:v1 {{\"other\": 1}} -->\n"),
        ]
        for comment in cases:
            with self.subTest(comment=comment["body"]):
                res = gate.evaluate_review_gate(
                    pr_author="kaifaty",
                    head_sha=HEAD,
                    is_draft=False,
                    comments=[comment],
                    reviews=[],
                    review_threads=[],
                )
                self.assertFalse(res.passed)
                self.assertFalse(res.retryable)
                self.assertEqual(res.status, "failed")

    def test_quota_exhausted_without_independent_approval_fails_closed(self) -> None:
        for quota_body in (QUOTA_OLD, QUOTA_NEW):
            with self.subTest(quota_body=quota_body):
                comments = [
                    make_codex_summary(HEAD, status="failed", failed_row=True),
                    make_comment(quota_body, second=12),
                    make_comment("Self-review passed, looks good!", second=30, login="kaifaty"),
                ]
                reviews = [
                    make_review("kaifaty", "COMMENTED", commit_id=HEAD, author_association="OWNER", second=31),
                    make_review("kaifaty", "APPROVED", commit_id=HEAD, author_association="OWNER", second=32),
                ]
                res = gate.evaluate_review_gate(
                    pr_author="kaifaty",
                    head_sha=HEAD,
                    is_draft=False,
                    comments=comments,
                    reviews=reviews,
                    review_threads=[],
                )
                self.assertFalse(res.passed)
                self.assertFalse(res.retryable)
                self.assertEqual(res.status, "quota_unbacked")
                self.assertEqual(res.quota_url, "https://example.test/comment/12")

    def test_independent_collaborator_approval_passes_and_survives_comment_review(self) -> None:
        comments = [
            make_codex_summary(HEAD, status="failed", failed_row=True),
            make_comment(QUOTA_NEW, second=12),
        ]
        reviews = [
            make_review("reviewer-a", "APPROVED", commit_id=HEAD, author_association="COLLABORATOR", second=20),
            make_review("reviewer-a", "COMMENTED", commit_id=HEAD, author_association="COLLABORATOR", second=25),
        ]
        res = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=comments,
            reviews=reviews,
            review_threads=[],
        )
        self.assertTrue(res.passed)
        self.assertEqual(res.status, "passed")
        self.assertEqual(res.source, "independent_approval")
        self.assertEqual(res.reviewer, "reviewer-a")
        self.assertEqual(res.quota_url, "https://example.test/comment/12")

    def test_allowlisted_reviewer_bot_vs_untrusted_and_pr_author(self) -> None:
        bot_review = make_review("gothic-reviewer[bot]", "APPROVED", commit_id=HEAD, author_association="NONE")

        denied = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[bot_review],
            review_threads=[],
        )
        self.assertFalse(denied.passed)
        self.assertEqual(denied.status, "missing")

        allowed = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[bot_review],
            review_threads=[],
            trusted_reviewers=frozenset({"gothic-reviewer[bot]"}),
        )
        self.assertTrue(allowed.passed)
        self.assertEqual(allowed.source, "independent_approval")
        self.assertEqual(allowed.reviewer, "gothic-reviewer[bot]")

        # PR author must NEVER pass even when OWNER and explicitly listed in trusted_reviewers.
        author_self = gate.evaluate_review_gate(
            pr_author="Kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[make_review("kaifaty", "APPROVED", commit_id=HEAD, author_association="OWNER")],
            review_threads=[],
            trusted_reviewers=frozenset({"kaifaty"}),
        )
        self.assertFalse(author_self.passed)
        self.assertEqual(author_self.status, "missing")

    def test_spoofed_codex_comment_by_non_codex_user_is_ignored(self) -> None:
        for spoofer in ("kaifaty", "random-user"):
            with self.subTest(spoofer=spoofer):
                res = gate.evaluate_review_gate(
                    pr_author="kaifaty",
                    head_sha=HEAD,
                    is_draft=False,
                    comments=[make_codex_summary(HEAD, status="completed", has_any_findings=False, login=spoofer)],
                    reviews=[],
                    review_threads=[],
                )
                self.assertFalse(res.passed)
                self.assertEqual(res.status, "missing")

    def test_unresolved_threads_and_changes_requested_lifecycle(self) -> None:
        blocked_thread = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[make_codex_summary(HEAD, status="completed", has_any_findings=False)],
            reviews=[make_review("reviewer-a", "APPROVED", commit_id=HEAD)],
            review_threads=[{"id": "t1", "isResolved": False}],
        )
        self.assertFalse(blocked_thread.passed)
        self.assertFalse(blocked_thread.retryable)
        self.assertEqual(blocked_thread.status, "changes_requested")
        self.assertEqual(blocked_thread.unresolved_threads, 1)

        blocked_cr = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[make_codex_summary(HEAD, status="completed", has_any_findings=False)],
            reviews=[
                make_review("reviewer-a", "CHANGES_REQUESTED", commit_id=OLD_HEAD, second=10),
                make_review("reviewer-b", "APPROVED", commit_id=HEAD, second=20),
            ],
            review_threads=[{"id": "t1", "isResolved": True}],
        )
        self.assertFalse(blocked_cr.passed)
        self.assertEqual(blocked_cr.status, "changes_requested")
        self.assertEqual(blocked_cr.changes_requested_by, ("reviewer-a",))

        superseded = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[
                make_review("reviewer-a", "CHANGES_REQUESTED", commit_id=OLD_HEAD, second=10),
                make_review("reviewer-a", "APPROVED", commit_id=HEAD, second=20),
            ],
            review_threads=[{"id": "t1", "isResolved": True}],
        )
        self.assertTrue(superseded.passed)
        self.assertEqual(superseded.source, "independent_approval")

        dismissed = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[
                make_review("reviewer-a", "APPROVED", commit_id=HEAD, second=10),
                make_review("reviewer-a", "DISMISSED", commit_id=HEAD, second=20),
            ],
            review_threads=[],
        )
        self.assertFalse(dismissed.passed)
        self.assertEqual(dismissed.status, "missing")

    def test_draft_invalid_sha_and_missing_author_fail_closed(self) -> None:
        draft = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=True,
            comments=[make_codex_summary(HEAD)],
            reviews=[make_review("reviewer-a", "APPROVED", commit_id=HEAD)],
            review_threads=[],
        )
        self.assertFalse(draft.passed)
        self.assertFalse(draft.retryable)
        self.assertEqual(draft.status, "blocked")

        bad_sha = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha="not-a-sha",
            is_draft=False,
            comments=[],
            reviews=[],
            review_threads=[],
        )
        self.assertFalse(bad_sha.passed)
        self.assertFalse(bad_sha.retryable)
        self.assertEqual(bad_sha.status, "failed")

        no_author = gate.evaluate_review_gate(
            pr_author="",
            head_sha=HEAD,
            is_draft=False,
            comments=[make_codex_summary(HEAD)],
            reviews=[],
            review_threads=[],
        )
        self.assertFalse(no_author.passed)
        self.assertFalse(no_author.retryable)
        self.assertEqual(no_author.status, "failed")

    def test_fetch_and_evaluate_rejects_head_sha_mismatch_and_formats_summary(self) -> None:
        class FakeClient:
            def get_json(self, path: str) -> dict:
                assert path == "pulls/99"
                return {"head": {"sha": HEAD}, "user": {"login": "kaifaty"}, "draft": False}

            def get_paginated(self, path: str) -> list[dict]:
                raise AssertionError(f"Unexpected call when SHA mismatches: {path}")

            def get_review_threads(self, pr_number: int) -> list[dict]:
                raise AssertionError(f"Unexpected call when SHA mismatches: {pr_number}")

        res = gate.fetch_and_evaluate(FakeClient(), 99, expected_head_sha=OLD_HEAD)
        self.assertFalse(res.passed)
        self.assertFalse(res.retryable)
        self.assertEqual(res.status, "stale")
        self.assertEqual(res.head_sha, HEAD)

        summary = gate.format_markdown_summary(99, res)
        self.assertIn("PR #99: FAIL", summary)
        self.assertIn(f"`{HEAD}`", summary)
        self.assertIn("`stale`", summary)

    def test_malformed_threads_and_missing_review_timestamps_fail_closed(self) -> None:
        null_thread = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[make_codex_summary(HEAD, status="completed", has_any_findings=False)],
            reviews=[],
            review_threads=[None, {"id": "t2", "isResolved": 1}],
        )
        self.assertFalse(null_thread.passed)
        self.assertEqual(null_thread.status, "changes_requested")
        self.assertEqual(null_thread.unresolved_threads, 2)

        unparsed_cr = make_review("reviewer-a", "CHANGES_REQUESTED", commit_id=HEAD, second=25)
        unparsed_cr["submitted_at"] = None
        blocked = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[
                make_review("reviewer-a", "APPROVED", commit_id=HEAD, second=20),
                unparsed_cr,
            ],
            review_threads=[],
        )
        self.assertFalse(blocked.passed)
        self.assertEqual(blocked.status, "changes_requested")
        self.assertEqual(blocked.changes_requested_by, ("reviewer-a",))

        unparsed_approve = make_review("reviewer-a", "APPROVED", commit_id=HEAD, second=25)
        unparsed_approve["submitted_at"] = None
        ignored = gate.evaluate_review_gate(
            pr_author="kaifaty",
            head_sha=HEAD,
            is_draft=False,
            comments=[],
            reviews=[unparsed_approve],
            review_threads=[],
        )
        self.assertFalse(ignored.passed)
        self.assertEqual(ignored.status, "missing")

    def test_client_pagination_graphql_validation_and_origin_guard(self) -> None:
        client = gate.GitHubClient("owner/repo", token="tok", api_url="https://api.github.com")

        with self.assertRaises(RuntimeError):
            client._next_link('<https://evil.example/next>; rel="next"')
        self.assertEqual(
            client._next_link('<https://api.github.com/repos/owner/repo/pulls/1/reviews?page=2>; rel="next"'),
            "https://api.github.com/repos/owner/repo/pulls/1/reviews?page=2",
        )

        with mock.patch.object(client, "_http_request", return_value=({"message": "oops"}, {})):
            with self.assertRaises(RuntimeError):
                client.get_paginated("pulls/1/reviews")

        bad_graphql_payloads = [
            {"data": {"repository": {"pullRequest": {"reviewThreads": None}}}},
            {"data": {"repository": {"pullRequest": {"reviewThreads": {"nodes": [None], "pageInfo": {"hasNextPage": False}}}}}},
            {"data": {"repository": {"pullRequest": {"reviewThreads": {"nodes": [], "pageInfo": {"hasNextPage": True, "endCursor": None}}}}}},
        ]
        for payload in bad_graphql_payloads:
            with self.subTest(payload=payload):
                with mock.patch.object(client, "_http_request", return_value=(payload, {})):
                    with self.assertRaises(RuntimeError):
                        client.get_review_threads(1)

    def test_run_check_handles_timeout_and_http_exception_without_crash(self) -> None:
        for exc in (TimeoutError("read timed out"), http.client.RemoteDisconnected("closed")):
            with self.subTest(exc=type(exc).__name__):
                with tempfile.TemporaryDirectory() as tmpdir:
                    summary_path = Path(tmpdir) / "summary.md"
                    args = argparse.Namespace(
                        pr=42,
                        head_sha=HEAD,
                        repo="owner/repo",
                        wait=0,
                        interval=1,
                        trusted_reviewers=None,
                        summary_file=str(summary_path),
                        json=True,
                    )
                    stdout = io.StringIO()
                    stderr = io.StringIO()
                    with (
                        mock.patch.object(gate, "fetch_and_evaluate", side_effect=exc),
                        mock.patch.object(sys, "stdout", stdout),
                        mock.patch.object(sys, "stderr", stderr),
                    ):
                        code = gate.run_check(args)
                    self.assertEqual(code, 1)
                    verdict = json.loads(stdout.getvalue())
                    self.assertFalse(verdict["passed"])
                    self.assertEqual(verdict["status"], "failed")
                    self.assertIn("Could not verify", verdict["reason"])
                    self.assertIn("PR #42: FAIL", summary_path.read_text(encoding="utf-8"))

        escaped = gate.format_markdown_summary(
            7,
            gate.GateResult(
                passed=False,
                retryable=False,
                status="failed",
                head_sha=HEAD,
                reason="line1 | pipe\nline2",
            ),
        )
        self.assertIn(r"line1 \| pipe line2", escaped)


if __name__ == "__main__":
    unittest.main()
