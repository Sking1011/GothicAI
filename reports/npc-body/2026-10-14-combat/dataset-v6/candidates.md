# Audit of all candidates and fixed selection

Completed all 6 candidates. Weights fixed 2026-10-14T09:02:35.266523+00:00; selection SHA `b8ae94660743319462ce6e24216f83e64fbe104e15885e08a1f8b0605b9022c0`. Complete SHA, checks and confusion matrices: [candidates.json](candidates.json).  prediction rows saved separately verified in [predictions.json](predictions.json).

| Model | Seed | The Age | Accuracy | Macro F1 / 11 | NLL | False wait | False strafe |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gru | 17 | 32 | 0.968153 | 0.354386 | 0.237208 | 0 | 0 |
| gru | 29 | 26 | 0.968153 | 0.354386 | 0.182613 | 0 | 0 |
| gru | 43 | 6 | 0.968153 | 0.345533 | 0.199111 | 5 | 0 |
| mlp | 17 | 11 | 0.936306 | 0.327330 | 0.424773 | 0 | 2 |
| mlp | 29 | 8 | 0.929936 | 0.321964 | 0.287877 | 1 | 2 |
| mlp | 43 | 7 | 0.949045 | 0.332400 | 0.275238 | 1 | 1 |

Selected GRU seed 29 / epoch 26, checkpoint `44727b7c99211c6a5e79b4f9aead852c33e277f6cee5dc4bbed95bd86af15c7c`; MLP seed 43 / epoch 7, checkpoint `21c81594817959490e2c4d8032d7a75296e878830ae34a89af6e56f0b084d5bf`. These are the best candidates for maximum fixed macro F1and then the minimum unweighted NLLonly fresh eval 223/227. Config/profile/dataset/normalizer SHA,  eval IDs/groups, all three seeds, per-arch selection and by-byte copies of published artifacts are verified.

From the chosen GRU: approach 67/67, turn 23/23, front attack 55/59, wait200 7/8. Precision all four classes represented — 1. Mistakes: 4 front attack → side attack (1 left, 3 right), 1 wait200 → right attack. There are no false expectations and strafe on these fresh-eval states.

From the chosen MLP: approach 65/67 (P=1), turn 23/23 (P=1), front attack 56/59 (P≈0,966), wait200 5/8 (P≈0,833). There is 1 false wait200 instead front attack and 1 strafe_left instead approach.

All 19 checks of each completed candidate have been completed: checkpoint/sidecar, dataset/normalizer/helper SHA, canonical embedded normalizer digest,  184 of /12 actions train episode IDs, config, best Era in F1 followed by NLL, continuous eval without artificial resets/duplicate burn-in labels, 12 frozen model-source hashes, supports and metrics from confusion.

Fresh eval it contains only four supported classes; upper-limb fixed F1 — 4/11.  loss-label -free conditions and protective response require separate checks.  test/OOD results in [predictions.md](predictions.md) were read after weight fixation and were not involved in the selection. No games, models, and tests were launched by this agent; fresh-screen gameplay never opened.
