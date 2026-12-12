## Trades and assignments

Part of the [feature registry](../features.md). See the [column guide](../features.md#reading-the-columns).

| Feature | How to disable | Module | Verification | Document |
|---|---|---|---|---|
| Deals, bargaining with basic prices, debts | no | `deals.py`, `deal_items.py` | e2e `deal`, `debt`, `haggle` (lively); bench `deal`, `test_deal_prices.py` | [npc-tools.md](../npc-tools.md#deals) |
| Xardas's assistance with money upon request: up to 50 free per branch, up to 200 unpaid debt | remove the NPC entry from the `purse` table in `gamedata/stash.json` as a stash | `purse.py`, `deals.py`, `gamedata/stash.json` | `test_purse.py`; e2e `xardas_money` (`LLM=fake`; live mode - manually) | [contracts.md](../contracts.md#how-it-works-now) |
| Experience, training, paid assignments, hiding place | no | `contracts.py`, `gamedata/stash.json` | e2e `contract` | [contracts.md](../contracts.md) |
| Chests NPC | `--no-chests` | `chests.py`; bridge — `ai_bridge/npcchests*` | e2e `chests`, `chests_lobart` | [npc-tools.md](../npc-tools.md#chests) |
| The guide: lead the hero away | `--no-lead` | `guide.py` | e2e `lead` | [npc-tools.md](../npc-tools.md#done-conductor) |
| Meeting with the hero at the appointed hour | `--no-meet`; it's not without a guide | `meetings.py` | e2e `meet`, `meet_missed` | [npc-tools.md](../npc-tools.md#done-meetings) |
|  NPC: Tell, Refer to, and Refer to | `--no-errands`; they're not guideless | `errands.py` | e2e `errand`, `errand_fork`, `errand_far`, `errand_give` | [npc-tools.md](../npc-tools.md#done-errands) |
