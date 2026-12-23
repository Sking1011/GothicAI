# Assignments and rewards

([npc-tools.md](npc-tools.md#deals)) deals only know what NPC holds in its hands, plus lies and debts.
13.10.2026 Xardas refused any contract: he had one robe, and the deal can not fit in any of the
commission, no experience. Hence, three mechanisms. Code — [contracts.py](../server/src/gothic_ai/contracts.py),
[deals.py](../server/src/gothic_ai/deals.py); protocol — [v17](protocol.md#instructions-v17).

## How it works now

`contracts.Stash` reads NPC stock of `gamedata/stash.json` items, shows its models in a setting
and spends through `propose_deal`. Xardas and Greg have the cache
(`PIR_1300_ADDON_GREG_NW`): captain 80 gold, rum ×3, white pearl and boarding knife.
It's a stock over and above the stuff NPC; the given is subtracted from the facts of the chronicle in the save branch.
To remove the NPC stash, remove its entry from the table. Checks — `tests/test_contracts.py`;
mechanism of transfer of things common to transactions and awards of orders.

`purse` in the same file, you set the limits of money NPC; xardas `gift: 50`, `loan: 200`, `asked: true`.
[purse.py](../server/src/gothic_ai/purse.py) check them in `propose_deal` before the window is shown: first request
about money in the words of the hero of the current meeting, then gifts and debt. The request code searches for the basics of the words about money and loan ("gold", "loan", "in debt") and the named amount ("200", "two hundred,"hundreds"); " the y reads like "an"and because speech recognition confuses them. For the whole branch, Xardas can give
more 50 factually golden `deal`: gold now and in `npc_later` minus the hero's gold now and later,
but not less than zero for each transaction. The hero's things don't cover the gift. Unpaid debt, including
the loan is not overdue, and the loan cannot be extended 200;  `repay` returns in the same transaction
deductible. Awards for completed orders are not subject to these restrictions. Give money,
the model is determined by character, the code only holds the limits. To remove them, delete the NPC record from the `purse`;
NPC without recording works as before. The checks are `tests/test_purse.py` and e2e `xardas_money`.

## The author's decisions (2026-10-13)

- **The reward is coded.** The word given by the Y key in the trade window holds the code. When the order is executed,
  the award goes to the hero as soon as he speaks to the NPC.  NPC then responds, knowing it.
- **You can order anyone**, including persons: a particular person or (being by symbol or name
  from cards), or the view - by the guild of scripts (`GIL_WOLF`, `GIL_DRAGON`, `GIL_BDT`…).
- **Teaching for points of study**, play-play. The deal checks in advance if they are enough.
- **Experience without ceiling.** How much to give, decides character. The code only sets the sanitary border (100 000).

## 1. Rewards over inventory

 `propose_deal` has three new fields for what NPC is giving away now:

- `npc_xp` — experience (`B_GivePlayerXP`);
- `npc_teach` — lesson, `[{what, arg, count}]`. These are the teaching functions of scripts: characteristic
  (`attribute`), weapons (`fight`), stealing skills (`thief`), magic circle (`circle`), rune (`rune`),
  potion (`alchemy`), forging (`smith`), trophies (`trophy`). The learning points take the function itself. Bridge beforehand
  they consider their price to be the same function of scripts (`B_GetLearnCost*`). If points are missing, no deal
  the window will pass, the window will leave, and NPC will hear as much as it needs, and may suggest otherwise;
- stash - things that NPC does not keep with him ([gamedata/stash.json](../server/src/gothic_ai/gamedata/stash.json)).
  In the transaction, NPC gives them through the same `npc_gives`: first what is with him, the missing one from the stash. Bridge
  creates a thing in the hands of NPC (`create`), then it is given away. The Remaining Remains of the Remaining —
  this is a cache minus what is recorded in the `deal` facts and `contract_paid`.  NPC 's cache sees in the setting.

Xardas' cache contains:
- gold;
- runes and scrolls of black magic (skeletal challenge, fear, army of darkness, cry of the dead and others);
- cure-potion and mana;
- magician;
- black-pearl;
- demon-heart.

Greg's cache contains 80 gold, rum ×3, white pearl and boarding knife. A model can
trade them through `propose_deal` as things from Xardas's stash.

There are no (`_MIS`) items in the hiding places. The cache of others NPC If necessary, the same file.

## 2. Reward-invoiced assignment

 `propose_deal` has two fields:

- `task {kill, bring, days}`:
  - `kill` — who to kill: `target` (symbol, name or `GIL_*`) `count`; single-handed count = 1;
  - `bring` — bring;
  - `days` — term in days, 0 - no term;
- `reward {npc_gives, xp, teach}` —  NPC will give when the order is executed.

No reward is accepted without an instruction: what NPC gives immediately goes to the usual fields.

In the deal window:
- heroes: "Order: Kill: Wolves ×2"and "Time: Until the End of the Day 5";
-  NPC - "For the commission: …".

How it goes:

1. Hero presses Y. The transaction is executed (what is given immediately), and the fact is written `contract`.
2. The game tells about everyone who was killed by the hero (`hero_kill`). The murder counts if it's the same
   guild-man; killed before the transaction is not counted. Every one of them is written `contract_kill`.
   When all are killed, `contract_done` is written, and the hero receives a "hint: The commission is fulfilled (Xardas) —
   come back for a reward».
3. The hero talks to NPC. Before he responds, the code gives the reward: "all or nothing, as"in the transaction. Brought in
   hero gives away.  `contract_paid` is written, and NPC is written in memory that the order was executed and that he gave it to the client.
4. The "only to bring" order is paid as soon as the hero speaks, having things with him.

What could go wrong:

- **Nothing to pay, lack of LP, things not brought.** The reward awaits. NPC he sees in the environment why.
- **The target didn't die at the hands of a hero.** The order cannot be executed anymore (`contract_void`). NPC remembers.
- **The deadline has passed, and not all of them have been killed.** This broken word, `broken {contract}`, is like a debt ungiven. If
  all are killed, not only things brought, the word is not broken: the reward awaits.
- **The game did not answer the payment in time.** No answer is not a refusal: a paused game keeps the command
  and runs it once it wakes. The reward is not sent again until the save branch is loaded anew, and NPC sees
  in the environment that the payment may already be made. The same holds for what NPC promised to give later
  (`npc_later`).

The award is given to a separate task. The waiting time for a move (3 s) may end, but the payout in the middle is not
the reward is not twice given.

## Checks

- `uv run pytest tests/test_contracts.py` — stash, lessons, experience, lack of LP, assignment to wolves,
  a man by name and his death by another's hand, "bring", term, rereading the branch that in the deal to enter
  cannot.
- `SAVE=… SCENARIO=contract scripts/e2e.sh` — at the game, with Xardas: experience and rune from the stash behind the golden.
  Next: The Wolf for the Power of +5 and Two Potions. The wolf kills the hero (`debug kill … by PLAYER`),
   `hero_kill` is counted, when talking, the code pays. Tested experience, rune, strength, learning points and potions
  hero.

## Plan and log

- 2026-12-21: a reward whose `story_effect` got no answer within 5 s was sent again on the next turn, while the
  paused game still ran the first command after the pause: experience, lessons and things came twice. An
  unanswered payment is now marked and not repeated (`Contract.unsure`, `NpcLater.unsure`);
  `test_reward_the_game_did_not_confirm_is_not_paid_again` and
  `test_handover_the_game_did_not_confirm_is_not_sent_again` check it.
- 2026-11-01: in the game, Xardas refused to open the loan window three times and asked the amount: the recognition recorded "loan please" as "zaimbo", and "come on, 200" and "yes" do not contain words about money. The request check reads the "y" as "and" and accepts the sum.
- 2026-10-21: according to the user's decision, Xardas itself does not offer money; may, if requested, give up
  50 the gold is free for the branch, more for the debt, with the limit of unpaid debt 200. Limits are kept
  in `purse` near the hiding places. Scale taken from vanilla economy start: bribery at gate — 100
  (`DIA_MIL_310_STADTWACHE_BRIBE`; our guards in `gates.py` trade from 60), Lobart's work clothes —
  80, discounted for his errands to 40 (`WERT_LOBARTSRUESTUNG`), Lobart's turnip - 5 gold.
  50 there is enough for food and potions, but not for the entrance to the city; 200 in debt - at the gate and at first.
- 21.10.2026: Greg added a pirate stash: 80 gold, rum ×3, white pearl and boarding
  knife. `test_greg_sees_his_pirate_stash_and_can_offer_it` check the situation and offer of the deal.
