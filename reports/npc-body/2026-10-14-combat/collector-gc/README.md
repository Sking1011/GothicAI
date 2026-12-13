# Diagnostics collector GC

Both launches are closed and tied to `diagnostic-binding.json`  wrapper,
report, resources and launcher. They don't pick weights, they don't open fresh
seeds give up quality credit. Old [load FAIL](../gate-v6/load-failure.md)
remains FAIL; his 169 ms pause has no own GC callbacks.

[Profile v1](profile-v1.json) — clean CPU diagnosis after preparation
eight GRU/MLP runtimes, without running the engine. Three full GC bypasses took
42,733592 / 32,217121 / 29,945750 ms. After static freeze — 0,003376 /
0,001903 / 0,000241 ms; frozen object count184812. GC stays on.
PyTorch intra-op1, interop12; weight-bearing.

[Profile v2, compact](profile-v2-summary.json) — genuine
quadri-Actor runner with native/GRU/MLP, 20 seconds
provider, without secure service requests and without behavioral credit.
Observed natural generation2 GC spans 73,338749 / 57,597238 /
49,018579 ms. The last one goes into the whole `DiagnosticEpisodeEnv.pull`
duration of 54,128573 ms. In the original profile — 686 GC spans and 68381
collector spans; only the upper spans and its context.

 7,97 MB profile remains on the server; his SHA is taken from a closed
binding, the big file didn't download. Summary does not make measurements
separate launch into a causal explanation gate-v6. Native source unchanged,
 native proof for these diagnostics is not declared.

Original:
`~/gothic-ai/body/data/stage8-collector-gc-profile-v1/` and
`~/gothic-ai/body/data/stage8-collector-gc-profile-v2/` on dev-ubuntu.
While maintaining this summary of models, tests, runner and service actions
never-started.

Additionally [ownership/bootstrap proof](ownership-bootstrap.json)
tie-in startup375 private Python3.12.13, an isolated comparison with
system3.14.4 and actual activation375→0/freeze8891/close0 starting-point SHA.
Private GC enabled/thresholds700/10/10 preserved; unknown nonzero ownership
never-deleted. Pure tests28 passed; old-fashioned [gate-v7 startup FAIL](../gate-v7/README.md)
 zero quality cases saved. These checks do not establish the cause
 gate-v6 gap169 ms and do not give the new gate model credit.
