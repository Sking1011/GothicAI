#  9 Stage: Multiple Process Environments and Packet Inference

15 october 2026, Ryzen 9 3950X. Checked whether one Python process will give several runner with
general model and package inferencing growth. **Episodes and training data do not change, but the fee for
this host is slower than **: 742 decision/s vs. 788 in the best layout on 24 environments. Memory
it is released, but it does not limit. There is only one default environment per process. Driver —
option.

## Design

[`body_rl_collect.py`](../../../scripts/body_rl_collect.py):

- `--envs-per-worker K`: each process leads to K media in threads. Each medium has its own runner
  `PolicyRuntime` and the same task distribution and seed sampling as before: the i environment plays
  `tasks[i::envs]` with seed i. So any layout of the same environments gives the same files.
- `SharedBackend` — one-loaded model per process:
  - `--inference exact` (default:)Each line is stepped separately under the lock, broken
    like realtime-runtime;
  - `--inference batched`: the lines of all the environments waiting at this moment go one step.
- Each thread clearly holds torch on a single computational stream, as realtime-runtime.

##  GRU Package Step Not Bitten

Checking for real signs from saved episodes: packet step differs from step on
in almost all logits and hidden states already with a packet of two. On the 4051 line
(packet 16):

| | |
|---|---:|
| Maximum Logistic Difference | 7,6·10⁻⁶ |
| Maximum difference in the hidden state | 2,4·10⁻⁶ |
| The smallest gap between the best action and the second | 1,1·10⁻³ |
| A Changed Greedy Election | 0 |
| Altered samples with T=1 (same random throw) | 0 |

In practice, the solutions are the same, but exact coincidence is not guaranteed: it is possible only when separated
less ~10⁻⁵. So, by default `exact`.

## Equivalence

| Run | Against what | Coincided |
|---|---|---:|
| 4  2 environment, `exact`, duels T=0 | realtime-standard | **64/64** |
| 4 × 2, `batched`, duel T=0 | realtime-standard | **64/64** |
| 8 × 3, `exact`, T=1: massif npz | 24 × 1 | **192/192** |
| 8 × 3, `batched`, T=1: massif npz | 24 × 1 | **192/192** |

## Speed

[`body_collect_scale_probe.py`](../../../scripts/body_collect_scale_probe.py), settled
regime 64 wednesday's episode BC, T=1, all flags of instruction.

| Processes × environment | ensemble | Decisions/c | Host loading | CPU Python / runner, with | Freely |
|---|---|---:|---:|---:|---:|
| 24 × 1 | exact | **788** | 75% | 486 / 404 | 4,9 GB |
| 12 × 2 | exact | 718 | 64% | 453 / 408 | 7,8 GB |
| 12 × 2 | batched | 742 | 66% | 435 / 420 | 7,8 GB |
| 8 × 3 | exact | 639 | 57% | 434 / 437 | 10,8 GB |
| 8 × 3 | batched | 680 | 59% | 402 / 426 | 10,8 GB |
| 32 × 1 | exact | 767 | 96% | 824 / 916 | 2,3 GB |
| 16 × 2 | batched | 741 | 86% | 705 / 922 | 6,3 GB |
| 8 × 4 | batched | 663 | 68% | 583 / 898 | 8,2 GB |

## Why not faster

- **GIL.** Almost all Python-code environment holds the interpreter: parsing JSON, packaging, runtime.
  The environments of one process are waiting for each other, and the loading of the host falls (75% → 57%). Runner though
  standstill.
- **Packages are small.** The lines follow each other, each has its own memory. In the bag
  only the environments that need a step at the same time are affected. On three Wednesdays, the trial 78%
  the packets consisted of one line, and the 62% lines were in a single step. And the GRU itself is about 0,2 ms from ~0,45 ms Python per line.
- **The host rests on CPU, not memory.** U 3950X 16 physical nuclei. After 24 processes, steam
  the load is growing, and solutions are fewer (32 × 1 — 767). Free memory is already enough for 24 × 1.

Packet mode gives +3–6% to the exact driver, but not to the layout of "one environment per process". Driver
it will come in handy when we stick to memory, or when the model becomes larger or goes into the future GPU. Then
the package step will be cheaper compared to the rest of the work.

## Next steps

About 790 solutions/s is the ceiling of this host at the current work on the solution. Then there's less work:

- runner sends only the necessary lines to `arena_advance` the enemy’s (lines are almost impossible
  it uses)the entire JSON of both participants;
- more compact format of the observation line so that its analysis costs less.

Data on Ryzen: `~/gothic-ai/body/rl/{drv-exact,drv-batched,dA,dB,dC}`, `scale/d-*`,
`profile/batch_*.py` (packet-step check).
