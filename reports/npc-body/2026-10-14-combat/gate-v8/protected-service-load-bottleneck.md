# Load Gate-v8: stored measurements

Full loading gate remains **FAIL / incomplete**:closed 5 from 12 episodes, next GRU- The episode stopped with `unexpected realtime decision refusal: masked`.  GRU only recorded 5 from 20 measurements to service. This paper analyzes the four completed nativewindows and does not replace the final gate.

[Source numbers and SHA 30 files](protected-service-load-bottleneck.json) tied `/home/kaifat/gothic-ai/body/data/stage8-final-gate-v8`. Only the stored data were read for the document. No new models, simulations, tests and service requests were launched.

Each native window lasts 20 seconds; all service requests are completed inside a healthy window. Each window contains 3736–3765 observation requests and 3734–3763 event requests. From the observation packages **86,88–86,99% idle**. The sum of the native `packet_transport.total_observer_wall_us` timer is 0,984–1,006 of a second per window; this is the time of packet assembly/sending, not a separate CPU profile. Runner expends an average **1,039–1,058 CPU-nucleus** and does not open a GPU device.

Baseline  native contains all 20 measurements per service, four series of five requests and two warm-ups just before the first one. The p95 deterioration threshold remains 10%.

| Service |  p95 baseline → native, MS | Change of change | Threshold |
|---|---:|---:|---|
| ASR | 821,685 → 813,694 | −0,973% | done |
| TTS | 438,123 → 482,050 | +10,026% | failed |
| Decider | 56,865 → 70,653 | +24,248% | failed |
| Gemma | 112,014 → 169,236 | +51,085% | failed |

Slowdown is also present in server timers: TTS `first_chunk_s` gives p95 437 → 481 ms; Decider `queue_ms + infer_ms` — 56,2 → 70,0 ms; Gemma `prompt_ms` — 107,007 → 163,920 ms. Reference rounding and definitions retained. The difference between client and server timers is not a separately measured network latency and **deductible** from the results gate.

This data justifies the optional expectation of native deadline before empty queries. It should preserve the 30 Hz physics, periodic observations of 20 Hz, and all real-world observations model forwards. **Improvement after this edit has not yet been measured.** There are no continuous GPU metrics, cgroup throttling timeline and CPU component profiles; the specific reason for the slowdown of protected models is not established by this data.
