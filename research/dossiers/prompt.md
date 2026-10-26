# Prompt assembly and the cache surface

## 1. Loop

One turn starts at `run_conversation` in `agent/conversation_loop.py:334`. `AIAgent` forwards there from `run_agent.py:4192`. The turn resolves a system prompt first. Then it calls the model and dispatches tools. The iteration cap defaults to 300. That default is declared twice, at `run_agent.py:385` and `agent/agent_init.py:95`. Two docstrings claim 90 instead (`agent/iteration_budget.py:9`, `agent/iteration_budget.py:25`). No 90 constant exists in the tree. Nothing in the prompt path depends on any of these numbers. The prompt is built before the first call.

## 2. Context management

The built-in compressor fires at 50 percent of the context window (`agent/context_compressor.py:531`). It protects the first 3 messages (`agent/context_compressor.py:532`) and the last 20 (`agent/context_compressor.py:533`). Summary output has a 12,000 token ceiling (`agent/context_compressor.py:75`). The abstract base declares 75 percent instead (`agent/context_engine.py:68`). Compression rebuilds the prompt from scratch (`agent/conversation_compression.py:492`). It then writes the new string to the session row (`agent/conversation_compression.py:528`). Every rebuild is a cache miss by construction. A summary failure aborts the turn only when the caller asks for that (`agent/context_compressor.py:542`). Tool result text caps at 100,000 characters per result and 200,000 characters per turn (`tools/budget_config.py:21`, `tools/budget_config.py:22`).

## 3. Prompt and caching

Assembly happens in three tiers (`agent/system_prompt.py:64`). Stable content comes first. The order never changes. Read it line by line:

- identity from SOUL.md or the fallback constant (`agent/prompt_builder.py:143`), appended at `agent/system_prompt.py:97`
- the self-help pointer at `agent/system_prompt.py:105`
- tool guidance joined into one block at `agent/system_prompt.py:126`
- computer-use guidance at `agent/system_prompt.py:132`
- the subscription block at `agent/system_prompt.py:136`
- enforcement plus per-model guidance at `agent/system_prompt.py:159`
- the skills index at `agent/system_prompt.py:189`
- environment hints at `agent/system_prompt.py:210`, built by `agent/prompt_builder.py:772`
- platform hints at `agent/system_prompt.py:214`

The context tier holds the caller message (`agent/system_prompt.py:231`) and any project instruction files (`agent/system_prompt.py:242`). The file loader is `agent/prompt_builder.py:1392`. The loader truncates each file at 20,000 characters (`agent/prompt_builder.py:860`). The volatile tier holds memory, the user profile, external memory, episodic recall, repository prefetch and the timestamp (`agent/system_prompt.py:244`). Three strings join with a blank line at `agent/system_prompt.py:341`.

Stable and context stay fixed for the life of a session. Volatile blocks also freeze at build time. The agent caches the whole string (`agent/system_prompt.py:328`). A later turn restores the exact bytes from the session row (`agent/conversation_loop.py:229`). The name "volatile" therefore describes intent, not behaviour. Those blocks move only when the prompt is rebuilt.

One breakpoint sits on the last block of the system message (`agent/prompt_caching.py:96`, `agent/prompt_caching.py:52`). The gate is `_use_prompt_caching` (`agent/conversation_loop.py:988`). History adds up to 3 more markers. The code clamps the total to 4, the provider's hard limit (`agent/prompt_caching.py:99`, `agent/prompt_caching.py:14`). The messages-mode transport passes 1 history marker, because the tools block takes a slot (`agent/conversation_loop.py:996`, `agent/chat_completion_helpers.py:277`). A useful second breakpoint would sit at the stable and context boundary. That boundary disappears at `agent/system_prompt.py:341`. The join destroys the only place a tier-aware breakpoint could attach.

Two volatile sources make a rebuild expensive. The timestamp is date-only. A rebuild on the same day is byte-identical (`agent/system_prompt.py:309`). The builder appends the session id only when the caller opts in (`agent/system_prompt.py:310`). Repository prefetch injects the branch and the recent commit list (`agent/context_prefetch.py:118`). Those lines change on every commit. A new session therefore starts with a different prefix. The TTL comes from config (`agent/agent_init.py:443`). The policy helper decides whether caching applies at all (`agent/agent_runtime_helpers.py:1096`).

## 4. Tool surface

Schema rendering starts at `tools/registry.py:653`. The registry emits names in sorted order (`tools/registry.py:670`). That ordering is a stated precondition for cache hits (`agent/prompt_caching.py:18`). The command `.venv/bin/python -c "from model_tools import get_tool_definitions as g; d=g(quiet_mode=True); import json; print(len(d), len(json.dumps(d)))"` prints `44 59597`, so this checkout exposes 44 tools and 59,597 bytes of schema text. That is roughly 14,900 tokens at the 4 characters per token estimate used elsewhere (`agent/model_metadata.py:1755`). The loader memoises definitions on toolset, registry generation and config mtime (`model_tools.py:351`). The config mtime affects the memo only. It never enters the prompt. Parallel dispatch uses at most 8 workers (`agent/tool_executor.py:64`). A guardrail runs before each call (`agent/tool_guardrails.py:245`). Plan mode blocks every non-read-only tool (`tools/registry.py:719`).

