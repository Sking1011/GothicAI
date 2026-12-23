# Instructions for agents

Start with the [project map](docs/README.md) and open the section that covers your task. Before working in [server/](server/AGENTS.md), [OpenGothic/ai_bridge/](OpenGothic/ai_bridge/AGENTS.md) or [mods/](mods/AGENTS.md), read the rules for each directory you touch. Codex and Claude Code share the same skills. Open the relevant [skill](.agents/skills/) and read its `SKILL.md`.

## Tests

- After editing, run `python3 scripts/check.py plan` and then `python3 scripts/check.py run` from the repository root. The script selects tests based on changes since `origin/main`, including the working tree. CI runs the full tier. Trigger `tests.yml` or the e2e regression suite manually only at the user's request.
- If game behavior changed, run one relevant [scenario](docs/e2e.md) on an available test machine. For the `platform` layer, also run the [standalone island](docs/e2e.md#standalone-island).
- Include the number of runs in your measurement plan and the queue time if you use a queue. Get approval before exceeding the budget.
- Check the result against the task. If a check is unavailable, run the independent checks and explain what remains unverified and why. Agree on any change to the intended result with the user first.

## Pull requests and `main`

- Every new worktree must start from the latest `origin/main` (use `scripts/new-worktree.sh <path> <branch>` or verify with `scripts/check-worktree-freshness.sh --sync` before starting work).
- All changes to protected `main` go through a PR. Before committing, check `git status` and stage files by name. Use the commit identity `Kaifat <11953142+kaifaty@users.noreply.github.com>`.
- For PR work, open [gothic-pr-review](.agents/skills/gothic-pr-review/SKILL.md). If asked only to review a PR, report your findings in chat and stop there.
- In autonomous/Teamwork PR work, run a separate read-only reviewer pass on the full diff and fix concrete blockers before relying on external review. A local Teamwork review sharing the author's credentials is an internal quality pass, not a merge proof.
- When opening a PR and after each push, verify an independent review on the exact current head SHA with `python3 scripts/review_gate.py check --pr <PR-number> --wait 600` (or `python3 scripts/wait_codex_review.py <PR-number>` to poll Codex specifically). Accepted independent confirmations on exact head SHA are a clean Codex Code Review (`chatgpt-codex-connector[bot]`) or an official `APPROVED` PR review from a separate trusted GitHub identity (`OWNER`/`MEMBER`/`COLLABORATOR` or an allowlisted read-only reviewer bot/App isolated from the coding agent).
- Never substitute an author self-review comment, author `COMMENTED`/`APPROVED` review, stale review on an older SHA, or untrusted check run for an independent review. If Codex quota is exhausted and no separate trusted reviewer identity has approved the exact head SHA, cite the quota notice link and leave the PR open. Also leave the PR open on missing, stale, skipped, failed, or timed-out review.
- Merge your own PR only when the task includes delivery to `main`. Merging someone else's PR requires explicit instructions. Ask the user to decide if the PR is a draft, the user asked you to wait, a finding is disputed or compatibility would break.
- Before merging, confirm that all review threads are resolved, there are no conflicts, all applicable checks (including `tests`) passed on the exact verified head SHA, and an independent review passed on that same SHA. Merge with ordinary `gh pr merge <PR-number> --merge --match-head-commit <SHA>` (no `--admin` bypass); if branch protection still requires an approving review, leave the PR open and report the blocker. Repeat verification if the SHA changes.
- This repository is public. Keep service addresses, service settings and both original and converted game assets out of git. The file size limit is 3 MB. Documentation may include compressed JPEG or PNG files and a short clip when essential to the explanation.
- Store full frames, test videos, montages, GLB, DDS, `.blend` files, weights, datasets and recordings in `.bench-out/` or `~/.local/share/gothic-ai/<task>/`. Use bulk storage for large data. Record the path in your notes.

## Ryzen is shared for heavy workloads

The instructions for Ryzen, `dev-ubuntu` and the MacBook apply to the shared test setup. Before using the GPU or `dev-ubuntu`, read `~/.config/gothic-ai/AGENTS.local.md` if it exists. On Ryzen, run Linux builds, game sessions, tests with game data, simulations and training through [scripts/gq](docs/compute.md#queue-gq) in `~/gothic-ai/<task>/`. Cancel your own job with `scripts/gq cancel <id>`. Leave other people's directories and processes alone. The user manages system settings, drivers, `sudo`, apt and reboots.

Use the [shared build pools](docs/ryzen-storage.md#builds-from-older-worktrees) on both Ryzen systems. From an older worktree, refresh `origin/main` and use `git show origin/main:scripts/ryzen-run | bash -s -- island RESULT_DIR` so the controller comes from the current main branch and the sources stay in the selected checkout. On Windows use `scripts/ryzen-run windows-build TARGET` for a game or contract target. For Windows experiments use [scoped temporary storage](docs/ryzen-storage.md#windows-temporary-files) on the work drive. Keep user TEMP and other sessions untouched. On Linux use `ryzen_cmake` from `scripts/ryzen-build.sh` inside the queued build job. Keep per-run binaries and results separate. Never run CMake directly into a task directory, disable the Windows compiler cache, replace a live slot or change another checkout.

## Where models run

[Game model services](docs/compute.md) run on `dev-ubuntu`. The MacBook may run the game, AI server, lightweight clients and small engine networks. Do not run large models there, even for benchmarks. The only exception for facial animation is [LAM Audio2Expression](reports/content/2026-11-hero-head/engine-plan.md#10-face-in-full-sound-after-step-7) on the AI server CPU when Audio2Face is unavailable. Small networks (P30 and navigation) train on Ryzen and run on the engine CPU. Update weights separately.

## Development and content

- The architecture targets one million individual NPCs at 120 FPS, with 8.33 ms for the entire frame. Preserve visible frame and animation quality when optimizing. Report subsystem budgets and benchmark thresholds separately.
- When introducing an item, effect, material, system, tool or technique for the first time without a recipe in `docs/`, start with a short investigation. Find a measurable reference, study existing solutions and pitfalls, and check engine capabilities in the code. Document the goal, method and acceptance criteria alongside the work. Include the goal and a link in the brief. After two rejected iterations, explain the cause before trying another revision.
- Check movement using a pair of frames or a clip. For a character, check support and weight transfer between poses. See [movement architecture](docs/movement-architecture.md) for skeleton and layer selection, [move-principles](.agents/skills/move-principles/SKILL.md) for visual evaluation and [own-animations](.agents/skills/own-animations/SKILL.md) for refining Kimodo clips on BIP01.
- Preserve the spirit, concept and palette of Gothic with modern graphics. Use [remaster](.agents/skills/remaster/SKILL.md) for buildings and sets, [object-design](.agents/skills/object-design/SKILL.md) for item design and [blender-3d](.agents/skills/blender-3d/SKILL.md) to model a concept. The video tool lives in the private `kaifaty/gothic-shorts` repository.
- 3D generators are allowed only for [city furniture](reports/content/remaster/city-furniture/decisions.md), [head shape references for ICT-FaceKit](reports/content/2026-11-hero-head/README.md), [shape and 4K PBR references for SOMA-X bodies and clothing](reports/content/2026-12-07-body-pipeline-research/README.md) and [botanical source models for baking close-up meadow ground cover](reports/engine/2026-12-07-grass-carpet/README.md#pipeline-and-models-tripo-h35).
- For original soundtrack composition and arrangement, use [compose-music](.agents/skills/compose-music/SKILL.md) and the [music workspace](scripts/content/music/README.md).
- For the non-voice sound atlas, creature calls, ambience and game effects, use [sound-design](.agents/skills/sound-design/SKILL.md) and the [effects workspace](scripts/content/sound-design/README.md).
- When delivering, replacing, removing or accepting an asset, use [asset-manifest](.agents/skills/asset-manifest/SKILL.md). Record changes to the working installation and the user's decision on the installed version in the manifest as part of the same task.

## Documentation

- When system behavior changes, update “How it works now” with the purpose, modules, disable switch, checks and limitations. Append the history to “Plan and log”.
- When adding or removing a module, service, flag, e2e scenario or document, update the relevant row in the [map](docs/map/). Register new features and flags in the [feature registry](docs/features.md) by area.
- First [reserve a new protocol number](docs/protocol.md#reserving-a-number) in a separate small PR to `main`.

## Technical debt

For a deliberate workaround, temporary mode or skipped check, file an issue with the `долг` label and link it in the same PR description. Include the location, reason, cost of the debt (what it disrupts and how often), remedy and completion criteria. Document feature scope under “Limitations”. Close manually filed debt with `Closes #N`. Keep new code out of frequently changed files and move details from oversized “How it works now” sections into a dedicated document or log. See [technical debt tracking](docs/tech-debt.md) for growth thresholds, duplicates and automatic issue closure.
