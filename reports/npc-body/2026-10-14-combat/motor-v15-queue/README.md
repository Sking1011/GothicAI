# Motor v15: queue-covering

[Audit of raw data](audit.json) passed 4/4 checks;
[six reader checks](pending-input-tests.xml) also passed.
Reading the exact frozen helper module was completely consistent with the
audited — [summary](summary.json).

Used the same native runner, engine source and library as in the
[Motor v14](../motor-v14/README.md). Runner SHA-256:
`ac2dfe85bc7dd255f08e3eff5502594f854241ee04985f698569f527d2652263`.
Only a separate Python script has been changed, creating a limited queue
routine; native-mechanics and limitations of API are maintained.

Actual results:

- 13 priority `body_heartbeat` adoptions before appropriate due tick;
  not more than one team on a deadline. These are heartbeat teams, not 13 combat teams
  examples of taking `body_action` before ticking.
- One confirmed order of reading request:
  READ → tick BEGIN/END → response with a new state after a tick.
- Two real waiting teams have passed constant checks of periodic
  surveillance, masks, tokens and TTL have native-event `started`;
  there are no rejections in these two attempts.
- In the magazine 61 BEGIN, 61 END and 2134 READ. Measured steps took
  4,36–75,39 ms; the steps remained indivisible. Time has not been deduced from
  post-observation.
- Real NPC kept HP and scripted ownership to normal `time_limit`;
  models, game clock pauses and physics substitutions were not used.

[Failed test Motor v14](../motor-v14/pending-input-probe-failed/summary.json)
 priority admissions is still a failure. The new result is not her
rewrite nameless.

Small originals are preserved [probe.json](probe.json),
[manifest.json](manifest.json), [audit.json](audit.json) and binding helper SHA.
Full IPC and native clock journals remain in the
`/home/kaifat/gothic-ai/body/data/stage8-motor-v15/pending-input-probe/` on
dev-ubuntu; their SHA-256 is given in the summary. This test doesn't evaluate combat
 GRU/MLP quality and does not close the 8 stage on its own.
