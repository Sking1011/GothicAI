# Technical debt

## How it works now

**Tracking.** GitHub issues labeled `долг` track technical debt. They come from two sources.

- **Manual.** When an agent deliberately takes a shortcut, it must open an issue as part of the same PR ([rule](../AGENTS.md#technical-debt)). Examples include a workaround, duplicated code, a temporary flag, an accepted risk or a skipped check. Describe the problem and its location, why the shortcut was taken, the ongoing cost and how to resolve it.
- **Automatic.** The weekly [debt workflow](../.github/workflows/debt.yml) measures code and documentation. It maintains a single issue for each finding with the labels `долг` and `долг-авто`.

The PR check compares `git merge-base <base> HEAD` with `HEAD`. Frequently edited files with open findings must not grow in line count. “How it works now” sections at or above the opening threshold must not grow in bytes. Edit frequency is measured over the 30 days before the common ancestor. Growth already merged into the base is excluded. New and infrequently changed files are exempt. Deletions and reductions pass silently.

Until the UTC date in `ratchet.enforce_from`, growth produces a warning. From that date onward it fails `pr-checks` and the final `tests` check. Measurements appear in PR annotations and the job summary.

The same job runs “Check engine layers” using `scripts/engine_layers.py check` from the PR base. It compares cross-layer includes at the common ancestor and `HEAD` across the platform, RPG framework, Gothic, import, AI bridge and test environments. Each new include produces a warning regardless of `enforce_from`. See the [layer inventory and design](../reports/engine/2026-11-10-engine-layers/README.md).

**Modules**
- [`scripts/debt.py`](../scripts/debt.py) supports `scan` to print findings as JSON, `sync` to reconcile them with issues, `ingest` to process Codex audit responses and `check` to detect debt growth in a PR.
- Thresholds and exceptions — [`scripts/debt.toml`](../scripts/debt.toml).
- Tests — [`scripts/tests/test_debt.py`](../scripts/tests/test_debt.py).
- Engine layers - [`scripts/engine_layers.py`](../scripts/engine_layers.py), tests — [`scripts/tests/test_engine_layers.py`](../scripts/tests/test_engine_layers.py).

**What we measure.** Each species has its own opening threshold and lower closing threshold to keep issue from blinking.

| Type | Open up | Close it |
|---|---|---|
| Hot file `hotspot:<путь>` | ≥ 2 500 strings and strings × commits in 30 days ≥ 300 000 |  < 150 000  < 2 000 strings |
| Section "How it works now" `doc-now:<путь>` | ≥ 60 KB | < 20 KB |
| Map and registry `doc-file:<путь>` | ≥ 150 KB | < 60 KB |
| `ruff:<проект>` | ≥ 10 breach | 0 |
| `orphan-scripts` | A file in `scripts/` whose name is not mentioned anywhere | none |

**Reconciliation without duplicates.** Findings are searched for by the hidden `<!-- debt-key: … -->` tag in the issue body, not by the title.
- No more is created for a run 5 new issuesThe rest are waiting for the next run. Order: First heavy, then hot files and documents, then ruff, last unlinked scripts (`priority` in config). Within the group, the first to go are those that have exceeded the opening threshold.
- In the open issue, only the measurement block was → "became is updated". The rest of the body is written by people, the joba doesn't touch it. Comment only appears when moving to a difficult level.
- Issue, closed as made, the joba reopens if the measurement is again above the opening threshold. Closed as "not planned" does not touch until the measurement increases by one and a half times.
- His issue Job closes itself when the meter dropped below the closing threshold.
- A manual issue (without `долг-авто`) with the same key is considered a find record: the job does not create or change anything. So glue the doubles: the key is added to the manual issue, and the automatic close as `duplicate`.
- If the issues list is not read in full, the run does not write anything.

**When it comes.**
- Cron mondays in 06:00 UTC and manual `workflow_dispatch`. Entry to issues - only on `main`; manual default start-up trial (`dry_run`).
- On PR, which changes `debt.py`, `debt.toml` or `debt.yml`, the job goes without recording and puts the plan in the summary: the consequences of editing the thresholds are visible before the drizzle.
- On every PR Job `pr-checks` in [`tests.yml`](../.github/workflows/tests.yml) runs `debt.py check` from SHA base PR, pathless.  `debt.py` and `debt.toml` are taken from the base, and the PR branch is measured: an old branch that does not yet have `check`,  `main` is checked by code, and PR thresholds are edited only after slug. If there is no `check` -based step yet, the step will put a warning and skip the check.

**Hands.**
- `python3 scripts/debt.py scan` — finds `HEAD`.
- `python3 scripts/debt.py check --base origin/main` — test the growth of a common ancestor with `origin/main`. Only Commites are Read: First, Edit. Ruff scripts without links are not checked here.
- `python3 scripts/debt.py sync` — plan against a living repository, without a record.
- `--apply` writer. Locally it does not run: writes Joba.

**Audit Codex.** Meaning debt is not measured: one rule in two places, rounds, forgotten flags, dead code, layer boundary crossing, logic without tests, fragile tests, a document that diverged from the code. He's looking for him once a week Codex ([design](../reports/infra/2026-11-02-tech-debt/codex-audit.md), [task](../reports/infra/2026-11-02-tech-debt/codex-audit-prompt.md)).
- Three `codex-worker scout` only read PR weeks by slice: A - server and services B - a graphics-free engine and UI, C - Scripts `launcher/core` and `.github`. Everyone gives JSON, no more 8, every quote has a quote `файл:строки`.
-  scout ’s fourth open issues `долг-авто`: Writes "Percent" and "How to Repay" instead of a stub.
- `python3 scripts/debt.py ingest FILE... [--only ID,...] [--apply]` check every quote from the commit that you read Codex. Key key — `codex:<вид>:<файл>#<символ>`. Findings that coincide with the already established issues are eliminated. New ones get a `долг-codex` tag, no more than 3 per run. The analysis fits only where there is still a stub. Possible errors are printed but not printed.
- The current scheduled audit does not include shaders, graphics, UI, content pipeline, shorts, website, launcher application.
- Runs the scheduled Claude Desktop `debt-codex-audit` task on the user's Mac, on Mondays in 10:00 MSC, after the joba. A week for her - from `head` of the previous audit in `reports/` to `main`. The task collects tasks, runs scouts, compares quotes, searches for informed solutions in documents and shows the list to the user.
- While the calibration is underway, issues is started only on the list approved by the user (`--only`). When he finds that at least two runs in a row are true 80%, the task will start to bring the findings to 3 itself.
- Codex  ChatGPT is based on Mac, so GitHub CI does not have it. The task goes only while the application is open: the missed start is performed at the next opening.

**Disassembly and settlement.** The session or user reads issues, glues the duplicates to the manual ones, and selects the 2–3 item with the highest percentage. The performer and tools for each item are selected by [AGENTS.md](../AGENTS.md). Cold debt that no one touches, not repay: interest on it is zero.

**Limitations.** Goba sees only the measurable: the size and frequency of edits. The code only sees the Codex audit, and it only looks at PR of the week, not all the code, and goes only to the Mac user.

**How to disable.** Turn off workflow `debt.yml` in Actions and audit is the `debt-codex-audit` task in the Scheduled section of the application Claude. To temporarily prevent the ratchet from only warning, shift `ratchet.enforce_from` to `debt.toml`. Manual issues does not depend on this.

## Plan and log

Design, measurement and acceptance — [note 2026-11-02](../reports/infra/2026-11-02-tech-debt/README.md).

- **2026-11-02.** User solution: to keep records of the debt through issues, which starts CI, without duplicates. Made `scan` and `sync`, job `debt.yml`, rule in `AGENTS.md`. He's got his first live run #793–#797.
- **2026-11-02.** User's solution: Codex is also looking for debt. The audit assignment is done and `ingest`. First audit of the week 10-26…11-02: 9 finds, all quotes are correct, the user recognized a real debt 7 (78%);  3 possible errors. User evaluation - in [note](../reports/infra/2026-11-02-tech-debt/codex-audit.md#log).
- **2026-11-03.** User decision: Codex audit is scheduled for Mondays. Until the end of the calibration, it only shows the list, turns the user on.
- **2026-11-05.**  `debt.py check --base <rev>` and `debt-ratchet.yml` are added to each PR. The ratchet compares a common ancestor to `HEAD`, warns to 2026-11-19 (UTC), then does not miss the growth of hot files and "large partitions".
- **2026-11-05.** `debt-ratchet` fell from `invalid choice: 'check'` to PR, whose branch is older than the ratchet: workflow launched `debt.py` from the branch. Now the script and thresholds are taken from the base PR.
- **2026-11-11.** Added step "Check engine layers": Census of inclusions by engine layers from 2026-11-10 study, warning only. A day between the census and the step in `main` came 5 new inclusions across the border (320 → 325).
- **2026-11-25.** Forklift moved to `pr-checks` job and shares checkout with checks on commit and file authors' addresses PR. Joba's result is included in final check `tests`.
- **Next steps.**
  - Long functions (`lizard`) and code duplicates - when we see the noise of the first five types.
