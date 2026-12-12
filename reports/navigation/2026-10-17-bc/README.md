# The First Walking Policy: Imitating the Teacher

2026-10-17,  1 "Training" and the stage 5 [navigation](../../../docs/navigation.md).

**Records check passed.**  **31 delayed pair / 16 826 solutions** GRU gives macro-F1 a turn of **0,7834** vs **0,3092** y "Always forward" and **0,2478** at the corner on the familiar road. Head Accuracy "Go" – **98,19% against 96,34%** for both bases; average completeness of its observed classes — **91,80% against 50,00%**. On 1000 successive steps, the logits numpy error relative to torch — **3,81×10⁻⁶**, state of GRU — **1,64×10⁻⁶**, tolerance **10⁻⁴**.

Price - **1 015 368 MAC** per solution. Ryzen 3950X, one stream of CPU: median numpy **504,54 µs**, torch **343,02 µs**. **Walking in the world remains the open next challenge.** Here, the previous keys are taken from the teacher's notes; the student’s own actions and the accumulation of errors in the closed circuit have not yet been checked.

## Data and entry

Source: `ryzen:/home/kaifaty/gothic-ai/nav-demos/episodes/`, [record-book](../2026-10-17-demos/README.md). The sign of success is strictly `success: true` from the final `episode.json`. From 191 episodes taken **156  97 198 solutions, 10 Hz**. All 35 unsuccessful excluded before preparation of signs and partitioning.

[Preparation of the cache](../../../scripts/nav_bc_data.py) only `nav_demos.learner_input()` mark. `keys` separate. `teacher_hint`, `position_cm`, `body_yaw_deg`, time and route identifiers are not transmitted to the network. The test changes the prompt, world posture, current action goals and absolute memory height and checks for the immutability of signs.

| Part of the entrance | Transformation |
|---|---|
| Eyes eye | 238 × 9: distance/range of a particular beam; 6  one-hot of the type of hit; vertical normality; sign hit. Order is a beam, then its 9 features. |
| Near memory | 64×64 → 32×32,  2×2 average, all 7 probabilistic channels. |
| A distant memory | 100×100 → 25×25,  4×4 average, same as 7 channels. |
| Earth in both maps |  2 channel: average relative height among known cells / 200 cm, limited ±10; fraction of cells with known height. Unknown height — 0. |
| Familiar roads, 10 numbers | Directions of the next point and objective; distance to them and the remainder of the visible area / 1000 cm, limited [0,50]; familiarity. |
| Body, 14 numbers | Speed / 500 cm/s, limited ±4; 5 flag; leg-up; slope / 90°; head angles / 180° and / 90°. |
| Past keys, 8 numbers | Three axes, two normalized head corners, walk/jump/climb. |

In the record, the height of the earth is absolute. The student's zero level is determined by **nearest known near-memory cell**, in the absence of a long-range. Selection uses the distance of the cell to the center of the sensor;  NPC coordinates are not readable. From the heights of both cards, this total level is first subtracted, then the average is taken. Vertical transfer of the scene does not change the entrance.

Outcome: **9×32×32** and **9×25×25** cards, **2174** vector. Cash: `ryzen:/home/kaifaty/gothic-ai/nav-bc/cache/`, **298 493 100 byte (284,67 MiB)**, and index. Probability and proportion of known heights – `uint8`, rounding `round(255*x)`; elevation — `float16`; post-reading — `float32`. Each episode is stored in a separate compressed NPZ. Preparation reads the original 32 step entries, the entire case is not loaded into memory.

## Breaking

Grouping – the exact pair `(start, goal)`, seed **17**, **31/156 pair (19,87%)** in the check. Number of pairs by place distributed by the method of greatest residues. The pairs are first sorted, then the NumPy permutation is applied inside the place seed. One-Pair Steps and Options Keep One Assignment.

| Place | Pair training/checking | Steps training/checking |
|---|---:|---:|
| Market | 22 / 5 | 15 458 / 3347 |
| harbor | 22 / 6 | 15 554 / 3126 |
| onara | 23 / 6 | 13 398 / 2250 |
| Lobart | 24 / 6 | 10 962 / 2266 |
| Port streets | 23 / 6 | 13 595 / 3616 |
| Upper quarter | 11 / 2 | 11 405 / 2221 |
| **Totally** | **125 / 31** | **80 372 / 16 826** |

