# Audit of saved prediction rows

All right 6 final eval/test/OOD evaluation artifacts checked after fixing the weights 2026-10-14T09:02:35.266523+00:00. Selection SHA `b8ae94660743319462ce6e24216f83e64fbe104e15885e08a1f8b0605b9022c0`. Full bindings, SHA prediction/metrics files, per-action metrics and 23 source episode manifest/records bindings: [predictions.json](predictions.json).

| Model | Split | Labels | Accuracy | Macro F1 / 11 | NLL | False wait | False strafe |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gru | eval | 157 | 0.968153 | 0.354386 | 0.182613 | 0 | 0 |
| gru | test | 80 | 0.737500 | 0.718259 | 1.466553 | 2 | 10 |
| gru | ood | 144 | 0.750000 | 0.588359 | 1.293259 | 11 | 15 |
| mlp | eval | 157 | 0.949045 | 0.332400 | 0.275238 | 1 | 1 |
| mlp | test | 80 | 0.725000 | 0.692774 | 0.743762 | 3 | 15 |
| mlp | ood | 144 | 0.756944 | 0.642814 | 1.131800 | 7 | 14 |

For each prediction, exact episode/actor generation/observation identity, causally aligned expert label and decision ID, t_game_ms, original observation sequence, raw availability and general policy mask. Tags recovered from SHA-bound canonical records via frozen periodic_model_view; no repetitions missed or invented by loss-rows. Masked entries  null log-probability, allowed - finite values with the sum exp≈1. Selected primitive - Allowed masked argmax; class weight coincident train normalizer.

Confusion, accuracy, precision/recall/F1  fixed macro F1 is recalculated from the JSONL. NLL  weighted NLL recalculated from log-probabilities, tolerance to 1e-5 aggregates takes into account float32 summation. All identity, mask and argmax tests were strictly checked. Artifacts were created after weights_fixed_at; checkpoint SHA coincident selection. Eval contains fresh seeds 223/227.

On the fresh eval, the selected GRU does not give falsehoods wait/strafe. On test it has a 2 false wait and 10 strafe;  OOD — 11 wait and 15 strafe 5 front attack → wait200. These errors limit conclusions about combat stability. MLP has a higher OOD macro F1 with a fixed GRU selection fresh eval. Macro F1 different splits it is not directly comparable without taking into account the missing classes.

This audit uses the already verified canonical records and its SHA; full re-checking of the original engine/teacher evidence remains a challenge independent reporter. No inference, no training, no games are launched here. Test/OOD they are only read after the weights are fixed; screening gameplay  service-load results were not opened.
