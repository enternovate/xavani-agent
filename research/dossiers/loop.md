# Turn loop study

## 1. Loop

One turn starts at the command line. The method at `run_agent.py:4192` forwards to the function at `agent/conversation_loop.py:334`. That function takes the user text and the prior history. It copies the history into a fresh list. It resets every retry counter for the turn. It builds a new budget at `agent/conversation_loop.py:477`. The loop condition sits at `agent/conversation_loop.py:765`. The condition tests the call count and the remaining budget. Each pass increments the count at line 777. The default cap is 300 calls at `agent/agent_init.py:95`. A shared counter enforces the cap at `agent/iteration_budget.py:41`. A grace call may run once past the cap. A text answer ends the turn at `agent/conversation_loop.py:4065`.

The body lives in a 4,553-line module. Every stage sits inside one indentation tree. The model call, the tool batch, the retry ladder and the compressor share local state. That shape explains most of the failure modes in this study. The function also hosts the post-turn hooks and the background memory and skill review nudges (`agent/conversation_loop.py:10`).

## 2. Context management

Compression starts at half the context window. The threshold sits at `agent/context_compressor.py:531`. The first three messages stay at `agent/context_compressor.py:532`. The last twenty stay at `agent/context_compressor.py:533`. A preflight check runs before the loop at `agent/conversation_loop.py:609`. A second check runs after each tool batch at `agent/conversation_loop.py:3668`. The gate at `agent/context_compressor.py:637` compares live prompt tokens to the threshold. Two weak passes disable compression at `agent/context_compressor.py:640`. That guard stops a loop that saves almost nothing. Old tool output becomes a short placeholder at `agent/context_compressor.py:78`.

Tool results carry their own caps. One result may hold 100,000 characters at `tools/budget_config.py:21`. A whole turn may hold 200,000 at `tools/budget_config.py:22`. The inline preview is 1,500 characters at `tools/budget_config.py:23`. Large output moves to a file and the model sees a pointer.

## 3. Prompt and caching

The system prompt is built once for a session. The restore path sits at `agent/conversation_loop.py:584`. A fresh build persists the text at `agent/conversation_loop.py:269`. The wire copy sends one stable string at `agent/conversation_loop.py:969`. Volatile recall goes into the user message at `agent/conversation_loop.py:918`. That choice keeps the prefix byte stable across turns.

Breakpoints are applied at `agent/conversation_loop.py:988`. The helper at `agent/prompt_caching.py:63` places them. The hard limit of four is enforced at `agent/prompt_caching.py:99`. A policy function decides when caching applies at `agent/agent_runtime_helpers.py:1148`. The policy returns two flags. One flag enables caching and the other selects the layout.

## 4. Tool surface

The tool list comes from `model_tools.py:317`. The command `.venv/bin/python -c 'from model_tools import get_tool_definitions as g; print(len(g()))'` returned 44 schemas on this machine. Each schema is a function block with a name and a parameter object. A batch runs on a pool of eight workers at `agent/tool_executor.py:64`. The pool size is capped at `agent/tool_executor.py:427`. Concurrent dispatch starts at `agent/tool_executor.py:194`. The sequential path starts at `agent/tool_executor.py:619`. Each call routes through `agent/agent_runtime_helpers.py:1593`. Results return as strings in call order. A failure flag comes from `agent/tool_executor.py:386`. Guard rules run before dispatch at `agent/tool_guardrails.py:245`. A block becomes a normal tool result and the loop continues.

## 5. Planning and subagents

There is no planner module. The model plans inside the message stream. A todo store holds the visible task list. Delegation is a tool call. The child cap is 50 steps at `tools/delegate_tool.py:522`. The child timeout is 600 seconds at `tools/delegate_tool.py:523`. At most three children run at once at `tools/delegate_tool.py:142`. The parent dispatch path sits at `agent/agent_runtime_helpers.py:1590`. A child holds its own budget. The parent budget is not shared with the child. Total work can exceed the parent cap.

## 6. State and sessions

Sessions live in a local database. The session schema starts at `xavani_state.py:206`. The block at `xavani_state.py:201` carries the `schema_version` table. At open, `_init_schema` at `xavani_state.py:589` diffs live columns against that block and adds any missing column at `xavani_state.py:611`. Every message row is appended at `xavani_state.py:1485`. A resume reads the row at `xavani_state.py:984`. The todo store refills from history at `agent/conversation_loop.py:496`. The turn bank refills at `agent/conversation_loop.py:521`. Memory counters rebuild from prior user turns at `agent/conversation_loop.py:508`. The system prompt column carries the cached prefix. A null or empty value triggers a warning at `agent/conversation_loop.py:237`. That warning exists because a silent miss costs real money.

