# Desktop study

Ten decisions for the Rust desktop. Each row names what the terminal UI does
today, what the desktop must do, and the path that proves the current behaviour.

| # | Decision | What we have today | What 0.4 does | Path |
| --- | --- | --- | --- | --- |
| 1 | Workbench shape | One Ink layout composes the regions in a single tree. | Keep the single-tree shape and move it into one Tauri window with resizable splits. | `ui-tui/src/components/appLayout.tsx` |
| 2 | Process boundary | The UI spawns a child process and speaks line-delimited JSON over stdio, with a WebSocket path for the gateway. | Keep the child process. The Rust core owns the loop and the UI talks to it over typed IPC, not raw stdio. | `ui-tui/src/gatewayClient.ts` |
| 3 | Event buffering | A circular buffer holds 2000 events, 200 log lines, 4096 bytes per line and a 240 byte preview. | Keep every cap. A desktop that buffers without a cap dies on a long run. | `ui-tui/src/gatewayClient.ts` |
| 4 | Startup timeout | Startup fails at 15 seconds and a request fails at 120 seconds, both from env. | Keep both budgets. The desktop adds a window-ready budget of 250 ms warm and 2 s cold. | `ui-tui/src/gatewayClient.ts` |
| 5 | Command surface | Slash commands live in two modules, one for core verbs and one for sessions. | One palette over commands, files, symbols and sessions. The command list stays the single source. | `ui-tui/src/app/slash/commands/core.ts` |
| 6 | Input handling | One handler module owns every key. | Keep one owner. The desktop adds a keybinding table with defaults and user overrides. | `ui-tui/src/app/useInputHandlers.ts` |
| 7 | Overlay stacking | A prompt zone and a floating overlay layer are separate components. | Keep two layers: docked panes and floating overlays. No third layer. | `ui-tui/src/components/appOverlays.tsx` |
| 8 | Session switching | A session picker and a session command both reach the same store. | One session surface. The picker becomes a panel, not a modal. | `ui-tui/src/components/sessionPicker.tsx` |
| 9 | Skill discovery | A skills hub component lists the index and loads a body on demand. | Keep the lazy load. The desktop adds a preview pane and never injects a body twice. | `ui-tui/src/components/skillsHub.tsx` |
| 10 | Task visibility | A todo panel shows the visible task list beside the transcript. | Replace it with the plan panel that reads the graph and offers Prove. | `ui-tui/src/components/todoPanel.tsx` |

## What the desktop must not inherit

1. Raw stdio as a protocol. The desktop uses typed IPC and the schema is checked.
2. A second command registry. One list drives the palette and the help.
3. Unbounded streaming render. The transcript virtualises above 2000 lines.
4. A modal session switcher. A modal that blocks the stream hides a failure.
5. Env vars for user settings. Settings go through the typed schema.

## Open question

The terminal UI measures no cold start. The desktop must, and the budget is
250 ms warm. Task W4 owns that measurement.
