# Drawdown to 1 frame / s at the start of the test bench with a layer of crops — 2026-11-21

The question was this: the price booth for Ryzen fell twice on the first run of the `crop-field-15` set (the `vobs.d/crop-field.json` layer, about 12,7 thousand objects) with a failure of "stayed at or below 2 FPS", and in the game log the ray scene was rearranged on each frame. Suspected ray scene.

**Conclusion.** The ray scene and the crop layer have nothing to do with it. This is a [#1686](https://github.com/kaifaty/GothicAI/issues/1686) booth failure: the Xwayland game window itself collapses, and the frames are shown once per second. Who is closing the window is still unknown. Nothing changed in the engine; the test bench now restarts the game once in such a failure.

## What the records showed

Fallen run: `perf-content-20261120T201028Z-10970/B/crops-onar/attempt-1` passed on the same commit and set: `perf-content-20261120T180313Z-10171/B/crops-onar/attempt-1` (storage Ryzen, `/mnt/shared/gothic-ai/perf-content-worktrees/runs/`).

| | Fallen | Past |
|---|---:|---:|
| First frame, MS from script start | 1385 | 380 |
| The first ~10 s | 11 | 753 |
| The first ~20 s | 21 | 2029 |
| Time frame | 1,02–1,09 s, exactly | 8–13 ms |
| Images of the scene of rays after the transfer of the hero | 17 056 | 17 060 |
| Increase in copies between the lines of the journal | 93–559 | 95–1239 |
| `build_ms` stage-rebuilding | 0,15–0,26 | 0,16–0,23 |

- Slowly from the first frame, to the command `goto` and before the arrival of the layer objects. The pace is exactly about a second per frame - this is what the wait for the show looks like, not the work.
- The ray scene grows the same in both runs: the same portions per frame, the same cause of `bucket`, the same price of 0,2 ms. The only difference is the length of the frame.
-  `rt landscape` lines are written no more than once per second. In a fallen run, they go on every frame because the frame lasts a second.
- That same evening, the watchman worked three more times on the ground without a layer of crops: `crops-game` and twice `grass-fields` (magazines `gq` `654df4303122`, `fd45c0a320c3`, `48f08147654f`). All five applications were submitted with an exclusive window, with no other applications coming close to each other.
- The signs are consistent with the ones in #1678 and #1683 incidentally  `Iconic`, `vkAcquireNextImageKHR` waiting for 999–1002 ms per frame ([grass-letter 2026-11-20](../../../docs/grass-plan.md#log)). The state of the window in our two runs is not recorded, so the match is set by the pace and the fact that the scene is the same.

This task did not spend runs on Ryzen: the failure cannot be caused by order, and the breakdown of the slow frame has already been removed in the video #1683.

## Why items come in portions

It's a full-time job, and it's cheap.

- Layer applied to world data when loading. The object is created later: in the near chunks at once, in the far ones - by `VobStreaming` (`common/graphics/worldview.cpp`) queue with a 2 ms budget per frame (`ChunkResidency::WorkBudget`). After transferring the hero to the field, it is about 200 items per frame.
- Every new meddling with a new texture is a new basket of ray scenes. With the new basket, `RtScene::commit` reassembles three arrays of descriptors and writes a string `reason=bucket`. BLAS the mesh is built when it is loaded, TLAS - once per frame on the modified slots.
- In the last run, the same load is the same portions and the length of the frame does not affect 753 first-person 10 s

## Work completed

`scripts/perf.sh`: when the watchman stops the game, the test environment transfers its files to `stalled-1/` nearby and once starts the game again. Second failure in a row - previous failure `stand failure`. The number of restarts is written in `metadata.json` (`stall_restarts`). Previously, the failure cost the entire application: warming up to 300 with and already removed runs, 8–10 minutes window; now, about 25 s.

 `test_perf_stall_guard` in `scripts/tests/test_perf_report.py`: no failure, one failure and success, two failures and failure. On live crash, the restart is not checked: it happens by itself - five alerts per 2026-11-20 evening - and is not called on order.

Duty #1686 remains open: restart reduces its price, but no source of curtailment found. Failures shorter than two watchdog intervals (20 s) can still be measured.
