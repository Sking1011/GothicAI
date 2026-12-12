# City gates

## How it works now

The hero can agree on the passage in a conversation by voice or text. Solution
the guard executes the code: the phrase "pass" by itself does not change the permission.
[gates.py](../server/src/gothic_ai/gates.py) — setting-up
" Gates and `let_pass` tools and `vouch_for_hero`. It's on by default;
`gothic-ai serve --no-gates` disables this extension and the condition of passage in transactions.
Native dialogues and community law patches remain independent ways.

Extension works for `MIL_310_STADTWACHE`, `MIL_333_STADTWACHE` and
`MIL_305_TORWACHE`, when the native `FIRSTWARN` post check is true:
the nearest point of the guard coincides with the point of his post. The first two are allowed
it is placed on both gates of the city;  `MIL_305` is just for him.
The guard maintains the native routine and security of the passage.

The code checks the bases via `story_eval`: the condition of the native node along with the
the condition of his branch, which actually puts `AIV_PASSGATE`. In the situation
only validated bases with an exact id for `basis`:

| The gatekeeper | Ground |
|---|---|
| `MIL_310` | `PASSIERSCHEIN`: hero's pass |
| `MIL_310` | `ZUMSCHMIED`: farmer's clothing and knowledge `DIA_MALETH_TOTHECITY` |
| `MIL_310` | `DIA_ADDON_MIL_310_STADTWACHE_CONSTANTINO`: herbs on Constantino's order |
| `MIL_305` | `PASSASCITIZEN`: township; `PASSASMIL`, `PASSASMAGE`, `PASSASSLD`: guild-like |

`let_pass{basis, claim, about}` there are three ways to allow entry. With id native
the code re-checks it and after the line executes the program
relevant node: story changes, pass resolution and log. Remarks
the menu is still in the conversation.  `basis: "claim"` NPC takes specific
heroism. `claim` contains from 1 to 200 characters; `about` — symbol NPC,
the one the hero referred to or an empty line. Code puts a passage and writes
`gate_claim{npc, claim, about, believed: true, day, hour, minute}` chronicle
save. It is the fact of the statement accepted, not the guard's knowledge of the truth.
The third way is `basis: "vouch"`, if the current gatekeeper has reached the current one
guarantee. Dragon stories do not give entry rights in themselves - it is direct
it says the gatekeeper model.

`vouch_for_hero{note}` only available to people with city weight
[gamedata/gates.json](../server/src/gothic_ai/gamedata/gates.json): paladin,
André and the militia commanders, masters Garad, Bosper, Constantino, Matteo and
Torbena, water magician Watras. Lothar is listed as a paladin. Will you agree
A man vouchs for it, decides a conversational model by his character; code
right to the instrument and records the author and the time of the guarantee in the chronicle.
The recording is created when `vouch_for_hero` is executed, so the following is the `plan tell`
in the same answer, the model can already select and transfer this guarantee.
It operates for two game days. The gatekeeper only finds out about him when
the guarantor is not further than 10 m from it or has fulfilled the existing
 `plan` 's order to "tell" this particular gatekeeper. Then in the Gateway "block"
name, position and time appear, for example: "Lothar vouched for the hero,
paladin, today in 14:30». The words of the hero about the guarantor of this basis do not create.

The guarantor is responsible for the hero while the guarantee and three more game
day after the end of the. If, within this period, the City Council becomes aware of
crime of the hero in the city, the guarantor receives a note and loses confidence in the
hero [trust.py](../server/src/gothic_ai/trust.py). A separate fact
`gate_vouch_broken` city rumors ' "X vouched for criminal'";
[people_knowledge.py](../server/src/gothic_ai/people_knowledge.py) keep them as
surety-knowledge. The original guarantee and the fact of someone else's crime is not
copy.
The trust of the surety describes the type of crime from `crime_kind`, and the title
"X The vouchers for the criminal" remains the text of the city rumor.

