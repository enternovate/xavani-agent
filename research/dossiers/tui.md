# Terminal user interface

This study follows one screen from the render call to the engine boundary. It names the regions, the framing, the timeouts and the caps. Every claim carries a path.

## 1. Loop

The interface has no agent loop. It has a render loop and a request loop.

The parent process starts the engine before it loads the interface. The start call sits at `ui-tui/src/entry.tsx:32`. The interface modules load later at `ui-tui/src/entry.tsx:72`. One render call mounts the tree at `ui-tui/src/entry.tsx:89`.

The provider wraps the layout at `ui-tui/src/app.tsx:14`. The layout owns the pane model.

The transcript is a sticky scroll box at `ui-tui/src/components/appLayout.tsx:91`. A top spacer holds the measured height of unmounted rows at `ui-tui/src/components/appLayout.tsx:104`. A scrollbar gutter sits beside it at `ui-tui/src/components/appLayout.tsx:152`. The streaming assistant draws below the history at `ui-tui/src/components/appLayout.tsx:141`.

Two panes share the content slot. The agents overlay takes the slot at `ui-tui/src/components/appLayout.tsx:396`. The transcript pane carries its own label at `ui-tui/src/components/appLayout.tsx:401`.

The prompt zone sits under the transcript at `ui-tui/src/components/appLayout.tsx:409`. The composer sits under the prompt zone at `ui-tui/src/components/appLayout.tsx:419`. The status rule can sit at the top or the bottom of the composer at `ui-tui/src/components/appLayout.tsx:348`. Floating menus paint above the input at `ui-tui/src/components/appOverlays.tsx:121`.

The engine drives each turn. The composer sends text to the engine at `ui-tui/src/app/useSubmission.ts:110`. Events return on the same transport. The interface repaints when an event lands.

The transport is a child process by default. The client spawns the engine module and binds its three standard streams at `ui-tui/src/gatewayClient.ts:326`. Requests travel as one line of text. Each line carries an id, a method and a params object. The write appends a newline at `ui-tui/src/gatewayClient.ts:675`.

Attach mode replaces the child with a socket. The client sends the same object as a text frame at `ui-tui/src/gatewayClient.ts:620`. The engine answers with a result at `tui_gateway/server.py:439`. Events use a separate shape at `tui_gateway/server.py:398`. One dispatcher routes every request at `tui_gateway/server.py:485`.

Three caps bound the transport. `MAX_BUFFERED_EVENTS` holds 2000 queued events at `ui-tui/src/gatewayClient.ts:12`. `MAX_GATEWAY_LOG_LINES` holds 200 log lines at `ui-tui/src/gatewayClient.ts:10`. `MAX_LOG_LINE_BYTES` truncates each line at 4096 characters at `ui-tui/src/gatewayClient.ts:11`.

Keyboard input takes one path. A single global handler owns the default key map at `ui-tui/src/app/useInputHandlers.ts:255`. It is not the only handler. The composer mounts one at `ui-tui/src/components/textInput.tsx:826`. Each prompt mounts one at `ui-tui/src/components/prompts.tsx:66`. A derived flag gates the global handler at `ui-tui/src/app/useInputHandlers.ts:258`. The flag is true when any overlay is open at `ui-tui/src/app/overlayStore.ts:21`.

## 2. Context management

The screen holds a window, not a full transcript.

The history array caps at 800 messages at `ui-tui/src/config/limits.ts:16`. The cap keeps the intro row and drops the oldest turns at `ui-tui/src/app/useMainApp.ts:54`.

Rows outside the tail render a bounded slice. Each such row trims to 16 lines and 800 characters at `ui-tui/src/config/limits.ts:12` and `ui-tui/src/config/limits.ts:11`. The live response has a larger budget of 16000 characters at `ui-tui/src/config/limits.ts:3`. The last 8 rows always render in full at `ui-tui/src/config/limits.ts:13`. The layout computes that test at `ui-tui/src/components/appLayout.tsx:128`. The trim itself lives in `ui-tui/src/lib/text.ts:132`.