Deferred numbers: `003, 010, 014, 015, 033, 044, 048, 049, 051, 060, 066, 077, 078, 079, 084, 095, 101, 103, 104, 111, 121, 129, 131, 138, 144, 145, 152, 162, 167, 174, 185`. The full index remains next to the cache on Ryzen. Deferred pairs are used to select a checkpoint; there is no independent test set here.

## Architecture and learning

[Model and export](../../../scripts/nav_bc_model.py), [training and evaluation](../../../scripts/nav_bc_train.py).

| Layer | Output | MAC decision |
|---|---|---:|
| Nearby map: Conv 3×3, stride 2, padding 1, 9→8; ReLU | 8×16×16 | 165 888 |
| Conv 3×3, stride 2, padding 1, 8→16; ReLU | 16×8×8 | 73 728 |
| AdaptiveAvgPool 2×2, flatten | 64 | — |
| Distant map: same layers, separate weights | 8×13×13 → 16×7×7 → 64 | 165 960 |
| vector: Linear 2174→128, ReLU | 128 | 278 272 |
| Concatenation 64+64+128; Linear 256→128, ReLU | 128 | 32 768 |
| GRU, one layer, input 128, state 256 | 256 | 294 912 |
| 6 linear heads, sizes 3+3+3+2+2+2 | 15 logits | 3840 |
| **Totally** | **615 247 parameters** | **1 015 368** |

ox forward/strafe/turn classify `[-1,0,1]`, walk/jump/climb - `[0,1]`; `walk=1` step. The look of the head on the exit is not learning. MAC considers matrix operations, including zero convolutional edges. Separately remain 768 elemental gate multiplications GRU, bias, activation and averaging; up to 2 million, stock.

**20 epoch**, AdamW, learning rate **3×10⁻⁴**, weight decay **10⁻⁴**, batch **8 episode**, truncated BPTT  **64 step (6,4 s)**, the gradient norm is limited **1**. Episodes are mixed between eras, segments within the episode go sequentially. The condition is transferred across the boundaries of the `detach` segments, reset in a new episode. The addition of short episodes is masked in loss.

Cross entropy weighted by class: `sqrt(N/(K_present*n_class))`, limitation **[0,5; 3]**. For the missing classes, the weight of 1, they have no positive goals.  forward weight `[-1,0,1]` — **[1; 3; 0,7237]**, for example turn — **[2,1507; 0,6249; 2,1186]**. Head weight: **2,1,2,1,1,1**, the amount divided by 8. Checking marks are not included in the calculation of class weights.

Selected **18-I'm an era** for average `turn macro-F1` and `forward balanced accuracy`. Loss  **0,3599** to **0,1041** by the 20 era. Time of eras together with their assessment is **262,8 with**, without importing processes and waiting for a lock. First-time 3 epochs passed CPU, the remaining 17 - free-for-free RTX 3080. The castle was liberated after each era; they were running between them. Maximum RSS learning – **2848 MIB (2,78 GiB)**, below 12 GB.

![Learning curves and delayed verification](curves.png)

Numbers of each epoch: [history.json](history.json).

## Metrics and bases

Accuracy — right-of-the-way. Macro-F1  **in all classes of the given head** is averaged, including those for which there are no F1=0. Balanced accuracy — average completeness of classes with non-zero support. Therefore, in monotonous heads, macro-F1 is equal to 1/3 or 1/2 even when the head is in a similar position 100% accuracy; the quality of the missing actions is not established by these data.

Both bases always move forward, do not press strafe/jump/climb. The first one doesn't turn. The second turns to the next **familiar** point of the road: `angle=atan2(next_direction.x,next_direction.z)`, `turn=-sign(angle)` outside the fixed threshold **5°**. No turning at zero direction. The threshold was not selected for inspection; the base grid prompts do not use.

