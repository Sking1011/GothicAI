
###  NEWWORLD loading, warm caches derivatives (MS, except for the total)

| Stage | base | t2 | t4 | w4 | w16 | g4 | g16 | g4t2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| total | 4,27 | 4,51 | 5,18 | 7,00 | 16,60 | 7,20 | 17,81 | 7,33 |
| piece-work | 544 | 547 | 541 | 2324 | 8406 | 2157 | 8330 | 2171 |
| packaging Near | 93 | 89 | 96 | 317 | 1254 | 316 | 1230 | 313 |
| landscape | 192 | 224 | 353 | 425 | 1374 | 489 | 1441 | 518 |
| static | 212 | 215 | 221 | 726 | 3017 | 778 | 3030 | 743 |
| vob'you | 369 | 402 | 543 | 412 | 366 | 637 | 1512 | 716 |
| STARTUP | 2018 | 2178 | 2267 | 2110 | 2130 | 2148 | 2139 | 2171 |
| textures when loading, MMB | 13 | 30 | 103 | 13 | 13 | 13 | 13 | 30 |

###  NEWWORLD loading, cold derivative caches MS, (except for the total)

| Stage | base | t2 | t4 | w4 | w16 | g4 | g16 | g4t2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| total | 7,21 | 6,54 | 7,53 | 9,76 | 19,58 | 9,44 | 21,22 | 9,68 |
| piece-work | 611 | 543 | 630 | 2250 | 8326 | 2138 | 8309 | 2121 |
| packaging Near | 95 | 91 | 94 | 324 | 1250 | 330 | 1226 | 321 |
| landscape | 308 | 231 | 308 | 590 | 1431 | 493 | 1434 | 528 |
| static | 828 | 771 | 798 | 1466 | 4640 | 1394 | 4679 | 1380 |
| vob'you | 509 | 392 | 564 | 542 | 340 | 589 | 1529 | 744 |
| STARTUP | 2458 | 2105 | 2431 | 2369 | 2089 | 2306 | 2153 | 2336 |
| textures when loading, MMB | 13 | 30 | 103 | 13 | 13 | 13 | 13 | 30 |

### Memory after loading (start point, warm caches)

| Metric | base | t2 | t4 | w4 | w16 | g4 | g16 | g4t2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RSS in the warm spot, MB | 1182 | 1185 | 1188 | 1022 | 1350 | 1031 | 1448 | 1282 |
|  GPU memory at the warm point, MB | 912 | 1296 | 1679 | 1296 | 1424 | 1168 | 1551 | 1168 |
| live malloc, MiB | 639 | 639 | 630 | 689 | 758 | 705 | 839 | 705 |
| textures lively, MiB | 60 | 203 | 775 | 60 | 60 | 60 | 60 | 203 |

### Flyover streaming (market → harbor → forest), window 800×600

| Metric | base | t2 | t4 | w4 | w16 | g4 | g16 | g4t2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|  5 m/s: frame p50, MS | 8,82 | 8,92 | 8,85 | 8,88 | 8,80 | 8,82 | 8,90 | 8,80 |
|  5 m/s: frame p99, MS | 11,83 | 11,33 | 12,05 | 11,59 | 11,16 | 11,42 | 11,33 | 11,66 |
|  5 m/s: frame max, MS | 27,3 | 18,8 | 26,3 | 25,3 | 42,3 | 26,9 | 43,2 | 25,4 |
|  5 m/s: GPU mean, MS | 2,30 | 1,96 | 1,89 | 1,92 | 1,90 | 1,87 | 2,17 | 1,87 |
|  5 m/s: GPU memory at the end, MB | 1040 | 1166 | 1936 | 1296 | 1296 | 1168 | 1680 | 1296 |
|  5 m / s: landscape pages, MIB | 40 | 40 | 40 | 90 | 300 | 90 | 300 | 90 |
|  5 m / s: textures live, MIB | 81 | 234 | 901 | 81 | 81 | 81 | 81 | 235 |
|  5 m/s: peak textures, MIB | 81 | 265 | 1024 | 81 | 81 | 81 | 81 | 265 |
| flight 20 m / s: frame p50, MS | 8,85 | 9,20 | 8,91 | 8,91 | 8,99 | 8,99 | 9,17 | 8,98 |
| flight 20 m / s: frame p99, MS | 12,46 | 12,31 | 12,20 | 11,65 | 11,65 | 12,05 | 12,15 | 11,87 |
| flight 20 m / s: frame max, MS | 26,1 | 25,5 | 25,9 | 17,0 | 22,9 | 26,9 | 17,9 | 26,0 |
|  20 m/s flight: GPU mean, MS | 2,30 | 2,21 | 1,97 | 1,91 | 1,87 | 1,91 | 2,18 | 1,88 |
|  20 m/s flight: GPU memory at the end, MB | 1040 | 1166 | 1936 | 1296 | 1296 | 1168 | 1680 | 1296 |
| flight 20 m / s: landscape pages, MIB | 40 | 40 | 40 | 90 | 300 | 90 | 300 | 90 |
| flight 20 m / s: textures live, MIB | 81 | 246 | 946 | 81 | 81 | 81 | 81 | 246 |
| flight 20 m / s: peak textures, MIB | 81 | 265 | 1024 | 81 | 81 | 81 | 81 | 265 |
| warming up: publication of Far p99, MS | 0,76 | 0,78 | 0,72 | 0,93 | 1,97 | 0,92 | 1,81 | 0,86 |
| warming up: publication of Far max, MS | 0,93 | 0,89 | 0,98 | 1,27 | 26,63 | 1,40 | 2,68 | 1,18 |
| warming up: max queue, ms | 8,2 | 9,3 | 7,7 | 2,3 | 26,6 | 3,7 | 3,3 | 3,7 |

