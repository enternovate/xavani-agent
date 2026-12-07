# Tool surface study

Our tool layer is wide on disk and narrow at runtime. This study measures both sizes. It then follows one call from the model to the handler. Every measured count below carries its command.

## 1. Loop

The model returns a batch of tool calls. The executor takes that batch at `agent/tool_executor.py:915`. That line calls `handle_function_call` at `model_tools.py:809`. The call lands in the registry at `tools/registry.py:706`. The registry looks up the entry and runs the handler at `tools/registry.py:733`. The turn cap is 300 calls at `agent/agent_init.py:95`.

A batch of one call runs on the sequential path. A batch of two or more calls meets one gate first. That gate is `_should_parallelize_tool_batch` at `agent/tool_dispatch_helpers.py:115`. The gate reads every name and every path. It returns False on the first unknown tool or mutating tool at `agent/tool_dispatch_helpers.py:159`. A False result sends the whole batch down the sequential path. The rule is fail closed.

## 2. Context management

The tool layer owns three character caps. One result may hold 100,000 characters at `tools/budget_config.py:21`. One turn may hold 200,000 characters at `tools/budget_config.py:22`. The inline preview holds 1,500 characters at `tools/budget_config.py:23`. The read tool never persists because its threshold is infinite at `tools/budget_config.py:16`. That pin stops a persist then read then persist loop.

Two more caps live in a separate module. Terminal output stops at 50,000 characters at `tools/tool_output_limits.py:43`. A file read stops at 2000 lines at `tools/tool_output_limits.py:44`. Both values are configurable. Both keep their old defaults.

Schemas also cost context. The live set serializes to 59,597 characters with `.venv/bin/python -c "import json; from model_tools import get_tool_definitions as g; d=g(quiet_mode=True); print(len(d), len(json.dumps(d)))"`. Our estimator divides that length by four at `agent/model_metadata.py:1837`. That division charges 14,900 tokens before any message text.

## 3. Prompt and caching

A tool schema is a plain dict. It holds a name, a description and a JSON parameter block. The read tool shows the shape at `tools/file_tools.py:1266`. The module then registers the tool at `tools/file_tools.py:1456`. That call passes the name, the toolset, the schema and the handler among other fields. The signature sits at `tools/registry.py:542`.

Order is stable. The registry sorts the requested names at `tools/registry.py:670`. It wraps each schema in the wire envelope at `tools/registry.py:699`. Three cold runs printed one identical hash with `.venv/bin/python -c "from model_tools import get_tool_definitions as g; print(','.join(t['function']['name'] for t in g(quiet_mode=True)))" | shasum`. All three lines read 0d6065e0bbc40bd4f5b33961d33e4367ce750d22. The caching module names that ordering rule as part of its contract at `agent/prompt_caching.py:18`.

The resolved list is memoized on a key of toolsets and config stat at `model_tools.py:358`. A sanitizer then rewrites odd schema shapes at `model_tools.py:547`. It works on a copy.

## 4. Tool surface

Counts first. `ls tools/*.py | wc -l` prints 131. The resolution command prints 44 with `.venv/bin/python -c "from model_tools import get_tool_definitions as g; print(len(g(quiet_mode=True)))"`. The discovery command prints 45 with `.venv/bin/python -c "from tools.registry import discover_builtin_tools as d; print(len(d()))"`. The registry command prints 80 with `.venv/bin/python -c "from tools.registry import discover_builtin_tools, registry; discover_builtin_tools(); print(len(registry.get_all_tool_names()))"`.

So 131 modules exist on disk. Only 45 of them declare a tool at import time. The registry holds 80 names when the registry loads alone. The full tool layer holds 87 entries after extra toolsets join the process. This command prints that second figure with `.venv/bin/python -c "import model_tools; from tools.registry import registry; print(len(registry._snapshot_entries()))"`.

Only 44 of the 80 names resolve under the default toolset filter.

