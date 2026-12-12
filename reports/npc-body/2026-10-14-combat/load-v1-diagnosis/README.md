# Diagnosis of the first load gate

Source: stored `stage8-final-gate-v1/load` on dev-ubuntu. New models, simulations, tests and service requests were not launched during this diagnosis; the original files have not been changed. [Numbers, timestamps and SHA](evidence.json).

- GRU 0/1: at 7567 ms loss of visibility NPC 3. All 64 commands accepted, fallback and no deviations. Visibility is lost during the right-hand circumference: body direction and BIP diverge approximately by 78°, the rays are free, the target within the radius. Later, the impact interrupts the bypass and leads to the operation of the existing guard. The strike was not the beginning of loss of visibility.
- GRU 2: another reason is that the seq 92 command is received after the next periodic observation. Native  `stale_observation` returns honestly, then runtime releases control. This is no reason to weaken the freshness test.
- Four native runs lasted 20 seconds with four real-world runs NPC. However, delays in all four services exceed the threshold 10%; this gate is not passed.
- Baseline sends 20 measured queries continuously, load run - four series with pauses of about 21 of a second. The first requests for the next series are noticeably slower. This is an observable difference in methodology; it doesn't prove that all the degradation is due to pauses.
- The usual RPC response takes up about 45 KB, full status is about 105 KB. Native performs 3587 survey cycles in 20 seconds; four owners add four heartbeat RPC cycle. Compact transport can remove this extra work without changing contracts.

 GRU 0/1 service requests were completed in 3–5 seconds, but they cannot be credited: physical possession was not preserved for all the stated window. GRU 2 retains cancelled partial requests without credit. Fresh screening at the time of diagnosis, it was not started.