###  CPU zones on the "run"aisle, average per frame, MS

| Zone | base | t2 | t4 | w4 | w16 | g4 | g16 | g4t2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tick | 3,85 | 3,95 | 3,95 | 3,95 | 3,97 | 3,95 | 4,01 | 3,94 |
| world_logic | 2,88 | 2,94 | 2,95 | 2,94 | 2,96 | 2,94 | 3,00 | 2,95 |
| physics | 0,48 | 0,50 | 0,50 | 0,49 | 0,47 | 0,48 | 0,47 | 0,46 |
| parallel_animation | 2,35 | 2,39 | 2,41 | 2,41 | 2,37 | 2,40 | 2,38 | 2,40 |
| prepare | 0,33 | 0,35 | 0,34 | 0,35 | 0,36 | 0,36 | 0,37 | 0,36 |
| encode | 2,24 | 2,14 | 2,10 | 2,09 | 2,03 | 2,06 | 2,05 | 2,05 |
| encode_main | 1,94 | 1,82 | 1,79 | 1,78 | 1,72 | 1,75 | 1,74 | 1,74 |
| encode_shadows | 0,07 | 0,07 | 0,07 | 0,07 | 0,07 | 0,07 | 0,07 | 0,07 |
| storage_commit | 0,42 | 0,43 | 0,43 | 0,43 | 0,43 | 0,43 | 0,44 | 0,43 |
| submit | 0,06 | 0,05 | 0,05 | 0,05 | 0,06 | 0,05 | 0,06 | 0,05 |
| present | 0,12 | 0,12 | 0,12 | 0,12 | 0,12 | 0,12 | 0,12 | 0,12 |

### Scene frame (perf.sh), window 1728×1117

| Metric | base | t2 | t4 | w4 | w16 | g4 | g16 | g4t2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| forest: frame p50, ms | 7,73 | 7,62 | 7,62 | — | — | — | 7,74 | 7,68 |
| forest: frame p95, ms | 8,97 | 8,53 | 8,60 | — | — | — | 8,82 | 8,72 |
| forest: GPU mean, ms | 2,39 | 2,35 | 2,33 | — | — | — | 2,51 | 2,35 |
| forest: triangles, million | 0,62 | 0,61 | 0,62 | — | — | — | 5,11 | 1,64 |
| forest: drawing-up | 69 | 69 | 68 | — | — | — | 69 | 68 |
| harbour: frame p50, ms | 7,62 | 7,61 | 7,66 | — | — | — | 7,61 | 7,64 |
| harbour: frame p95, ms | 9,33 | 9,36 | 9,45 | — | — | — | 8,94 | 9,10 |
| harbour: GPU mean, ms | 2,34 | 2,32 | 2,33 | — | — | — | 2,47 | 2,37 |
| harbour: triangles, million | 0,68 | 0,68 | 0,68 | — | — | — | 4,24 | 1,78 |
| harbour: drawing-up | 71 | 71 | 71 | — | — | — | 71 | 71 |
| interior: frame p50, ms | 7,63 | 7,55 | 7,59 | — | — | — | 8,24 | 7,72 |
| interior: frame p95, ms | 9,09 | 8,92 | 8,94 | — | — | — | 9,71 | 9,09 |
| interior: GPU mean, ms | 2,45 | 2,42 | 2,43 | — | — | — | 2,72 | 2,50 |
| interior: triangles, million | 0,24 | 0,24 | 0,24 | — | — | — | 2,00 | 0,61 |
| interior: drawing-up | 72 | 72 | 72 | — | — | — | 72 | 72 |
| market: frame p50, ms | 7,92 | 7,92 | 7,96 | — | — | — | 7,89 | 7,83 |
| market: frame p95, ms | 9,40 | 9,24 | 9,32 | — | — | — | 9,41 | 9,18 |
| market: GPU mean, ms | 2,51 | 2,50 | 2,52 | — | — | — | 2,62 | 2,50 |
| market: triangles, million | 0,72 | 0,71 | 0,71 | — | — | — | 4,10 | 1,65 |
| market: drawing-up | 69 | 69 | 69 | — | — | — | 69 | 69 |

Overflight with profiler overflow (report to overflow, lost frame attempts at end of "aisle"): g16 — 681, g4 — 64, g4t2 — 122, w16 — 802, w4 — 22.
