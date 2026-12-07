# Failure handling study

This study reads the failure paths in the turn engine. Every claim carries a path and a line. A claim without a line is a guess.

## 1. Loop

One turn enters at `agent/conversation_loop.py:334`. That function holds the model call, the retry ladder and the tool batch in one body. The outer condition at `agent/conversation_loop.py:765` tests the call count and the remaining budget. A local string records why the turn ended. The string starts as `unknown` at `agent/conversation_loop.py:702`. The retry ladder is a nested loop at `agent/conversation_loop.py:1109`. Its limit comes from the agent setting at `agent/conversation_loop.py:1090`. The default is three attempts at `agent/agent_init.py:1161`. Three attempts is a small number. A provider outage can outlast it.

## 2. Context management

Compression is the first recovery for an oversized prompt. The classifier marks overflow at `agent/error_classifier.py:803`. It sets the compress flag just below at `agent/error_classifier.py:807`. The turn caps compression at three attempts at `agent/conversation_loop.py:1092`. A compression restart still spends a retry at `agent/conversation_loop.py:3127`. That choice stops a loop that shrinks the prompt by a few tokens each pass. A successful shrink restarts the call at `agent/conversation_loop.py:2709`. A failed shrink ends the turn at `agent/conversation_loop.py:2716`. That return marks the turn as partial. It also leaves the exit reason unset.

## 3. Prompt and caching

A retry rebuilds the request from the live message list at `agent/conversation_loop.py:1159`. The request body is the unit of change on a retry. An oversized image becomes a smaller image at `agent/conversation_loop.py:2213`. That repair edits the message parts before the next try. Classification order matters here. A transport alert becomes a plain retry at `agent/error_classifier.py:590`. It never triggers compression. A wrapped provider body can fail to parse. The parser drops that body at `agent/error_classifier.py:425`. The classifier then falls back to the outer message. That fallback can hide the real cause.

## 4. Tool surface

A tool exception never escapes the batch. The executor turns it into a result string at `agent/tool_executor.py:383`. It then computes a failure flag at `agent/tool_executor.py:386`. The model sees the error text on the next step. A bad tool name gets three chances at `agent/conversation_loop.py:3402`. After that the turn stops as partial. A guardrail decision halts the turn at `agent/conversation_loop.py:3609`. That halt sets a named exit reason. An unanswered tool call gets a synthetic error result at `agent/conversation_loop.py:4101`. That repair keeps the message list valid for the next request.

## 5. Planning and subagents

A child agent has a hard wall clock. The default is 600 seconds at `tools/delegate_tool.py:523`. A timeout returns a status field at `tools/delegate_tool.py:1664`. The parent sees the word timeout and the call count. The engine cannot kill the child thread. The executor shuts down without waiting at `tools/delegate_tool.py:1676`. A stuck child keeps its thread until the process exits. A timeout with zero API calls writes a diagnostic file at `tools/delegate_tool.py:1612`. That dump is the only trace of a child that never reached the network.

## 6. State and sessions

A failed turn persists its messages before it returns. The max-retry path saves at `agent/conversation_loop.py:3052`. One path refuses that save. A large session with a 400 error skips persistence at `agent/conversation_loop.py:2972`. That guard stops a growth loop on the next attempt. The empty path writes a sentinel at `agent/conversation_loop.py:3975`. Later code can tell a real empty reply from a fabricated one. The persistence error feeds the user text at `agent/conversation_loop.py:4287`. A save fault therefore reaches the explanation.

## 7. Telemetry and cost

A long backoff must look alive. The wait loop touches activity every 30 seconds at `agent/conversation_loop.py:1478`. A gateway monitor reads that signal. The turn also prints the wait to the user at `agent/conversation_loop.py:3079`. A final failure writes the request to a debug dump at `agent/conversation_loop.py:3049`. That dump carries the full payload. The watchdog raises one status line through its callback at `agent/api_call_watchdog.py:93`.

## 8. Failure handling

The taxonomy holds 18 classes at `agent/error_classifier.py:37`. The catch-all sits last at `agent/error_classifier.py:70`. Twelve classes carry a retry hint. The set covers rate limit, overload, server error and timeout. It also covers context overflow, payload size and image size. Four provider quirks retry too: a signature fault, a tier gate, a beta gate and a grammar fault. A rate limit is retryable at `agent/error_classifier.py:714`. A server error is retryable at `agent/error_classifier.py:730`. Five classes refuse a retry. The set covers auth, billing, a missing model, a policy block and a format fault. Billing refuses a retry at `agent/error_classifier.py:773`. One class is never produced. The value `auth_permanent` appears only in its own definition and one set test at `agent/error_classifier.py:38`. No branch returns it.

The backoff has two shapes. An invalid response waits with a 5 second base at `agent/conversation_loop.py:1455`. A transport or API error waits with a 2 second base at `agent/conversation_loop.py:3077`. The delay doubles per attempt and stops at the cap. The formula sits at `agent/retry_utils.py:57`. Jitter is uniform from zero to half the delay at `agent/retry_utils.py:62`. The ratio is 0.5 at `agent/retry_utils.py:31`. The 120 second cap becomes 180 seconds after jitter. A rate limit reads the server header first at `agent/conversation_loop.py:3075`. A valid header wins over the local curve at `agent/retry_utils.py:123`.

