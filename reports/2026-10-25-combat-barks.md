# Combat Lines: Gemma cache and 25 acceptance in October 2026

The term of the finished phrase remains **1,2 with from `combat_hit`**, including opening the persona and waiting for warming up. Lack of model, lateness and discarding of response leave silence.

## Where time passed

The measurement was made for the same Lobart (`BAU_950_LOBART`) and the same `gemma-4-12b` used in two unsuccessful live runs. Address received via `quick_url` from user settings; addresses and keys are not included in the report. The service and its settings have not changed. llama.cpp assemble `b1-d812350`; the process has three slots on the 16384 token, `--reasoning-budget 0` and `enable_thinking=false`.

For both types of query, the same person instructions (5629 characters, SHA-256 `3fa5574be14dc8aaea872ac998ceee381dd4e62d8cb2a7b9dc87f2571997744c`) and one brief summary from the previous live run (411 characters are taken). Match of instructions with the saved track checked. History to generation has not been passed on. Combat prompt - literal from the mission, the reason `hurt`, hit - hero.  SVM uses `$NEVERHITMEAGAIN` and the real text of Lobart's `OU.BIN`"voice: Don't even try to raise your weapon against me!".

Requests sent sequentially to `/v1/chat/completions`, 0,7 temperature, 120 token maximum. The diagnostic flow was read to the end for the final `timings` and `usage`; the readiness of the first phrase was measured separately by the same `_FIRST_SENTENCE` / `paragraph_end` as in the game. First token – the first non-empty `delta.content`, including the mood tag. In the game, the flow still stops after the first phrase.

The cold request uses the `cache_prompt=false`; "persona" - preliminary request for instructions from `max_tokens=1`; "entire request" - control with a preliminary request for the same summary and tips. Diagnostic queries are assigned to one slot. Reset service and cleaning of other people's slots were not performed.

| Request | Preparation | Total tokens of the prompt | `cache_n` | `prompt_n` | `prompt_ms` | First token, ms | Ready phrase, MS |
|---|---|---:|---:|---:|---:|---:|---:|
| Combat | cold | 2005 | 0 | 2005 | 717,9 | 1531,9 | 1656,0 |
| Combat | persona | 2005 | 1756 | 249 | 314,6 | 329,0 | 492,7 |
| Combat | request | 2005 | 2004 | 1 | 145,5 | 162,3 | 298,3 |
| SVM | cold | 2034 | 0 | 2034 | 777,8 | 839,0 | 1151,8 |
| SVM | persona | 2034 | 1756 | 278 | 375,4 | 390,8 | 856,0 |
| SVM | request | 2034 | 2033 | 1 | 162,6 | 177,6 | 466,2 |

`usage.prompt_tokens = cache_n + prompt_n`: `prompt_n` — re-processed tokens, not the entire prompt. Additional 6 tokens in the warm-up request – end of the turn and start of generation; A suitable common prefix – 1756 tokens. **The prefix of the combat request already coincides with SVM and regular warming up.** Combat Request Even Shorter than SVM on 29 Tokens; change the order of messages, instructions or summary for the sake of cache is not required.

The cold combat `prompt_ms + predicted_ms = 717,9 + 186,3 = 904,2 мс` query, and the observed first phrase is 1656,0 ms. It's not just generation: it's about 752 ms outside of these meters. The log of the same query shows about 1480 ms from `launch_slot` to completion at 904,2 ms of the accounted calculation; A significant portion of the extra time is on the server side outside of `prompt/eval` timers. The journal does not share a specific internal operation; attribute the entire network or token calculation cannot be. After warming up, the difference between the wall time of the entire short phrase and the sum of the counters is about 15 ms.

Warming up the cold persona separately took 673,9 ms wall / 659,7 ms `prompt_ms` on 1762 tokens. Together with debounce warming up and the subsequent phrase, the first reaction can cross 1,2 s the following. Therefore, the initial strike is necessary to prepare the next, and the period of the first attempt is not extended.

The historical 0,44 s for SVM refer to a different measurement than Lobart's cold query. Here, SVM control with a heated full request gave 466,2 ms. Warming up only the person leaves more summary and hint for processing.

## What is changed and remeasuring

The first `combat_hit` of the new fight opens conversations of live human participants without a spoken move and launches the existing `_start_prewarm` for the punched and hit. The waiting warm-ups are preserved: the appearance of the second fighter does not cancel the request of the first fighter. The battle request is waiting for its warming up through `shield` within the previous 1,2 term; his timeout does not interrupt the preparation of the subsequent strike. Added to the track `first_token_ms`.

Re-check by the same `make_quick(...).prewarm(instructions=..., messages=[])` and the same prompts:

