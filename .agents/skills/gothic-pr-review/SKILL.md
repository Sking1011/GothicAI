---
name: gothic-pr-review
description: Review GothicAI pull requests, check Code Review after opening a PR or pushing changes, resolve findings and merge when the task includes delivery to main.
---

# Reviewing GothicAI pull requests

**Review only.** Read the full diff, check results and discussions. Verify findings against the current SHA. Report them in chat and make no changes on GitHub, even for your own PR.

**Branch work.** Check the base, author and PR status. If asked only to update the branch, leave the PR open. For a draft or a request to wait, await the user's decision. Run commands from the GothicAI checkout.

1. After opening a PR and after each push, run `python3 scripts/wait_codex_review.py <PR-number>`. While waiting, inspect CI and read the full `gh pr diff <PR-number>`. The script polls GitHub once a minute for up to 10 minutes. On success, stdout contains the full SHA and stderr contains the result and link. Assess findings even if the script exits successfully.
2. Compare the diff with the task, documentation and project map. Look for concrete errors, leaks, stray files, large artifacts, incomplete changes and debt without an issue. Watch for code in the wrong layer, experimental branches in production paths, duplicated formulas and format changes without a version bump. For each blocker, describe the harm and a remedy. For large diffs reviewed through Teamster, use the `design` perspective for this. Style and naming alone do not block a merge.
3. Check findings and open discussions against the current code. Fix valid findings on the same branch. For the rest, reply with a link to the relevant code or check. After pushing, review the new diff and wait for CI and review on the new SHA. If the script confirms that the Code Review quota is exhausted, include its link in your own review and continue normal checks. Leave the PR open on timeout, API error or an unconfirmed cause. Ask the user about disputed findings or compatibility breaks affecting the protocol, saves or a live service on `dev-ubuntu`.

## Delivery to `main`

When the task includes delivery, merge your own PR or the PR of someone you assigned to the task. Other people's PRs require explicit instructions. After your review and task-specific checks, confirm that the final `tests` check passed on the same SHA and there are no conflicts. Leave one line in the PR about what you reviewed and fixed. Run `gh pr merge <PR-number> --merge --match-head-commit <SHA-from-script>`. If GitHub rejects the merge because of a new commit, repeat verification for the new SHA.

[Review polling script](../../../scripts/wait_codex_review.py) · [CI checks](../../../docs/map/tests.md) · [Technical debt tracking](../../../docs/tech-debt.md)