The truth of the statement with `about` owns the code. When issuing a passage, he checks
the real connection of the hero with the called NPC: surety, commission, deal,
the appointment of this NPC in the chronicle or apprenticeship with him in VM
(`PLAYER_ISAPPRENTICE` master). Without such a connection, the statement is false. If
`about` the rule does not check it: there are ordinary evidence and witnesses.
NPC, he is the only one who is called to be true and who denies the lie
the application is asked through `ask_witness` or told about it.
To check through `ask_witness`, the gatekeeper copies the text of the accepted statement
in `said` from the "Gateway block". Other NPC questions retain the usual evidence,
hero cover and tools; the application verification is not repeated.
Simultaneous inspections use one set verdict. Memory of the named
NPC it is recorded after a successful revocation of the passage, so replays when the game is mistaken
they don't accumulate the same notes. The gatekeeper doesn't get his own catch rumor.

The next game morning, with 06:00, the gatekeeper is checking in
statement if the named is an accessible citizen, which can be reached.
If he is not a citizen, has no available routine, is dead or absent,
the Chronicle Marks Morning Checkup as Missed (`truth: null`, `skipped`).
She no longer calls the world's poll; A personal survey called NPC remains possible.
Disclosed lies run through existing `quests.caught`, trust and rumors:
passage is revoked by the count's program,
both guards have `AIV_PASSGATE` reset and
`MIL_*_SCHONMALREINGELASSEN`, so that the native `FIRSTWARN` does not let the hero again.
The gatekeeper remembers the lies in `trust`, there is a rumor among the city guards, and
the minimum bribe of this gatekeeper for the hero doubles to 120 gold.
A truthful statement of these consequences does not cause.

The bribe is issued through [deals.py](../server/src/gothic_ai/deals.py):
`propose_deal`  `let_pass: true` and immediate transfer of gold from the hero.
`MIL_310`  `MIL_333` starts with 100 gold, minimum — 60; lower-price
reject with reason for the model. `MIL_305` bribe-free; other NPC squirrel
deal-dealing. When you accept Y, the gold and resolution change
play-play. As in native `BRIBE`, personal level of scapegoating
the speaker becomes current plus one; the crime is not paid for by this.
The `let_pass` field and the description of the passage are in the transaction scheme only for the gatekeeper
post; `--no-gates` remove them from model requests.

