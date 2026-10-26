# Context management today

This study reads our context path from the loop to the summary call. Every claim points at a file and a line in this tree.

## 1. Loop

One turn is a bounded tool loop. `agent/conversation_loop.py:765` repeats while the API call count stays under the step limit. The default step limit is 300 (`agent/agent_init.py:95`). A pass calls the model then runs tools then appends results.

Context pressure is checked twice per turn. A preflight check runs before the first call (`agent/conversation_loop.py:609`). A post-turn check runs after tool results land (`agent/conversation_loop.py:3668`). Both compare one token count against one stored threshold (`agent/context_engine.py:53`). A third decision path covers resumed turns (`agent/turn_context.py:1159`). That path runs the same test against the same number.

## 2. Context management

**Measurement.** The unit is tokens. Every stored field is an integer (`agent/context_engine.py:50`). Two sources feed the count.

The first source is the provider response. `update_from_response` copies `prompt_tokens` and `completion_tokens` from the usage block (`agent/context_compressor.py:626`). This is the only exact figure we hold.

The second source is an estimate. We divide character count by four (`agent/model_metadata.py:1738`). We add a flat image cost of 1500 tokens each (`agent/model_metadata.py:1749`). We add the serialized tool schemas (`agent/model_metadata.py:1836`). The estimator rounds the result up so short tool results never count as zero tokens (`agent/model_metadata.py:1732`).

**Thresholds.** Each constant below decides when a stage fires.

- The compressor fires at 50% of the window (`agent/context_compressor.py:531`).
- The base class default is 75% (`agent/context_engine.py:68`). The concrete engine overrides it.
- The threshold never drops below 64000 tokens (`agent/model_metadata.py:144`).
- Head protection is the system prompt plus 3 messages (`agent/context_compressor.py:1345`).
- Tail protection starts at 20 messages (`agent/context_compressor.py:533`).
- The tail token budget is 20% of the threshold (`agent/context_compressor.py:576`).
- The summary floor is 2000 tokens (`agent/context_compressor.py:71`).
- The summary ratio is 0.20 of compressed content (`agent/context_compressor.py:73`).
- The summary ceiling is 12000 tokens (`agent/context_compressor.py:75`).
- The live summary cap is also 5% of the window (`agent/context_compressor.py:578`).
- A failed summary blocks retries for 600 seconds (`agent/context_compressor.py:92`).
- Two weak passes stop further compression (`agent/context_compressor.py:640`).
- The budget surface warns at 0.85 (`agent/context_budget_ui.py:20`).
- The budget surface blocks at 0.95 (`agent/context_budget_ui.py:21`).
- Gateway hygiene fires at 0.85 of the window (`gateway/run.py:8198`).
- Gateway hygiene also fires at 400 messages (`gateway/run.py:8322`).
- Injected file references stop at 50% of the window (`agent/context_references.py:171`).

Config defaults repeat the 0.50 threshold and the 20 message tail (`xavani_cli/config.py:907`). Config also sets the 400 message hygiene limit (`xavani_cli/config.py:910`).

**Stage order.** `compress` runs a fixed sequence. Phase one prunes old tool results (`agent/context_compressor.py:1563`). Phase two sets the head boundary (`agent/context_compressor.py:1571`). It then finds the tail cut by token budget (`agent/context_compressor.py:1575`). Phase three writes the summary (`agent/context_compressor.py:1622`). Phase four assembles the new list (`agent/context_compressor.py:1651`). Cleanup removes orphaned tool pairs (`agent/context_compressor.py:1736`). A final pass strips old images (`agent/context_compressor.py:1744`).

The head keeps the system prompt with an added note (`agent/context_compressor.py:1656`). The head messages and the tail messages stay byte identical. The middle becomes one summary message. The latest user message is always pulled into the tail (`agent/context_compressor.py:1490`).

**Tool output.** The context engine holds no total tool budget. Caps live in the tool layer. Terminal output stops at 50000 characters (`tools/tool_output_limits.py:43`). File reads stop at 2000 lines (`tools/tool_output_limits.py:44`). The compressor then replaces any old tool result above 200 characters (`agent/context_compressor.py:788`). It shrinks tool call arguments above 500 characters (`agent/context_compressor.py:812`). Duplicate results collapse into a back reference (`agent/context_compressor.py:754`).

**Recent window.** The recent window is not a stored object. The engine recomputes it on each pass by walking backward (`agent/context_compressor.py:1460`). It protects at least 20 messages (`agent/context_compressor.py:533`) and at least 3 messages as a hard floor (`agent/context_compressor.py:1455`). The walk may pass the budget by 1.5 times before it stops (`agent/context_compressor.py:1456`).

## 3. Prompt and caching

The system prompt is built once per session and reused (`agent/conversation_loop.py:584`). The stamp inside it carries a date only (`agent/system_prompt.py:303`). That choice keeps the prefix byte stable for a whole day. Prefetched repository state joins the volatile block (`agent/system_prompt.py:297`).

Cache markers sit on the system prompt and the last three messages (`agent/prompt_caching.py:9-10`). Tool schemas keep a fixed order so the prefix matches across turns (`agent/prompt_caching.py:17`). Compression rebuilds the prompt and drops the cache (`agent/conversation_compression.py:491`). The repository probe has a 5 second timeout (`agent/context_prefetch.py:30`).

## 4. Tool surface

Tool schemas are part of the budget. Above 50 tools the schemas alone add 20 to 30 thousand tokens (`agent/conversation_compression.py:579-580`). The estimator counts them (`agent/model_metadata.py:1836`). The compressor treats old tool results as the cheapest thing to drop first (`agent/context_compressor.py:1563`). It writes a one line summary in place of the body (`agent/context_compressor.py:791`).

