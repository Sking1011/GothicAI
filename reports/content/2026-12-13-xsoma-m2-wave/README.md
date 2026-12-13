# Stage M2: Native X-SOMA Wave 2 (Guards, Dialog Gestures & Item Consumption)

Date: 2026-12-13 · Status: **Accepted & installed** (user decision 2026-12-13; installed in `~/.local/share/gothic-ai/content/animations/xsoma/` and tracked under component `xsoma-animations-wave-m2` in [`data/content/manifest.json`](../../../data/content/manifest.json)).

## Scope (33 Native X-SOMA Clips on `HUM_RIG_SOMA.MDH`)

Targets the three highest-impact non-combat human families identified in the [Stage M1 Khorinis coverage report](../2026-12-09-xsoma-m1-coverage/README.md) (~34.2% of visible legacy human screen time once NPC guilds migrate to `HUM_RIG_SOMA`), generated natively via `Kimodo-SOMA-RP-v1.2` (`somaskel77`, 22 prompts × 4 samples = 88 candidates on `dev-ubuntu`), screened quantitatively on `HUM_RIG_SOMA`, exported directly without `BIP01` retargeting via `xsoma_export.py` (including seamless `--loop` / `--loop-sec` raised-cosine closure), and packed via `xsoma_pack.py --strict-keys`:

1. **Family A — Guard Stances & Transitions (10 clips):**
   - `HUMANS:S_HGUARD` (`full_body`, `loop: true`, `4.0 s`, `seam: 0.00°`, `max_step: 0.52°`), `T_STAND_2_HGUARD`, `T_HGUARD_2_STAND`, `T_HGUARD_LOOKAROUND` (`upper_body`, `Spine1`).
   - `HUMANS:S_LGUARD` (`full_body`, `loop: true`, `4.0 s`, `seam: 0.00°`, `max_step: 0.90°`), `T_STAND_2_LGUARD`, `T_LGUARD_2_STAND`, `T_LGUARD_CHANGELEG`, `T_LGUARD_SCRATCH`, `T_LGUARD_STRETCH` (`upper_body`, `Spine1`).
2. **Family B — Dialog Gestures & Social Emotes (15 clips; `01..10` also cover `11..20` via `HUMANS.MSB` aliases):**
   - `HUMANS:T_DIALOGGESTURE_01` .. `T_DIALOGGESTURE_10` (`upper_body`, `Spine1`, `2.4–3.2 s`).
   - `HUMANS:T_YES`, `T_NO`, `T_DONTKNOW`, `T_GREETNOV`, `T_GREETGRD` (`upper_body`, `Spine1`, `1.4–1.8 s`).
3. **Family C — Item Hold & Consumption (8 clips, matching `ZS_LEFTHAND`):**
   - `HUMANS:S_POTION_S0` (`full_body`, `loop`, `seam: 0.00°`) + `T_POTION_RANDOM_1` (`upper_body`, `4.13 s`).
   - `HUMANS:S_MEAT_S0` (`full_body`, `loop`, `seam: 0.00°`) + `T_MEAT_RANDOM_1` (`upper_body`, `2.87 s`).
   - `HUMANS:S_FOODHUGE_S0` (`full_body`, `loop`, `seam: 0.00°`) + `T_FOODHUGE_RANDOM_1` (`upper_body`, `3.30 s`).
   - `HUMANS:S_JOINT_S0` (`full_body`, `loop`, `seam: 0.00°`) + `T_JOINT_RANDOM_1` (`upper_body`, `3.30 s`).

## Tooling Updates

- Added seamless stationary loop closure (`--loop`, `--loop-sec <S>`) and `seam_before_deg` / `seam_max_deg` / `seam_pos_cm` diagnostics to [`character-tool/src/character_tool/anim/xsoma_export.py`](../../../character-tool/src/character_tool/anim/xsoma_export.py), tested in [`scripts/tests/test_xsoma_anim_tools.py`](../../../scripts/tests/test_xsoma_anim_tools.py).
- Added Wave M2 A/B showcase bench [`scripts/bench/xsoma-m2-showcase.bench`](../../../scripts/bench/xsoma-m2-showcase.bench).

## Verification Results

### 1. Paired Showcase A/B (`xsoma-m2-showcase.bench`, `MOTION_MATCHING=0`, 1280×720)

All 33 sidecars loaded with zero warnings (`animations: loaded 1 clips` × 33); `Worst events: none`.

| Segment | Old (`legacy-bip01`) `anim pop` p99 / max | New (`xsoma-native` Wave M2) `anim pop` p99 / max | Old events | New events |
| --- | ---: | ---: | --- | --- |
| `m2_hguard` | 5.8 / 10.7 cm | **0.3 / 0.4 cm** | none | none |
| `m2_lguard` | 16.4 / 19.5 cm | **0.3 / 0.5 cm** | none | none |
| `m2_dialog` | 19.2 / 28.9 cm | **0.1 / 0.1 cm** | `anim_pop 1` (`28.9 cm`) | **none** |
| `m2_items` | 12.5 / 16.1 cm | **10.4 / 14.1 cm** | none | none |

