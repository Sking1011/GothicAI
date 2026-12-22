"""The Code Review wait recognises an exhausted quota from the bot's comments."""

import importlib.util
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "wait_codex_review.py"
SPEC = importlib.util.spec_from_file_location("wait_codex_review", SCRIPT)
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)

HEAD = "a" * 40
OLD = "You have reached your Codex usage limits for code reviews. You can see your limits in the dashboard."
NEW = "Codex usage limits have been reached for code reviews. Please check with the admins of this repo."
SECURITY = "The account paying for this security review has reached its Codex usage limits."


def comment(body, second, login="chatgpt-codex-connector[bot]"):
    return {"user": {"login": login}, "body": body, "html_url": f"https://example.test/{second}",
            "created_at": f"2026-01-02T03:04:{second:02}Z"}


def failed_summary():
    return comment(
        f"{review.SUMMARY}\n"
        f'<!-- codex-review-state:v1 {{"code_review":{{"commit_sha":"{HEAD}","status":"failed"}}}} -->\n'
        '| 📝 **Code Review** | ❌ **Failed** <relative-time datetime="2026-01-02T03:04:05.5Z">'
        "2026-01-02T03:04:05.5Z</relative-time> | `aaaaaaa` | PR opened |\n", 9)


class QuotaTest(unittest.TestCase):
    def test_both_wordings_confirm_the_quota(self):
        for body in (OLD, NEW):
            with self.subTest(body=body):
                done, message = review.review_result(HEAD, [failed_summary(), comment(body, 11)])
                self.assertTrue(done)
                self.assertIn("quota", message)
                self.assertIn("https://example.test/11", message)

    def test_other_notices_do_not_confirm_the_quota(self):
        for notice in (comment(SECURITY, 11), comment(NEW, 11, login="someone"), comment(NEW, 1)):
            with self.subTest(notice=notice):
                done, message = review.review_result(HEAD, [failed_summary(), notice])
                self.assertFalse(done)
                self.assertIn("'failed'", message)


if __name__ == "__main__":
    unittest.main()
