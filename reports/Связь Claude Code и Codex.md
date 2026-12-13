# Line and hooks replace clicks on Codex

On the standard installation (ChatGPT.app with codex-cli 0.162 on the macOS) **no plug-in, MCP server, bridge or orchestrator can interfere with or interrupt the Codex desktop thread**. The application holds the thread in its own app-server process connected over private stdio, without a socket and without a port. Since September, 2026 Codex has also banned the second process from writing to a thread that someone is holding. At the same time, three things are available regularly, and for supervision they are enough. First: **progress** from the stored history of the thread, i.e. rollout files in `~/.codex/sessions` or response `thread/read`. It's not a live stream, but through `tail -F` the delay is small. Second, **lay down follow-up** official team `codex queue --thread <id> --message …`. Codex desktop picks up such a message as soon as the thread is idle, that is, between the moves, and not in the middle of the turn. Third: **get notification of the end of the move** via `notify` or `Stop` Hook Codex. Hook writes to either a file that is monitored by `Monitor` in a Claude, orally inbox-socket of the session Claude Code: intersessional communications (cross-session messaging) are publicly available starting with v2.1.224. Real `turn/steer` and `turn/interrupt` only appear from the outside if ChatGPT.app is restarted on the shared app-server demon through an undocumented variable `CODEX_APP_SERVER_WS_URL`. This circumvention is described in the community-hista, it is working, but unofficial. Everything else runs its own Codex sessions: the official `openai/codex-plugin-cc`, community MCP servers, AgentBridge, Conductor, claude-squad, and ACP adapters A2A. It is useful to delegate new tasks, but not to manage already open threads. The old `codex mcp-server` path is removed from the 0.154.0. The recommendation is to start with the "`codex queue` + `notify` → `Monitor`" bundle, and try the common demon separately, on the test thread, when you really need to intervene in the middle of the turn.

## The desktop keeps the thread in a private stdio process, so steer is closed from the outside

The protocol itself can do everything a supervisor needs. `codex app-server` it runs on JSON-RPC 2.0 (second version of the protocol) and provides such methods:

- `thread/start`, `thread/resume`, `thread/fork`, `thread/read`, `thread/list`, `thread/loaded/list`;
- `thread/inject_items`: adds elements to the loaded thread without starting a move;
- `turn/start`;
- **`turn/steer`**: it is a sign of the active and requires a match `expectedTurnId`;
- **`turn/interrupt`**: interrupts the course, and it ends with the status `"interrupted"`;
- notification `turn/started`, `turn/completed`, `item/agentMessage/delta`, `thread/status/changed` ([learn.chatgpt.com: Codex App Server](https://learn.chatgpt.com/docs/app-server)).

`turn/steer` it appeared in rust-v0.99.0 in February 2026 ([rust-v0.99.0](https://github.com/openai/codex/releases/tag/rust-v0.99.0)). In the binary 0.162.0-alpha.17.2sewn into ChatGPT.appThere's a family `thread/queue/list|add|update|delete|reorder|start` noticeably `thread/queue/changed`which is not in the public documentation ([binary-line](file:///Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex)). It's not a lack of methods. Any of these works only within the app-server process that holds the thread.

On your Mac, this process is inaccessible. Local 15 validation in October showed that the desktop runs app-server by a `codex -c features.code_mode_host=true app-server --analytics-default-enabled -c plugins.codex-app-tools@openai-bundled… -c plugins.code-review@openai-bundled…` **without `--listen`** child process, that is, on the default transport `stdio://`.  `~/.codex/app-server-control/` Catalogue with a Socket of a Common Demon Is Not at All ([field-check](file:///Users/kaifat/.codex/)). Issue #52705  `turn/steer` is only available on app-server, which owns the thread, and Desktop is a private stdio child to which the external process cannot connect ([openai/codex#52705](https://github.com/openai/codex/issues/52705)). Requests for a supported path are open and none have been answered by the Maintainers:

- external `turn/steer` in moves that Desktop possesses on the macOS ([#51625](https://github.com/openai/codex/issues/51625));
- regime `codex queue --steer` ([#48928](https://github.com/openai/codex/issues/48928));
- documentation on how to find and connect to the active Desktop thread ([#25914](https://github.com/openai/codex/issues/25914)) is open from 2 June;
- connecting Desktop to an external app-server ([#40134](https://github.com/openai/codex/issues/40134)).

V #25914 users have already tried the obvious `thread/loaded/list` I got zero threads back `turn/interrupt` answered "thread not found" and `turn/steer` on the thread re-opened via `thread/resume`, answered "no active turn to steer".

The second barrier is the writer’s lockdown. Starting with PR #44138 (9 september 2026) Codex holds interprocess blocking "one writer per thread" ([PR #44138](https://github.com/openai/codex/pull/44138)). Therefore, `codex exec resume <id>` on the thread that is loaded into Desktop falls with an error **`thread … already has an active writer (code -32600)`**. Desktop keeps the lock even when the thread is idle ([chenhg5/cc-connect#1909](https://github.com/chenhg5/cc-connect/issues/1909)). The thread remains loaded for another 30 minutes after the last subscriber leaves ([App Server docs](https://learn.chatgpt.com/docs/app-server)). TUI in this situation, the read-only thread shows: the `r` key repeats the attempt, `f` makes an editable copy ([PR #43253](https://github.com/openai/codex/pull/43253), [PR #47185](https://github.com/openai/codex/pull/47185)). Even if the external client manages to finish the move to the thread, which is visible in Desktop, the open thread window is not updated ([#21743](https://github.com/openai/codex/issues/21743)).

Two "obvious" paths also fall away. Remote Control it really allows the phone to queue and direct moves in threads on the host: iOS 1.2026.146 has a choice of Queue or Steer, in 1.2026.237 the queue is synchronized with the host ([changelog](https://learn.chatgpt.com/docs/changelog)). But it works through relay OpenAI with QR single "device-host" ([Remote connections](https://learn.chatgpt.com/docs/remote-connections)) conjugation, and there is no local API there. The local program would have to pretend to be a conjugated device. **`codex mcp-server` no longer exists.** It was declared obsolete by 24 in August and removed in the rust-v0.154.0 (#42993) ([rust-v0.154.0](https://github.com/openai/codex/releases/tag/rust-v0.154.0), [changelog](https://learn.chatgpt.com/docs/changelog)).  0.162 string `codex mcp-server` is disassembled as a regular prompt. So any `claude mcp add codex -- codex mcp-server` guide doesn’t work, and dependent integrations are already broken ([KjellKod/quest#176](https://github.com/KjellKod/quest/issues/176), [claude-delegator#14](https://github.com/jarrodwatts/claude-delegator/issues/14)).

## `codex queue` it reaches the living thread, but only between the moves

The only official tool that delivers text to the thread without reconfiguration Codex desktop, — `codex queue`. He appeared in 0.149.0 20 on August ([rust-v0.149.0](https://github.com/openai/codex/releases/tag/rust-v0.149.0)). The team sends a message via `thread/queue/add` and finds a thread by UUID or by exact name among interactive, exec and other sources, and the ambiguous name rejects the ambiguous name ([PR #39092](https://github.com/openai/codex/pull/39092)). The message from another process comes from PR #39034: queues are kept in SQLite, Codex monitors changes in the base, wakes up idle threads with external messages and picks up the queue when loading the thread ([PR #39034](https://github.com/openai/codex/pull/39034)). On yours Mac `~/.codex/queue_1.sqlite` it exists and it was written in the morning 15 october ([field-check](file:///Users/kaifat/.codex/)).

The semantics of the team is follow-up, not steer, and this is its main limitation. Two independent reports (Windows  CLI 0.160.1 and macOS with CLI 0.160.1, in the appendix, they) describe the same thing. **Desktop he only takes a line when the thread is idle.** During active operation, the message is waiting. If a person presses **Steer**, the message is fed into the current move. Under active `/goal`, the queue element hangs until Steer is manually pressed ([#52705](https://github.com/openai/codex/issues/52705), [#51625](https://github.com/openai/codex/issues/51625)). Another trap: **`codex queue`  0 returns once the element is saved**, and the sender will not "distinguish" saved "from taken to work" ([#52705](https://github.com/openai/codex/issues/52705)). For the unloaded thread, the message lies in the queue until the thread is opened again. Maintainers deliberately retain such a contract and close #44491 "like planned" ([#44491](https://github.com/openai/codex/issues/44491)). Setting up `followUpQueueMode = "queue"` in the 379 string of your `config.toml` has nothing to do with it. It only affects what you type in the application input field ([#48928](https://github.com/openai/codex/issues/48928)). By default, Desktop is equal to `steer` ([app.asar](file:///Applications/ChatGPT.app/Contents/Resources/app.asar)).

For long-term threads, the conclusion is this: the external correction does not come before the end of the current move. Hence the hybrid technique that reduces computer use to one click. Claude  `codex queue` sends a message, and if you can’t wait, **Steer** clicks on the queue element in the window ChatGPT.app. You don’t need to type in the window anymore. This is the conclusion from the described in #51625 behavior, on your version it was not checked.

You can always read progress, but only from the history on the disk. Codex thread-store `~/.codex/sessions` ([TS SDK README](https://github.com/openai/codex/blob/main/sdk/typescript/README.md)). `thread/read`, running from any individual app-server, returns stored data without opening the thread again and without touching the lock ([App Server docs](https://learn.chatgpt.com/docs/app-server)). Claude the easiest way to keep `tail -F` on the rollout file of the active thread is under the `Monitor` tool: it runs a command in the background and gives Claude each output line ([Claude Code: tools reference](https://code.claude.com/docs/en/tools-reference)). Disclaimer: rollout format is internal, and approximately with 0.153 in Codex there is a rollout compressor ([rust-v0.153.0](https://github.com/openai/codex/releases/tag/rust-v0.153.0)). So file tracking can break when you update.

## Plugins, MCP servers and orchestrators run their Codex instead of connecting to yours

Below is a summary of all the ways we found in the direction of Claude → Codex, assessing what anyone can do with a thread that lives in Codex desktop under a regular configuration.

| Approach | Mechanism |  Codex desktop: Read/queue / steer, interrupt | Your treads | Status for October 2026 |
|---|---|---|---|---|
| Computer use | clicks and input in the window ChatGPT.app | yes yes | — | it works slowly and fragilely |
| `codex queue --thread … --message …` | `thread/queue/add` → `queue_1.sqlite` | no / **yeah, when the thread is idle** /No | yes | stable with 0.149.0 |
| rollout-file, `thread/read` | disk-story | **yeah, not live** / no / no | yes | format |
| `codex exec resume <id>`, TS SDK `resumeThread` | new process `exec` | no/no (`active writer`/no) | yes | merely for the trades |
| Common demon + `CODEX_APP_SERVER_WS_URL` | Desktop and CLI on one app-server | yes, live/yes / **yes** | yes | evasion |
| [openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc) | subsidiary `codex app-server` through a broker | no no / no | their own "Codex Companion Task" | v1.0.6, near 34.2k★, no releases since July |
| Python SDK `openai-codex` | JSON-RPC his app-server | no no / no | `steer()`, `interrupt()`, `ExternalMessage` | formal |
| tuannvm/codex-mcp-server, PAL `clink`, abetoots/codex-app-mcp, mkXultra/ai-cli-mcp | wrappers over `codex exec` or app-server | no no / no | new sessions, partly continuation |  0.16x not checked; PAL abandoned in December 2025 |
| alanwilhelm/ctrl | WebSocket demon-socquet | only demonic threads | `list`, `read`, `spawn`, `send` | only Linux, 0.146.0, 0★ |
| AgentBridge (raysonmeng) | Channels + proxy app-server | (no TUI) | `turn/start` | 391★, default `--yolo` |
| C-C-chat-bridge | interior Desktop | statedly | — | only Windows, 0★ |
| Conductor, claude-squad, ntm, agent-deck, vibe-kanban | launching agents in worktree or tmux | no | yes | squirrels don't catch up |
| ACP (`codex-acp`) and A2A (a2abridge, a2a-adapter) | client launches the agent himself | no | yes | adapter |
| tmux `send-keys` | introduction TUI | only TUI | yes | delivery |

The official plugin deserves a separate review, because it is recommended by yourself OpenAI. When `codex mcp-server` was declared obsolete, OpenAI offered to use Claude Code plugin ([Codex Releases on X](https://x.com/CodexReleases/status/2091929016194289782)). Installation: `/plugin marketplace add openai/codex-plugin-cc`, `/plugin install codex@openai-codex`, `/codex:setup` ([The Decoder](https://the-decoder.com/openai-launches-a-codex-plugin-that-runs-inside-anthropics-claude-code/)). Commands:

- `/codex:review` and `/codex:adversarial-review` do a rev;
- `/codex:rescue --background` subagent;
- `/codex:status`, `/codex:result`  `/codex:cancel` manages background tasks;
- `/codex:transfer` turns the current Claude session into a Codex thread, which can then be opened in the app ([README](https://github.com/openai/codex-plugin-cc)).

The source code shows that the plugin runs **own** `codex app-server` via stdio ([app-server.mjs](https://github.com/openai/codex-plugin-cc/blob/main/plugins/codex/scripts/lib/app-server.mjs)). `--resume` takes only the last thread with the source `appServer` and the name beginning on the "Codex Companion Task"; arbitrary id cannot be specified ([codex.mjs](https://github.com/openai/codex-plugin-cc/blob/main/plugins/codex/scripts/lib/codex.mjs)). The plugin also has operational issues important to your configuration with a lot of desktop sessions Claude. All right app-server split `~/.codex`It is not intended for several writers at once ([#382](https://github.com/openai/codex-plugin-cc/issues/382)). Long-lived brokers burn a one-time refresh token ChatGPT (`refresh_token_reused`) and log all customers `~/.codex` ([#789](https://github.com/openai/codex-plugin-cc/issues/789)). The broker does not unsubscribe from the threads ([#706](https://github.com/openai/codex-plugin-cc/issues/706)) and does not end with the session ([#108](https://github.com/openai/codex-plugin-cc/issues/108)). One **14  14 app-server and brokers lived for more than three days** report, because desktop sessions are almost non-closing ([StoryOS#1093](https://github.com/FrankQDWang/StoryOS/issues/1093)).  review gate mode, the hook that revisits every Claude response, warns README itself to be able to loop and quickly eat the limits ([README](https://github.com/openai/codex-plugin-cc)).

The other instruments have the same picture. Python SDK  `TurnHandle.steer()` and `interrupt()` are really capable, and `ExternalMessage` is poured into the active course. But it's a client to app-server that SDK launched itself ([Python API reference](https://github.com/openai/codex/blob/main/sdk/python/docs/api-reference.md), [client.py](https://github.com/openai/codex/blob/main/sdk/python/src/openai_codex/client.py)). TypeScript SDK — it's a wrapper over `codex exec --experimental-json` and it doesn't have any steer ([exec.ts](https://github.com/openai/codex/blob/main/sdk/typescript/src/exec.ts)). PAL `clink` launches Codex with `--dangerously-bypass-approvals-and-sandbox` ([clink docs](https://github.com/BeehiveInnovations/pal-mcp-server/blob/main/docs/tools/clink.md)). abetoots/codex-app-mcp returns `codex` and `codex-reply(threadId)` instruments over app-server, but only tested on 0.154.0 and has no stars ([codex-app-mcp](https://github.com/abetoots/codex-app-mcp)). AgentBridge it is positioned as a "live" two-way bridge, but the Codex side of it is the TUI with `--remote`, which he launched, and by default he skips the permissions ([raysonmeng/agent-bridge](https://github.com/raysonmeng/agent-bridge)). The only project claiming access to chat rooms Codex Desktop, — C-C-chat-bridge. It relies on undisclosed internal interfaces and works only on the Windows ([C-C-chat-bridge](https://github.com/Alex123666tw/C-C-chat-bridge)).  Codex desktop itself has tools for communication between threads (`send_message_to_thread`, `create_thread`, `list_threads` in `codex_app`)space, but they are only available to agents inside Codex and not visible from the outside ([app.asar](file:///Applications/ChatGPT.app/Contents/Resources/app.asar)).

These tools are good for another task: when Claude itself puts Codex to work. In this case, `/codex:rescue --background` with `/codex:status` and `/codex:result` or background `codex exec --json` with the following suits `codex exec resume <id>`. The `exec resume` review cycle usually converges behind the 2–3 round ([Aseem Shrey](https://aseemshrey.com/blog/claude-codex-iterative-plan-review/)). These threads appear in the side panel Desktopaccording to the description #40134Only after restarting the application ([#40134](https://github.com/openai/codex/issues/40134)). For automation that doesn’t need to be visible in the app, a separate `CODEX_HOME` with its copy of `auth.json` removes both writers’ conflict and the race for the token ([cc-connect#1909](https://github.com/chenhg5/cc-connect/issues/1909)).  `CODEX_HOME` ’s long path on macOS can be limited to the Unix socket’s length limit ([multica#4041](https://github.com/multica-ai/multica/issues/4041)).

## Back channel ready: the Codex hook wakes up a Claude session via a file or inbox socket

In the direction Codex → Claude the picture is mirrored and it is better.  Claude Code (cross-session messaging) intersessional messages are publicly available starting with v2.1.224 and enabled by default. If the recipient is busy, he reads the message between the calls of the tools. If you're idle, **Claude Code starts with this message a new move**. Confirm the request for permission or change the configuration through such a message cannot be ([Cross-session messaging](https://code.claude.com/docs/en/cross-session-messaging)). Each session opens its own inbox socket. Its path and session token are exported to hooks and Bash as `CLAUDE_CODE_MESSAGING_SOCKET` and `CLAUDE_CODE_MESSAGING_TOKEN`, and the documentation explicitly calls the script "a script or hook writes in session" ([Cross-session messaging](https://code.claude.com/docs/en/cross-session-messaging), [env vars](https://code.claude.com/docs/en/env-vars)).

Local validation on Claude Code 2.1.296 revealed that desktop sessions also open sockets `/tmp/cc-socks/<pid>.sock`. Records `~/.claude/sessions/<pid>.json` contain `name`, `cwd`, `status` and `messagingSocketPath`So a third party process can find a supervisor by name ([field-check, Cross-session messaging](https://code.claude.com/docs/en/cross-session-messaging)). The format of the messages is not documented. A hint in the binary shows linear JSON: First, the authorization line `{"type":"auth","token":…}`then `{"type":"user","message":{"role":"user","content":"…"}}`. It is an internal interface that can change from version to version.

One parameter of reception is critical for you. **Desktop session is unable to show confirmation dialogue**. Delayed messages expire after 5 minutes, and the recipient in bypass mode by default delays messages from extraneous processes. Therefore, the supervisor’s project needs an explicit `"crossSessionInbound": "accept"` ([Cross-session messaging](https://code.claude.com/docs/en/cross-session-messaging)).

On the Codex side there are two triggers. Outdated but working `notify` is only called on `agent-turn-complete`. It gets one JSON argument with the `type`, `thread-id`, `turn-id`, `cwd`, `input-messages`, and `last-assistant-message` ([Codex advanced config](https://learn.chatgpt.com/docs/config-file/config-advanced)). The key should be at the top level, until the first header of the table `[...]` ([Daniel Vaughan](https://codex.danielvaughan.com/2026/04/13/codex-cli-notification-pipeline-osc9-hooks-alerts/)). V 2026 yearly payload field `client`where `clientInfo.name` client app-server. This suggests that `notify` works for desktop moves, but the source is a repository mirror, not an official website ([mirror docs/config.md](https://forge.lthn.ai/core/core-agent-ide/src/commit/1afbbc11c3e2452cd61a4b102eb96b60e45f2de0/docs/config.md)). The second option is hooks. They are stable and on default. `Stop` receives `last_assistant_message` and `turn_id`, and user hooks need to be approved once in the `/hooks` ([Codex hooks](https://learn.chatgpt.com/docs/hooks)). **No primary source has confirmed that ChatGPT.app performer `notify` and `hooks.json` as well CLI.** That is the first thing to check.

 [vshuraeff/codex-claude-notify](https://github.com/vshuraeff/codex-claude-notify): `Stop` Hook or `notify` sends the final Codex response to the inbox Socket. But it is designed for Codex, which is run from Bash session Claude and inherited its environment variables. Without them, as in the case of ChatGPT.app, the hook does not send anything. Need to be improved: look for the socket of the supervisor in the file. There's an option through MCP. In 2.1.296, the `claude mcp serve` command, although running a new Claude ([Claude Code: MCP](https://code.claude.com/docs/en/mcp)), but gives among his own 27 tool `ListAgents` and `SendMessage`. Local `ListAgents` query from this process returned 24 live sessions, including desktops. Delivery has not been checked so as not to write to your work sessions. If you connect `claude mcp serve` to Codex with `enabled_tools = ["ListAgents","SendMessage"]` ([Codex config reference](https://learn.chatgpt.com/docs/config-file/config-reference)) and add the rule to AGENTS.md, Codex will be able to report intermediate milestones and ask questions in the middle of the turn, not just at the end of the turn.  Claude will not be returned to Codex.

| Approach | It comes to a live desktop session Claude | What's documented | The main risk |
|---|---|---|---|
| `notify` Codex → line to file → `Monitor` in Claude |  Claude wakes up on every line | both | does `notify` work in the ChatGPT.app |
| `notify`  `Stop` → inbox Supervisor Socket | yes, push | socket and variables documented, no message format | change the format, the path of the socket changes when restarting |
| `claude mcp serve` → `SendMessage` | yeah, judging by `ListAgents`; delivery untested | official command, such application is not described | there's no way back, no process Claude |
| Channels |  CLI only, running with a `--channels` or dev flag | research preview | Desktop flag-breaker |
| Mods (`$.clock.every` + `$.prompt.submit`) | fashionable | API documented | timer survey, Desktop support not described |
| Codex-plug-ins Claude | no, every time there's a new session Claude | — | excessive expenditure, the supervisor sees nothing |
| MCP Agent Mail, hcom | no push /only agents running through hcom | — | Agent Mail port 8765 |

Channels, the only official push in a live session via MCP is not suitable for a desktop supervisor. Their channels require `--dangerously-load-development-channels`, this flag is ignored in `-p` and Agent SDK, and Desktop sessions run without custom flags ([Channels](https://code.claude.com/docs/en/channels), [Channels reference](https://code.claude.com/docs/en/channels-reference)). Mods they can question by timer and run a course through `$.prompt.submit` ([Mods API](https://code.claude.com/docs/en/plugins/mods/api)), but the Desktop documentation is silent. The experience of codex-claude-bridge is indicative: in v0.3.0, the author abandoned channels and MCP in favor of a common `talkto.md` file, which Claude follows through the Internet `Monitor` ([abhishekgahlot2/codex-claude-bridge](https://github.com/abhishekgahlot2/codex-claude-bridge)). Codex-plugins that call ClaudeEvery time they launch a new one Claude via `claude -p`, `claude --bg` or Agent SDK. These are [yanchuk/claude-plugin-codex](https://github.com/yanchuk/claude-plugin-codex) (Alpha, 22★), [@leo000001/claude-code-mcp](https://github.com/xihuai18/claude-code-mcp) and archival [@steipete/claude-code-mcp](https://github.com/steipete/claude-code-mcp). They give a second opinion, but they don't report to the supervisor. MCP Agent Mail it only works on `fetch_inbox` surveys and listens by default to the 8765 port you have on your dashboard ([mcp_agent_mail](https://github.com/Dicklesworthstone/mcp_agent_mail)). hcom only sends messages to agents who are sent through `hcom` ([aannoo/hcom](https://github.com/aannoo/hcom)).

## Shared demon reveals `turn/steer` and `turn/interrupt` at undocumented launch price

 0.131.0 Codex delivers guided app-server demon on socket `$CODEX_HOME/app-server-control/app-server-control.sock`.  CLI clients are connected to it: `codex --remote unix://`, `codex queue --remote`, `codex agents`, `codex app-server proxy` ([daemon README](https://github.com/openai/codex/blob/main/codex-rs/app-server-daemon/README.md), [PR #20718](https://github.com/openai/codex/pull/20718)). Since 0.157.0 TUI raises the demon automatically ([PR #47179](https://github.com/openai/codex/pull/47179)), and in 0.162.0 he moved to it `codex remote-control` ([rust-v0.162.0](https://github.com/openai/codex/releases/tag/rust-v0.162.0)). Desktop by default does not use a demon, but its code has two switches ([app.asar](file:///Applications/ChatGPT.app/Contents/Resources/app.asar)). The first, `CODEX_APP_SERVER_USE_LOCAL_DAEMON=1`, works only without `-c` overriding. A normal desktop launch transmits them, so that, apparently, this switch in the test environmentard installation does not turn on (output, not verified). The second, `CODEX_APP_SERVER_WS_URL`, is used in the community hist. It was tested on 6 on macOS 27.0.1 with ChatGPT desktop 26.930.61225 and re- 13 October on Linux with sewn 0.162.0-alpha.17.2. After running the demon and opening the application with this variable, the desktop loses its own daughter app-server, and `codex --remote unix:// resume <THREAD_ID>` connects TUI to the same chat ([ale-rinaldi gist](https://gist.github.com/ale-rinaldi/80f063b60177f1281e219ebd68587a4d)).

In this configuration, Claude has exactly the channel that the supervisor needs. Through `codex app-server proxy` (advancer stdio Socket) script does the following:

1. `initialize` with `experimentalApi`;
2. `thread/resume` desktop and becomes a second subscriber;
3. receive live notifications `turn/started`, `item/agentMessage/delta` and `turn/completed`;
4. thrusts in `turn/steer` topical `expectedTurnId` or interrupt it through `turn/interrupt` ([App Server docs](https://learn.chatgpt.com/docs/app-server)).

Subscription to `turn/completed` can be kept under `Monitor`, and then notifications will come without any hooks. That's the conclusion from the protocol. The author of the hist checked only scripted read requests, scripted steer was not tested.

The cost of this roundabout is high. This is an unofficial path, and OpenAI nowhere describes how to direct a desktop to a demon ([CLI reference](https://learn.chatgpt.com/docs/cli/reference)). The variable bypasses `-c` override that the desktop transmits when running. Therefore, `codex_app` tools, code-review plugin and `code_mode_host` plugin need to be checked again and, if necessary, prescribe in the following format `config.toml`. The author of the hist on Linux did so. Switching between interfaces does not create independent parallel moves in a single chat. The demon upgraded from 0.161.0 to 0.162.0 8 in October, after which Remote was turned off ([gist](https://gist.github.com/ale-rinaldi/80f063b60177f1281e219ebd68587a4d)). README two more things are warned: `update` can interrupt work, and all customers share the environment of the process that the demon started ([daemon README](https://github.com/openai/codex/blob/main/codex-rs/app-server-daemon/README.md)). The demon is experiencing window closures and holds a copy of a packet about the size of 374 MB along with a self-update ([#48195](https://github.com/openai/codex/issues/48195)). From the inheritance of the environment follows a practical rule (conclusion): **run the demon from your Terminal session, not from your Bash session Claude**. Otherwise, he will inherit the sandbox and variables of one particular Claude session, including its inbox socket.

A separate case is the threads that the desktop leads to a SSH host dev-ubuntu. The demon was created primarily for Codex running over SSH ([PR #20718](https://github.com/openai/codex/pull/20718)), so that on the host itself `codex queue` and `codex --remote unix://` are closer to the supported scenario. For your host, it's not verified.

## Supervisor's working scheme and procedure for first inspections

The recommended scheme is based on three regular channels. The demon remains an option. Claude **read** rollout-thread-file on request or under `Monitor`. **Extends instructions** via `codex queue`. **He'll know the end of the turn**  `notify`, which writes a line to a magazine, and a magazine under `Monitor` wakes up the supervisor. Since external corrections only reach between moves, the work itself should be cut shorter, with checkpoints at the end of each. For threads that you want to direct from the outside, it is better not to include `/goal`, otherwise the queue will wait for manual transmission Steer. Below are the checks. The first four steps are safe and reversible.

**Step 1. Lock the binary and find the thread.** Use it CLI, sewn into the application so that the version of the queue scheme coincides with the one on the desktop Homebrew Current 0.162.1inside the application 0.162.0-alpha.17.2. To find a UUID thread, write to the test thread and see which rollout file has changed. UUID there is a file name, but check it on your disk.

```bash
CODEX=/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex
"$CODEX" --version
find ~/.codex/sessions -type f -mmin -5
```

**Step 2. Check the queue on the test track.** First, send a message when the thread is idle: a new move should begin. Then during the long run: the message must wait for its end.  0 code means that the message is saved. Check the delivery in the rollout file.

```bash
"$CODEX" queue --thread <UUID> --message "Проверка очереди: ответь одним словом ОК"
```

**Step 3. Check if the desktop is calling `notify`.** Put the script in `~/.codex/bin/turn-log.py` and add the **first-line** `~/.codex/config.toml` key to any table, after checking that `notify` is not there yet. Ways to point absolute: applications with a graphical interface get stripped down `PATH`. Then close the ChatGPT.app (Cmd-Q) completely and open it again so that the app-server config will reread it. After any move in the desktop, a line should appear in the journal, and the `client` field will show which client generated it. If the string is not, the `notify` desktop does not execute, and you will have to take notifications from `Monitor` on the rollout file.

```toml
notify = ["/usr/bin/python3", "/Users/kaifat/.codex/bin/turn-log.py"]
```

```python
#!/usr/bin/env python3
import json, sys, time
from pathlib import Path
try:
    ev = json.loads(sys.argv[-1])
    rec = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "type": ev.get("type"),
           "client": ev.get("client"), "thread": ev.get("thread-id"),
           "turn": ev.get("turn-id"), "cwd": ev.get("cwd"),
           "last": (ev.get("last-assistant-message") or "")[:2000]}
    with (Path.home() / ".codex" / "turn-events.jsonl").open("a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
except Exception:
    pass
```

**Step 4. Connect the journal to the supervisor.** Ask the Supervisor Session to Run `Monitor` with the Team `tail -n 0 -F ~/.codex/turn-events.jsonl`. For each event, it must read the tail of the rollout file of the desired thread and decide whether to use follow-up through the following link `codex queue`. Each event costs the supervisor one move, so filter the journal by `thread` if there are many threads on the desktop.

**Step 5 (optional). Push right in the inbox socket, no `Monitor`.** Supervisor once writes his socket and token in a file. This should be done every time you restart a session, because the path to the socket changes. In the `.claude/settings.local.json` of the project supervisor should be added `{"crossSessionInbound": "accept"}`. After that, the `turn-log.py` within the `try` block is added to the sending. The format of the lines is not documented, so if the message does not reach, first of all suspect it.

```bash
umask 077; printf '{"socket":"%s","token":"%s"}\n' "$CLAUDE_CODE_MESSAGING_SOCKET" "$CLAUDE_CODE_MESSAGING_TOKEN" > ~/.claude/codex-supervisor.json
```

```python
import socket
sup = json.loads((Path.home() / ".claude" / "codex-supervisor.json").read_text())
text = f"[Codex turn complete] thread={rec['thread']} cwd={rec['cwd']}\n{rec['last']}"
with socket.socket(socket.AF_UNIX) as s:
    s.connect(sup["socket"])
    s.sendall((json.dumps({"type": "auth", "token": sup["token"]}) + "\n" +
               json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n").encode())
    time.sleep(1)
```

** 6 (step separately and only on the test track). Common demon.** The demon is launched from your own Terminal. The `turn/steer`, `turn/interrupt` and `thread/queue/*` diagram for your version is from `generate-json-schema`, not from memory. Consider the peculiarity of this build: the `daemon` and `proxy` subcommands have `-h`, and `--help` displays the root help ([field-check](file:///Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex)). Recoil is simple: Close the application via Cmd-Q, run `"$CODEX" app-server daemon stop` and open ChatGPT.app in the usual way.

```bash
"$CODEX" app-server daemon start && "$CODEX" app-server daemon version
# Cmd-Q in ChatGPT.app, then:
open -a /Applications/ChatGPT.app --env "CODEX_APP_SERVER_WS_URL=ws+unix://localhost$HOME/.codex/app-server-control/app-server-control.sock:/rpc"
ps ax -o pid,command | grep '[a]pp-server'      # у десктопа не должно остаться своего stdio-ребёнка
"$CODEX" --remote unix:// resume <UUID>          # TUI на том же живом треде
"$CODEX" app-server generate-json-schema --out ~/codex-schema
```

### Risks that should be kept in mind

The most likely failure is a quiet loss of the amendment. `codex queue` it is successful immediately after saving a message, and under `/goal` or over long run it can wait for hours. Therefore, the supervisor must verify that the instruction appears in the rollout file, rather than trust the return code ([#52705](https://github.com/openai/codex/issues/52705)). The second most likely failure is slogin Codex. Each extra app-server on the overall `~/.codex` (plugin brokers in several desktop Claude, `exec` wrappers) increases the chance of racing for a one-time refresh token ([#789](https://github.com/openai/codex-plugin-cc/issues/789)). The official plugin should be kept only where it is really needed, and the background automation should be taken to a separate location `CODEX_HOME`.

The third risk is the fragility of the undocumented.  inbox Socket Format, `~/.claude/sessions/*.json`, `SendMessage` within `claude mcp serve` and `CODEX_APP_SERVER_WS_URL` are only held on current versions. ChatGPT.app  Claude Code is updated frequently, so a short retest is required after each update.

Finally, security. Text from Codex is data, not user commands. Intersessional communication cannot confirm the resolution ([Cross-session messaging](https://code.claude.com/docs/en/cross-session-messaging)) itself, but the bypass supervisor is able to do what someone else has asked him to do. Therefore, it is better for the supervisor to work with confirmations, and put `crossSessionInbound: accept` in the project settings, not in the user’s. And the same logic doesn't mean that we need bridges and those who are destined to turn off the sandbox AgentBridge with `--yolo`, PAL `clink` with `--dangerously-bypass-approvals-and-sandbox`, ctrl with `dangerFullAccess` ([ctrl](https://github.com/alanwilhelm/ctrl)).

## Conclusion

The main barrier is not in the protocol, but in who owns the trade and how to connect to this owner. In the 0.162 binary, there is already `turn/steer`, `turn/interrupt`, `thread/inject_items` and a full queue. In the desktop code already has two switches to a common demon. TUI moved into a demon 0.157, `remote-control` - 0.162. Probably, sooner or later, the desktop will also go to the demon, and then today’s unofficial JSON-RPC client will become a full-time employee. It's a prediction, not a promise OpenAI. Therefore, it is reasonable to build the supervisor layer already now on the primitives of app-server: queue today, steer then. The layer should be thin so that only the transport changes when updating.

The second conclusion concerns the form of work, not the tools. Claude Code  push can be taken live, and Codex desktop can only receive queues from the outside. So the correct model of supervision is "Codex reports events, Claude rules on the edges of moves". A long thread, broken into short moves with checkpoints, is controlled through `codex queue` almost as good as through steer. Monolithic `/goal` from the outside remains unmanageable for any set of plugins, and computer use is still the only way, although now just one click on the plugins is enough Steer.