| Request | Testing | Total / cache / new tokens | `prompt_ms` | First token, ms | Ready phrase, MS |
|---|---:|---:|---:|---:|---:|
| Combat | 1 | 2005 / 1756 / 249 | 333,4 | 350,4 | 509,2 |
| Combat | 2 | 2005 / 1756 / 249 | 325,0 | 342,0 | 466,7 |
| Combat | 3 | 2005 / 1756 / 249 | 313,4 | 327,2 | 503,3 |
| SVM | 1 | 2034 / 1756 / 278 | 332,2 | 348,1 | 659,5 |
| SVM | 2 | 2034 / 1756 / 278 | 347,5 | 363,4 | 695,3 |
| SVM | 3 | 2034 / 1756 / 278 | 313,2 | 334,1 | 600,5 |

Combat query after preparation gave 466,7–509,2 ms to phrase, median 503,3 ms; all 3 samples were compliant with 1,2. It is a dimension of a model without play, TTS and competitive conversational movement. Live results are checked separately.

`ally_down` when `PLAYER` falls, it now selects the closest living person in 15 m: a companion on orders / known mark `party` or a person with `att_hero=friendly` from the obtained data `npc_views`. The distance to the hero is taken from roster. Two parameterized cases test the choice of a closer friend and companion when each other is outside 15 m; hero speaks.

## Checks

- `pytest tests/test_combat_barks.py tests/test_dialogue.py tests/test_protocol.py tests/test_cli.py -q`: **281 passed, 27,57 with**.  `test_dialogue.py` checks haven't changed. The first launch revealed the cancellation of the warming up of the first fighter second; corrected. The next one reached the final check of the pause and revealed the wrong preparation of the fixture: it set the time for speech even to a conversation open only for warming up. Fictature now shifts only the existing speech time. Final set is green;  5 rule with retained.
- Ruff the modified Python files were. C++ continued; both Mac-assemblies of the previous stage have been completed with exit 0.
- Fake-e2e on Mac: **3/3, exit 0**. The opening strike starts the fight and starts the warming up the following confirms `damage=5`, HP `150/160`, `hurt`, `said`, `overlay=true` and real voice. "Don’t get in!": first **0,8 ms** token, finished **1,1 ms** phrase, sending voice **33,9 ms**. Before launch, the missing predefined log catalog has been corrected; that launch didn't start the game or check the mechanics.
- The only live e2e sequel with Gemma from the settings and `TTS=inworld`: **2/3, exit 1**. Initial contact – `busy` via 191,5 ms; participant warms up before the test blow. Next `combat_hit` is correct: `damage=5`, HP `150/160`.  `hurt` gave **`late` via 1205,6 ms** back to the first text token. `first_phrase_ms`  `voice_ms` missing: no combat phrase and voice sent. Reception of a live voice failed; there was no second live run.

### Why a single hot request passes, and the game is late again

The llama.cpp log shows a significant difference from the sequential diagnostic query attached to the slot:

| Observation | Measurement in live run |
|---|---|
| Warming up Lobart's persona | slot 0, task 502; 6 new tokens for 607,58 ms `prompt_ms`; completed before the verifiable request |
| Verified combat request | task 505 choose a **slot 1**, not a newly heated slot 0; LCP similarity 0,909, `f_keep=0,977` |
| Cache transfer/cache displacement | after 349,2 ms, after task 505 is launched, the server deletes the old prompt cache record **988,606 MiB** |
| Competitive requests |  693,0 ms after task 505 launch already launched task 506 in the 0 slot and additional warming up of task 507 in the slot 2; later task 508 |
| Cancellation task 505 | server processes cancellation via 1828,0 ms after `launch_slot`, frees the slot via 1980,9 ms; the local deadline has already ended at 1205,6 ms |
| SVM same Lobart near time | `$WHATAREYOUDOING`, "Hey! Careful!" – also `late`, **2001,2 ms**, received only a fragment of "What are you doing, ma?" |

The intervals in the table are calculated from the monotone marks of the process log; this is not a subtraction of Mac clock and server. The cancelled combat request does not have a final SSE with `timings/cache_n/prompt_n`: the exact values for it are not replaced by an estimate from the coefficient LCP. On release, the slot reports `n_tokens=1937`, but it is not an analogue of the `usage.prompt_tokens` completed request.

The problem is not reduced to the missing common prefix: its use is confirmed by accurate counters in completed requests, warming up in a live run passed, and at the same time late and the previous one SVM. After warming up, there is an automatic choice of another slot, operations with a large RAM cache and competition of requests. From this journal, you can not separate the exact price of copying the cache from the expectation of joint computing. Three Fast Isolated Samples Don't Prove Stable Time-Time-Making in the World.

