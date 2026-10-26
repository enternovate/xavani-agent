# Planning and delegation study

## 1. Loop

One turn starts at the function at `agent/conversation_loop.py:334`. It takes the user text and the prior history. The loop gate sits at `agent/conversation_loop.py:765`. That gate tests the call count and the budget. Nothing else. No planning stage runs before the first model call. The engine holds no code that turns a goal into steps. The model plans inside the message stream. It writes that plan by calling the todo tool at `tools/todo_tool.py:161`. It splits work by calling the delegate tool at `tools/delegate_tool.py:1995`. Both are ordinary tool calls. Both return strings into the same transcript.

The shape has one consequence. A plan exists only as text the model wrote. A skipped todo call leaves no plan. A restarted process leaves no plan either.

## 2. Context management

Delegation is the main context lever. A child runs in its own conversation. The tool description states the contract at `tools/delegate_tool.py:2615`. Only the final summary returns. Intermediate tool results stay in the child. The parent pays one summary and one metadata block.

The parent still caps what it accepts. One tool result holds 100,000 characters at `tools/budget_config.py:21`. A whole turn holds 200,000 at `tools/budget_config.py:22`. The inline preview holds 1,500 at `tools/budget_config.py:23`.

Compression removes the raw todo result. The compressor swaps it for a placeholder at `agent/context_compressor.py:444`. The store keeps the list. The compression path re-injects that list as a user message at `agent/conversation_compression.py:476`. The message carries pending and in-progress items only.

## 3. Prompt and caching

The delegation limits reach the model through the tool description. The registry rebuilds that text on every definitions call at `tools/registry.py:690`. So the model sees the live concurrency cap and the live depth cap. The same text states the summary contract at `tools/delegate_tool.py:2615`.

The child gets a separate system prompt. It states the goal, the context and the workspace path. It tells the child that its response returns as a summary at `tools/delegate_tool.py:634`. The child never sees the parent transcript.

Background review keeps the prefix cache warm. The fork inherits the parent's cached system prompt at `agent/background_review.py:512`. It also pins the session id and the start time. A byte-identical prefix keeps the cache hit.

## 4. Tool surface

`delegate_task` is one schema in one toolset at `toolsets.py:238`. It takes a single goal or a batch. The engine rejects a batch over the cap at `tools/delegate_tool.py:2087`. It does not queue the extra tasks.

The child surface is narrower. The default holds terminal, file and web at `tools/delegate_tool.py:534`. The engine blocks five tools at `tools/delegate_tool.py:55`. A child cannot delegate, ask the user, write shared memory, send a message or run a script. The todo tool is also absent from the default list. A child doing fifty steps has no visible task list unless the parent names that toolset.

## 5. Planning and subagents

The engine does not plan explicitly. The model chooses when to write a todo list and when to fan work out. One tool holds the list for the model's own steps. The other tool sends work to children.

Two searches settle the module question. A file name search for plan modules returned one email and day planning tool at `tools/email_planner.py`. A text search for planner and plan document returned four hits. One hit is the read-only flag at `tools/registry.py:719`. The next two are a recovery helper at `tools/self_healing.py:68` and a skill path at `agent/workflow_catalog.py:43`. A prompt line sits at `agent/prompt_builder.py:267`. None of those is a planner module. None is a plan document type. Human plans live under `planning/README.md:3`. The engine does not load that folder as a plan type.

The default child cap is 50 steps at `tools/delegate_tool.py:522`. The default timeout is 600 seconds at `tools/delegate_tool.py:523`. At most three children run at once by default at `tools/delegate_tool.py:142`. The default depth is one at `tools/delegate_tool.py:143`. A child gets a fresh budget at `tools/delegate_tool.py:1185`. The model cannot raise its own cap. The config value wins at `tools/delegate_tool.py:2055`.

The result returns as a JSON string at `tools/delegate_tool.py:2382`. The parent sees one entry per task. Each entry carries a status, a summary, the call count and the duration. It holds the exit reason at `tools/delegate_tool.py:1758` and token counts at `tools/delegate_tool.py:1759`. It carries a tool trace of names and byte counts at `tools/delegate_tool.py:1716`. The parent never sees child tool output. The status reads completed when the summary is non-empty at `tools/delegate_tool.py:1698`. A child that hit its cap can still report completed. The exit reason carries that fact at `tools/delegate_tool.py:1744`.

## 6. State and sessions

The task list lives in memory. The agent builds one store per session at `agent/agent_init.py:982`. The store holds a plain list at `tools/todo_tool.py:41`. No table backs it. No file backs it.

The list survives compression. The compression path asks the store for a snapshot at `agent/conversation_compression.py:476`. The store renders active items only at `tools/todo_tool.py:117`. Completed items stay out of the snapshot. A stale completed item makes the model redo finished work.

