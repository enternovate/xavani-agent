# Harness rules

60 rules. Each rule states a behaviour, the evidence for it, and the crate that
owns it. A rule without a source is deleted. `holds` means the behaviour exists
today and the cited evidence proves it. `gap` means Part 7 builds it or proves it.

Format: `N. Rule. Source: path or basis row. Home: crate. State: holds or gap.`

## Core loop, `xv-core`

1. One turn is a bounded loop. The loop tests the call count and the remaining budget. Source: `agent/conversation_loop.py:765`. Home: `xv-core`. State: holds.
2. The step cap has one owner. The value lives in one place and the loop reads it. Source: `agent/agent_init.py:95` and the duplicate at `run_agent.py:385`. Home: `xv-core`. State: gap.
3. A grace call may run once past the cap so the model can answer. Source: `agent/conversation_loop.py:787`. Home: `xv-core`. State: holds.
4. Every exit sets exactly one reason from a closed set. Source: `agent/turn_completion_explainer.py:60` to `:120`. Home: `xv-core`. State: holds.
5. A turn that ends on a text answer sets `text_response`. Source: `agent/conversation_loop.py:4065`. Home: `xv-core`. State: holds.
6. A user cancel sets `interrupted_by_user` and keeps the partial turn. Source: `agent/conversation_loop.py:772`. Home: `xv-core`. State: holds.
7. A spent budget sets `budget_exhausted` and reports the cap it hit. Source: `agent/conversation_loop.py:787`. Home: `xv-core`. State: holds.
8. A stuck turn stops at 8 identical failing calls. Source: `agent/conversation_loop.py:3355`. Home: `xv-core`. State: holds.
9. A soft stuck reminder fires at 5 identical calls and resets on any different call. Source: `agent/iteration_budget.py:41` and the stuck path. Home: `xv-core`. State: gap.
10. The turn writes its cost record before it returns, including a failed turn. Source: `agent/usage_pricing.py:749`. Home: `xv-core`. State: holds.
11. The loop owns no tool knowledge. A tool call resolves through one registry entry. Source: `tools/registry.py:706`. Home: `xv-core`. State: holds.
12. A post-turn hook runs after the answer and cannot change it. Source: `agent/conversation_loop.py:10`. Home: `xv-core`. State: holds.

## Context, `xv-ctx`

13. Context pressure is measured in tokens and not in characters. Source: `agent/context_engine.py:50`. Home: `xv-ctx`. State: holds.
14. The exact count comes from the provider usage block when it is present. Source: `agent/context_compressor.py:626`. Home: `xv-ctx`. State: holds.
15. The estimate divides characters by four and rounds up. Source: `agent/model_metadata.py:1738`. Home: `xv-ctx`. State: holds.
16. An image costs a flat token figure and one figure serves the whole engine. Source: the split between `agent/context_compressor.py:87` and `agent/model_metadata.py:1749`. Home: `xv-ctx`. State: gap.
17. Elision starts at 0.60 of the window. Source: basis B5 and the policy in Part 3. Home: `xv-ctx`. State: gap.
18. Summarization starts at 0.85 of the window. Source: basis B5. Home: `xv-ctx`. State: gap.
19. The recent window is 0.30 of the window and never fewer than 2 turns. Source: basis B5. Home: `xv-ctx`. State: gap.
20. A tool body over 24,000 characters is elided to a stub with a recall id. Source: basis B5 and `tools/budget_config.py:21`. Home: `xv-ctx`. State: gap.
21. The preamble and the recent window are never elided. Source: `agent/context_compressor.py:532` and `:533`. Home: `xv-ctx`. State: holds.
22. Pruning runs before summarization. Source: `agent/context_compressor.py:1563`. Home: `xv-ctx`. State: holds.
23. Assembly is deterministic. The same history yields the same bytes. Source: Part 3, task P3.T5. Home: `xv-ctx`. State: gap.
24. A summary failure either aborts or is loud. It never drops the middle in silence. Source: `agent/context_compressor.py:542`. Home: `xv-ctx`. State: gap.

## Prompt, `xv-prompt`

25. The prefix is the system prompt plus the sorted tool schemas plus the repo map. Source: `agent/system_prompt.py:64`. Home: `xv-prompt`. State: gap.
26. The prefix carries no timestamp, no session id and no file mtime. Source: `agent/context_prefetch.py:118` and `agent/system_prompt.py:309`. Home: `xv-prompt`. State: gap.
27. Tool schemas sort by name so the block is byte stable. Source: `tools/registry.py:670`. Home: `xv-prompt`. State: holds.
28. Volatile data enters the first user message after the breakpoint. Source: `agent/conversation_loop.py:918`. Home: `xv-prompt`. State: holds.
29. A cache breakpoint sits at the end of the system block. Source: `agent/prompt_caching.py:96`. Home: `xv-prompt`. State: holds.
30. The engine uses at most 4 breakpoints. Source: `agent/prompt_caching.py:99`. Home: `xv-prompt`. State: holds.
31. The prompt has a token budget and not only per-file caps. Source: `xavani_cli/prompt_size.py:68`, which cannot run today. Home: `xv-prompt`. State: gap.
32. A prompt change updates a snapshot and an ADR. Source: Part 3, task QA6. Home: `xv-prompt`. State: gap.