## 5. Planning and subagents

Delegation is flat by default. Depth stops at 1 (`tools/delegate_tool.py:143`). Child count comes from config (`tools/delegate_tool.py:339`). Each child holds its own budget (`agent/iteration_budget.py:27`). Planning is not a loop stage. Plan mode is a tool gate (`tools/registry.py:719`). Plans live as files under `planning/` (`planning/README.md:3`). The prompt carries no plan state. That keeps the prefix stable across a long task.

## 6. State and sessions

The schema has a deduplicating prompt table (`xavani_state_common.py:414`). Sessions carry a prompt hash column (`xavani_state_common.py:433`) and an index on it (`xavani_state_common.py:668`). A missing column is added at open: `_init_schema` runs `_reconcile_columns` after the schema script (`xavani_state.py:589`, `xavani_state.py:611`). That method diffs live columns against the schema and runs `ALTER TABLE ADD COLUMN` for each missing column (`xavani_state.py:545`, `xavani_state.py:578`). The live writer ignores both. It updates the text column only (`xavani_state.py:796`). The reader fetches the row (`xavani_state.py:984`). Restore logic distinguishes four states: missing, null, empty and present (`agent/conversation_loop.py:188`). A null or empty value triggers a warning (`agent/conversation_loop.py:237`). Resume reuses the stored bytes when they exist (`agent/conversation_loop.py:229`). The hash table stays empty in practice.

## 7. Telemetry and cost

The loop accumulates usage per turn and per session (`run_agent.py:4299`). The cache hit rate divides cache reads by prompt tokens (`run_agent.py:4334`). That line hides itself when either value is zero. Budget limits live on a session governor (`agent/budget_governor.py:47`). It warns at 80 percent (`agent/budget_governor.py:56`). The prompt leaves the machine as part of the request body (`agent/chat_completion_helpers.py:253`). No local prompt hash leaves with it.

## 8. Failure handling

Every prompt restore failure logs at WARNING (`agent/conversation_loop.py:219`). A failed persist also warns (`agent/conversation_loop.py:271`). Those warnings exist because a silent miss broke gateway caching before. Invalid API responses retry with jittered exponential backoff: 5 second base, 120 second cap (`agent/conversation_loop.py:1455`). The retry count comes from `agent._api_max_retries` and defaults to 3 (`agent/conversation_loop.py:1090`, `agent/agent_init.py:1161`). Guardrails can halt a turn after a repeated failure (`agent/tool_guardrails.py:310`). A turn can end with a pending tool result (`agent/conversation_loop.py:4228`). The loop reports that state instead of hiding it.

## 9. Desktop or CLI surface

The project declares the console entry point at `pyproject.toml:240`. The console registers the `prompt-size` parser at `xavani_cli/subcommands/prompt_size.py:17`. The console router lists it at `xavani_cli/console_engine.py:640`. The measurement itself is broken. `compute_prompt_breakdown` imports a symbol that no longer exists (`xavani_cli/prompt_size.py:68`). I ran that function and got an ImportError. I also ran the console command and it fell through to a chat request. No cold start measurement exists today. The design intent is one build per session, then a database read.

## 10. Licence and transplant decisions

The project licence is MIT (`LICENSE:1`). Assembly code, cache markers and the session restore path stay as they are. The dependency register tracks third-party terms (`research/dependency-licences.md:1`). One listed package has an unknown licence (`research/dependency-licences.md:13`). That entry needs review before any transplant. We rewrite the measurement path. It carries our own code and no third-party terms. A rewrite has no licence risk.

## 11. Five things worth taking

1. Tiered assembly with volatile content last (`agent/system_prompt.py:244`). The order keeps the changing blocks at the tail.
2. Prompt reuse from the session row (`agent/conversation_loop.py:229`). This survives a fresh process per message.
3. Rebuild on compression, session resume and branch or fork (`agent/conversation_compression.py:491`, `xavani_cli/cli_commands_mixin.py:1293`, `xavani_cli/cli_commands_mixin.py:1660`). The trigger set is explicit, not time-based.
4. A date-only timestamp (`agent/system_prompt.py:309`). Rebuilds within one day stay byte-identical.
5. Sorted tool schemas (`tools/registry.py:670`). The order is deterministic across processes.

## 12. Five things we refuse

1. Repository state inside the cached string (`agent/context_prefetch.py:118`). Risk: every commit changes the prefix for new sessions.
2. A prompt-size command that cannot run (`xavani_cli/prompt_size.py:68`). Risk: no budget number at all.
3. Two sources of truth for skill placement. The builder appends the index to stable (`agent/system_prompt.py:189`). The diagnostic says volatile (`xavani_cli/prompt_size.py:257`). Risk: a future breakpoint lands in the wrong place.
4. A prompt hash column with no writer (`xavani_state.py:796`). Risk: duplicate prompts grow the database.
5. Two disagreeing iteration caps (`run_agent.py:385`, `agent/iteration_budget.py:25`). Risk: operators cannot predict the stop point.