The effect is a fixed ceiling on mounted text. A ten thousand line tool log costs the same as a short one at render time. The clamp applies at the message line at `ui-tui/src/components/messageLine.tsx:152`.

## 3. Prompt and caching

The composer prompt is a short computed string. It swaps to a shell glyph in shell mode at `ui-tui/src/lib/prompt.ts:1`.

The interface keeps no prompt cache. The engine owns that. The interface caches geometry instead.

A height cache key mixes session, width, prompt width, compact flag and detail layout at `ui-tui/src/app/useMainApp.ts:250`. Height caches rotate after 12 buckets at `ui-tui/src/app/useMainApp.ts:47`.

Row offsets live in a reused typed array at `ui-tui/src/hooks/useVirtualHistory.ts:126`. The array rebuilds only when a counter changes. This avoids a fresh allocation on every stream frame.

Volatile data stays out of those keys. Streaming text updates a separate turn store, so cached heights survive a token burst.

## 4. Tool surface

Tools arrive as events, not as a schema table.

A tool row opens on the tool start event at `ui-tui/src/app/createGatewayEventHandler.ts:518`. The tool progress event updates the same row at `ui-tui/src/app/createGatewayEventHandler.ts:504`.

Each row renders through the message line. The detail mode gates the body at `ui-tui/src/components/appLayout.tsx:126`. Reasoning text clamps to 160 characters at `ui-tui/src/config/limits.ts:17`.

The interface never dispatches a tool. It renders what the engine reports.

## 5. Planning and subagents

The interface does not plan. It shows the plan.

A todo panel attaches to the last user row at `ui-tui/src/components/appLayout.tsx:135`. The panel follows the prompt during scroll.

Subagent rows open on the subagent start event at `ui-tui/src/app/createGatewayEventHandler.ts:614`. The agents pane takes the whole content slot at `ui-tui/src/components/appLayout.tsx:396`. A reader can watch the tree without losing the session.

## 6. State and sessions

Two atoms hold interface state.

The main atom carries theme, status, cost flag and usage snapshot at `ui-tui/src/app/uiStore.ts:31`. Overlay state is separate. The blocked flag derives from ten overlay fields at `ui-tui/src/app/overlayStore.ts:21`.

Resume asks the engine for the transcript. The resume call sits at `ui-tui/src/app/useSessionLifecycle.ts:216`. The reply rebuilds the history and the session id.

The split is clear. The interface owns the draft, the queue at `ui-tui/src/hooks/useQueue.ts:16`, the selection, the scroll offset and the overlay flags. The engine owns sessions, turns, tool execution, cost and the transcript of record. The interface keeps a display copy. Resume rebuilds that copy from the engine.

## 7. Telemetry and cost

Event frames can leave the process.

Event frames mirror to an optional sidecar at `ui-tui/src/gatewayClient.ts:281`. The mirror forwards the raw frame at `ui-tui/src/gatewayClient.ts:289`. It runs only when the sidecar URL is set.

Cost is counted by the engine. The `/usage` command reads it at `ui-tui/src/app/slash/commands/session.ts:508`. The status rule prints the figure only when the cost flag is on at `ui-tui/src/components/appChrome.tsx:346`.

No spending cap exists in the interface. The engine reports the number and the interface formats it.

## 8. Failure handling

Startup has a hard timer. It fires at `ui-tui/src/gatewayClient.ts:236` with a default limit of 15 seconds at `ui-tui/src/gatewayClient.ts:14`. The limit never drops below 5 seconds. On expiry the client publishes a startup timeout event. The handler prints a short stderr tail at `ui-tui/src/app/createGatewayEventHandler.ts:448`. The reader sees the failing command and the working directory.

A request has a longer timer. The default limit is 120 seconds at `ui-tui/src/gatewayClient.ts:15`. The floor is 30 seconds. Each pending call arms its timer at `ui-tui/src/gatewayClient.ts:608`. On expiry the client rejects the call with the method name.