## Tools, `xv-tools`

33. Every tool declares a name, a description, a JSON schema, a read-only flag and a parallel-safe flag. Source: `tools/registry.py:706`. Home: `xv-tools`. State: gap.
34. The default surface is 30 to 35 tools and the rest sit behind a flag. Source: basis B2 and Part 5, task P5.T6. Home: `xv-tools`. State: gap.
35. A path resolves through one guard before any read or write. Source: `tools/path_security.py:46`. Home: `xv-tools`. State: gap.
36. The guard rejects a path outside the workspace root. Source: Part 2, task P2.T1. Home: `xv-tools`. State: gap.
37. The guard rejects a symlink escape. Source: Part 2, task P2.T1. Home: `xv-tools`. State: gap.
38. The guard rejects a credential name class. Source: Part 2, task P2.T1. Home: `xv-tools`. State: gap.
39. A write requires a fresh read with a matching content hash. Source: Part 2, task P2.T2. Home: `xv-tools`. State: gap.
40. At most 8 read-only calls run at once and a test proves the peak. Source: `agent/tool_executor.py:64`. Home: `xv-tools`. State: gap.
41. A write and a read on overlapping paths are serialized. Source: `agent/tool_executor.py:194`. Home: `xv-tools`. State: gap.
42. One result is capped at 100,000 characters. Source: `tools/budget_config.py:21`. Home: `xv-tools`. State: holds.
43. One turn is capped at 200,000 characters. Source: `tools/budget_config.py:22`. Home: `xv-tools`. State: holds.
44. A result over the cap becomes a file plus a pointer. Source: `tools/budget_config.py:23`. Home: `xv-tools`. State: holds.
45. Guard rules run before dispatch and a block returns a normal result. Source: `agent/tool_guardrails.py:245`. Home: `xv-tools`. State: holds.
46. An error names the fix and not a code. Source: Part 2, task SUP6. Home: `xv-tools`. State: gap.

## Provider, `xv-provider`

47. A provider is chosen from effort and profile and never silently downgraded. Source: basis B2 and Part 4, task P4.T6. Home: `xv-provider`. State: gap.
48. Every provider streams deltas, tool calls and usage with cache fields. Source: Part 4, task P7.T1. Home: `xv-provider`. State: gap.
49. The voice stage runs in the adapter and not at a call site. Source: Part 3, task P5V.T5. Home: `xv-provider`. State: gap.
50. A key comes from the keychain, then the environment, then a file with mode 0600. Source: Part 4, task P7.T2. Home: `xv-provider`. State: gap.
51. A key never enters a prompt and never enters a log. Source: `agent/redact.py` and Part 1, task A2.8. Home: `xv-provider`. State: holds.
52. A hung call has a timeout it cannot outlive. Source: `agent/api_call_watchdog.py:12`. Home: `xv-provider`. State: gap.

## Policy, `xv-policy`

53. Effort levels carry hard caps on context, steps and dollars. Source: basis B12 and Part 4, task P4.T2. Home: `xv-policy`. State: gap.
54. Planning is decided by the policy table and not by the model. Source: basis B5 and Part 4, task P4.T3. Home: `xv-policy`. State: gap.
55. Only four typed subagents exist. Source: basis B3 and Part 4, task P4.T5. Home: `xv-policy`. State: gap.
56. A child cap is 50 steps and 600 seconds, with 3 children at once and depth 1. Source: `tools/delegate_tool.py:522`, `:523`, `:142`, `:143`. Home: `xv-policy`. State: holds.
57. A child status is honest. A child that hit its cap never reads as completed. Source: `tools/delegate_tool.py:1698` and `:1744`. Home: `xv-policy`. State: gap.

## Skills, plan and bench

58. A skill is a data file with a 57 character trigger and it loads only when the model names it. Source: basis B9 and Part 3, task P5.T2. Home: `xv-skills`. State: gap.
59. A task closes on stored evidence and not on a look. Source: Part 4, task D4. Home: `xv-plan`. State: gap.
60. A benchmark reports cost and wall time beside the score, and a held-out split. Source: basis B12 and Part 10, task SUP10. Home: `xv-bench`. State: gap.

## Counts

| State | Rules |
| --- | --- |
| holds | 25 |
| gap | 35 |
| total | 60 |