## 7. Telemetry and cost

The only outbound traffic is the model request. The approval reasoning log is a local file at `xavani_cli/command_telemetry.py:36`. Nothing in this path uploads a report. Token counts come from the provider response at `agent/conversation_loop.py:1746`. Cost is computed at `agent/usage_pricing.py:749`. A session budget warns at 80 percent at `agent/budget_governor.py:56`. The cap is optional. A zero value disables it.

## 8. Failure handling

Retries use a jittered backoff with a 5 second base and a 120 second cap (`agent/conversation_loop.py:1455`). The retry limit comes from the `_api_max_retries` setting (`agent/conversation_loop.py:1090`). The turn caps compression at three attempts (`agent/conversation_loop.py:1092`). A stale call is killed at `agent/chat_completion_helpers.py:162`. A watchdog warns after 120 seconds at `agent/api_call_watchdog.py:12`. Error bodies stop at 64 KB at `agent/bounded_response.py:34`. A body read stops after 10 seconds at `agent/bounded_response.py:38`. A repeated tool signature ends the turn at `agent/conversation_loop.py:3355`. A guardrail stop exits at `agent/conversation_loop.py:3609`. A user cancel exits at `agent/conversation_loop.py:772`. A budget stop exits at `agent/conversation_loop.py:787`. The exit reason is one string. Values are `interrupted_by_user`, `budget_exhausted`, `interrupted_during_api_call`, `all_retries_exhausted_no_response`, `guardrail_halt`, `partial_stream_recovery`, `fallback_prior_turn_content`, `empty_response_exhausted`, `text_response`, `error_near_max_iterations`, `max_iterations_reached`, set between `agent/conversation_loop.py:772` and `agent/conversation_loop.py:4128`. Every branch must set it or the log says unknown.

## 9. Desktop or CLI surface

The command registry holds 91 entries at `xavani_cli/commands.py:74`. Help and gateway menus read the same list. One table drives every surface. The desktop shell starts at `ui-tui/src/app.tsx:9`. It composes five regions in one layout. The layout lives at `ui-tui/src/components/appLayout.tsx`. The regions are actions, composer, progress, status and transcript. Cold start cost is not measured in this study. That gap is worth closing before 0.4 ships.

## 10. Licence and transplant decisions

The tree carries the MIT licence at `LICENSE:1`. The loop is a derived work. We keep the budget, the watchdog and the bounded read. We rewrite the turn body as named stages. The current body is one function at `agent/conversation_loop.py:334`. Its own header calls it a 3,900-line body at `agent/conversation_loop.py:8`. That size is the main transplant cost. A stage split also gives us a place to test each limit.

## 11. Five things worth taking

1. The budget refunds cheap code calls at `agent/iteration_budget.py:49`. A short script call does not consume a full step.
2. The runaway detector compares tool signatures at `agent/conversation_loop.py:3355`. It turns a silent hang into a clear error.
3. The bounded error read at `agent/bounded_response.py:41` protects the error path. A hostile body cannot stall the turn.
4. The completion gate at `agent/completion_contract.py:123` checks host receipts. A confident answer cannot pass without evidence.
5. The watchdog at `agent/api_call_watchdog.py:12` reports a silent call. The user sees a warning instead of a frozen screen.

## 12. Five things we refuse

1. We cut the single turn function in a 4,553-line module at `agent/conversation_loop.py:334`. No reviewer can hold that body in mind. The risk is a slow rewrite of working control flow.
2. We cut bare swallow blocks such as `agent/conversation_loop.py:379`. They hide real faults. The risk is noisier logs from optional features.
3. We cut the 300-step default at `agent/agent_init.py:95`. It masks a bad plan with a long run. The risk is fewer recoveries on hard tasks.
4. We cut provider id checks inside the loop at `agent/conversation_loop.py:1115`. Each branch doubles the test surface. The risk is a lost workaround for one endpoint.
5. We cut the summary call after budget exhaustion at `agent/chat_completion_helpers.py:939`. It spends money past the cap. The risk is a bare failure message with no summary.