A 95% block helper exists (`agent/context_budget_ui.py:75`). A search of the tree finds calls only in tests (`tests/agent/test_context_budget_ui.py:11`). The block level is displayed and not enforced in the loop.

## 5. Planning and subagents

A subagent gets a fresh conversation and its own task scope (`tools/delegate_tool.py:10`). The parent context sees the call and the final summary only (`tools/delegate_tool.py:20`). The child cap is 50 steps (`tools/delegate_tool.py:522`). Config sets that cap through `max_iterations` (`tools/delegate_tool.py:2054`). That split bounds parent growth, because no child tool output enters the parent list.

The plan survives compaction. The todo store is formatted and appended after the summary (`agent/conversation_compression.py:476`). Loaded skill receipts survive too (`agent/conversation_compression.py:485-487`). The reload instruction keeps the receipt check honest (`agent/workflow_skills.py:50`).

## 6. State and sessions

Compression writes a snapshot before any change (`agent/conversation_compression.py:408`). It then ends the old session (`agent/conversation_compression.py:501`). A new identifier is minted (`agent/conversation_compression.py:503`). The new row points at the old row (`agent/conversation_compression.py:518`). The title is renumbered for the lineage (`agent/conversation_compression.py:524`). Two compressions trigger a warning to start fresh (`agent/conversation_compression.py:569`).

On resume the engine searches the protected head for a stored summary (`agent/context_compressor.py:1589`). It reuses that text as the base for the next update (`agent/context_compressor.py:1595`). Session start also recalls durable facts from past sessions (`agent/context_prefetch.py:79`).

## 7. Telemetry and cost

Text is redacted before it reaches the summary model (`agent/context_compressor.py:861`). Egress policy is enforced at the transport layer when default deny is on (`tools/egress_enforcement.py:5`). Redaction runs on tool arguments too (`agent/context_compressor.py:882`).

Cost is tracked per session. The governor records input, output, cache and cost on each response (`agent/budget_governor.py:60`). It warns at 0.8 of any configured budget (`agent/budget_governor.py:56`). The usage view prints cost (`cli.py:10152`) and the context budget level (`cli.py:10165`). Token counters come from the provider rather than from our estimate (`agent/context_compressor.py:626`).

## 8. Failure handling

A failed summary starts a 600 second cooldown (`agent/context_compressor.py:92`). The engine then takes one of two paths. With the abort flag set it returns the input unchanged (`agent/context_compressor.py:1635`). With the default it inserts a static marker and drops the middle (`agent/context_compressor.py:1673`). A broken summary model falls back to the main model (`agent/context_compressor.py:902`). A pass that saves under 10% counts as ineffective (`agent/context_compressor.py:1752`). Two of those stop the next pass (`agent/context_compressor.py:640`).

Provider image limits have a repair path. Oversized image parts are re-encoded before a retry (`agent/conversation_compression.py:607`). A context length error steps the window down instead of aborting (`agent/conversation_loop.py:2832`).

## 9. Desktop or CLI surface

The CLI exposes a manual compaction command (`xavani_cli/commands.py:132`). The status bar snapshot carries a context level (`cli.py:3307`). The usage report prints the budget suggestion (`cli.py:10165`). The tree also ships a desktop pane model. `ui-tui/src/components/appLayout.tsx:23` imports `FloatingOverlays` and `PromptZone`. The layout renders the overlay pane at `ui-tui/src/components/appLayout.tsx:253`.

We hold no recorded cold start figure. A local timing of a bare import of the entry module took 0.81 seconds on this host. That number is not a constant in the code and it will move with the environment.

## 10. Licence and transplant decisions

102 of the 110 files in `agent/*.py` carry the same header and the MIT licence (`agent/context_engine.py:2`). `agent/turn_context.py:1` opens with a module docstring and carries no header. It is one of the eight without one. The repository licence is the MIT licence (`LICENSE:1`). Transplanted helpers record their upstream change number (`agent/context_compressor.py:304`).

We keep the compressor core, the budget surface and the prefetch block. We rewrite the estimator. Two modules hold different image costs today (`agent/context_compressor.py:87` and `agent/model_metadata.py:1749`). One number must win. The risk is a shift in how early compaction fires on image heavy sessions.

## 11. Five things worth taking

1. Protect the tail by token budget, not by message count (`agent/context_compressor.py:1575`). The tail then scales with the model window.
2. Anchor the cut to the latest user message (`agent/context_compressor.py:1490`). The active task cannot fall into the summary.
3. Update the previous summary instead of rewriting it (`agent/context_compressor.py:1595`). Detail survives repeated passes.
4. Gate compaction behind a transcript snapshot (`agent/conversation_compression.py:408`). A failed snapshot stops the pass before data loss.
5. Reinject the plan after compaction (`agent/conversation_compression.py:476`). The task list outlives the summary.

## 12. Five things we refuse

1. Two image cost constants (`agent/context_compressor.py:87` and `agent/model_metadata.py:1749`). Reason: budgets drift between modules. Risk of cutting: compaction timing changes on image heavy sessions.
2. The silent middle drop on summary failure (`agent/context_compressor.py:1673`). Reason: it loses turns with only a static marker. Risk of cutting: a failed summary now freezes the session.
3. A tail budget derived from the threshold rather than the real window (`agent/context_compressor.py:576`). Reason: the reserve shrinks when the threshold is lowered. Risk of cutting: a larger tail raises cost per call.
4. A block level with no caller in the loop (`agent/context_budget_ui.py:75`). Reason: the display promises a guard that does not exist. Risk of cutting: we lose the visible warning until a real guard lands.
5. Base class defaults that differ from the live engine (`agent/context_engine.py:70`). Reason: a plugin engine silently protects 6 messages instead of 20. Risk of cutting: plugins must state their own numbers.