Most entries carry runtime metadata. This command prints 80 entries, 68 check functions, 9 async handlers and 75 validation plans with `.venv/bin/python -c "from tools.registry import discover_builtin_tools, registry; discover_builtin_tools(); e=registry._snapshot_entries(); print(len(e), sum(1 for x in e if x.check_fn), sum(1 for x in e if x.is_async), sum(1 for x in e if x.validation_plan))"`. The registry alone reports 33 toolsets with `.venv/bin/python -c "from tools.registry import discover_builtin_tools, registry; discover_builtin_tools(); print(len(registry.get_registered_toolset_names()))"`.

The pool holds 8 workers at `agent/tool_executor.py:64`. The batch size caps the pool at `agent/tool_executor.py:427`. A write is not serialized against every read. It is serialized against a read on the same path. Four measured shapes show the rule. Two reads on two paths run in parallel. A read and a write on one path run in sequence. A read and a write on two paths run in parallel. A read and a terminal call run in sequence.

The path rule sits at `agent/tool_dispatch_helpers.py:150`. Both the read tool and the write tool are path scoped. Their paths must not overlap.

Guard rules run in a fixed order. A plugin may block the call first at `agent/tool_executor.py:259`. The loop guardrail runs next at `agent/tool_executor.py:269`. Plan mode then rejects the call at `tools/registry.py:719`. Schema validation rejects bad arguments at `tools/registry.py:726`. A terminal command meets the approval gate inside its handler at `tools/terminal_tool.py:1947`.

A blocked call returns a JSON object with an error string. The guardrail form carries the decision too at `agent/tool_guardrails.py:387`. The plain form comes from the helper at `tools/registry.py:892`. An unknown tool returns its own message at `tools/registry.py:718`. The exact failure block needs the hard stop flag and fires at 5 repeats at `agent/tool_guardrails.py:79`. The no progress block needs the same flag and fires at 5 repeats at `agent/tool_guardrails.py:83`. A denied dangerous command returns a message that forbids a retry at `tools/approval.py:1320`.

The approval layer holds 12 hardline patterns at `tools/approval.py:280` and 52 dangerous patterns. This command prints both counts with `.venv/bin/python -c "from tools.approval import HARDLINE_PATTERNS, DANGEROUS_PATTERNS; print(len(HARDLINE_PATTERNS), len(DANGEROUS_PATTERNS))"`.

## 5. Planning and subagents

Plan mode is a dispatch gate. It is not a prompt hint. The allowlist holds 14 names at `tools/registry.py:100` by `.venv/bin/python -c "from tools.registry import _PLAN_READ_ONLY_TOOLS as s; print(len(s))"`. Every other tool returns a block at `tools/registry.py:719`. The list is fail closed.

Delegation builds a child agent with a narrower surface. The child toolset list loses four toolsets at `tools/delegate_tool.py:698`. The default depth is one at `tools/delegate_tool.py:143`. A child cannot spawn a grandchild at that depth.

## 6. State and sessions

A file write is journalled. The handler captures the old file at `tools/file_tools.py:1412`. It commits the entry after a good write at `tools/file_tools.py:1425`. A failed write discards the entry.

The executor takes a checkpoint before a write or a patch at `agent/tool_executor.py:234`. A destructive terminal command gets a checkpoint too. Approval grants are stored per session at `tools/approval.py:837`. A session grant survives later calls in that session. It dies with the session.

## 7. Telemetry and cost

The tool layer writes two local records. The first is the approval decision at `tools/approval.py:96`. That call hands the record to `record_approval_reasoning` at `xavani_approval_reasoning.py:45`. The record holds a decision, a reason, a short command and a session key. The second is the mutation audit at `tools/mutation_audit.py:34`. Both records stay under our own home directory.

The tool layer enforces one aggregate budget. The check sits at `tools/tool_result_storage.py:212`. It sorts the large results first. It persists them until the total fits. The tool layer holds no price table. Cost accounting reads the usage block outside this layer.