### 2. Live Khorinis Coverage (`xsoma-anim-coverage.bench`, `MOTION_MATCHING=1`, `NEWWORLD.ZEN`)

Compared against [M1 baseline](../2026-12-09-xsoma-m1-coverage/README.md) (`baseline-mm1-full` vs `khorinis-m2`, `Worst events: none`):

- **X-SOMA human clip-layer coverage:** `0.69%` → **`3.21%` (`+2.52 pp`, `xsoma-native +2.54 pp`)**.
- **Actively triggered in Khorinis on `HUM_RIG_SOMA` actors:** `S_LGUARD` (`120.00 s` visible / `3,801` evals), `S_HGUARD` (`63.07 s` / `3,060` evals), `T_LGUARD_CHANGELEG` (`11.23 s`), `T_LGUARD_STRETCH` (`5.83 s`), `T_LGUARD_SCRATCH` (`5.70 s`), `T_DIALOGGESTURE_01` (`2.63 s`), `T_HGUARD_LOOKAROUND` (`0.37 s`), `T_STAND_2_HGUARD`, `T_STAND_2_LGUARD`.

### 3. Visual Review (`move-principles` Checklist)

Reviewed 16-frame overview sheets (`showcase-new-mm0/sheets/m2_{hguard,lguard,dialog,items}.png`) and composed side-by-side MP4 (`~/.local/share/gothic-ai/xsoma-m2/compare/xsoma_m2_before_after.mp4`, `3.6 MB`):

| # | Principle | Verdict | Notes |
| ---: | --- | --- | --- |
| 1 | Support & Foot stability | Yes | Zero foot sliding (`contact p90/max = 0.0 / 0.1 cm`, `IK on 98–100%`). |
| 2 | Weight & Arcs | Yes | Smooth torso/shoulder lead-in across gestures, lookaround, scratch, stretch, and drink/eat arcs; `max_joint_step <= 15.7°`. |
| 3 | Silhouette & Gothic fidelity | Mostly yes (1 minor note) | `S_HGUARD` (hands on hips), `S_LGUARD` (arms crossed), all gestures/emotes, and `ZS_LEFTHAND` item holds/consume read cleanly from 3/4 view. **Note:** `T_STAND_2_LGUARD` briefly passes hands slightly high near collarbone/chin before settling across chest (`m2_lguard.png` tile 2) — candidate for trimming/swapping to `lguard_enter_exit/out_02` if distracting on video. |
| 4 | Loop seams & Repeatability | Yes | All 6 looping idles (`S_HGUARD`, `S_LGUARD`, `S_POTION_S0`, `S_MEAT_S0`, `S_FOODHUGE_S0`, `S_JOINT_S0`) have `0.00°` seam and calm breathing (`0.5–2.9°/frame`). |

## Acceptance & Installation (2026-12-13)

- **User decision (2026-12-13):** Accepted all 33 Wave M2 clips as shown in `xsoma_m2_before_after.mp4` and approved installation into the working game content (`~/.local/share/gothic-ai/content/animations/xsoma/`).
- **Installation verification:** Packed via `xsoma_pack.py --strict-keys` (`33` clips + `manifest.json`, `0` warnings), verified byte-for-byte against staged output via `cmp`.
- **Asset manifest:** Recorded under `components.xsoma-animations-wave-m2` (`decision: "accepted"`) in [`data/content/manifest.json`](../../../data/content/manifest.json); `compare_install.py ~/.local/share/gothic-ai/content` exited `0` (`883` files, `1,085,118,819` bytes, `847` unique objects, `matches_feed: false` until next `play-content` feed publish).

## Local Artifacts (Outside Git)

- Side-by-side comparison video: `~/.local/share/gothic-ai/xsoma-m2/compare/xsoma_m2_before_after.mp4` (`3.6 MB`), plus per-family `m2_{hguard,lguard,dialog,items}_ba.mp4`.
- Staged candidate content package: `~/.local/share/gothic-ai/xsoma-m2/content/animations/xsoma/` (`33` clips + `manifest.json`).
- Raw Kimodo `somaskel77` outputs: `~/.local/share/gothic-ai/xsoma-m2/kimodo-out/` (mirror on `dev-ubuntu:~/gothic-ai/kimodo/xsoma-m2/`).
- Bench captures: `~/.local/share/gothic-ai/xsoma-m2/{showcase-old-mm0,showcase-new-mm0,khorinis-m2}/`.