Work is stopped with these numbers.  1,2 s Term, Service Settings, SVM Path and Combat Talk Moves Unchanged.  NPC slot binding, new priority policy or RAM cache change were not added: this is the next implementation choice, going beyond the warm-up and general prefix checked here.

The script releases NPC before each strike to test the free fighting cry rather than trigger the captured person's spoken move NPC. Between contacts, he stops the body while waiting for warm-up and a pause in speech. Probabilistic filter in the scenario is fixed to the pass; the distribution is checked by the unit test. In the working code, the probability of 0,5 is saved.

Ryzen continued. Paid recognition was not included; Inworld TTS used only in the requested live run.

## Fixed slots: the continuation of 25 October

Added card NPC → `id_slot` for three slots. The slot is assigned both during warming up, and at the first present request of unheated NPC. When the card is filled, the long-standing NPC slot is replaced with a free from real requests. Real requests reserve the slot until the stream closes;  NPC queries are serialized. Warming up on a busy slot is not started, and the present request cancels the already ongoing warming up of its slot and does not wait for it. All NPC lines use a single card; the tone of wolves clearly goes without `id_slot`. When 400 is in the field, the adapter repeats the request without it, remembers the rollback and warns once.  llama.cpp settings and deadlines unchanged.

 `pytest tests/test_dialogue.py tests/test_combat_barks.py tests/test_llm_items.py tests/test_beasts.py tests/test_protocol.py -q` — **272 passed, 27,61 with**, the first set run, exit 0. Ruff  11 changed Python files passed. New fake checks confirm LRU and protection of the occupied slot, one slot id for all types of requests, cancelling your warm-up, banning new warm-up during this request, no fixation for wolves and a single rollback HTTP. Existing heating checks have not changed; in the first strike test, the preparation allows the warm-up to be completed while another battle request takes over the world, since the present request is now obliged to cancel its warming up.

### Alive `combat_barks`

Tested strike after the start of the fight: **3/3, exit 0**, `PLAYER` struck 5 HP, the remainder `150/160`. Gemma I said, "Fuck you, you bastard!" with `overlay=true`, the voice started Inworld.

| Indicator | Value |
|---|---:|
| Fixed slot | 0 |
| The first text token from `combat_hit` | 455,9 ms |
| Ready phrase | **648,4 ms** |
| Sending of votes | **900,7 ms** |
| `cache_n` | **1759** |
| `prompt_n` | **163** |
| Amount of the tokens of the prompt | 1922 |

Counters are derived from intermediate `timings` real llama.cpp stream, before closing after the first phrase. Server log confirms `selected slot by id (0)`, `prompt_ms=418,72` on 163 new tokens and `predicted_ms=193,80` on 17 generated tokens. No more selecting another slot for the similarity of the prefix for this request.

A warming contact in the same run separately gave `late` via **1201,2 ms**, the first 1083,9 ms, `slot=0`, `cache_n=1782`, `prompt_n=65`; there was no speech in his place. Checked contact begins after the slot is ready and the usual pause of speech. The total 1,2 period is also valid for the warming attempt.

Prior to this acceptance, one launch was mistakenly interrupted by an external observer on the warming contact (`late` 1217,1 ms), before the contact being checked. Corrected observation boundary; in the readiness of the script added verification that the slot is free from the previous present request. These are two launches of the game, one of which went to check the mechanics after preparation. Numbers of initial interrupted launch shall not be issued as the result of the test impact.

### Live `svm_lines` and stoppage

One launch with the same Gemma settings and `TTS=inworld`. Xardas `$NOTNOW`'s first verifiable line, "Leave me alone!" **`late` via 2001,6 ms**. Text before cancellation did not come; `first_phrase_ms`  `voice_ms` is missing, no voice or line sent. Run stopped at the first such recording by an external observer (the output of the 143 script after the regular recording cleanup); the rest of the SVM tests were not started.

The seal is observed here: task 649 magazine shows `selected slot by id (0)`. Immediately after selecting the slot, llama.cpp replaced the RAM cache record **1310,855 MiB**; between the choice of slot and `launch_slot` passed **772,8 ms** monotone-marked. After cancellation, the slot will report `n_tokens=2234`; there are no final `timings/cache_n/prompt_n` and text tokens, so this number does not replace the counters of the completed request.

Combat check after preparation now passes 1,2 term with fixed slot. Acceptance SVM it is not complete, even when it is right `id_slot` first-question NPC it has been a costly change of contents/RAM- cache and didn't fit in the old days 2 s. Work stopped on this `late` as requested by the user. New runs, service settings, changes in terms and appeals to Ryzen after it was not.