Two detectors stop a stuck turn. The first compares tool-call signatures. It stops when the last N signatures match at `agent/conversation_loop.py:3355`. The counter is a list on the agent at `agent/conversation_loop.py:442`. Its limit is five repeats by default at `agent/conversation_loop.py:445`. The read at `agent/conversation_loop.py:3354` carries a fallback of three. That fallback never applies because the attribute is always set. The second detector is the iteration budget. It refuses the next step at `agent/iteration_budget.py:44`.

The turn has 11 exit reasons. They start at `agent/conversation_loop.py:772` and end at `agent/conversation_loop.py:4128`. The final result carries the value at `agent/conversation_loop.py:4361`. Several branches leave the loop before that line. Twenty-two early returns sit between the loop and the tail. None of them sets the reason. The invalid response path is one example at `agent/conversation_loop.py:1446`. That result has no exit reason key. The turn therefore reports nothing about its own ending.

A hung call has four guards. The request timeout defaults to 1800 seconds at `run_agent.py:928`. The stale detector defaults to 300 seconds at `run_agent.py:952`. A large context raises that to 600 seconds at `run_agent.py:963`. A stream waits 180 seconds for a chunk at `agent/chat_completion_helpers.py:1935`. A stale call is killed by closing the client at `agent/chat_completion_helpers.py:215`. That close interrupts the socket read. A watchdog warns at 120 seconds at `agent/api_call_watchdog.py:12`. The stop call waits one second at `agent/api_call_watchdog.py:82`. A live callback thread stays tracked at `agent/api_call_watchdog.py:85`. So the engine can end a hung socket. It cannot end a hung callback.

An error body read is bounded in both size and time. The cap is 64 KB at `agent/bounded_response.py:34`. The deadline is 10 seconds at `agent/bounded_response.py:38`. The read runs on a worker thread and the caller waits at `agent/bounded_response.py:89`. On timeout the code closes the response at `agent/bounded_response.py:100`. The partial bytes survive.

A partial stream has its own path. The helper checks for sent deltas at `agent/chat_completion_helpers.py:2029`. It returns a stub instead of raising. The loop then reuses the delivered text at `agent/conversation_loop.py:3760`. That branch sets the partial recovery reason. The user keeps the text that arrived.

Silent paths exist. The rate guard swallows every fault at `agent/conversation_loop.py:1155`. The signature detector logs its own fault at debug only at `agent/conversation_loop.py:3374`. The file-mutation footer fails quietly at `agent/conversation_loop.py:4258`. The turn explainer swallows a config fault at `agent/turn_completion_explainer.py:55` and stays on at `agent/turn_completion_explainer.py:56`. Each path is deliberate. Each path hides a fault class from the operator.

## 9. Desktop or CLI surface

The terminal shows the retry state. A rate limit prints its wait at `agent/conversation_loop.py:3079`. The watchdog prints one warning line through its callback at `agent/api_call_watchdog.py:93`. A turn that ends badly gets a plain sentence. The explainer maps each reason to text at `agent/turn_completion_explainer.py:84`. An unknown reason gets a generic line at `agent/turn_completion_explainer.py:153`. A turn that ends on a pending tool result logs a warning at `agent/conversation_loop.py:4228`. That log line names the stuck case.

## 10. Licence and transplant decisions

The tree carries the MIT licence at `LICENSE:1`. We keep the classifier as is at `agent/error_classifier.py:354`. Its priority order is the most valuable asset in this area. We keep the watchdog shape and the bounded read. We rewrite the exit-reason plumbing. One string in one function is too weak for 22 early returns. A small result type would carry the reason on every path. The risk is a wide edit in the hottest function. We stage that edit behind tests.

## 11. Five things worth taking

1. The SSL branch at `agent/error_classifier.py:590` turns a transport alert into a cheap retry.
2. The jittered curve at `agent/retry_utils.py:57` decorrelates concurrent retries.
3. The header check at `agent/retry_utils.py:123` lets the server set the wait.
4. The bounded read at `agent/bounded_response.py:89` keeps the error path responsive.
5. The watchdog at `agent/api_call_watchdog.py:93` reports a silent call.

## 12. Five things we refuse

1. We cut the 22 early returns that drop the reason. The invalid response path at `agent/conversation_loop.py:1446` proves the gap. The risk is a wider change surface.
2. We cut the silent rate guard at `agent/conversation_loop.py:1155`. It hides a broken guard. The risk is noisy logs on every turn.
3. We cut the dead `auth_permanent` value at `agent/error_classifier.py:38`. A class with no producer misleads a reader. The risk is a lost hook for a future refresh path.
4. We cut the unused default of three at `agent/conversation_loop.py:3354`. It reads as the real limit and it is not. The risk is a small edit in a guarded block.
5. We cut the debug-only detector fault at `agent/conversation_loop.py:3374`. A broken detector must not look healthy. The risk is extra log lines.