The list survives a restart only through history. The loop refills the store at `agent/conversation_loop.py:496`. The refill replays the most recent todo tool response at `run_agent.py:2345`. A session with no todo call in its history starts empty.

A review fork runs after the answer. The loop starts it at `agent/conversation_loop.py:4518`. The fork holds 16 steps at `agent/background_review.py:472`. It sees memory and skill tools only at `agent/background_review.py:532`. It writes memory through the memory tool at `agent/background_review.py:382`. It writes skills through the skill tools in that same whitelist. It writes no session row. Persistence is off at `agent/background_review.py:493`. The turn also stores a hindsight lesson in memory at `agent/conversation_loop.py:4465`.

A child result becomes a normal tool message in the parent session. The engine writes no separate child record.

## 7. Telemetry and cost

The engine counts cost locally. The parent folds each child cost into its own total at `tools/delegate_tool.py:2368`. The child cost field disappears before the result reaches the model at `tools/delegate_tool.py:2338`. The model sees token counts at `tools/delegate_tool.py:1759`. It does not see dollars.

That split has a use. The model can compare token spend across children. It cannot quote a price it never saw.

## 8. Failure handling

A child runs under a hard timeout at `tools/delegate_tool.py:1581`. A timeout interrupts the child and marks the entry. A zero-call timeout writes a diagnostic file at `tools/delegate_tool.py:1261`. The dump carries the worker stack at `tools/delegate_tool.py:1340`. That dump turns an opaque hang into evidence.

A heartbeat watches the child. An idle child goes stale after 15 cycles at `tools/delegate_tool.py:532`. A child stuck on one tool goes stale after 40 cycles at `tools/delegate_tool.py:533`. The parent reports a stale child. It does not kill the child.

The operator holds two levers. One child can be interrupted at `tools/delegate_tool.py:198`. New fan-out can be paused at `tools/delegate_tool.py:180`. A paused spawn returns an error and leaves running children alone.

An interrupted parent abandons pending children at `tools/delegate_tool.py:2203`. The model-facing contract states that the work is discarded at `tools/delegate_tool.py:2636`. The parent gets status interrupted and no summary.

## 9. Desktop or CLI surface

The command list holds the hub entry at `cli.py:10746`. The hub lists live children, steers one, kills one and revives a parked one. Steering injects text into a running child at `xavani_cli/agent_hub.py:33`. A kill interrupts the child and parks its goal at `xavani_cli/agent_hub.py:50`. A revive replays that goal through the delegate tool at `xavani_cli/agent_hub.py:85`.

The desktop draws a tree from flat events. The builder at `ui-tui/src/lib/subagentTree.ts:17` groups events by parent id. Older gateways omit that id and the tree renders flat. This study does not measure cold start cost.

## 10. Licence and transplant decisions

The tree carries the MIT licence at `LICENSE:1`. The delegation module has one public entry point at `tools/delegate_tool.py:1995`. It runs 2,911 lines. That size is the transplant cost.

We keep the caps. We keep the config authority at `tools/delegate_tool.py:2055`. We rewrite the child runner as named stages. The current runner mixes build, heartbeat, timeout and result shaping in one function. A stage split gives each limit a test.

We keep the todo store. It runs 282 lines and it needs nothing from the loop. It moves to 0.4 almost as is.

## 11. Five things worth taking

1. A child gets a fresh budget at `tools/delegate_tool.py:1185`. A runaway child cannot drain the parent.
2. The config owns the cap at `tools/delegate_tool.py:2055`. A model cannot shrink its own budget.
3. The engine rejects an over-cap batch at `tools/delegate_tool.py:2087`. The parent learns the limit at once.
4. A zero-call timeout dumps the worker stack at `tools/delegate_tool.py:1340`. A silent hang leaves evidence.
5. The todo list returns after compression at `agent/conversation_compression.py:476`. Long work keeps its plan.

## 12. Five things we refuse

1. We cut the child default that omits the todo tool at `tools/delegate_tool.py:534`. A long child cannot show its plan. The risk is a larger child prompt.
2. We cut byte-count tool traces at `tools/delegate_tool.py:1716`. A size is not a result. The risk is less forensic detail.
3. We cut the process-wide plan flag at `tools/registry.py:719`. One session can block writes for every session. The risk is a lost rehearsal mode.
4. We cut the default depth of one at `tools/delegate_tool.py:143`. It forces wide fan-out where a nested split fits. The risk is more parent turns.
5. We cut the lenient status at `tools/delegate_tool.py:1698`. A capped child reads as done. The risk is more visible failures in the desktop.
