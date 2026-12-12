# Child BC v2: selected weights and numerical audit

Independent numerical audit v3 — **PASS**, 3867 file-bound.
Source: `/home/kaifat/gothic-ai/body/data/stage8-defence-bc-v2`.
 approvals initial sequences, continuous sequences tested, train-only
normalization, all six candidates and saved predictions. The report describes
tag-training;  gate phase 8 is still being performed.

In the 207 case of episodes: 148 train, 20 eval, 19 test, 20 OOD. All right 72 new
reactive-block episodes have a completed 9 command and a true prevented
blow-up. Train contains 1104 tags, eval — 169; eval supports five 11
class. Preparation stays in raw, model sequence starts with real-world
prepared anchor with dt0.

Weights fixed **2026-10-14 11:15:23.540769 UTC**. Choices only by choice
continuous eval, macro F1, then unweighted NLL; test/OOD weight-select.

| Model | Seed | The Age | Warm CPU step p95, ms | Tiny overfit accuracy |
| --- | ---: | ---: | ---: | ---: |
| GRU | 11 | 25 | 0,132028 | 1,0 |
| MLP | 11 | 14 | 0,117020 | 1,0 |

GRU checkpoint: `e9a605b4ae15e30ad7e2dd632c10c882c56f98b19f40cace3d8b2343a693b3eb`.
MLP checkpoint: `d17752fd0fc765f2ab841eec107f0a8ccbf77fd5db83ceabbee866e33a1073c9`.

| Save split, GRU | Faithful labels | Accuracy | Right block labels | False block labels |
| --- | ---: | ---: | ---: | ---: |
| Eval | 164/169 | 0,970414 | 12/12 | 0 |
| Test | 74/92 | 0,804348 | 17/18 | 0 |
| OOD | 117/156 | 0,750000 | 15/18 | 0 |

GRU eval macro F1 fixed 11 classes — 0,445295, NLL — 0,141480.
Metrics are the ones that are saved teacher labels. Own protective response
 task success models are tested separately after fixation checkpoint.

Six CUDA jobs completed  GPU user unit — 23 min 7,662 s; CPU evaluate —
1 min 15. Profile recorded 120 eras, patience25 and allocator cap 1024 MiB.
 GPU monitor has retained 681 sample: peak memory of our processes
472 MiB, free-limit VRAM 4646 MiB. All four secure services
 active/running remained with the previous PID. Models on Mac did not start.

[Selection](selection.json), [audition](audit/report.md) and
full-fledged evidence JSON (1,7 MB, the repository does not store dev-ubuntu `~/gothic-ai/body/data/stage8-defence-bc-v2/validation/defence-audit-v3/report.json`) contain precise bindings.
Dataset SHA: `e61890483f66166e9717d700602c9469a30e6f3bd2531462f94fef6dd17542a8`;
normalizer SHA: `c6ee3acdea6a065c04f6de2e88eb4fe7af189d50aee3c699f925ffadbd7438fe`.
Verified reporter v3 SHA:
`d2cffbe93415f1afe2ff2eab30c479201707e86a1c193aa7ee9a318ef95dcd10`.
Previous reader failures are saved in `failed-audit/` and `failed-audit-v2/`.

A separate gate-v1 gave real rejections reaction/load; gate-v2 stop
 infrastructure training reaction. Fresh screening  240 episodes
never launched. Gate-v3  compact/Motor-v13 proof with the previous
weight; the numerical audit does not closed-loop quality credit.
Stage 8 — **IN_PROGRESS**. [Current status gate](../../../../docs/npc-body-combat-gate.md).
