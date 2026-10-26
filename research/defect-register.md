# Defect register

Every row was found by a study of our own code and then checked by the parent
with a command. A row states what the code does today, not what it should do.

Severity: **high** means data loss, a false measurement or an unenforced limit.
**medium** means a trap for the next reader or the next subclass. **low** means a
documentation gap.

| # | Defect | Evidence | Severity | Closes in |
| --- | --- | --- | --- | --- |
| D1 | Two image token constants. The compressor counts 1600 and the estimator counts 1500. | `agent/context_compressor.py:87` against `agent/model_metadata.py:1749` | high | P3.T1 |
| D2 | The 95 percent budget block never runs. `should_block_new_tools` has no production caller. | `agent/context_budget_ui.py:75`, no reference outside tests | high | P1.T3 |
| D3 | The prompt measuring tool is dead. It imports a symbol that no longer exists. | `xavani_cli/prompt_size.py:68` raises `ImportError: parse_config_string_list` | high | P3.T6 |
| D4 | The `system_prompts` table is never written. No insert exists in the tree. | `xavani_state_common.py:414`, `xavani_state_common.py:479`, `xavani_cli/session_recovery.py:1134` | high | P1.T3 |
| D5 | The iteration cap is declared twice, and two docstrings state a cap that does not exist. `max_iterations: int = 300` appears in both `agent/agent_init.py:95` and `run_agent.py:385`. Two docstrings claim a default of 90 at `agent/iteration_budget.py:9` and `agent/iteration_budget.py:25`. No `90` constant exists in the tree. | `agent/agent_init.py:95`, `run_agent.py:385`, `agent/iteration_budget.py:9` | high | P7.T1 |
| D6 | The abstract context base declares a threshold the live engine never uses. | `agent/context_engine.py:68` says 0.75, the only subclass overrides it at `agent/context_compressor.py:531` with 0.50 | medium | P3.T1 |
| D7 | Documentation drift on the skills index tier. | `agent/system_prompt.py:189` places it in stable, `xavani_cli/prompt_size.py:257` claims volatile | low | P3.T6 |
| D8 | A summary failure drops the middle window by default and inserts a placeholder. The behaviour is deliberate and silent. | `agent/context_compressor.py:542` and the comment below it | high | P3.T4 |
| D9 | A blocked provider call cannot be ended. The watchdog fires one warning at 120 seconds and the docstring states Python cannot terminate the callback. | `agent/api_call_watchdog.py:12` and `agent/api_call_watchdog.py:20` | medium | P2.T6 |
| D10 | A child agent reports `completed` whenever its summary is not empty, even when it stopped at the step cap. The parent must read `exit_reason` to see the truth. | `tools/delegate_tool.py:1698` sets the status, `tools/delegate_tool.py:1744` carries the real reason | high | P4.T5 |
| D11 | The path security module has no test. It has 13 call sites and no test names it. | `tools/path_security.py:46`, `rg -l path_security tests/` returns nothing | high | P2.T1 |
| D12 | Two schema versions are live. The store stamps 11 and the recovery path imports 30. | `xavani_state.py:52` says 11, `xavani_state_common.py:357` says 30, `xavani_cli/session_recovery.py:24` imports the 30 one | high | P1.T3 |
| D13 | The dollar cap is advisory. Over budget logs a warning and never stops the turn or trims the context. | `agent/conversation_loop.py:1813` calls `is_over_budget` and the branch only logs | high | P7.T4 |
| D14 | A response with no usage block skips cost accounting, so the call vanishes from the ledger. | `agent/conversation_loop.py:1745` guards the whole accounting block on `response.usage` | high | P7.T4 |
| D15 | 22 early returns inside the loop carry no turn exit reason, so those turns report nothing about their ending. | `agent/conversation_loop.py`, reported by the failure study | medium | P7.T1 |
| D16 | No CI check blocks a merge. The `protect-main` ruleset carries only deletion, non-fast-forward and linear history. Classic protection returns 404. A green check is advisory. | `gh api repos/enternovate/xavani-agent/rulesets/16698232` lists 3 rules and no `required_status_checks` | high | H2, SEC6 |
| D17 | Six checker scripts had no workflow caller: brand, dossiers, plan commands, product boundary, study paths and the citation verifier. The toolchain gate had none either. | `research/dossiers/governance.md`, and `rg -l check_dossiers .github/workflows` returned nothing | high | H2.1 |
| D18 | The `--max-turns` help says 90 while the config default is 300, and `_CLI_SUBCOMMANDS` lists 26 names against 58 live parsers with 6 phantom entries. | `research/dossiers/cli.md`, verified with `xavani policies` | medium | P9.T2 |

## Rejected rows

These were reported as defects and failed the check. They stay here so a reviewer
does not raise them again.

| Claim | Why it is not a defect |
| --- | --- |
| Two compression thresholds are a bug | The base class is an ABC with one subclass that overrides the value. Nothing instantiates the base. The real issue is D6, which is a documentation trap and not a live fault. |
| The watchdog never kills a call | The docstring states the limit of the mechanism. It is a documented constraint, not a coding fault. The fix is a transport timeout, which P2.T6 owns. |

## What the register is for

1. A study finds something and cites the line.
2. The parent checks it with a command.
3. A real defect gets a severity and a task id.
4. The task closes when a test fails before the fix and passes after it.

## Open questions a study raised

- The recent window may overshoot its budget by 1.5 times.
- The `@` injection path may stop at 50 percent.
- The summary target may range from 2000 to 12000 tokens.

Each one needs a command before it becomes a row.