| Head | GRU accuracy | GRU macro-F1 | Let's go accuracy | Let's go macro-F1 | Road accuracy | Road macro-F1 |
|---|---:|---:|---:|---:|---:|---:|
| Go/back | **98,19%** | **0,5883** | 96,34% | 0,3271 | 96,34% | 0,3271 |
| sideways | 100,00% | 0,3333 | 100,00% | 0,3333 | 100,00% | 0,3333 |
| Turn | **91,73%** | **0,7834** | 86,47% | 0,3092 | 30,60% | 0,2478 |
| Step/run | 100,00% | 0,5000 | 100,00% | 0,5000 | 100,00% | 0,5000 |
| Jump | 100,00% | 0,5000 | 100,00% | 0,5000 | 100,00% | 0,5000 |
| Get in | 100,00% | 0,5000 | 100,00% | 0,5000 | 100,00% | 0,5000 |

Forward check-up: **616 stops / 16 210 forward movements / 0 backwards**.  **523 stop (84,90%)** is correctly recognized and **15 998 movement (98,69%)**. Balanced accuracy **91,80%**, both bases **50,00%**. Excellence is achieved both in normal accuracy and in the average completeness of classes.

Successful records have no back, strafe, running, jump and climb. These outputs are still repeating the observed constants. For the rest of the action, new successful examples will be needed.

Matrix of Turning Errors, Lines – Teacher, Columns – Model:

| Teacher \  Model Model | −1 | 0 | +1 |
|---|---:|---:|---:|
| −1 | 750 | 310 | 20 |
| 0 | 353 | 13 774 | 423 |
| +1 | 12 | 274 | 910 |

All heads, matrices, support and bases: [metrics.json](metrics.json).

## Where wrong

| Place | Steps | Accuracy forward | Accuracy turn | Macro-F1 turn |
|---|---:|---:|---:|---:|
| Market | 3347 | 97,82% | 91,57% | 0,8042 |
| harbor | 3126 | 97,73% | 91,55% | 0,7875 |
| onara | 2250 | 98,84% | 93,11% | 0,7811 |
| Lobart | 2266 | 98,46% | 92,54% | 0,7704 |
| Port streets | 3616 | 98,26% | 89,99% | 0,7535 |
| Upper quarter | 2221 | 98,33% | 92,80% | 0,7968 |

On the streets of the port, the turn is weakest: **10,01% mistake**, macro-F1 **0,7535**. Upper Quarter only 2 pairs tested; quality is not established throughout the quarter.

| Situation | Steps | Accuracy forward | Accuracy turn | Macro-F1 turn |
|---|---:|---:|---:|---:|
| The wall | 560 | 98,04% | 87,86% | 0,6993 |
| The teacher turns | 2276 | 89,15% | 72,93% | 0,5568 |
| First-time 2 episode-on | 620 | 93,23% | 87,10% | 0,7552 |

Wall is defined by the eyes: hit closer to 100 cm, horizontally ±30° from the body, vertically ±20°, `abs(normal_y)<0,5`. The angles of the rays are adjusted to the corner of the head. "Turn" is a non-zero target turn; the beginning of the first 20 solutions. These are just signs of disassembly; they're not transmitted to the network. Groups may overlap. There are no neutral target classes in the "Teacher Turns" line, which also reduces macro-F1 when averaging across three classes.

Isa **1392 pivot**: **584 missed corner**, **776 superfluous**, **32 opposite-sign**. The main problem is the moment of turning on / off the turn. When the teacher turns, the error is **27,07%**, in forward — **10,85%**; at all stages, it is **8,27%** and **1,81%**. At the beginning of the episode, forward is also weaker than average. This is consistent with the difficulty of changing the movement and beginning of history; the causal effect of memory was not separately measured.

## Exports, benchmark and price

Libra: **`ryzen:/home/kaifaty/gothic-ai/nav-bc/run/policy.navbc`**, **2 471 583 byte**. One UTF-8 string JSON contains architecture, input conversions, ray layout and table `{name, shape, dtype, offset, nbytes}`; further raw `float32` little-endian in C-order. Displacements – from the first byte after the translation of the title line. Linear stored OI, convolution — OIHW. All right bias preserved.