Known by law, unpaid assault, theft or murder closes everything
grounds accepted on faith request and bribery through `city_entry_blocked()`.
Checks of the law, fast, basis and availability of gold are repeated in execution.
The sheep itself does not close the entrance. Payment to the lawyer lifts the ban on the usual
rules [community](crime.md#city-gate-after-the-layer-3).

The passage is executed by the existing graph protocol: `graph_patch` puts
a one-time `state` trigger, its program writes `AIVAR[14]`, the native variable
`MIL_*_SCHONMALREINGELASSEN` cause `B_CHECKLOG`. Program wrapped
`city_entry_program` from
[crime_law_graph.py](../server/src/gothic_ai/crime_law_graph.py); after-response
`trigger_fired` time-trigger off. New message or number
no protocol. For each guard, one counter and one reuse
variable; old trigger is removed before resetting their values and installation
new. When the notification timeout, the code reads the counter and the result from the game so that it is already
the completed passage was considered successful. If you read the results after five seconds
failure to read the counter again or uncertain transaction status
protect against re-write-off: model does not get the right to take the fee again.
Zero counters confirmed after trigger is removed mean normal failure.
If the `let_pass{claim}` outcome is unknown, the accepted statement is retained
 `admission: unknown` and the model receives an unknown outcome.
If the outcome of the bribe remains unknown, the transactions of this gatekeeper are blocked
before loading the world: this retains protection against repayment.
A simultaneous attempt by the same guard is rejected.
[vanilla._bridge](../server/src/gothic_ai/vanilla.py) translator
 `set_field AIVAR AIV_PASSGATE` and `B_CHECKLOG` native to internal servers
effects of `gate_pass` and `gate_checklog`. So the ending
`MIS_ADDON_LESTER_PICKFORCONSTANTINO` may be performed through `accept_quest`.

Checks on expansion — [test_gates.py](../server/tests/test_gates.py),
[test_gate_rules.py](../server/tests/test_gate_rules.py) and
[test_gate_payment.py](../server/tests/test_gate_payment.py), neighbouring
pathologies — `test_deals.py`, `test_vanilla.py`, `test_crime_law_graph.py`,
`test_crime_law_runtime.py`, `test_witnesses.py`, `test_errands.py`,
`test_gate_responsibility.py`, `test_people_knowledge.py` and `test_rumor_subject_readers.py`.
Scenario [gate.py](../server/src/gothic_ai/scenarios/gate.py),
`SCENARIO=gate LLM=fake scripts/e2e.sh`, testing new game: 100 gold,
deal and Y, pass at `310` and `333`, entry of the hero without the city `SECONDWARN`/`ATTACK`,
then load the original saving and the `claim` resolution with chronicle writing.
`SCENARIO=gate_vouch LLM=fake scripts/e2e.sh` check out:
Lothar is vouchsafed and reports it `MIL_310`, `let_pass{basis: "vouch"}`
opens the door to `310` and `333`; after downloading the lie, "Garad is waiting for me"
the next morning, the couple's revocation of the passage and the fact `caught`.
The individual part checks the true `ITWR_PASSIERSCHEIN` and
`let_pass{basis: "DIA_MIL_310_STADTWACHE_PASSIERSCHEIN"}` menuless and family-free
line. The success of the script – all the values of the result begin with `done`.

`PAL_205` gets a patch of law for native dialogues;
he doesn’t have a `let_pass` conversational tool.

## Plan and log

**2026-10-21 — step-review 2.** The guarantee is available to the order from
same-model. Checking the application entirely uses the existing lock:
repeated waiting poll receives code verdict without duplicate memory,
a The unsuccessful review does not record the witness' note. The trust of the guarantor shows
crime; the doorkeeper is excluded from the recipients of his own hearing.

**2026-10-21 — step-over 2.** Unchecked applications in the morning receive final
marking; questions are compared to witnesses in the text and do not repeat the performed
checks. Delivered guarantee does not supersede other news. A game mistake
does not lose the long question, and the unknown outcome of the passage does not lose the accepted statement.
Confirmed non-execution of the program does not block transactions. Checked note
the Trustee and the Dissemination of Real Rumor of His Responsibility.

**2026-10-21 — the truth and the lie, the lie, the lie 2.** Dear citizens
they can vouch for two days and inform the gatekeeper personally or on an assignment.
Code checks links from a statement called NPC answers truth code,
the morning check reveals lies and revokes the couple's passage. Guarantor
loses credibility in a known city crime during the term of responsibility,
there is a separate rumor about him in town. After the disclosure, the minimum
bribery. Fixed re-execution of remaining trigger, uncertain
the result of payment and the excess static operation of the law `--no-crimes`.
 `gate_vouch` added, including native base with pass.

**2026-10-21 — step-review 1.** The deal's scheme is limited to post,
 `trigger_fired` loss is checked by game state, pass variables
overused. Test Constantino checks both guards' flags.

**2026-10-21 — passage by the gatekeeper's decision, step 1.** After the live game,
in which the words hour could not change the resolution of the gate, added the real
bases from native nodes, a request accepted on faith and a bribe through a transaction.
The code stores the fact of the permission and application issued, NPC decides what to believe.
At the upper quarter of `MIL_305` and `PAL_205` removed the additional condition of presence
criminal case for the entire mixed dialogue: the law is projected by the program,
so with a clean law, the home stop at the post is again available.
The next step is to guarantee and reveal accepted lies.