A bad frame becomes a protocol error at `ui-tui/src/gatewayClient.ts:313`. The line reader does the same on stdout at `ui-tui/src/gatewayClient.ts:335`. A restart rejects every pending call at `ui-tui/src/gatewayClient.ts:207`. A late close from an old socket is ignored by identity at `ui-tui/src/gatewayClient.ts:456`.

The log tail is a ring buffer. It holds 200 lines at `ui-tui/src/gatewayClient.ts:10`. Each line truncates at 4096 characters at `ui-tui/src/gatewayClient.ts:11`. The ring discards the oldest entry on push at `ui-tui/src/lib/circularBuffer.ts:14`.

## 9. Desktop or CLI surface

The surface is a terminal. There is no desktop shell in this tree.

Inline mode skips the alternate screen at `ui-tui/src/config/env.ts:13`. The layout picks the shell at `ui-tui/src/components/appLayout.tsx:389`. In that mode the host terminal keeps the scrollback.

The command list holds 53 entries in five modules at `ui-tui/src/app/slash/registry.ts:8`. The core module holds 23 of them at `ui-tui/src/app/slash/commands/core.ts:55`.

Cold start has no stated figure in this tree. The only stated bound is the 15 second startup timeout at `ui-tui/src/gatewayClient.ts:14`. Engine boot overlaps interface load because start runs first at `ui-tui/src/entry.tsx:32`.

## 10. Licence and transplant decisions

The repository licence is MIT at `LICENSE:1`.

The renderer is a local package. The manifest points at a folder path at `ui-tui/package.json:20`. It is not a download. Each third party dependency keeps its own licence at `THIRD_PARTY_NOTICES.md:75`.

Neither interface manifest declares a licence field. The repository licence governs the interface source and the renderer package.

The transplant split follows the evidence. Keep the renderer, the virtual window and the frame caps. Rewrite the input layer and the queue. The reasons appear below.

## 11. Five things worth taking

1. The bounded history slice. A row outside the tail costs at most 16 lines at `ui-tui/src/config/limits.ts:12`. Page back stays cheap on a long session.
2. The mounted row cap. At most 120 rows stay mounted at `ui-tui/src/hooks/useVirtualHistory.ts:25`. The overscan of 20 rows covers the viewport edge at `ui-tui/src/hooks/useVirtualHistory.ts:19`.
3. The global key handler with an explicit gate. One handler holds the default key map at `ui-tui/src/app/useInputHandlers.ts:255`. A derived flag stops it while an overlay is open at `ui-tui/src/app/useInputHandlers.ts:258`.
4. The scroll fall through. Scroll keys still reach the transcript while a prompt is open at `ui-tui/src/app/useInputHandlers.ts:274`. The reader keeps context during an approval.
5. The slash registry split. The list is local at `ui-tui/src/app/slash/registry.ts:8`. An unknown name falls back to the engine at `ui-tui/src/app/createSlashHandler.ts:77`.

## 12. Five things we refuse

1. Keyboard ownership spread across components. The global handler at `ui-tui/src/app/useInputHandlers.ts:255` shares the keyboard with the composer at `ui-tui/src/components/textInput.tsx:826` and each prompt at `ui-tui/src/components/prompts.tsx:66`. Risk of cutting: a rewrite must reproduce every chord and every focus rule.
2. An uncapped prompt queue. Queued text is a plain array with no length limit in `ui-tui/src/hooks/useQueue.ts:16`. Risk of cutting: a fast typist loses the ability to stage several turns.
3. A cost display with no cap. The interface prints cost at `ui-tui/src/components/appChrome.tsx:346` and enforces no budget. Risk of cutting: users lose the live figure and must ask the engine.
4. History that silently drops turns. The 800 message cap at `ui-tui/src/config/limits.ts:16` removes old rows without a marker. Risk of cutting: memory grows with session length in the parent process.
5. An unmeasured cold start. The tree states no figure and relies on a 15 second timeout at `ui-tui/src/gatewayClient.ts:14`. Risk of cutting: a slower engine shows a long blank screen with no progress signal.