[Clean numpy pass](../../../scripts/nav_bc_numpy.py) reads the file torch. `NumpyPolicy.step(near, far, vector, hidden)` returns logits and the next state `[256]`; `hidden=None` drop off GRU. Review gates — reset/update/new; reset apply hiddenParts of the candidate together with biaslike-in torch. AdaptiveAvgPool the map takes into account the overlapping windows 7×7 → 2×2.

 **first 1000 successive decisions of a delayed episode 033** tested, without state reset within the sequence.  15 logits and 256 values were compared at each step hidden. Maximum absolute errors of **3,8147×10⁻⁶** and **1,6391×10⁻⁶**. Entrances, logits torch, hidden and reset mask for future C++ reconciliation: **`ryzen:/home/kaifaty/gothic-ai/nav-bc/run/reference-1000.npz`**, **6 282 862 byte**.

Ryzen 9 3950X, Python **3.12.13**, numpy **2.5.4**, torch **2.11.0+cu128**, CPU float32. `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, torch intra/inter-op = 1. For time: 30 heating solutions and 1000 measurements batch=1/time=1, transfer of GRU, repeat pre-entry. The entire call of the model with Python-binding is measured, without loading the weights and preparing the sensors.

| Passage | Median, Mx | Medium, mx | p95, µs |
|---|---:|---:|---:|
| numpy | 504,54 | 504,68 | 515,90 |
| torch CPU | 343,02 | 344,69 | 354,86 |

Details: [verification.json](verification.json). Cache, checkpoints, reference tensors and weights remain on Ryzen.  git – code, report, metrics and curves.

## Testing and repetition

- **10 the tests were conducted on Ryzen for 2,91 s:** leakless signs, relative height, pooling, turn sign, break, successful episodes, export, transfer/dump GRU, torch/numpy.
- **`python3 -I scripts/nav_demos.py check`** episode-wise 001, 051, 185: **3 episode / 2891 decision**, `validated=true`. Subset – Real directories with links to source files; the original records were only read.
- Deferred metrics, standard tolerance and MAC limit passed.  pytest, e2e and the game did not start.

Code for Ryzen: `/home/kaifaty/gothic-ai/nav-bc/scripts/`. Your own environment through `~/.local/bin/uv`; installed numpy, torch, matplotlib and pytest. For a new environment, first set numpy/matplotlib/pytest with a normal index, then torch with a normal index `https://download.pytorch.org/whl/cu128`.

```bash
# Nana Ryzen; before training to check the vacant place and employment GPU.
BC_ROOT=/home/kaifaty/gothic-ai/nav-bc
df -h ~
nvidia-smi
flock /home/kaifaty/gothic-ai/body-simulation.lock \
  "$BC_ROOT/.venv/bin/python" -I "$BC_ROOT/scripts/nav_bc_data.py" prepare \
  --source /home/kaifaty/gothic-ai/nav-demos --output "$BC_ROOT/cache"

# One era for the castle takeover. When busy GPU choose --device cpu.
# A free catalogue is required for pure repetition run; here's the original.
BC_RESUME=''
for BC_EPOCH in $(seq 1 20); do
  if [ -f "$BC_ROOT/run/last.pt" ]; then BC_RESUME=--resume; fi
  flock /home/kaifaty/gothic-ai/body-simulation.lock \
    env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=6 MALLOC_ARENA_MAX=2 \
    "$BC_ROOT/.venv/bin/python" -I "$BC_ROOT/scripts/nav_bc_train.py" train \
    --cache "$BC_ROOT/cache" --output "$BC_ROOT/run" --device cuda \
    --epochs "$BC_EPOCH" $BC_RESUME
done

for BC_COMMAND in evaluate verify plot; do
  flock /home/kaifaty/gothic-ai/body-simulation.lock \
    env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    "$BC_ROOT/.venv/bin/python" -I "$BC_ROOT/scripts/nav_bc_train.py" "$BC_COMMAND" \
    --cache "$BC_ROOT/cache" --output "$BC_ROOT/run" --device cpu
done
```