## 8. Failure handling

Every handler runs inside a try block at `tools/registry.py:729`. An exception becomes an error object at `tools/registry.py:745`. The string passes a sanitizer first. Framing tokens from an exception never reach the model as structure.

The loop guardrail counts failures per signature. A warning fires at 2 exact repeats. A halt fires at 8 failures of one tool at `agent/tool_guardrails.py:81`. Hard stops are off by default. A user must opt in.

An interrupt skips the rest of the batch at `agent/tool_executor.py:204`. Each skipped call gets a tool message with a cancel note. The loop never sees a missing tool result.

## 9. Desktop or CLI surface

The command list carries two entries for this layer. The tools command lists, disables or enables a tool at `xavani_cli/commands.py:215`. The toolsets command lists the toolsets at `xavani_cli/commands.py:217`. Both are CLI only.

The interface also gets tool events. A start event fires at `agent/tool_executor.py:298`. A completed event fires at `agent/tool_executor.py:531`. A pane or a spinner can bind to those two names.

Cold start is real. Three runs of one import plus one resolve took 6.92, 5.31 and 5.59 seconds with `/usr/bin/time -p .venv/bin/python -c "import model_tools; model_tools.get_tool_definitions(quiet_mode=True)"`. The registry alone loads in 1.76, 1.60 and 1.81 seconds by the same clock. Most of the rest is the module set behind the tool files.

## 10. Licence and transplant decisions

The tree is MIT at `LICENSE:1`. Most tool modules repeat that header at `tools/registry.py:2`. 126 of the 131 carry it by `grep -l "MIT License -- See LICENSE" tools/*.py | wc -l`. The notices file records the derivation and the ports at `THIRD_PARTY_NOTICES.md:7`.

Three decisions follow from the code. We keep the registry as our own code. The schema sanitizer is ours and it runs on a copy at `tools/schema_sanitizer.py:49`. We keep the ported output limiter and its old default values, as the module states at `tools/tool_output_limits.py:41`. We add the hardline floor above the dangerous list. That floor is our own safety layer.

Five tool modules show the test spread. The file tools have `tests/tools/test_file_tools.py`. The terminal tool has `tests/tools/test_terminal_tool.py`. The budget module has `tests/tools/test_budget_config.py`. The result store has `tests/tools/test_tool_result_storage.py`. The path security helper has none. Its two functions at `tools/path_security.py:46` serve 13 files and no test names them. The first count comes from `grep -rl "has_traversal_component\|validate_within_dir" tools/ agent/ | wc -l`. The second prints 0 with the same grep over `tests/`. The whole directory holds 281 test files by `ls tests/tools/*.py | wc -l`.

## 11. Five things worth taking

1. Sort tool names before you emit schemas at `tools/registry.py:670`. The order is byte stable.
2. Validate arguments before the handler runs at `tools/registry.py:726`. Bad calls never touch state.
3. Gate the batch before the pool at `agent/tool_dispatch_helpers.py:150`. Path overlap decides safety.
4. Persist a large result and return a pointer at `tools/tool_result_storage.py:121`. The model keeps a path.
5. Journal every file write at `tools/file_tools.py:1412`. A bad write has a rollback.

## 12. Five things we refuse

1. The 131 module directory. We cut it to the 45 that register under the rule at `tools/registry.py:83`. Risk: a hidden import path breaks.
2. Two toolsets for one area. The file tools sit at `tools/file_tools.py:1456` and the document tools sit at `tools/document_tools.py:155`. We cut one. Risk: a config key breaks.
3. A free pool of 8 workers with no path reservation at `agent/tool_executor.py:427`. We replace it with explicit path claims. Risk: slower batches.
4. A fixed worker cap of 8 at `agent/tool_executor.py:63`. We move it to config. Risk: an operator sets a value that starves the host.
5. Comments that quote counts. The note at `tools/approval.py:306` says 47 patterns and the file holds 52. We cut the number. Risk: none to behaviour.
