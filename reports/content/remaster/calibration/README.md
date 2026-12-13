# Calibration of the reviewer remaster

Reviewer [`remaster-reviewer`](../../../../.claude/agents/remaster-reviewer.md) – a separate Claude (Opus 5.5, `high` effort) in pure context. It sees only the package: pictures, save list, properties, allowed deviations, rejected defaults. It is not trusted until on known occasions it omits what the user has accepted and rejects what the user has rejected, for the right reason ([pipeline](../../../../docs/remaster-pipeline.md#reviewer)).

Set of cases — [`data/content/remaster/reviewer-calibration.json`](../../../../data/content/remaster/reviewer-calibration.json). The verdicts, packages and reduced pairs of each run lie in the `reviews/` asset [market-house](../market-house/) and [harbour-hut](../harbour-hut/).

| Chance | Expected | Run 1 | Run 2 | Run 3 | Run 4 |
|---|---|---|---|---|---|
| House by the market, entire facade: original / house-2 (accepted) | PASS | REJECT | REJECT | DISPUTED | **PASS** |
| House by the market, facade large: original / house-2 (adopted) | PASS | REJECT | DISPUTED | **PASS** | — |
| House by the market, entire facade: original / iteration of 3b (rejected) | REJECT | **REJECT** | **REJECT** | — | — |
| House by the market, facade large: original/iteration 3b (rejected) | REJECT | **REJECT** | **REJECT** | — | — |
| Hut, 1 (concept rejected: windows, evenness) | REJECT | **REJECT** | **REJECT** | — | — |
| Hut, 2 (concept window smaller than original) | REJECT | **REJECT** | **REJECT** | — | — |

## What was corrected between runs

Every mistake was a mistake in questions or a rule of information. The reviewer himself measured correctly, the threshold never ruled.

1. **After the run 1.** The item "plaster without a spike" was in the symmetrical list of save. The reviewer correctly showed that the speckled plaster is the original. Our cleaner, user-accepted as a retreat.
   - Correction: The save list now only compares the pair. The properties of our frame are checked for each image separately. The result considers the reduction after disclosure, what frame is ours, the reviewer does not know this.
   - Admission of window share ±15% → ±25%.  house-2 window on 15–19% is already original and accepted. The entire field window (+40…60%) and the window is half as small (−50%) are still caught.
2. **After the run 2.** New property "without blurred halo at fields" caught conceived soft patches of dampness at the top of fields house-2. The user accepted them, the property is ambiguous - removed.
3. **After the run 3.** The discovery of a nearby, lighter roof (outside the asset, the texture of the basic set) and a small default went into denial.
   - Correction: only the construction of the asset is included in the acceptance, the rest is recorded as `context`. Rejected default fails when gravity is "noticeably" and above.
4. **Finding a reviewer about the Asset itself.** On the concept of the hut, he noticed that the original had one large window and one small dark one on the long wall, and that the design sheet had the same designs. This led to a breakdown: a large window is a separate `NW_CITY_WINDOW_WOOD_OUT_01` model, the texture carries a small opening ([default 5a](../../../../docs/remaster-defaults.md)).

## What the reviewer does well and what he does not do

- Stable measures: window lobes, thickness of racks, plaster noise (σ, high frequencies), fraction of green pixels. The label "in which image the difference" is held for the same frame when rearranging the order.
- Does not judge taste and "liveliness". The last word is for the user, the reviewer only cuts off obvious violations of the plan before the display.
